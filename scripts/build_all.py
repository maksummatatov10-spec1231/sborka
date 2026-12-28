#!/usr/bin/env python3
"""
Build the ported modpack.

  base    : the Vulkan Optimization .mrpack (optimisation foundation, always kept)
  curated : mapping/curated.json — mods of the source build that really exist for the
            target Minecraft version + loader, with optional `pin` / `skip`
  cf      : mapping/cf_verified.json — mods resolved on CurseForge

For every curated project the best compatible version is pulled from the Modrinth
API, its *required* dependencies are resolved recursively (with a fallback chain, so
libraries tagged 26.1/26.1.1 still satisfy 26.1.2 mods), renderer conflicts with
VulkanMod are dropped, unresolved requirements are reported, and everything is
packed into a .mrpack together with the base pack's overrides.

Runs on a GitHub runner (needs outbound internet to api.modrinth.com).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

API = "https://api.modrinth.com/v2"
UA = "sborka-port/1.0 (github actions)"

CONFLICT_WITH_VULKANMOD = {
    "sodium", "embeddium", "rubidium", "magnesium", "optifine", "optifabric", "iris",
    "oculus", "canvas", "nvidium", "sodium-extra", "reeses-sodium-options",
}

# Версии игры, которые считаются совместимыми с целевой (хотфиксы одной линейки).
FALLBACK_MC = ["26.1", "26.1.1"]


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


def versions_for(slug_or_id: str, game_versions: list[str], loader: str) -> list[dict]:
    q = urllib.parse.urlencode(
        {"game_versions": json.dumps(game_versions), "loaders": json.dumps([loader])}
    )
    data = http_json(f"{API}/project/{slug_or_id}/version?{q}") or []
    data.sort(key=lambda v: v.get("date_published", ""), reverse=True)
    return data


def pick_version(slug_or_id: str, mc: str, loader: str, pin: str | None = None,
                 allow_fallback: bool = True) -> tuple[dict | None, str]:
    """Return (version, how) using a fallback chain: exact mc -> hotfixes -> loader only."""
    chain = [mc] + (FALLBACK_MC if allow_fallback else [])
    for i, gv in enumerate(chain):
        versions = versions_for(slug_or_id, [gv], loader)
        if pin:
            for v in versions:
                if pin in (v.get("id"), v.get("version_number")):
                    return v, f"pin/{gv}"
        if versions:
            return versions[0], ("exact" if i == 0 else f"fallback:{gv}")
    return None, "none"


def compact(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def slug_by_name(name: str) -> str | None:
    """Dependencies sometimes arrive without project_id, only a file name.
    Ask Modrinth search and accept the hit whose slug/title matches the name."""
    base = re.sub(r"[-_.]?v?\d[\w.+\-]*\.jar$", "", name or "", flags=re.I)
    base = base or name
    query = re.sub(r"[^A-Za-z0-9]+", " ", base).strip()
    if not query:
        return None
    q = urllib.parse.urlencode({"query": query, "limit": 5, "facets": json.dumps([["project_type:mod"]])})
    data = http_json(f"{API}/search?{q}") or {}
    target = compact(base)
    for hit in data.get("hits", []):
        if compact(hit.get("slug", "")) == target or compact(hit.get("title", "")) == target \
           or target in compact(hit.get("slug", "")) or compact(hit.get("title", "")) in target:
            return hit["slug"]
    return None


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
    ap.add_argument("--cf", default="mapping/cf_verified.json")
    ap.add_argument("--outdir", default="dist")
    ap.add_argument("--name", default="Компот 9.3 → Vulkan 26.1.2")
    ap.add_argument("--version-id", default="kompot-9.3-26.1.2-v3")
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
    unresolved: list[dict] = []

    def add(entry: dict, label: str = "") -> str:
        pid = entry.get("_project_id") or ""
        fname = os.path.basename(entry["path"]).lower()
        if fname in seen_files or (pid and pid in seen_projects):
            return "duplicate"
        if pid in CONFLICT_WITH_VULKANMOD:
            return "renderer-conflict"
        entry.pop("_project_id", None)
        files.append(entry)
        seen_files.add(fname)
        if pid:
            seen_projects.add(pid)
        return "ok"

    # --- base ---------------------------------------------------------------
    base_mods = []
    skipped_base: list[str] = []
    base_skip_raw = curated.get("base_skip") or []
    base_skip = [(e["file"].lower() if isinstance(e, dict) else e.lower()) for e in base_skip_raw]
    base_reason = {e["file"].lower(): e.get("reason", "") for e in base_skip_raw if isinstance(e, dict)}
    for entry in base_index["files"]:
        fname_l = os.path.basename(entry["path"]).lower()
        hit = next((t for t in base_skip if t in fname_l), None)
        if hit:
            skipped_base.append(os.path.basename(entry["path"]))
            log.append(f"- ⛔️ из базы убран `{os.path.basename(entry['path'])}` "
                       f"({base_reason.get(hit, 'несовместим с Vulkan-пакетом')})")
            continue
        pid = (re.search(r"/data/([A-Za-z0-9]+)/", entry["downloads"][0]) or [None, ""])[1]
        entry["_project_id"] = pid
        if add(entry) == "ok":
            base_mods.append(os.path.basename(entry["path"]))
    log.append(f"- ✅ база Vulkan Optimization: {len(base_mods)} модов")

    # --- curated ------------------------------------------------------------
    included: list[dict] = []
    skipped: list[dict] = []
    versions_cache: dict[str, dict] = {}

    pin_map: dict[str, str] = curated.get("dep_pins", {}) or {}
    skip_map: dict[str, str] = {}
    for item in curated["include"]:
        if item.get("skip"):
            skip_map[item["slug"]] = item.get("skip_reason", "помечен skip в curated.json")

    seen_curated: set[str] = set()
    for item in curated["include"]:
        slug = item["slug"]
        if slug in skip_map:
            if slug not in seen_curated:
                skipped.append({"slug": slug, "reason": skip_map[slug]})
                seen_curated.add(slug)
            continue
        if slug in seen_curated:
            continue
        seen_curated.add(slug)
        version, how = pick_version(slug, mc, loader, item.get("pin"))
        if not version:
            skipped.append({"slug": slug, "reason": f"нет сборки под {mc}/{loader}"})
            log.append(f"- ⚠️ `{slug}` — сборки под {mc} {loader} нет")
            continue
        project = http_json(f"{API}/project/{slug}") or {}
        entry = entry_from_version(version, project)
        verdict = add(entry, slug)
        if verdict != "ok":
            skipped.append({"slug": slug, "reason": verdict})
            continue
        versions_cache[slug] = version
        included.append({
            "slug": project.get("slug", slug),
            "title": project.get("title", slug),
            "version_number": version.get("version_number"),
            "filename": primary_file(version)["filename"],
            "kind": item.get("kind", "port"),
            "from": item.get("from", ""),
            "how": how,
        })
        if how.startswith("fallback"):
            log.append(f"- ↪️ `{slug}` взят из {how} (тот же хотфикс-ряд)")
        time.sleep(0.08)

    # --- recursive required dependencies -----------------------------------
    dep_added: list[dict] = []

    def resolve_deps(version: dict, depth: int = 0):
        if depth > 5:
            return
        for dep in version.get("dependencies") or []:
            if dep.get("dependency_type") != "required":
                continue
            pid = dep.get("project_id")
            vid = dep.get("version_id")
            if not pid:
                guess = slug_by_name(dep.get("file_name") or "")
                if not guess:
                    continue
                versions = versions_for(guess, [mc], loader)
                if not versions:
                    versions = versions_for(guess, FALLBACK_MC, loader)
                if versions:
                    project = http_json(f"{API}/project/{guess}") or {}
                    if add(entry_from_version(versions[0], project)) == "ok":
                        dep_added.append({"slug": project.get("slug", guess),
                                          "title": project.get("title", guess),
                                          "version_number": versions[0].get("version_number")})
                continue
            if pid in seen_projects:
                continue
            dep_version = None
            if pin_map:
                pre = http_json(f"{API}/project/{pid}") or {}
                pin = pin_map.get(pre.get("slug") or "")
                if pin:
                    dep_version, how_pin = pick_version(pid, mc, loader, pin)
                    if dep_version:
                        log.append(f"- 📌 `{pre.get('slug')}` запинен на {dep_version.get('version_number')} ({how_pin})")
            if not dep_version and vid:
                dep_version = http_json(f"{API}/version/{vid}")
            if not dep_version:
                dep_version, _how = pick_version(pid, mc, loader)
            if not dep_version:
                dep_project = http_json(f"{API}/project/{pid}") or {}
                unresolved.append({"project": dep_project.get("slug") or pid,
                                   "needed_by": version.get("project_id")})
                continue
            dep_project = http_json(f"{API}/project/{pid}") or {}
            entry = entry_from_version(dep_version, dep_project)
            if add(entry) == "ok":
                dep_added.append({"slug": dep_project.get("slug", pid),
                                  "title": dep_project.get("title"),
                                  "version_number": dep_version.get("version_number")})
                resolve_deps(dep_version, depth + 1)
            time.sleep(0.08)

    unresolved_ids: set[str] = set()

    def collect_unresolved(version: dict, depth: int = 0):
        """Second pass: remember which project ids stayed unresolved."""
        if depth > 5:
            return
        for dep in version.get("dependencies") or []:
            if dep.get("dependency_type") != "required":
                continue
            pid = dep.get("project_id")
            if pid and pid in seen_projects:
                continue
            if pid and pid in unresolved_ids:
                continue
            if pid:
                unresolved_ids.add(pid)

    for dep_item in curated.get("extra_deps", []):
        if isinstance(dep_item, dict):
            slug = dep_item.get("slug")
            dep_pin = dep_item.get("pin")
        else:
            slug, dep_pin = dep_item, None
        if not slug or slug in seen_curated:
            continue
        version, how = pick_version(slug, mc, loader, dep_pin)
        if not version:
            log.append(f"- ⚠️ extra-dependency `{slug}` недоступна под {mc}")
            continue
        project = http_json(f"{API}/project/{slug}") or {}
        if add(entry_from_version(version, project)) == "ok":
            dep_added.append({"slug": project.get("slug", slug),
                              "title": project.get("title", slug),
                              "version_number": version.get("version_number")})
            versions_cache[f"extra:{slug}"] = version
            log.append(f"- ➕ extra-dependency `{slug}` ({how})")

    for slug, version in list(versions_cache.items()):
        if slug.startswith("extra:"):
            continue
        resolve_deps(version)
    for slug, version in list(versions_cache.items()):
        collect_unresolved(version)
    log.append(f"- 🔗 обязательных зависимостей добавлено: {len(dep_added)}")
    if unresolved:
        names = ", ".join(sorted({u["project"] for u in unresolved}))
        log.append(f"- ⚠️ не найдено обязательных зависимостей: {names}")

    if unresolved_ids:
        broken = []
        for item in list(included):
            version = versions_cache.get(item["slug"])
            if not version:
                continue
            needs = [d for d in (version.get("dependencies") or [])
                     if d.get("dependency_type") == "required" and d.get("project_id") in unresolved_ids]
            if not needs:
                continue
            broken.append(item)
            included.remove(item)
            fname = item["filename"].lower()
            files[:] = [f for f in files if os.path.basename(f["path"]).lower() != fname]
            seen_files.discard(fname)
            skipped.append({"slug": item["slug"],
                            "reason": "удалён: обязательная зависимость недоступна под "
                                      f"{mc} ({', '.join(str(n.get('file_name') or n.get('project_id')) for n in needs)})"})
        if broken:
            log.append(f"- ❌ удалены из-за недоступных зависимостей: {', '.join(i['slug'] for i in broken)}")

    # --- CurseForge additions ----------------------------------------------
    cf_taken: list[dict] = []
    if os.path.exists(args.cf):
        cf = json.load(open(args.cf, encoding="utf-8"))
        curated_slugs = {i["slug"] for i in curated["include"]}
        for label, item in cf.items():
            if item.get("status") != "ok" or item.get("slug") in curated_slugs:
                continue
            entry = {
                "path": f"mods/{item['filename']}",
                "hashes": {"sha1": item["sha1"], "sha512": item["sha512"]},
                "env": {"client": "required", "server": "required"},
                "downloads": [item["url"]],
                "fileSize": item.get("size", 0),
            }
            if add(entry) == "ok":
                cf_taken.append({"label": label, "title": item.get("title") or label,
                                 "slug": item.get("slug"), "filename": item["filename"],
                                 "version": item.get("display")})
        log.append(f"- 🟠 добавлено с CurseForge: {len(cf_taken)}")
    else:
        log.append("- 🟠 файл CurseForge-резолва не найден, шаг пропущен")

    # --- write --------------------------------------------------------------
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
        f"- всего модов: **{len(files)}** (перенесено из Компота: {len(included)},"
        f" зависимостей: {len(dep_added)}, с CurseForge: {len(cf_taken)})",
        f"- суммарный вес: {total / 1e6:.1f} MB",
        "",
        "## Перенесённые моды",
        "",
        "| мод | версия | тип | источник версии | исходник |",
        "|---|---|---|---|---|",
    ]
    for m in sorted(included, key=lambda x: x["title"].lower()):
        kind = "порт" if m["kind"] == "port" else "аналог"
        report.append(f"| [{m['title']}](https://modrinth.com/mod/{m['slug']}) | `{m['version_number']}` |"
                      f" {kind} | {m['how']} | `{m['from']}` |")
    if dep_added:
        report += ["", "## Автоматически подтянутые зависимости", "", "| мод | версия |", "|---|---|"]
        for d in sorted(dep_added, key=lambda x: str(x["title"]).lower()):
            report.append(f"| {d['title']} | `{d['version_number']}` |")
    if cf_taken:
        report += ["", "## Добавлено с CurseForge", "", "| мод | файл | версия |", "|---|---|---|"]
        for c in sorted(cf_taken, key=lambda x: str(x["title"]).lower()):
            report.append(f"| [{c['title']}](https://www.curseforge.com/minecraft/mc-mods/{c['slug']}) |"
                          f" `{c['filename']}` | {c['version'] or '—'} |")
    report += ["", "## База: Vulkan Optimization 26.1.2-6.2", "", "| файл |", "|---|"]
    for b in sorted(base_mods):
        report.append(f"| `{b}` |")
    if skipped:
        report += ["", "## Пропущено при сборке", "", "| проект | причина |", "|---|---|"]
        for s in skipped:
            report.append(f"| `{s['slug']}` | {s['reason']} |")
    if unresolved:
        report += ["", "## Не найдены обязательные зависимости", "",
                   "| зависимость | нужна моду (project id) |", "|---|---|"]
        for u in {u["project"]: u for u in unresolved}.values():
            report.append(f"| `{u['project']}` | `{u['needed_by']}` |")
    report += ["", "## Лог", ""] + log
    open(os.path.join(args.outdir, "BUILD-REPORT.md"), "w", encoding="utf-8").write("\n".join(report) + "\n")
    json.dump(index, open(os.path.join(args.outdir, "modrinth.index.json"), "w"), indent=2, ensure_ascii=False)

    print(f"built {out_path}: {len(files)} files, {total/1e6:.1f} MB,"
          f" curated={len(included)}, deps={len(dep_added)}, cf={len(cf_taken)},"
          f" unresolved={len({u['project'] for u in unresolved})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
