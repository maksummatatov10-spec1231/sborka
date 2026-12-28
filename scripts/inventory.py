#!/usr/bin/env python3
"""
Inventory a Minecraft modpack archive (.zip of a launcher instance, or .mrpack).

For every jar in mods/ it extracts mod metadata from:
  - fabric.mod.json          (Fabric)
  - quilt.mod.json           (Quilt)
  - META-INF/neoforge.mods.toml (NeoForge)
  - META-INF/mods.toml       (Forge)

Outputs:
  inventory/mods.json      - machine readable manifest of every jar
  inventory/mods.txt       - one jar per line
  inventory/structure.json - every file in the archive with size
  inventory/report.md      - human readable report
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import sys
import zipfile
from collections import Counter, defaultdict

MOD_DIRS = ("mods", "mods/1.21.2", "mods/26.1.2", "mods/26.1")
SKIP_DIRS = ("saves", "logs", "crash-reports", "screenshots", "backups", "schematics")


def toml_blocks(text: str, table: str) -> list[str]:
    """Very small TOML helper: return the raw text of every [[table]] block."""
    out, cur, inside = [], [], False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("[["):
            if inside:
                out.append("\n".join(cur))
                cur = []
            inside = stripped.lower() == f"[[{table.lower()}]]"
            continue
        if stripped.startswith("[") and inside:
            out.append("\n".join(cur))
            cur, inside = [], False
            continue
        if inside:
            cur.append(line)
    if inside:
        out.append("\n".join(cur))
    return out


def toml_value(block: str, key: str) -> str | None:
    m = re.search(rf'^\s*{key}\s*=\s*"([^"]*)"', block, re.M)
    return m.group(1) if m else None


def parse_forge_toml(text: str) -> dict:
    mods = {}
    blocks = toml_blocks(text, "mods")
    for block in blocks:
        mid = toml_value(block, "modId")
        if not mid:
            continue
        mods[mid] = {
            "id": mid,
            "name": toml_value(block, "displayName") or mid,
            "version": toml_value(block, "version") or "unknown",
        }
    mc = set()
    for block in toml_blocks(text, "dependencies"):
        for line in block.splitlines():
            if re.search(r'modId\s*=\s*"minecraft"', line):
                continue
        m = re.findall(r'modId\s*=\s*"minecraft"[\s\S]{0,400}?versionRange\s*=\s*"([^"]*)"', block)
        mc.update(m)
    return {"mods": mods, "minecraft": sorted(mc)}


def read_jar(data: bytes) -> dict:
    info = {"loader": None, "mods": [], "minecraft": [], "fabric_api_needed": None}
    try:
        jar = zipfile.ZipFile(io.BytesIO(data))
    except Exception as exc:  # not a zip
        info["error"] = f"not a zip: {exc}"
        return info
    names = set(jar.namelist())

    if "fabric.mod.json" in names:
        info["loader"] = "fabric"
        try:
            meta = json.loads(jar.read("fabric.mod.json").decode("utf-8", "replace"))
        except Exception as exc:
            info["error"] = f"bad fabric.mod.json: {exc}"
            return info
        entries = [meta] if "id" in meta else []
        for key in ("jars",):  # nested jars (jiJ)
            for nested in meta.get(key, []) or []:
                entries.append(nested if isinstance(nested, dict) else {})
        for entry in entries:
            if not isinstance(entry, dict) or not entry.get("id"):
                continue
            depends = entry.get("depends") or {}
            mc = depends.get("minecraft")
            if isinstance(mc, str):
                mc = [mc]
            info["mods"].append(
                {
                    "id": entry.get("id"),
                    "name": entry.get("name") or entry.get("id"),
                    "version": entry.get("version") or "unknown",
                    "authors": entry.get("authors") or [],
                    "environment": entry.get("environment"),
                    "depends": sorted(depends.keys()) if isinstance(depends, dict) else [],
                }
            )
            if mc:
                info["minecraft"].extend(mc)
            if isinstance(depends, dict) and "fabric-api" in depends:
                info["fabric_api_needed"] = depends["fabric-api"]
        return info

    if "quilt.mod.json" in names:
        info["loader"] = "quilt"
        try:
            meta = json.loads(jar.read("quilt.mod.json").decode("utf-8", "replace"))
            ql = meta.get("quilt_loader", {})
            info["mods"].append(
                {
                    "id": ql.get("id"),
                    "name": ql.get("metadata", {}).get("name") or ql.get("id"),
                    "version": str(ql.get("version", "unknown")),
                    "authors": [],
                    "environment": ql.get("metadata", {}).get("environment"),
                    "depends": [],
                }
            )
        except Exception as exc:
            info["error"] = f"bad quilt.mod.json: {exc}"
        return info

    for toml_name, loader in (("META-INF/neoforge.mods.toml", "neoforge"), ("META-INF/mods.toml", "forge")):
        if toml_name in names:
            info["loader"] = loader
            parsed = parse_forge_toml(jar.read(toml_name).decode("utf-8", "replace"))
            info["mods"] = [
                {**m, "authors": [], "environment": None, "depends": []} for m in parsed["mods"].values()
            ]
            info["minecraft"] = parsed["minecraft"]
            return info

    # --- legacy Forge (1.7.10 – 1.12.2): mcmod.info -------------------------
    if "mcmod.info" in names:
        info["loader"] = "forge-legacy"
        raw = jar.read("mcmod.info").decode("utf-8", "replace")
        try:
            parsed = json.loads(raw)
        except Exception:
            try:  # some old jars wrap the JSON in an array with trailing commas
                parsed = json.loads(re.sub(r",\s*([\]}])", r"\1", raw))
            except Exception as exc:
                info["error"] = f"bad mcmod.info: {exc}"
                return info
        if isinstance(parsed, dict):
            parsed = parsed.get("modList") or parsed.get("modlist") or [parsed]
        for entry in parsed or []:
            if not isinstance(entry, dict):
                continue
            mid = entry.get("modid") or entry.get("modId")
            if not mid:
                continue
            info["mods"].append(
                {
                    "id": mid,
                    "name": entry.get("name") or mid,
                    "version": entry.get("version") or "unknown",
                    "authors": [entry.get("authorList")] if entry.get("authorList") else [],
                    "environment": None,
                    "depends": list(entry.get("requiredMods") or []),
                }
            )
            if entry.get("mcversion"):
                info["minecraft"].append(entry["mcversion"])
        if not info["mods"]:
            info["error"] = "mcmod.info without usable entries"
        return info

    info["loader"] = "unknown"
    return info


def sha(data: bytes) -> tuple[str, str]:
    return hashlib.sha1(data).hexdigest(), hashlib.sha512(data).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("archive", help="path to .zip / .mrpack")
    ap.add_argument("-o", "--out", default="inventory")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    archive = zipfile.ZipFile(args.archive)

    structure = []
    mods = []
    dirs = Counter()
    total = 0

    for entry in archive.infolist():
        if entry.is_dir():
            continue
        name = entry.filename
        top = name.split("/")[0] + "/" if "/" in name else "(root)"
        if top.lower() in {d + "/" for d in SKIP_DIRS}:
            continue
        dirs[top] += 1
        structure.append({"path": name, "size": entry.file_size})
        total += entry.file_size

        lower = name.lower()
        if not lower.endswith(".jar"):
            continue
        parent = os.path.basename(os.path.dirname(name)).lower()
        if parent not in {"mods", "1.21.2", "26.1.2", "26.1"}:
            continue
        data = archive.read(entry)
        info = read_jar(data)
        s1, s512 = sha(data)
        mods.append(
            {
                "file": os.path.basename(name),
                "path": name,
                "size": entry.file_size,
                "sha1": s1,
                "sha512": s512,
                **info,
            }
        )

    mods.sort(key=lambda m: m["file"].lower())
    with open(os.path.join(args.out, "mods.json"), "w") as fh:
        json.dump({"archive": os.path.basename(args.archive), "mod_count": len(mods), "mods": mods}, fh, indent=2)
    with open(os.path.join(args.out, "mods.txt"), "w") as fh:
        for m in mods:
            fh.write(m["file"] + "\n")
    with open(os.path.join(args.out, "structure.json"), "w") as fh:
        json.dump({"total_size": total, "top_dirs": dict(dirs.most_common()), "files": structure}, fh, indent=1)

    loaders = Counter(m["loader"] for m in mods)
    lines = [
        f"# Inventory: {os.path.basename(args.archive)}",
        "",
        f"- files: {len(structure)}",
        f"- unpacked size: {total / 1e9:.2f} GB",
        f"- jars in mods/: {len(mods)}",
        f"- loaders: " + ", ".join(f"{k}={v}" for k, v in loaders.most_common()),
        "",
        "## Top level folders",
        "",
    ]
    for d, c in dirs.most_common():
        lines.append(f"- `{d}` — {c} files")
    lines += ["", "## Mods", "", "| # | file | mod id | name | version | mc | loader |", "|---|---|---|---|---|---|---|"]
    for i, m in enumerate(mods, 1):
        first = m["mods"][0] if m["mods"] else {}
        mc = ",".join(sorted(set(m["minecraft"])))[:40]
        lines.append(
            f"| {i} | `{m['file']}` | `{first.get('id','?')}` | {first.get('name','?')} | "
            f"`{first.get('version','?')}` | `{mc}` | {m['loader']} |"
        )
    with open(os.path.join(args.out, "report.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"inventoried {len(mods)} jars, {len(structure)} files, {total/1e9:.2f} GB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
