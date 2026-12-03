#!/usr/bin/env python3
"""Injecte le modèle « page service » (bloc prix + CTA) sur 3 pages EU."""
import os
import re
import sys

ROOT = "/Users/admin/work/Sites/_worktrees/t-service-eu-20261203"
MARKER = 'data-service-block="eu-2026-12"'
FICHA_URL = "https://eletricista-norte-reparos.pt/ficha-eletrotecnica"

GRID = (
    "Mão de obra 70 €/h + 30 € de deslocação (dias úteis, 09h–18h), TTC, IVA incluído. "
    "Fora desse horário, aos fins de semana e feriados: 100 €/h + 50 € de deslocação."
)
FICHA = "Ficha Eletrotécnica e Termo de Responsabilidade: a partir de 350 € TTC, sob orçamento conforme o caso."
FOOT = (
    "Atendimento telefónico 24h/24, 7 dias por semana. A disponibilidade é confirmada conforme "
    "a localização e a situação operacional. Seguro de responsabilidade civil profissional até 50.000 €."
)

PAGES = {
    "precos.html": {
        "aria": "Pedir orçamento",
        "h2": "Pedir orçamento",
        "p": (
            "Estes são os valores que aplicamos: mão de obra e deslocação, TTC, IVA incluído. O "
            "orçamento é escrito antes de qualquer intervenção. O trabalho é assinado, quando a lei "
            "o exige, pelo Técnico Responsável inscrito na DGEG, <strong>TRIESP n.º 90062</strong>."
        ),
        "price": GRID,
        "note": "O valor final depende do trabalho a realizar. Orçamento por escrito antes de qualquer intervenção.",
        "extra": "",
    },
    "quem-pode-emitir-ficha-eletrotecnica.html": {
        "aria": "Pedir a Ficha Eletrotécnica",
        "h2": "Pedir a Ficha Eletrotécnica",
        "p": (
            "A nossa equipa emite a <strong>Ficha Eletrotécnica</strong> e o <strong>Termo de "
            "Responsabilidade</strong> através do Técnico Responsável inscrito na DGEG, "
            "<strong>TRIESP n.º 90062</strong>, para instalações em Baixa Tensão até <strong>41,4 kVA</strong>."
        ),
        "price": FICHA,
        "note": "O valor final depende do tipo de trabalho (nova instalação, aumento de potência, legalização). Orçamento por escrito antes de qualquer intervenção.",
        "extra": f'<p style="font-size:.95rem;margin:0 0 14px 0;"><a href="{FICHA_URL}" style="color:#1e40af;font-weight:600;">Ver a página completa da Ficha Eletrotécnica →</a></p>',
    },
    "certiel-dgeg.html": {
        "aria": "Pedir orçamento de certificação",
        "h2": "Pedir orçamento",
        "p": (
            "Emitimos a Ficha Eletrotécnica e o Termo de Responsabilidade através do Técnico "
            "Responsável inscrito na DGEG, <strong>TRIESP n.º 90062</strong>. Antes de decidir, "
            "explicamos o que a sua instalação precisa."
        ),
        "price": FICHA,
        "note": "O valor final depende do estado da instalação e do tipo de documento necessário. Orçamento por escrito antes de qualquer intervenção.",
        "extra": f'<p style="font-size:.95rem;margin:0 0 14px 0;"><a href="{FICHA_URL}" style="color:#1e40af;font-weight:600;">Ver a página completa da Ficha Eletrotécnica →</a></p>',
    },
}


def block(cfg):
    return f"""<section {MARKER} aria-label="{cfg['aria']}" style="background:linear-gradient(135deg,#eff6ff 0%,#dbeafe 100%);border:2px solid #dc2626;border-radius:10px;padding:22px 24px;margin:24px 0 28px 0;">
<h2 style="margin-top:0;border-bottom:none;padding-bottom:0;font-size:1.3rem;">{cfg['h2']}</h2>
<p style="margin-bottom:10px;">{cfg['p']}</p>
<p style="font-size:1.15rem;font-weight:700;color:#1e40af;margin:6px 0 4px 0;">{cfg['price']}</p>
<p style="font-size:.92rem;color:#57534e;margin-bottom:14px;">{cfg['note']}</p>
{cfg['extra']}<p style="margin:0;">
<a href="tel:+351932321892" onclick="if(window.trackTelClick)window.trackTelClick('+351932321892')" style="background:#dc2626;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:8px;display:inline-block;margin:0 8px 8px 0;">📞 Ligar 932 321 892</a>
<a href="https://wa.me/351932321892" onclick="if(window.trackWhatsAppClick)window.trackWhatsAppClick('service-block')" style="background:#16a34a;color:#fff;text-decoration:none;font-weight:700;padding:14px 22px;border-radius:8px;display:inline-block;margin:0 0 8px 0;">💬 WhatsApp</a>
</p>
<p style="font-size:.88rem;color:#57534e;margin:10px 0 0 0;">{FOOT}</p>
</section>"""


def main():
    done, skipped, problems = 0, 0, []
    for name, cfg in PAGES.items():
        p = os.path.join(ROOT, name)
        if not os.path.exists(p):
            problems.append((name, "absent"))
            continue
        h = open(p, encoding="utf-8").read()
        if MARKER in h:
            skipped += 1
            continue
        m = re.search(r"</h1>", h, re.I)
        if not m:
            problems.append((name, "pas de </h1>"))
            continue
        h = h[: m.end()] + "\n" + block(cfg) + h[m.end():]
        open(p, "w", encoding="utf-8").write(h)
        done += 1
    print("[service-blocks-eu] pages=%d injectees=%d deja_ok=%d problemes=%d" % (len(PAGES), done, skipped, len(problems)))
    for x in problems:
        print("   ", x)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
