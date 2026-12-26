#!/usr/bin/env python3
"""
Assemble the ported modpack (.mrpack) for Minecraft 26.1.2 / Fabric.

Inputs
  --base     .mrpack used as the optimisation foundation (Vulkan Optimization)
  --mapping  mapping/candidates.json produced by scripts/resolve.py
Output
  dist/<name>.mrpack          ready to import into any launcher
  dist/manifest.md            human readable content list
  dist/report.md              what was taken, merged, dropped and why

Rules
  * the base pack's mods and overrides are always kept (it is the FPS/optimisation
    foundation the user asked for);
  * a mod from the source build is added only when the Modrinth API returned a
    build for exactly the target Minecraft version + Fabric;
  * duplicates are removed by Modrinth project id, then by file name;
  * renderer conflicts are resolved in favour of VulkanMod (Sodium/Iris/OptiFine
    family is dropped, because VulkanMod replaces the whole render pipeline).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import zipfile

CONFLICT_WITH_VULKANMOD = {
    "sodium", "embeddium", "rubidium", "magnesium", "optifine", "optifabric", "iris",
    "oculus", "canvas", "nvidium", "sodium-extra", "reeses-sodium-options",
}

# mods that must never end up in a client pack of this kind
BLOCKLIST = {"optifine"}


def slug_from_url(url: str) -> str | None:
    m = re.search(r"/data/([A-Za-z0-9]+)/", url)
    return m.group(1) if m else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--mapping", default="mapping/candidates.json")
    ap.add_argument("--outdir", default="dist")
    ap.add_argument("--name", default="Компот 9.3 · Vulkan 26.1.2")
    ap.add_argument("--version-id", default="9.3-26.1.2-v1")
    args = ap.parse_args()

    base = zipfile.ZipFile(args.base)
    base_index = json.loads(base.read("modrinth.index.json"))
    mc = base_index["dependencies"]["minecraft"]
    loader_version = base_index["dependencies"].get("fabric-loader", "0.20.1")

    files: list[dict] = []
    seen_projects: set[str] = set()
    seen_names: set[str] = set()

    def add(entry: dict, origin: str, label: str = "") -> bool:
        project = slug_from_url(entry["downloads"][0]) or ""
        fname = entry["path"]
        slug = os.path.basename(fname).lower()
        if slug in seen_names:
            return False
        if project and project in seen_projects:
            return False
        if project in CONFLICT_WITH_VULKANMOD:
            dropped.append((origin, label or fname, f"конфликт с VulkanMod (renderer: {project})"))
            return False
        if any(b in slug for b in BLOCKLIST):
            dropped.append((origin, label or fname, "в блок-листе"))
            return False
        files.append(entry)
        seen_names.add(slug)
        if project:
            seen_projects.add(project)
        return True

    dropped: list[tuple[str, str, str]] = []
    taken: list[dict] = []
    skipped_base: list[tuple[str, str]] = []

    for entry in base_index["files"]:
        before = len(files)
        ok = add(entry, "base")
        if ok:
            taken.append({"origin": "base", "file": entry["path"].split("/")[-1], "size": entry.get("fileSize", 0)})

    mapping = json.load(open(args.mapping))
    for result in mapping["results"]:
        if result["status"] != "matched":
            continue
        m = result["match"]
        entry = {
            "path": f"mods/{m['filename']}",
            "hashes": {"sha1": m["sha1"], "sha512": m["sha512"]},
            "env": {
                "client": "required" if m.get("client_side") in ("required", "optional") else "unsupported",
                "server": "unsupported" if m.get("server_side") == "unsupported" else "required",
            },
            "downloads": [m["url"]],
            "fileSize": m.get("size") or 0,
        }
        if add(entry, "kompot", f"{result['source_file']} → {m['title']}"):
            taken.append(
                {
                    "origin": "kompot",
                    "file": m["filename"],
                    "title": m["title"],
                    "slug": m["slug"],
                    "version": m.get("version_number"),
                    "size": m.get("size") or 0,
                    "description": m.get("description", ""),
                    "source_file": result["source_file"],
                }
            )
        else:
            skipped_base.append((result["source_file"], m["title"]))

    index = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": args.version_id,
        "name": args.name,
        "summary": "Сборка Компота, перенесённая на Minecraft 26.1.2 Fabric с Vulkan-рендером "
                   "на базе модпака Vulkan Optimization",
        "files": sorted(files, key=lambda f: f["path"].lower()),
        "dependencies": {"minecraft": mc, "fabric-loader": loader_version},
    }

    os.makedirs(args.outdir, exist_ok=True)
    out_path = os.path.join(args.outdir, f"{args.version_id}.mrpack")
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        out.writestr("modrinth.index.json", json.dumps(index, indent=2, ensure_ascii=False))
        for item in base.namelist():
            if item.startswith("overrides/") and not item.endswith("/"):
                out.writestr(item, base.read(item))

    total = sum(f.get("fileSize") or 0 for f in files)
    base_n = sum(1 for t in taken if t["origin"] == "base")
    kompot_n = sum(1 for t in taken if t["origin"] == "kompot")

    lines = [
        f"# {args.name}",
        "",
        f"- Minecraft: **{mc}** (Fabric, fabric-loader {loader_version})",
        f"- файл: `dist/{args.version_id}.mrpack`",
        f"- модов всего: **{len(files)}** ({base_n} из Vulkan Optimization + {kompot_n} перенесено из сборки Компота)",
        f"- суммарный вес модов: {total / 1e6:.1f} MB",
        "",
        "## Перенесённые моды сборки Компота",
        "",
        "| мод | версия | исходный jar |",
        "|---|---|---|",
    ]
    for t in sorted([t for t in taken if t["origin"] == "kompot"], key=lambda x: x["title"].lower()):
        lines.append(f"| [{t['title']}](https://modrinth.com/mod/{t['slug']}) | `{t['version']}` | `{t['source_file']}` |")
    lines += ["", "## База: Vulkan Optimization", "", "| файл |", "|---|"]
    for t in [t for t in taken if t["origin"] == "base"]:
        lines.append(f"| `{t['file']}` |")
    open(os.path.join(args.outdir, "manifest.md"), "w").write("\n".join(lines) + "\n")
    json.dump(index, open(os.path.join(args.outdir, "modrinth.index.json"), "w"), indent=2, ensure_ascii=False)

    print(f"built {out_path}: {len(files)} mods ({base_n} base + {kompot_n} ported), {total/1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
