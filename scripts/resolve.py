#!/usr/bin/env python3
"""
Resolve every mod of the source pack against Modrinth for a target
Minecraft version + loader.

Input : inventory/mods.json   (produced by scripts/inventory.py)
Output: mapping/candidates.json, mapping/report.md

For each source jar we build a set of search queries (clean file name, mod ids,
known alias table), ask the Modrinth search API restricted to the target
version/loader, score the hits and, for the best hit that passes the score
threshold, pull the newest compatible version (url + hashes) for the pack.
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.modrinth.com/v2"
UA = "sborka-port/1.0 (github actions; contact: repo owner)"

# ---------------------------------------------------------------- aliases ----
# Hand curated: source mod id / file-name fragment -> Modrinth slug or search
# query. Only used to steer the automated search, everything is still verified
# against the Modrinth API afterwards.
ALIASES: dict[str, str] = {
    # optimisation / performance (the ones we actually want on 26.1.2)
    "betterfps": "betterfps",
    "foamfix": "foamfix",
    "phosphor": "phosphor",
    "vanillafix": "vanillafix",
    "surge": "surge",
    "texfix": "texfix",
    "fastcraft": "fastcraft",
    "optifine": "optifine",
    "entityculling": "entityculling",
    "ferritecore": "ferritecore",
    "krypton": "krypton",
    "lithium": "lithium",
    "sodium": "sodium",
    "iris": "iris",
    "indium": "indium",
    "lazy-dfu": "lazy-dfu",
    "modernfix": "modernfix",
    "clumps": "clumps",
    "chunk-pregenerator": "chunk-pregenerator",
    "ai-improvements": "ai-improvements",
    "dynamic-fps": "dynamic-fps",
    "immediatelyfast": "immediatelyfast",
    "moreculling": "moreculling",
    "noisium": "noisium",
    "particle-core": "particle-core",
    "scalablelux": "scalablelux",
    "vulkanmod": "vulkanmod",
    "vmp": "vmp-fabric",
    "c2me": "c2me-fabric",
    # QoL / client
    "journeymap": "journeymap",
    "xaeros-minimap": "xaeros-minimap",
    "xaeros-world-map": "xaeros-world-map",
    "jei": "jei",
    "rei": "rei",
    "wthit": "wthit",
    "hwyla": "hwyla",
    "mouse-tweaks": "mouse-tweaks",
    "controlling": "controlling",
    "modmenu": "modmenu",
    "zoomify": "zoomify",
    "optigui": "optigui",
    "appleskin": "appleskin",
    "inventory-profiles-next": "inventory-profiles-next",
    "item-scroller": "item-scroller",
    "shulkerboxtooltip": "shulkerboxtooltip",
    # content that has a living modern port
    "twilightforest": "twilightforest",
    "buildcraft": "buildcraft",
    "bibliocraft": "bibliocraft",
    "chisel": "chisel",
    "chiseled-me": "chisels-bits",
    "worldedit": "worldedit",
    "baubles": "baubles",
    "blockcraftery": "blockcraftery",
    "carpenters-blocks": "carpenters-blocks",
    "architecturecraft": "architecturecraft",
    "aperture": "aperture",
    "blockbuster": "blockbuster",
    "mca": "mca",
    "customnpcs": "customnpcs",
    "decocraft": "decocraft",
    "malisisdoors": "malisisdoors",
    "vehicle-mod": "immersive-vehicles",
    "flans": "immersive-vehicles",
    "techguns": "techguns",
    "trapcraft": "trapcraft",
    "simpleplanes": "simpleplanes",
    "vending": "vending-block",
    "secretroomsmod": "secretroomsmod",
    "mutantbeasts": "mutant-monsters",
    "zombie-awareness": "zombie-awareness",
    "waterframes": "waterframes",
    "webdisplays": "webdisplays",
    "gravestone": "gravestone-mod",
    "aquaculture": "aquaculture",
}

NOISE = re.compile(
    r"""(?ix)
     mc?1\.(?:7|8|12|16|18|19|20)(?:\.\d+)?      # mc versions
    |1\.1[0-9](?:\.\d+)?
    |forge|fabric|universal|compot[-_ ]?edition
    |(?:^|[-_ ])v?\d+(?:\.\d+)+[a-z]?           # version numbers
    |(?:^|[-_ ])b(?:eta)?\d+
    |(?:^|[-_ ])\d{2}[a-z]{3}\d{2}              # 05jul20
    |sources?|dev|dist|all|alpha|beta|pre\d*
    |\(.*?\)|\[.*?\]
    """,
)


def norm_tokens(text: str) -> list[str]:
    text = re.sub(r"\.jar$", "", text, flags=re.I)
    text = NOISE.sub(" ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text.lower())
    return [t for t in text.split() if len(t) > 2]


def http_json(url: str, tries: int = 4):
    delay = 2.0
    for attempt in range(tries):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=45) as fh:
                return json.loads(fh.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code in (429, 500, 502, 503, 504):
                time.sleep(delay * (attempt + 1))
                continue
            if exc.code == 404:
                return None
            raise
        except Exception:
            time.sleep(delay * (attempt + 1))
    return None


def search(query: str, mc: str, loader: str, limit: int = 8) -> list[dict]:
    facets = json.dumps([["versions:%s" % mc], ["categories:%s" % loader], ["project_type:mod"]])
    url = f"{API}/search?" + urllib.parse.urlencode(
        {"query": query, "facets": facets, "limit": limit, "index": "relevance"}
    )
    data = http_json(url) or {}
    return data.get("hits", [])


def project_versions(slug: str, mc: str, loader: str) -> list[dict]:
    q = urllib.parse.urlencode(
        {"game_versions": json.dumps([mc]), "loaders": json.dumps([loader])}
    )
    data = http_json(f"{API}/project/{slug}/version?{q}")
    return data or []


def compact(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def score(hit: dict, tokens: list[str], query: str) -> float:
    """Blend token overlap (handles 'Journey Map' vs 'journeymap') with a
    compact character similarity (handles 'Twilight Forest' vs 'twilightforest')."""
    title_tokens = set(norm_tokens(hit.get("title", "")))
    slug_tokens = set(re.split(r"[-_ ]", hit.get("slug", "").lower()))
    want = set(tokens)
    overlap = len(want & (title_tokens | slug_tokens)) / len(want) if want else 0.0

    want_c = compact(" ".join(tokens) or query)
    q_c = compact(query)
    sim_title = difflib.SequenceMatcher(None, want_c, compact(hit.get("title", ""))).ratio()
    sim_slug = difflib.SequenceMatcher(None, q_c, compact(hit.get("slug", ""))).ratio()
    exact = 1.0 if hit.get("slug", "").lower() == query.lower() else 0.0
    return round(max(overlap, sim_title, sim_slug) + 0.25 * exact, 3)


def resolve_one(mod: dict, mc: str, loader: str, min_score: float = 0.6) -> dict:
    file_tokens = norm_tokens(mod["file"])
    ids = [m["id"] for m in mod.get("mods", []) if m.get("id")]
    queries: list[str] = []
    for ident in ids:
        if ident in ALIASES:
            queries.append(ALIASES[ident])
        queries.append(ident.replace("_", " "))
    cleaned = " ".join(file_tokens)
    if cleaned:
        queries.append(cleaned)
    head = cleaned.split(" ")[0] if cleaned else ""
    if head and head in ALIASES:
        queries.append(ALIASES[head])

    seen, tried = set(), []
    alts: list[dict] = []
    best = None
    for query in queries:
        if not query or query in seen:
            continue
        seen.add(query)
        hits = search(query, mc, loader)
        tried.append(query)
        for hit in hits:
            s = score(hit, file_tokens or query.split(), query)
            alts.append({"score": s, "slug": hit.get("slug"), "title": hit.get("title")})
            if s < min_score:
                continue
            if best is None or s > best[0]:
                best = (s, hit, query)
        if best and best[0] >= 1.0:
            break
        time.sleep(0.12)

    result = {
        "source_file": mod["file"],
        "source_ids": ids,
        "size": mod.get("size"),
        "queries": tried,
        "status": "missing",
        "match": None,
        "alternatives": sorted(
            {a["slug"]: a for a in alts if a["slug"]}.values(), key=lambda a: -a["score"]
        )[:3],
    }
    if best:
        s, hit, query = best
        versions = project_versions(hit["slug"], mc, loader)
        if versions:
            versions.sort(key=lambda v: v.get("date_published", ""), reverse=True)
            ver = versions[0]
            primary = next((f for f in ver["files"] if f.get("primary")), ver["files"][0])
            result.update(
                {
                    "status": "matched",
                    "score": s,
                    "match": {
                        "slug": hit["slug"],
                        "title": hit.get("title"),
                        "description": hit.get("description"),
                        "downloads": hit.get("downloads"),
                        "project_id": hit.get("project_id"),
                        "version_id": ver["id"],
                        "version_number": ver.get("version_number"),
                        "published": ver.get("date_published"),
                        "filename": primary["filename"],
                        "url": primary["url"],
                        "size": primary.get("size"),
                        "sha1": primary["hashes"].get("sha1"),
                        "sha512": primary["hashes"].get("sha512"),
                        "client_side": hit.get("client_side"),
                        "server_side": hit.get("server_side"),
                    },
                }
            )
        else:
            result.update(
                {
                    "status": "project_without_target_build",
                    "score": s,
                    "match": {"slug": hit["slug"], "title": hit.get("title"), "description": hit.get("description")},
                }
            )
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inventory", default="inventory/mods.json")
    ap.add_argument("--out", default="mapping")
    ap.add_argument("--mc", default="26.1.2")
    ap.add_argument("--loader", default="fabric")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--min-score", type=float, default=0.72)
    args = ap.parse_args()

    inv = json.load(open(args.inventory))
    mods = inv["mods"]
    if args.limit:
        mods = mods[: args.limit]

    os.makedirs(args.out, exist_ok=True)
    results = []
    for i, mod in enumerate(mods, 1):
        try:
            res = resolve_one(mod, args.mc, args.loader, args.min_score)
        except Exception as exc:  # keep going, one bad mod must not kill the run
            res = {
                "source_file": mod["file"],
                "source_ids": [],
                "status": "error",
                "error": repr(exc),
                "match": None,
            }
        results.append(res)
        print(f"[{i}/{len(mods)}] {res['status']:<28} {mod['file'][:55]:<55} -> {(res.get('match') or {}).get('slug','-')}", flush=True)

    json.dump({"target": {"minecraft": args.mc, "loader": args.loader}, "results": results}, open(os.path.join(args.out, "candidates.json"), "w"), indent=2)

    matched = [r for r in results if r["status"] == "matched"]
    partial = [r for r in results if r["status"] == "project_without_target_build"]
    missing = [r for r in results if r["status"] == "missing"]
    errors = [r for r in results if r["status"] == "error"]

    lines = [
        f"# Сопоставление модов сборки Компота с {args.mc} / {args.loader}",
        "",
        f"- всего модов в исходной сборке: **{len(results)}**",
        f"- найдено с рабочей сборкой под {args.mc} {args.loader}: **{len(matched)}**",
        f"- проект есть, но нет сборки под {args.mc}: **{len(partial)}**",
        f"- не найдено на Modrinth: **{len(missing)}**",
        f"- ошибок запроса: **{len(errors)}**",
        "",
        "## Совместимые моды",
        "",
        "| исходный jar | проект | версия | файл |",
        "|---|---|---|---|",
    ]
    for r in matched:
        m = r["match"]
        lines.append(f"| `{r['source_file']}` | [{m['title']}](https://modrinth.com/mod/{m['slug']}) | `{m['version_number']}` | `{m['filename']}` |")
    lines += ["", "## Проект есть, но без сборки под целевую версию", "", "| исходный jar | проект |", "|---|---|"]
    for r in partial:
        m = r["match"]
        lines.append(f"| `{r['source_file']}` | [{m['title']}](https://modrinth.com/mod/{m['slug']}) |")
    lines += [
        "",
        "## Не найдено автоматически (нужна ручная проверка)",
        "",
        "| исходный jar | близкие результаты поиска |",
        "|---|---|",
    ]
    for r in missing:
        alts = ", ".join(f"[{a['title']}](https://modrinth.com/mod/{a['slug']}) ({a['score']})" for a in r.get("alternatives", []))
        lines.append(f"| `{r['source_file']}` | {alts or '—'} |")
    if errors:
        lines += ["", "## Ошибки", ""]
        for r in errors:
            lines.append(f"- `{r['source_file']}` — `{r.get('error')}`")
    open(os.path.join(args.out, "report.md"), "w").write("\n".join(lines) + "\n")

    print(f"\nmatched={len(matched)} partial={len(partial)} missing={len(missing)} errors={len(errors)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
