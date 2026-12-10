#!/usr/bin/env python3
"""F2 EU (2026-12-10): one service-hub link + one price link in blog articles with traffic.

Source: _audit/2026-12-09-funnel-blog-money/matrice-proposee-EU.csv (articles with GSC clicks
over 28 days and no link to their cluster hub). The block goes just before the
"evidence-box" section, so the article text and the CTAs stay unchanged.
Idempotent: an existing f2-hub block is replaced, never duplicated.

usage: python3 scripts/f2_blog_hub_links.py [--check]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HUBS = {
    "/curto-circuito": "curto-circuito: causas e reparação",
    "/quadro-disjuntor-dispara": "quadro ou disjuntor que dispara",
    "/tomada-queimada": "tomada queimada ou cheiro a queimado",
}

MAP = {
    "cabo-eletrico-tipos": "/curto-circuito",
    "curto-circuito-causas": "/curto-circuito",
    "cabo-eletrico-danificado-arranjar": "/curto-circuito",
    "curto-circuito": "/curto-circuito",
    "disjuntor-dispara-noite-causas-solucoes": "/quadro-disjuntor-dispara",
    "quadro-eletrico-antigo-modernizar": "/quadro-disjuntor-dispara",
    "instalar-tomada-extra": "/tomada-queimada",
    "instalar-tomada-exterior": "/tomada-queimada",
    "tomada-nao-funciona": "/tomada-queimada",
    "instalar-campainha": None,
    "interruptor-nao-funciona": None,
    "lampada-pisca": None,
    "fusivel-queima-causas": None,
    "ligar-placa-inducao": None,
    "instalar-detetor-fumo": None,
}

START, END = "<!-- f2-hub:start -->", "<!-- f2-hub:end -->"
ANCHOR = '      <section class="evidence-box"'
OLD = re.compile(r"      " + re.escape(START) + r".*?" + re.escape(END) + r"\n", re.S)


def block(hub):
    if hub:
        body = ('Veja também <a href="%s">%s</a> e a <a href="/precos">tabela de preços</a> '
                'antes de nos contactar.' % (hub, HUBS[hub]))
    else:
        body = 'Consulte a <a href="/precos">tabela de preços</a> antes de nos contactar.'
    return '      %s<p class="hub-link">%s</p>%s\n' % (START, body, END)


def transform(html, hub):
    html = OLD.sub("", html)
    if html.count(ANCHOR) != 1:
        raise ValueError("anchor count %d" % html.count(ANCHOR))
    return html.replace(ANCHOR, block(hub) + ANCHOR, 1)


def main():
    check = "--check" in sys.argv
    changed = []
    for slug, hub in MAP.items():
        f = ROOT / "blog" / (slug + ".html")
        cur = f.read_text(encoding="utf-8")
        new = transform(cur, hub)
        if new != cur:
            changed.append(slug)
            if not check:
                f.write_text(new, encoding="utf-8")
    print("%s: %d/%d %s" % ("check" if check else "write", len(changed), len(MAP),
                            "to change" if check else "changed"))
    if check and changed:
        sys.exit(1)


if __name__ == "__main__":
    main()
