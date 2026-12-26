#!/usr/bin/env python3
"""
Resolve mods on CurseForge without an API key.

Discovery trick: api.cfwidget.com returns the full public file list of a project
(no key, no Cloudflare), including per-file loader + game version tags, so we can
ask "does this project have a Fabric build for 26.1.2?" and get the exact file.

Hashes: the .mrpack format needs sha1+sha512 of every jar, and CurseForge does not
publish them, so the file is downloaded once, hashed, and thrown away.

Input : mapping/cf_candidates.tsv   (<label>\t<curseforge slug>)
Output: mapping/cf_verified.json, mapping/cf_verified.md
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
}
CFWIDGET = "https://api.cfwidget.com/minecraft/mc-mods/{slug}"
CDN_TEMPLATES = (
    "https://mediafilez.forgecdn.net/files/{a}/{b}/{name}",
    "https://edge.forgecdn.net/files/{a}/{b}/{name}",
    "https://media.forgecdn.net/files/{a}/{b}/{name}",
)


def fetch(url: str, timeout: int = 90) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def fetch_json(url: str):
    try:
        return json.loads(fetch(url).decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise
    except Exception:
        return None


def pick_file(project: dict, mc: str, loader: str) -> dict | None:
    best = None
    for f in project.get("files") or []:
        versions = [str(v).lower() for v in (f.get("versions") or [])]
        if mc.lower() not in versions:
            continue
        if loader.lower() not in versions:
            continue
        if not str(f.get("name", "")).lower().endswith(".jar"):
            continue
        key = f.get("uploaded_at") or ""
        if best is None or key > (best.get("uploaded_at") or ""):
            best = f
    return best


def cdn_url(file_id: int, name: str) -> list[str]:
    a, b = file_id // 1000, file_id % 1000
    return [tpl.format(a=a, b=b, name=urllib.parse.quote(name)) for tpl in CDN_TEMPLATES]


def head_ok(url: str) -> bool:
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return r.status == 200
    except Exception:
        return False


def download_and_hash(url: str) -> dict | None:
    try:
        data = fetch(url, timeout=300)
    except Exception:
        return None
    if not data:
        return None
    return {
        "sha1": hashlib.sha1(data).hexdigest(),
        "sha512": hashlib.sha512(data).hexdigest(),
        "size": len(data),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", default="mapping/cf_candidates.tsv")
    ap.add_argument("--out", default="mapping")
    ap.add_argument("--mc", default="26.1.2")
    ap.add_argument("--loader", default="fabric")
    ap.add_argument("--no-hash", action="store_true", help="skip downloading jars (fast dry run)")
    args = ap.parse_args()

    results = {}
    for line in open(args.candidates, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = [p.strip() for p in line.split("\t") if p.strip()]
        if len(parts) < 2:
            continue
        label, slug = parts[0], parts[1]
        project = fetch_json(CFWIDGET.format(slug=slug))
        if not project:
            results[label] = {"label": label, "slug": slug, "status": "not_found"}
            print(f"{'not_found':<16} {label[:40]:<40} -> {slug}", flush=True)
            time.sleep(0.4)
            continue

        f = pick_file(project, args.mc, args.loader)
        if not f:
            results[label] = {
                "label": label,
                "slug": slug,
                "title": project.get("title"),
                "project_id": project.get("id"),
                "status": "no_target_build",
            }
            print(f"{'no_target_build':<16} {label[:40]:<40} -> {slug}", flush=True)
            time.sleep(0.4)
            continue

        entry = {
            "label": label,
            "slug": slug,
            "title": project.get("title"),
            "project_id": project.get("id"),
            "status": "ok",
            "file_id": f["id"],
            "filename": f["name"],
            "display": f.get("display"),
            "uploaded_at": f.get("uploaded_at"),
            "size": f.get("filesize"),
        }
        urls = cdn_url(f["id"], f["name"])
        entry["candidates_urls"] = urls
        chosen = next((u for u in urls if head_ok(u)), None)
        entry["url"] = chosen
        if chosen and not args.no_hash:
            h = download_and_hash(chosen)
            if h:
                entry.update(h)
            else:
                entry["status"] = "download_failed"
        elif not chosen:
            entry["status"] = "cdn_404"
        results[label] = entry
        print(f"{entry['status']:<16} {label[:40]:<40} -> {slug:<28} {f['name'][:50]}", flush=True)
        time.sleep(0.4)

    os.makedirs(args.out, exist_ok=True)
    json.dump(results, open(os.path.join(args.out, "cf_verified.json"), "w"), indent=2, ensure_ascii=False)

    ok = {k: v for k, v in results.items() if v["status"] == "ok"}
    lines = [f"# CurseForge: проверка кандидатов под {args.mc} / {args.loader}", "",
             f"- проверено: {len(results)}, найдено сборок: {len(ok)}", "",
             "| мод Компота | проект на CurseForge | файл | размер |", "|---|---|---|---|"]
    for label, v in results.items():
        if v["status"] == "ok":
            lines.append(f"| {label} | [{v['title']}](https://www.curseforge.com/minecraft/mc-mods/{v['slug']}) | `{v['filename']}` | {(v.get('size') or 0)/1e6:.1f} MB |")
        else:
            lines.append(f"| {label} | ❌ {v['status']} (`{v['slug']}`) | — | — |")
    open(os.path.join(args.out, "cf_verified.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"\nok={len(ok)} / {len(results)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
