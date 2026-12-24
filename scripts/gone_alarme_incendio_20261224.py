#!/usr/bin/env python3
"""EU: serve 410 for /blog/alarme-incendio-obrigatorio (Filipe, 2026-12-24: no alarm work).

Idempotent. Run from the repository root, then python3 scripts/inject_hub_maillage.py.
"""
import json, os, re

SLUG = "/blog/alarme-incendio-obrigatorio"
URL = "https://eletricista-urgente.pt" + SLUG

for f in ("blog/alarme-incendio-obrigatorio.html", "blog/alarme-incendio-obrigatorio.md"):
    if os.path.exists(f):
        os.remove(f)

# vercel.json: 410, edited as text to keep the formatting
vj = open("vercel.json").read()
have = {r["source"] for r in json.loads(vj)["redirects"]}
new = [s for s in (SLUG, SLUG + ".html") if s not in have]
if new:
    lines = "".join('    {"source": "%s", "statusCode": 410, "destination": "/"},\n' % s for s in new)
    assert vj.count('"redirects": [\n') == 1
    vj = vj.replace('"redirects": [\n', '"redirects": [\n' + lines, 1)
    json.loads(vj)
    open("vercel.json", "w").write(vj)

# blog/index.html: list item + ItemList entry, positions renumbered
s = open("blog/index.html").read()
s = s.replace('<li><a href="%s">Alarme de Incêndio Obrigatório? Guia Completo 2026</a></li>' % SLUG, "")
item = re.compile(r'\{"@type": "ListItem", "position": \d+, "name": "[^"]*", "url": "%s"\}, ' % re.escape(URL))
if item.search(s):
    s = item.sub("", s)
    n = iter(range(1, 1000))
    s = re.sub(r'"position": \d+', lambda m: '"position": %d' % next(n), s)
    count = len(re.findall(r'"@type": "ListItem"', s))
    s = re.sub(r'"numberOfItems": \d+', '"numberOfItems": %d' % count, s)
open("blog/index.html", "w").write(s)

# hub-maillage.json (source of concelhos/index.html)
hub = json.load(open("data/hub-maillage.json"))
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, list):
                o[k] = [x for x in v if not (isinstance(x, dict) and x.get("href") == SLUG)]
            walk(o[k])
    elif isinstance(o, list):
        for x in o:
            walk(x)
walk(hub)
open("data/hub-maillage.json", "w").write(json.dumps(hub, ensure_ascii=False, indent=1) + "\n")

# core list and sitemaps
core = "scripts/core-urls-eu.txt"
keep = [l for l in open(core).readlines() if l.strip() != URL]
open(core, "w").write("".join(keep))
for f in ("sitemap.xml", "sitemap-extra.xml"):
    t = open(f).read()
    t2 = re.sub(r"\n?<url>\s*<loc>%s</loc>(?:(?!</url>).)*</url>" % re.escape(URL), "", t, flags=re.S)
    if t2 != t:
        open(f, "w").write(t2)
print("redirects_added", len(new))
