#!/usr/bin/env python3
"""EU 2026-12-26 : RC publiée alignée sur 20-BUSINESS-FACTS (RC 50 000 EUR, source 2026-09-24)
et garantie 5 anos (non documentée, labor 0) -> garantia do fabricante.

Usage : python3 scripts/fix_rc50k_20261226.py [--check|--apply]
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    "blog/melhores-eletricistas-braganca-2026.md",
    "blog/melhores-eletricistas-braganca-como-escolher.html",
    "blog/eletricista-vs-bricolagem-quando-vale-pena.md",
    "blog/eletricista-vs-bricolagem-quando-chamar.html",
    "blog/quanto-custa-tomada-exterior-2026.md",
    "blog/quanto-custa-quadro-fusiveis-2026.md",
    "blog/quanto-custa-mudar-quadro-eletrico-fusiveis.html",
]
RULES = [
    ("Seguro RC 100.000€", "Seguro RC 50.000€"),
    ("Cobertura completa danos", "Documentação a pedido"),
    ('id="seguro-rc-100-000"', 'id="seguro-rc-50-000"'),
    ("Garantia 5 anos. Ligue", "Garantia do fabricante nos equipamentos. Ligue"),
    ("testes e garantia 5 anos", "testes e garantia do fabricante nos equipamentos"),
    ("certificação, garantia 5 anos", "certificação e garantia do fabricante nos equipamentos"),
    ("- Garantia 5 anos", "- Garantia do fabricante nos equipamentos"),
    ("✅ Garantia 5 anos", "✅ Garantia do fabricante nos equipamentos e peças"),
    ("✅ 5 anos material + mão obra", "✅ Garantia do fabricante nos equipamentos e peças"),
    ("</h3>\n<p>Material + mão obra</p>", "</h3>\n<p>Documentação a pedido</p>"),
    ("Sem Os equipamentos e peças têm a garantia do fabricante. feito", "Sem garantia do trabalho realizado"),
]
BANNED = re.compile(r"RC 100\.000€|Garantia 5 anos|garantia 5 anos", re.I)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    changed, residual = 0, 0
    for name in FILES:
        path = ROOT / name
        before = path.read_text(encoding="utf-8")
        after = before
        for old, new in RULES:
            after = after.replace(old, new)
        if BANNED.search(after):
            residual += 1
            print(f"RESIDU {name}: {BANNED.search(after).group(0)}")
        if after != before:
            changed += 1
            if args.apply:
                path.write_text(after, encoding="utf-8")
    print(f"population={len(FILES)} changed={changed} residual={residual} apply={args.apply}")
    return 1 if residual or (args.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
