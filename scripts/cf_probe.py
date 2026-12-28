#!/usr/bin/env python3
"""Probe: what we can actually read from cfwidget + search engines on a runner."""
import json, re, urllib.parse, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}

def get(url, raw=False, timeout=40):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
        return data if raw else data.decode("utf-8", "replace")

def show(title, fn):
    print(f"\n===== {title} =====", flush=True)
    try:
        fn()
    except Exception as e:
        print("ERROR:", repr(e), flush=True)

def cfwidget_keys():
    d = json.loads(get("https://api.cfwidget.com/minecraft/mc-mods/jei"))
    print("keys:", sorted(d.keys()))
    files = d.get("files") or []
    print("files:", len(files))
    if files:
        print("first file:", json.dumps(files[0], ensure_ascii=False)[:900])
        tar = [f for f in files if any(v.get("game") == "26.1.2" for v in f.get("versions") or [])]
        print("26.1.2 files:", len(tar))
        for f in tar[:2]:
            print("  ", json.dumps(f, ensure_ascii=False)[:500])

def cfwidget_by_id():
    d = json.loads(get("https://api.cfwidget.com/238222"))
    print("by id ok:", d.get("title"), "files:", len(d.get("files") or []))

def ddg():
    q = "site:curseforge.com/minecraft/mc-mods techguns"
    html = get("https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(q))
    links = re.findall(r'curseforge\.com/minecraft/mc-mods/([a-z0-9\-]+)', html)
    print("ddg html len:", len(html), "slugs:", sorted(set(links))[:10])

def bing():
    q = "site:curseforge.com/minecraft/mc-mods techguns"
    html = get("https://www.bing.com/search?q=" + urllib.parse.quote(q))
    links = re.findall(r'curseforge\.com/minecraft/mc-mods/([a-z0-9\-]+)', html)
    print("bing html len:", len(html), "slugs:", sorted(set(links))[:10])

def lite_ddg():
    q = "techguns curseforge"
    html = get("https://lite.duckduckgo.com/lite/?q=" + urllib.parse.quote(q))
    links = re.findall(r'curseforge\.com/minecraft/mc-mods/([a-z0-9\-]+)', html)
    print("lite ddg len:", len(html), "slugs:", sorted(set(links))[:10])

for name, fn in [
    ("cfwidget keys/jei", cfwidget_keys),
    ("cfwidget by id", cfwidget_by_id),
    ("duckduckgo html", ddg),
    ("bing", bing),
    ("lite duckduckgo", lite_ddg),
]:
    show(name, fn)
