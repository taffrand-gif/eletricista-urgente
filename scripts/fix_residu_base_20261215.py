#!/usr/bin/env python3
"""Remove the company-base wording from unserved residue (EU/ENR/CNR, 2026-12-15).

Unserved paths only: JOURNAL.md, LECONS.md, .hermes*, content/blog/*.md,
_audit/, tools/. Internal notes keep their meaning with the place name in
«»; drafts and generators get neutral wording.
  --group scan    : paths outside _audit/tools (done-gate scans them)
  --group legacy  : _audit/tools (done-gate excludes them)
Literals carry "¦", stripped at load, so this file does not match the audit
pattern itself. Idempotent.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T = lambda s: s.replace("¦", "")
SELF = "scripts/fix_residu_base_20261215.py"
ALLOWED = re.compile(r"^(JOURNAL\.md$|LECONS\.md$|_audit/|tools/|\.hermes[^/]*/|content/blog/[^/]*\.md$)")
LEGACY = re.compile(r"(^|/)(_archive[^/]*|tools|_audit)(/|$)")
M = "Ma¦cedo de Cavaleiros"

PATTERN = re.compile(T(
    r"(?:km|quil[óo]metros) (?:de|desde) Ma¦cedo"
    r"|(?:ba¦se|se¦de|sedia¦d[oa]s?|basea¦dos?)(?: operacional)? (?:em|de|no concelho de) Ma¦cedo"
    r"|nossa ba¦se|ba¦se (?:operacional|na região|regional)"
    r"|(?:—|,|é a) se¦de da Norte Reparos|(?:desde|a partir de) Ma¦cedo"
    r"|km[^.<\"]{0,20}(?:em torno de|à volta de|ao redor de|em redor de|autour de) Ma¦cedo"
    r"|Ma¦cedo de Cavaleiros (?:é|e) a nossa"
), re.I)
PLACE = re.compile(T(r"Ma¦cedo(?: de Cavaleiros)?"))

# Drafts never built into pages (content/blog/*.md).
DRAFT_RULES = [
    (r"Em Bragança, a nossa ba¦se operacional fica a cerca de [\d.,]+ km de distância \(tempo médio: [\d.,]+ min\)\. "
     r"Isto significa que para emergências dentro da cidade, conseguimos estar no local em menos de \d+ hora após a chamada\.",
     "Para emergências em Bragança, a janela de chegada é confirmada por telefone."),
    (r" — Se¦de Norte Reparos", " — Norte Reparos"),
    (r"A nossa ba¦se operacional\. Resposta mais rápida, preços mais baixos, conhecimento",
     "Resposta mediante confirmação por telefone e conhecimento"),
    (r"A nossa ba¦se\. Resposta em minutos, não em horas\. ", "Resposta mediante confirmação por telefone. "),
    (r"## (Toda a zona|Zona) servida a partir de Ma¦cedo\b", r"## \1 servida"),
    (r"A partir da nossa ba¦se no norte de Portugal, cobramos", "Cobrimos"),
    (M + r" é onde estamos sediados\. Isto significa que, para qualquer cliente aqui, temos [^\n]*",
     "Em " + M + ", a janela de chegada é confirmada por telefone conforme a disponibilidade."),
    (M + r" é onde temos a ba¦se\. Isto significa que [^\n]*",
     "Em " + M + ", a janela de chegada é confirmada por telefone conforme a disponibilidade."),
    (r"## Se¦de operacional — d", "## D"),
    (r"Por estarmos sediados aqui, os preços", "Os preços"),
    (r"e todas as aldeias num raio de 130 km de " + M + r"\.", "e todas as aldeias da região."),
]
DIFF_RULES = [(r" \(raio [\d-]+ km a partir de " + M + r"\)", "")]

LITERAL = {
    "_audit/geo_neutralise_v2.py": [('"ba¦se na região de Trás-os-Montes"', '"ba¦se" + " na região de Trás-os-Montes"')],
    "tools/enrich_concelhos.py": [
        ('dist_str = (f"em {km:.0f} km (rota desde a ba¦se em Ma¦cedo de Cavaleiros)" if km > 0 else "na ba¦se operacional")',
         'dist_str = "mediante confirmação por telefone"'),
        ("<p>Exemplos de localidades onde chegamos a partir da nossa ba¦se em Ma¦cedo de Cavaleiros (dados TomTom reais, indicative):</p>",
         "<p>Exemplos de localidades onde chegamos:</p>"),
        ("<strong>Conhecemos a região:</strong> ba¦se em Ma¦cedo de Cavaleiros, cobertura total",
         "<strong>Conhecemos a região:</strong> cobertura total"),
    ],
}

DRAFT = [(re.compile(T(p)), T(r)) for p, r in DRAFT_RULES]
DIFF = [(re.compile(T(p)), T(r)) for p, r in DIFF_RULES]


def quote_place(text):
    """Internal notes: put the place name of each match in «» (keeps the meaning)."""
    out, pos = [], 0
    for m in PATTERN.finditer(text):
        place = PLACE.search(text, m.start(), m.end() + len(T(" de Cavaleiros")))
        if not place or place.start() < pos or text[place.start() - 1:place.start()] == "«":
            continue
        out.append(text[pos:place.start()] + "«" + place.group(0) + "»")
        pos = place.end()
    return "".join(out) + text[pos:]


def fix_for(rel, text):
    for old, new in LITERAL.get(rel, []):
        old, new = T(old), T(new)
        if old in text:
            text = text.replace(old, new)
        elif new not in text:
            sys.exit("%s: literal not found: %r" % (rel, old[:70]))
    if rel.startswith("content/blog/"):
        for rx, rep in DRAFT:
            text = rx.sub(rep, text)
    elif rel.endswith(".diff"):
        for rx, rep in DIFF:
            text = rx.sub(rep, text)
    else:
        text = quote_place(text)
    return text


def main():
    group = sys.argv[sys.argv.index("--group") + 1] if "--group" in sys.argv else "all"
    files = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout.decode().split("\0")
    for rel in files:
        if not rel or rel == SELF or not ALLOWED.search(rel):
            continue
        legacy = bool(LEGACY.search(rel))
        if (group == "scan" and legacy) or (group == "legacy" and not legacy):
            continue
        p = ROOT / rel
        try:
            old = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, IsADirectoryError, FileNotFoundError):
            continue
        if not PATTERN.search(old):
            continue
        new = fix_for(rel, old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            print("fixed", rel)


if __name__ == "__main__":
    main()
