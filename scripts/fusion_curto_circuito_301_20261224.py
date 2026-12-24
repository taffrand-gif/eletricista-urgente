#!/usr/bin/env python3
"""EU (GO Filipe 2026-12-24 « go pour décisions 1,2,3 ») : 301 /blog/curto-circuito -> /blog/curto-circuito-causas.

Idempotent. Run from the repository root:
    python3 scripts/fusion_curto_circuito_301_20261224.py [--check]
Then (if not --check): python3 scripts/inject_hub_maillage.py
G1: unique, non-tariff content of the redirected page is transferred to the pivot
(section « O Que Protege Cada Proteção », no price, no statistic).
No price / delay / zone is added anywhere.
"""
import json, os, re, sys
from pathlib import Path

CHECK = "--check" in sys.argv
ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

SLUG = "/blog/curto-circuito"
DEST = "/blog/curto-circuito-causas"
PIVOT_H1 = "Curto-Circuito: 10 Causas e Como Prevenir (Guia 2026)"
H = "\n".join([
    "## O Que Protege Cada Proteção",
    "",
    "A instalação elétrica doméstica tem três níveis de proteção, cada um com uma função diferente:",
    "",
    "- **Disjuntores**: protegem os cabos contra sobrecarga e curto-circuito. Desligam o circuito quando a corrente é demasiado alta (10 A para iluminação, 16 A para tomadas, 32–40 A para placa ou forno). Têm de existir em todos os circuitos.",
    "- **Disjuntor diferencial (30 mA)**: protege as pessoas contra choque elétrico. Deteta a fuga de corrente para a terra e desliga em milésimos de segundo. Obrigatório nas instalações desde 2006.",
    "- **Protetor de sobretensão**: protege aparelhos e quadro contra picos de tensão (raios, rede). Recomendado em todas as casas, sobretudo rurais e isoladas.",
    "",
    "Um curto-circuito que não é travado a tempo pode provocar incêndio, danos nos aparelhos, danos nos cabos e choque elétrico. Estas três proteções são o que os evita.",
    "",
    "Qualquer intervenção é precedida de orçamento por escrito.",
    "",
    "## O Que Fazer em Emergência",
])
ops, errs = [], []

def write(path, txt):
    ops.append(path)
    if not CHECK:
        open(path, "w").write(txt)

# 1) G1 — pivot .md: insert section before « O Que Fazer em Emergência » (idempotent)
md = "blog/curto-circuito-causas.md"
s = open(md).read()
if "## O Que Protege Cada Proteção" not in s:
    if s.count("## O Que Fazer em Emergência") != 1:
        errs.append(f"{md}: anchor '## O Que Fazer em Emergência' count != 1")
    else:
        s = s.replace("## O Que Fazer em Emergência", H, 1)
        write(md, s)
# 1b) pivot .html: same section, same anchor. The .md of the pivot is refused by render-blog-md.js
# (pre-doctrine price ranges, CONFORMITY BLOCK) -> the served html is patched directly, like before this lot.
ch = "blog/curto-circuito-causas.html"
s = open(ch).read()
if 'id="o-que-protege-cada-protecao"' not in s:
    anchor = '<h2 id="o-que-fazer-em-emergencia">O Que Fazer em Emergência</h2>'
    if s.count(anchor) != 1:
        errs.append(f"{ch}: anchor count != 1")
    else:
        BH = ("<h2 id=\"o-que-protege-cada-protecao\">O Que Protege Cada Proteção</h2>\n"
              "<p>A instalação elétrica doméstica tem três níveis de proteção, cada um com uma função diferente:</p>\n"
              "<ul>\n"
              "<li><strong>Disjuntores</strong>: protegem os cabos contra sobrecarga e curto-circuito. Desligam o circuito quando a corrente é demasiado alta (10 A para iluminação, 16 A para tomadas, 32–40 A para placa ou forno). Têm de existir em todos os circuitos.</li>\n"
              "<li><strong>Disjuntor diferencial (30 mA)</strong>: protege as pessoas contra choque elétrico. Deteta a fuga de corrente para a terra e desliga em milésimos de segundo. Obrigatório nas instalações desde 2006.</li>\n"
              "<li><strong>Protetor de sobretensão</strong>: protege aparelhos e quadro contra picos de tensão (raios, rede). Recomendado em todas as casas, sobretudo rurais e isoladas.</li>\n"
              "</ul>\n"
              "<p>Um curto-circuito que não é travado a tempo pode provocar incêndio, danos nos aparelhos, danos nos cabos e choque elétrico. Estas três proteções são o que os evita.</p>\n"
              "<p>Qualquer intervenção é precedida de orçamento por escrito.</p>\n"
              + anchor)
        write(ch, s.replace(anchor, BH, 1))
# 2) redirected page removed
for f in ("blog/curto-circuito.html", "blog/curto-circuito.md"):
    if os.path.exists(f):
        ops.append("rm " + f)
        if not CHECK:
            os.remove(f)
# 3) vercel.json: 301, edited as text to keep formatting
vj = open("vercel.json").read()
have = {r["source"] for r in json.loads(vj)["redirects"]}
new = [s_ for s_ in (SLUG, SLUG + ".html") if s_ not in have]
if new:
    lines = "".join('    {"source": "%s", "destination": "%s", "statusCode": 301},\n' % (s_, DEST) for s_ in new)
    if vj.count('"redirects": [\n') != 1:
        errs.append("vercel.json: redirects anchor != 1")
    else:
        vj = vj.replace('"redirects": [\n', '"redirects": [\n' + lines, 1)
        json.loads(vj)
        write("vercel.json", vj)
# 4) blog/index.html: list item + ItemList entry
bi = "blog/index.html"
s = open(bi).read()
s2 = re.sub(r'<li><a href="%s">[^<]*</a></li>\n?' % re.escape(SLUG), "", s)
item = re.compile(r'\{"@type": "ListItem", "position": \d+, "name": "[^"]*", "url": "https://eletricista-urgente\.pt%s"\}, ?' % re.escape(SLUG))
if item.search(s2):
    s2 = item.sub("", s2)
    n = iter(range(1, 1000))
    s2 = re.sub(r'"position": \d+', lambda m: '"position": %d' % next(n), s2)
    count = len(re.findall(r'"@type": "ListItem"', s2))
    s2 = re.sub(r'"numberOfItems": \d+', '"numberOfItems": %d' % count, s2)
if s2 != s:
    write(bi, s2)
# 5) hub-maillage.json (source of concelhos/*.html): drop the entry (pivot already listed in the same list)
hm = "data/hub-maillage.json"
hub = json.load(open(hm))
removed = [0]
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, list):
                keep = [x for x in v if not (isinstance(x, dict) and x.get("href") == SLUG)]
                removed[0] += len(v) - len(keep)
                o[k] = keep
            walk(o[k])
    elif isinstance(o, list):
        for x in o:
            walk(x)
walk(hub)
if removed[0]:
    write(hm, json.dumps(hub, ensure_ascii=False, indent=1) + "\n")
# 6) static related link (protecao-sobretensao.html, hand block absent from .md): repoint href only
ps = "blog/protecao-sobretensao.html"
s = open(ps).read()
s2 = s.replace('<a href="%s">Curto-Circuito: O Que É, Causas e Como Prevenir</a>' % SLUG,
               '<a href="%s">%s</a>' % (DEST, PIVOT_H1))
if s2 != s:
    write(ps, s2)
pm = "blog/protecao-sobretensao.md"  # markdown source of the same related-links block
s = open(pm).read()
s2 = s.replace('[Curto-Circuito: O Que É, Causas e Como Prevenir](%s)' % SLUG, '[%s](%s)' % (PIVOT_H1, DEST))
if s2 != s:
    write(pm, s2)
# 6b) concelho pages: markdown source (data/refonte, generator gen_concelhos_refonte.py) + generated html body link
ANCHOR_OLD, ANCHOR_NEW = "Curto-circuito: o que fazer", PIVOT_H1
for p in sorted(Path("data/refonte").glob("*.md")):
    s = p.read_text()
    s2 = s.replace("[%s](%s)" % (ANCHOR_OLD, SLUG), "[%s](%s)" % (ANCHOR_NEW, DEST))
    s2 = s2.replace("[Curto-circuito](%s)" % SLUG, "[%s](%s)" % (ANCHOR_NEW, DEST))
    if s2 != s:
        write(str(p), s2)
for p in sorted(Path("concelhos").glob("*.html")):
    s = p.read_text()
    s2 = s.replace('<a href="%s">%s</a>' % (SLUG, ANCHOR_OLD), '<a href="%s">%s</a>' % (DEST, ANCHOR_NEW))
    s2 = s2.replace('<a href="%s">Curto-circuito</a>' % SLUG, '<a href="%s">%s</a>' % (DEST, ANCHOR_NEW))
    if s2 != s:
        write(str(p), s2)
# 7) core list, sitemaps, call-tracking list
for f in ("scripts/core-urls-eu.txt",):
    t = open(f).read()
    keep = [l for l in t.splitlines(True) if l.strip() != "https://eletricista-urgente.pt" + SLUG]
    if "".join(keep) != t:
        write(f, "".join(keep))
URL = "https://eletricista-urgente.pt" + SLUG
for f in ("sitemap.xml", "sitemap-extra.xml"):
    t = open(f).read()
    t2 = re.sub(r"\n?<url>\s*<loc>%s</loc>(?:(?!</url>).)*</url>" % re.escape(URL), "", t, flags=re.S)
    t2 = re.sub(r"    <url>\n\s*<loc>%s</loc>(?:(?!</url>).)*</url>\n" % re.escape(URL), "", t2, flags=re.S)
    if t2 != t:
        write(f, t2)
cc = "scripts/check-compteur.mjs"
t = open(cc).read()
t2 = t.replace('"blog/curto-circuito.html", ', "")
if t2 != t:
    write(cc, t2)
# residual: any remaining reference (outside vercel.json, DELETE scope)
left = []
for p in Path(".").rglob("*"):
    sp = str(p)
    if p.is_file() and p.suffix in (".html", ".md", ".json", ".mjs", ".js", ".xml", ".txt", ".py") \
       and "_archive" not in sp and ".git" not in sp and sp.endswith(("vercel.json",)) is False \
       and not sp.endswith("fusion_curto_circuito_301_20261224.py"):
        try:
            t = p.read_text(errors="ignore")
        except Exception:
            continue
        if re.search(re.escape(SLUG) + r'(?![\w-])', t):
            left.append(sp)
print("CHECK" if CHECK else "APPLY", "ops:", len(ops), ops)
print("erreurs:", errs)
print("residuel (hors vercel.json):", left)
sys.exit(2 if errs else 0)
