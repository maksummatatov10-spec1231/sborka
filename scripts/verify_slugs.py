#!/usr/bin/env python3
"""
Verify hand-picked candidate mods (slug or search query) against Modrinth for a
target Minecraft version + loader.

Input file format (tab separated, '#' starts a comment):
    <source jar or #group>	<modrinth slug>|?<search query>

Output: mapping/verified.json  +  mapping/verified.md
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resolve import API, http_json, project_versions, search  # noqa: E402


def lookup(spec: str, mc: str, loader: str) -> dict:
    spec = spec.strip()
    if not spec:
        return {"status": "empty"}
    if spec.startswith("?"):  # explicit search query
        hits = search(spec[1:], mc, loader, limit=6)
        if not hits:
            return {"status": "not_found", "query": spec[1:], "tried": [h["slug"] for h in hits]}
        best = hits[0]
        slug, title = best["slug"], best.get("title")
    else:
        proj = http_json(f"{API}/project/{spec}")
        if not proj:
            return {"status": "not_found", "query": spec}
        slug, title = proj["slug"], proj.get("title")

    versions = project_versions(slug, mc, loader)
    if not versions:
        return {"status": "no_target_build", "slug": slug, "title": title}
    versions.sort(key=lambda v: v.get("date_published", ""), reverse=True)
    ver = versions[0]
    primary = next((f for f in ver["files"] if f.get("primary")), ver["files"][0])
    return {
        "status": "ok",
        "slug": slug,
        "title": title,
        "version_number": ver.get("version_number"),
        "filename": primary["filename"],
        "url": primary["url"],
        "size": primary.get("size"),
        "sha1": primary["hashes"].get("sha1"),
        "sha512": primary["hashes"].get("sha512"),
        "published": ver.get("date_published"),
        "loaders": ver.get("loaders"),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default="mapping/proposals.tsv")
    ap.add_argument("--out", default="mapping")
    ap.add_argument("--mc", default="26.1.2")
    ap.add_argument("--loader", default="fabric")
    args = ap.parse_args()

    results = {}
    for line in open(args.file, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            print("skip malformed line:", line, flush=True)
            continue
        source, spec = parts[0].strip(), parts[1].strip()
        res = lookup(spec, args.mc, args.loader)
        results[source] = {"spec": spec, **res}
        print(f"{res['status']:<16} {source[:44]:<44} -> {spec:<28} {(res.get('version_number') or '')}", flush=True)
        time.sleep(0.15)

    os.makedirs(args.out, exist_ok=True)
    json.dump({"target": {"minecraft": args.mc, "loader": args.loader}, "results": results},
              open(os.path.join(args.out, "verified.json"), "w"), indent=2, ensure_ascii=False)

    ok = {k: v for k, v in results.items() if v["status"] == "ok"}
    lines = [f"# Проверка кандидатов для {args.mc}/{args.loader}", "",
             f"- проверено: {len(results)}, найдено сборок: {len(ok)}", "",
             "| исходный мод | проект | версия |", "|---|---|---|"]
    for src, v in results.items():
        if v["status"] == "ok":
            lines.append(f"| `{src}` | [{v['title']}](https://modrinth.com/mod/{v['slug']}) | `{v['version_number']}` |")
        else:
            lines.append(f"| `{src}` | ❌ {v['status']} (`{v['spec']}`) | — |")
    open(os.path.join(args.out, "verified.md"), "w").write("\n".join(lines) + "\n")
    print(f"\nok={len(ok)} / {len(results)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
