#!/usr/bin/env python3
"""
Build the ported modpack.

  base    : the Vulkan Optimization .mrpack (optimisation foundation, always kept)
  curated : mapping/curated.json — the mods of the source build that really exist
            for the target Minecraft version + loader

For every curated project the newest compatible version is pulled from the
Modrinth API, its *required* dependencies are resolved recursively, renderer
conflicts with VulkanMod are dropped, and everything is packed into a .mrpack
together with the base pack's overrides.

Runs on a GitHub runner (needs outbound internet to api.modrinth.com).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile

API = "https://api.modrinth.com/v2"
UA = "sborka-port/1.0 (github actions)"

CONFLICT_WITH_VULKANMOD = {
    "sodium", "embeddium", "rubidium", "magnesium", "optifine", "optifabric", "iris",
    "oculus", "canvas", "nvidium", "sodium-extra", "reeses-sodium-options",
}


def http_json(url: str, tries: int = 4):
    delay = 2.0
    for attempt in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as fh:
                return json.loads(fh.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            time.sleep(delay * (attempt + 1))
        except Exception:
            time.sleep(delay * (attempt + 1))
    return None


def newest_version(slug_or_id: str, mc: str, loader: str) -> dict | None:
    q = urllib.parse.urlencode({"game_versions": json.dumps([mc]), "loaders": json.dumps([loader])})
    versions = http_json(f"{API}/project/{slug_or_id}/version?{q}") or []
    if not versions:
        return None
    versions.sort(key=lambda v: v.get("date_published", ""), reverse=True)
    return versions[0]


def version_by_id(version_id: str) -> dict | None:
    return http_json(f"{API}/version/{version_id}")


def primary_file(version: dict) -> dict:
    files = version.get("files") or []
    return next((f for f in files if f.get("primary")), files[0])


def entry_from_version(version: dict, project: dict | None) -> dict:
    f = primary_file(version)
    client_side = (project or {}).get("client_side", "required")
    server_side = (project or {}).get("server_side", "required")
    return {
        "path": f"mods/{f['filename']}",
        "hashes": {"sha1": f["hashes"]["sha1"], "sha512": f["hashes"]["sha512"]},
        "env": {
            "client": "required" if client_side in ("required", "optional") else "unsupported",
            "server": "unsupported" if server_side == "unsupported" else "required",
        },
        "downloads": [f["url"]],
        "fileSize": f.get("size", 0),
        "_project_id": version.get("project_id"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--curated", default="mapping/curated.json")
    ap.add_argument("--cf", default="mapping/cf_verified.json", help="CurseForge resolver output")
    ap.add_argument("--outdir", default="dist")
    ap.add_argument("--name", default="Компот 9.3 → Vulkan 26.1.2")
    ap.add_argument("--version-id", default="kompot-9.3-26.1.2-v1")
    args = ap.parse_args()

    curated = json.load(open(args.curated, encoding="utf-8"))
    mc = curated["target"]["minecraft"]
    loader = curated["target"]["loader"]

    base = zipfile.ZipFile(args.base)
    base_index = json.loads(base.read("modrinth.index.json"))
    loader_version = base_index["dependencies"].get("fabric-loader", "0.20.1")
    if base_index["dependencies"].get("minecraft") != mc:
        print(f"! base pack targets {base_index['dependencies'].get('minecraft')}, expected {mc}")

    files: list[dict] = []
    seen_projects: set[str] = set()
    seen_files: set[str] = set()
    log: list[str] = []

    def add(entry: dict, origin: str, label: str = "") -> bool:
        pid = entry.get("_project_id") or ""
        fname = os.path.basename(entry["path"]).lower()
        if fname in seen_files or (pid and pid in seen_projects):
            return False
        if pid in CONFLICT_WITH_VULKANMOD:
            log.append(f"- ❌ `{label or fname}` — конфликт с VulkanMod, пропущен")
            return False
        entry.pop("_project_id", None)
        files.append(entry)
        seen_files.add(fname)
        if pid:
            seen_projects.add(pid)
        return True

    base_mods = []
    for entry in base_index["files"]:
        pid = (re.search(r"/data/([A-Za-z0-9]+)/", entry["downloads"][0]) or [None, ""])[1]
        entry.setdefault("_project_id", pid)
        if add(entry, "base"):
            base_mods.append(os.path.basename(entry["path"]))
    log.append(f"- ✅ база Vulkan Optimization: {len(base_mods)} модов")

    included: list[dict] = []
    skipped: list[dict] = []

    for item in curated["include"]:
        slug = item["slug"]
        version = newest_version(slug, mc, loader)
        if not version:
            skipped.append({**item, "reason": "нет сборки под целевую версию"})
            log.append(f"- ⚠️ `{slug}` — сборки под {mc} {loader} больше нет, пропущен")
            continue
        project = http_json(f"{API}/project/{slug}") or {}
        entry = entry_from_version(version, project)
        if not add(entry, "kompot", slug):
            skipped.append({**item, "reason": "дубликат"})
            continue
        included.append(
            {
                "slug": project.get("slug", slug),
                "title": project.get("title", slug),
                "version_number": version.get("version_number"),
                "filename": primary_file(version)["filename"],
                "kind": item.get("kind", "port"),
                "from": item.get("from", ""),
                "downloads": project.get("downloads"),
            }
        )
        time.sleep(0.1)

    # --- recursive required dependencies -----------------------------------
    resolved_dep_slugs: set[str] = set()
    dep_added: list[dict] = []

    def resolve_deps(version: dict, depth: int = 0):
        if depth > 4:
            return
        for dep in version.get("dependencies") or []:
            if dep.get("dependency_type") != "required":
                continue
            pid = dep.get("project_id")
            vid = dep.get("version_id")
            if not pid or pid in seen_projects:
                continue
            dep_version = version_by_id(vid) if vid else newest_version(pid, mc, loader)
            if not dep_version:
                continue
            dep_project = http_json(f"{API}/project/{pid}") or {}
            entry = entry_from_version(dep_version, dep_project)
            if add(entry, "dependency", dep_project.get("slug", pid)):
                dep_added.append({"slug": dep_project.get("slug", pid), "title": dep_project.get("title"), "version_number": dep_version.get("version_number")})
                resolve_deps(dep_version, depth + 1)
            time.sleep(0.1)

    for item in curated["include"]:
        slug = item["slug"]
        if slug in resolved_dep_slugs:
            continue
        resolved_dep_slugs.add(slug)
        version = newest_version(slug, mc, loader)
        if version:
            resolve_deps(version)

    log.append(f"- 🔗 обязательных зависимостей добавлено: {len(dep_added)}")

    # --- CurseForge additions ----------------------------------------------
    # Моды, которых нет на Modrinth под 26.1.2, но которые публикуются на CurseForge.
    cf_taken: list[dict] = []
    cf_path = args.cf
    if os.path.exists(cf_path):
        cf = json.load(open(cf_path, encoding="utf-8"))
        curated_slugs = {i["slug"] for i in curated["include"]}
        for label, item in cf.items():
            if item.get("status") != "ok":
                continue
            if item.get("slug") in curated_slugs:
                continue  # уже взято с Modrinth
            entry = {
                "path": f"mods/{item['filename']}",
                "hashes": {"sha1": item["sha1"], "sha512": item["sha512"]},
                "env": {"client": "required", "server": "required"},
                "downloads": [item["url"]],
                "fileSize": item.get("size", 0),
            }
            if add(entry, "curseforge", item.get("title") or label):
                cf_taken.append({
                    "label": label,
                    "title": item.get("title") or label,
                    "slug": item.get("slug"),
                    "filename": item["filename"],
                    "version": item.get("display"),
                })
        log.append(f"- 🟠 добавлено с CurseForge: {len(cf_taken)}")
    else:
        log.append("- 🟠 файл CurseForge-резолва не найден, шаг пропущен")

    index = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": args.version_id,
        "name": args.name,
        "summary": "Сборка Компота, перенесённая на Minecraft 26.1.2 (Fabric) с Vulkan-рендером",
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
    report = [
        f"# {args.name}",
        "",
        f"- Minecraft **{mc}**, Fabric, fabric-loader `{loader_version}`",
        f"- файл: `{out_path}`",
        f"- всего модов: **{len(files)}** (из них перенесено из Компота: {len(included)},"
        f" зависимостей: {len(dep_added)}, с CurseForge: {len(cf_taken)})",
        f"- суммарный вес: {total / 1e6:.1f} MB",
        "",
        "## Перенесённые моды",
        "",
        "| мод | версия | тип | исходник |",
        "|---|---|---|---|",
    ]
    for m in sorted(included, key=lambda x: x["title"].lower()):
        kind = "порт" if m["kind"] == "port" else "аналог"
        report.append(f"| [{m['title']}](https://modrinth.com/mod/{m['slug']}) | `{m['version_number']}` | {kind} | `{m['from']}` |")
    report += ["", "## Автоматически подтянутые зависимости", "", "| мод | версия |", "|---|---|"]
    for d in sorted(dep_added, key=lambda x: str(x["title"]).lower()):
        report.append(f"| {d['title']} | `{d['version_number']}` |")
    if cf_taken:
        report += ["", "## Добавлено с CurseForge", "", "| мод | файл | версия |", "|---|---|---|"]
        for c in sorted(cf_taken, key=lambda x: str(x["title"]).lower()):
            report.append(f"| [{c['title']}](https://www.curseforge.com/minecraft/mc-mods/{c['slug']}) | `{c['filename']}` | {c['version'] or '—'} |")
    report += ["", "## База: Vulkan Optimization 26.1.2-6.2", "", "| файл |", "|---|"]
    for b in sorted(base_mods):
        report.append(f"| `{b}` |")
    if skipped:
        report += ["", "## Пропущено при сборке", "", "| проект | причина |", "|---|---|"]
        for s in skipped:
            report.append(f"| `{s['slug']}` | {s['reason']} |")
    report += ["", "## Лог", ""] + log
    open(os.path.join(args.outdir, "BUILD-REPORT.md"), "w").write("\n".join(report) + "\n")
    json.dump(index, open(os.path.join(args.outdir, "modrinth.index.json"), "w"), indent=2, ensure_ascii=False)

    print(f"built {out_path}: {len(files)} files, {total/1e6:.1f} MB, ported={len(included)}, deps={len(dep_added)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
