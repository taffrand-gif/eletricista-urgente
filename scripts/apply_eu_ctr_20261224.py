#!/usr/bin/env python3
"""EU CTR lot (GO Filipe 2026-12-24, décision 1): title + description (+ og/twitter mirrors)
of the 7 blog pages with >= 200 GSC impressions and CTR < 1 % (28 j, 25/11-22/12).
Head only. H1, body, links, JSON-LD untouched. Same rules as ENR #841.
Usage: python3 scripts/apply_eu_ctr_20261224.py [--apply]
"""
import html, re, sys
from pathlib import Path

APPLY = "--apply" in sys.argv
ROOT = Path(__file__).resolve().parent.parent
NEW = {
 "lampada-pisca": (
   "Luz a Piscar em Casa: 7 Causas e Como Resolver",
   "A luz ou a lâmpada pisca? Lâmpada LED incompatível, mau contacto ou tensão instável: as 7 causas e como resolver. Orçamento por escrito."),
 "fusivel-queima-causas": (
   "Fusível Queimado: 10 Causas e Como Resolver",
   "O fusível queimou? Veja as 10 causas mais comuns, o que verificar antes de trocar e como resolver com segurança. Orçamento por escrito."),
 "interruptor-nao-funciona": (
   "Interruptor Não Liga a Luz? 7 Causas e Teste Simples",
   "O interruptor não acende a luz? Faça o teste simples, conheça as 7 causas (lâmpada, disjuntor, cabos) e saiba quando chamar eletricista."),
 "tomada-nao-funciona": (
   "Tomada Não Funciona: 8 Causas e O Que Verificar",
   "Tomada sem corrente? Veja as 8 causas (disjuntor, ficha, cabos), o teste simples e o que verificar no quadro elétrico antes de chamar eletricista."),
 "curto-circuito-causas": (
   "Curto-Circuito: 10 Causas e O Que Fazer",
   "Curto-circuito na tomada ou no circuito? As 10 causas, os primeiros passos de segurança e como prevenir antes de chamar um eletricista."),
 "disjuntor-dispara-noite-causas-solucoes": (
   "Disjuntor Dispara à Noite? Causas e Soluções",
   "O disjuntor dispara sempre à noite? Veja as causas mais comuns (aparelhos, humidade, sobrecarga) e o que verificar antes de chamar eletricista."),
 "tomada-faisca-perigo": (
   "Tomada Faz Faíscas? 7 Causas e O Que Fazer",
   "A tomada faz faíscas ou estala ao ligar aparelhos? Veja as 7 causas mais comuns e o que fazer com segurança antes de chamar eletricista."),
}
FORBID = [r"Ligue", r"932", r"\b24\s?h\b", r"urgente", r"Trás-os-Montes", r"PT-PT", r"€", r"IMEDIATAMENTE",
          r"PERIGO", r"você", r"cadê", r"tremula", r"\bsem surpresas\b", r"IVA"]
META_KEYS = ("description", "og:title", "og:description", "twitter:title", "twitter:description")
errors, changed = [], 0
for slug, (T, D) in NEW.items():
    for label, txt in (("title", T), ("meta", D)):
        if len(T) > 60: errors.append(f"{slug}: title {len(T)} > 60")
        if len(D) > 155: errors.append(f"{slug}: meta {len(D)} > 155")
        for f in FORBID:
            if re.search(f, txt, re.I if f.islower() else 0):
                errors.append(f"{slug}: {label} matches {f}")
    p = ROOT / "blog" / f"{slug}.html"
    s = p.read_text()
    head_end = s.find("</head>")
    head, rest = s[:head_end], s[head_end:]
    tags = re.findall(r"<meta\b[^>]*>", head)
    n_hit = 0
    for tag in tags:
        am = re.search(r'\b(?:name|property)="([^"]+)"', tag)
        if am and am.group(1) in META_KEYS:
            n_hit += 1
            val = html.escape(T if am.group(1).endswith("title") else D, quote=True)
            if re.search(r'\bcontent="[^"]*"', tag):
                head = head.replace(tag, re.sub(r'\bcontent="[^"]*"', 'content="%s"' % val, tag, count=1), 1)
            else:
                errors.append(f"{slug}: meta {am.group(1)} without content")
    if n_hit == 0:
        errors.append(f"{slug}: no description/og meta found")
    if not re.search(r'<meta\b[^>]*name="description"|<meta\b[^>]*content="[^"]*"[^>]*name="description"', head):
        # add a description right after <title>
        head = re.sub(r"(</title>\s*)", r'\1  <meta name="description" content="%s">\n' % html.escape(D, quote=True), head, count=1)
        n_hit += 1
    t_hit = len(re.findall(r"<title>", head))
    if t_hit != 1:
        errors.append(f"{slug}: <title> count {t_hit}")
    else:
        head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % html.escape(T, quote=False), head, count=1, flags=re.S)
    new = head + rest
    if new != s:
        changed += 1
        print(("APPLY " if APPLY else "DRY   ") + slug, "metas:", n_hit)
        if APPLY:
            p.write_text(new)
print("changed:", changed, "errors:", errors)
sys.exit(2 if errors else 0)
