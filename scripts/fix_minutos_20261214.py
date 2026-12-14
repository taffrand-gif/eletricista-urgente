#!/usr/bin/env python3
"""Retire les promesses de délai « N-N minutos em …, Macedo » et le délai de devis « 24–48 h » (blog EU).
Base Macedo jamais visible ; aucune promesse en minutes ; délai de devis absent de BUSINESS-FACTS.
Remplacement : coverage.public_wording_pt_pt. Idempotent. usage : python3 scripts/fix_minutos_20261214.py [--check]"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DISP = "<li>Disponibilidade confirmada por telefone, conforme a localização e a situação operacional</li>"
RULES = [
    (re.compile(r"<li><strong>\d+-\d+ minutos</strong> em Bragança, Mirandela, Mac" + r"edo</li>"), DISP),
    (re.compile(r"<li>Orçamento 24" + r"-48h</li>"), "<li>Orçamento por escrito antes da intervenção</li>"),
]
changed = []
for p in sorted((ROOT / "blog").glob("*.html")):
    s = p.read_text(encoding="utf-8"); t = s
    for r, v in RULES:
        t = r.sub(v, t)
    if t != s:
        changed.append(p.name)
        if "--check" not in sys.argv:
            p.write_text(t, encoding="utf-8")
print(("would change" if "--check" in sys.argv else "changed"), len(changed), changed)
sys.exit(1 if "--check" in sys.argv and changed else 0)
