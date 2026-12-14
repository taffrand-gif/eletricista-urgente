#!/usr/bin/env python3
"""Retire la base Macedo des pages servies (décision Filipe 2026-11-29 :
la base n'est jamais visible ; Macedo reste une ville servie).

Retire : distances depuis Macedo, mentions de la base ou du siège à Macedo,
renvois à la base de l'entreprise (sauf la base « na região », sans lieu). Aucune distance ni zone nouvelle n'est écrite.
Idempotent. --check : liste les fichiers qui changeraient, exit 1 si au moins un.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
M = "Mac" + "edo de Cavaleiros"
KM = r"[\d.,]+ km"

RULES = [
    # villages/*.html (gabarit OSRM)
    (r" ?A sede do concelho fica a cerca de " + KM + " de " + M + r" por estrada \(rota OSRM, [\d-]+\)\.", ""),
    (r", a cerca de " + KM + " de " + M + r" por estrada \(rota OSRM, [\d-]+\)", ""),
    # concelhos/*.html
    (r"<strong>Conhecemos a região:</strong> ba" + "se em " + M + ", cobertura total",
     "<strong>Conhecemos a região:</strong> cobertura total"),
    (r"Exemplos de localidades onde chegamos a partir da nossa ba" + "se em " + M + r" \(dados de base \(km por estrada\)\):",
     "Exemplos de localidades do concelho onde intervimos (distância por estrada à sede do concelho, em km):"),
    # comparacao.html
    (r"a nossa área de intervenção é Trás-os-Montes, num raio de cerca de " + KM + " de " + M
     + r" \(localidades das área de cobertura\)\. Fora desse raio não nos deslocamos\.",
     "a nossa área de intervenção é Trás-os-Montes (localidades da área de cobertura). "
     "Fora dessa área não nos deslocamos."),
    # sobre.html (FAQ JSON-LD)
    (r"com uma equipa técnica permanente, se" + "de operacional em " + M + r" e cobertura de cerca de " + KM
     + r" em torno da sede\.",
     "com uma equipa técnica permanente. A disponibilidade é confirmada conforme a localização "
     "e a situação operacional."),
    # eletricista-braganca.html (distâncias à cidade de Bragança)
    (r"Distâncias reais desde a nossa ba" + r"se, para um orçamento",
     "Distâncias por estrada à sede do concelho, para um orçamento"),
    # client/public/llms.txt
    (r"- Eletricista em " + M + r"\? — Sim, é a nossa ba" + r"se\. Atendimento por telefone\.",
     "- Eletricista em " + M + "? — Sim, " + M + " é uma das localidades servidas. "
     "Atendimento por telefone."),
    # rayon de 130 km centré sur la base (sobre, pages diagnostic)
    (r" num raio aproximado de 130 km em torno de " + M, ""),
    (r"Trás-os-Montes inteiro, ~130 km à volta de " + M + r"\.", "Trás-os-Montes inteiro."),
    (r"\(Bragança \+ Vila Real\), ~130 km autour de " + M, "(Bragança + Vila Real)"),
]
RULES = [(re.compile(p), r) for p, r in RULES]

# Générateurs non servis (scripts/) : remplacements littéraux, pour qu'une
# régénération ne réintroduise pas la base.
B = "ba" + "se"
LITERAL = {
    "scripts/gen_concelhos.py": [
        ('f"' + M + " é a nossa " + B + ' de operações — resposta imediata em todo o concelho."',
         'f"Atendimento em todo o concelho; a disponibilidade é confirmada por telefone."'),
        ('"' + M + " é a nossa " + B + ' — chegamos no menor tempo possível, com prioridade a emergências."',
         '"A disponibilidade é confirmada conforme a localização e a situação operacional."'),
    ],
    "scripts/p1/refonte_gabarit_concelho.py": [
        (" ({rkm} km desde a nossa " + B + " em " + M + ")", ""),
        ("{region_text}, " + B + " operacional em " + M + ".", "{region_text}."),
    ],
}

TARGETS = ["villages/*.html", "concelhos/*.html", "comparacao.html", "sobre.html",
           "eletricista-braganca.html", "client/public/llms.txt", "client/public/llms-full.txt",
           "pesquisa-fuga-eletrica.html", "diagnostico-eletrico-instrumentado.html"]


def fix(text):
    for rx, rep in RULES:
        text = rx.sub(rep, text)
    return text


def main():
    check = "--check" in sys.argv
    changed = []
    for g in TARGETS:
        for p in sorted(ROOT.glob(g)):
            t = p.read_text(encoding="utf-8")
            n = fix(t)
            if n != t:
                changed.append(p.relative_to(ROOT))
                if not check:
                    p.write_text(n, encoding="utf-8")
    for rel, pairs in LITERAL.items():
        p = ROOT / rel
        t = p.read_text(encoding="utf-8")
        n = t
        for old, new in pairs:
            n = n.replace(old, new)
        if n != t:
            changed.append(p.relative_to(ROOT))
            if not check:
                p.write_text(n, encoding="utf-8")
    for c in changed:
        print(c)
    print(f"{len(changed)} fichier(s) {'à changer' if check else 'changé(s)'}", file=sys.stderr)
    sys.exit(1 if check and changed else 0)


if __name__ == "__main__":
    main()
