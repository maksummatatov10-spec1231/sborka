#!/usr/bin/env python3
"""Inspect Modrinth metadata for the library mods that the pack still misses."""
import json
import urllib.parse
import urllib.request

UA = {"User-Agent": "sborka-pack/1.0 (modpack porting)"}
API = "https://api.modrinth.com/v2"


def get(path, **params):
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def search(q, limit=8, versions=None):
    facets = []
    if versions:
        facets.append([f"versions:{v}" for v in versions])
    params = {"query": q, "limit": limit}
    if facets:
        params["facets"] = json.dumps(facets)
    d = get("/search", **params)
    print(f"\n-- search {q!r} ({'26.1.2' if versions else 'any'}) -> {d.get('total_hits')} hits")
    for hit in d.get("hits", []):
        print(f"   {hit['slug']:<32} {hit.get('title','')[:40]:<42} loaders={hit.get('categories')} "
              f"versions={','.join(hit.get('versions', [])[-4:])}")


def versions(slug, game="26.1.2"):
    try:
        vs = get(f"/project/{slug}/version", game_versions=json.dumps([game]))
    except Exception as exc:
        print(f"\n-- {slug}: ERROR {exc!r}")
        return []
    print(f"\n-- {slug} versions for {game}: {len(vs)}")
    for v in vs[:6]:
        for fl in v.get("files", []):
            print(f"     file {fl.get('filename')} primary={fl.get('primary')} size={fl.get('size')} url={fl.get('url','')[:60]}")
        deps = [(d.get("project_id"), d.get("dependency_type"), d.get("version_id")) for d in v.get("dependencies", [])]
        print(f"   {v['version_number']:<28} {v['loaders']} {v['date_published'][:10]} deps={deps[:4]}")
    return vs


print("===== library hunt =====")
for slug in ("codecui", "codec-ui", "codecui-lib"):
    try:
        p = get(f"/project/{slug}")
        print(f"project {slug}: {p.get('title')} / {p.get('slug')}")
    except Exception as exc:
        print(f"project {slug}: ERROR {exc!r}")

search("codecui")
search("aaa particles")
search("codec ui moonlight")
search("yumi")
search("common protection api")
search("codec", versions=["26.1.2"])
search("config lib mehvahdjukaar", versions=["26.1.2"])

print("\n===== moonlight / supplementaries version matrix =====")
versions("aaa-particles")
versions("moonlight")
versions("supplementaries")
try:
    p = get("/project/moonlight")
    print("moonlight title:", p.get("title"), "updated:", p.get("updated"))
except Exception as exc:
    print("moonlight project ERROR", repr(exc))

print("\n===== author projects (mehvahdjukaar) =====")
for user in ("mehvahdjukaar", "MehVahdJukaar"):
    try:
        ps = get(f"/user/{user}/projects")
        print(f"{user}: {len(ps)} projects")
        for p in ps:
            print(f"   {p.get('slug'):<34} {p.get('title')}  loaders={p.get('loaders')} updated={str(p.get('updated'))[:10]}")
        break
    except Exception as exc:
        print(f"{user}: ERROR {exc!r}")

print("\n===== description greps (codec / library notes) =====")
for slug in ("moonlight", "supplementaries", "dummmmmmy", "amendments"):
    try:
        p = get(f"/project/{slug}")
    except Exception as exc:
        print(f"{slug}: ERROR {exc!r}")
        continue
    body = p.get("body") or ""
    hits = [ln.strip() for ln in body.splitlines() if "codec" in ln.lower() or "librar" in ln.lower()]
    print(f"\n-- {slug}: title={p.get('title')} loaders={p.get('loaders')} game_versions={p.get('game_versions', [])[-4:]}")
    for ln in hits[:12]:
        print("   ", ln[:220])
