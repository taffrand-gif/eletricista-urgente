#!/usr/bin/env python3
"""Correction textuelle EU, source 20-BUSINESS-FACTS.json, décisions 2026-10-13/26.

Périmètre : HTML servis racine + premier niveau, et sources Markdown du blog.
--check ne modifie rien ; --apply ne modifie que les textes remplacés.
Retour arrière : git revert du commit de correction.
"""
from __future__ import annotations

import argparse
import difflib
import re
from collections import Counter
from pathlib import Path

WARRANTY = "Os equipamentos e peças têm a garantia do fabricante."
MANUFACTURER = "garantia do fabricante"
PAYMENT = "Pagamento em dinheiro, Multibanco, MB Way, transferência bancária ou cartão. Fatura com NIF."
PAYMENT_METHODS = "dinheiro, Multibanco, MB Way, transferência bancária, cartão"
BRANDS = re.compile(r"Philips|Osram|Ledvance|Plexo|Kidde", re.I)

# Arbitrage : aucune garantie commerciale Norte, aucun moyen de paiement retiré.
# Témoins issus de 20-BUSINESS-FACTS.json (payments, warranty) du 2026-12-26.
WHOLE = {
    "Sim, 2 anos garantia e fatura com NIF. MB Way e cartão aceites.":
        "Sim, fatura com NIF. Aceitamos dinheiro, Multibanco, MB Way, transferência bancária e cartão. A garantia dos equipamentos e peças é a do fabricante.",
    "**Não no local**, mas aceitamos MB Way (instantâneo) ou transferência bancária.":
        "**Sim.** " + PAYMENT,
    "Não no local, mas aceitamos MB Way (instantâneo) ou transferência bancária.": "Sim. " + PAYMENT,
    "**Sim, 12 meses** igual a dias úteis. Se problema voltar, arranjamos grátis.":
        WARRANTY,
    "**Sim, 12 meses.** Mesma garantia que dias úteis. Se problema voltar, arranjamos gratuitamente.":
        WARRANTY,
    "**Mínimo aceitável:** 12 meses": "**Equipamentos e peças:** " + MANUFACTURER,
    "**Ideal:** 24-60 meses": "**Equipamentos e peças:** " + MANUFACTURER,
    "Sempre exigir garantia escrita": "Exigir a garantia do fabricante nos equipamentos e peças",
    "Recebeu garantia por escrito": "Recebeu informação sobre a garantia do fabricante nos equipamentos e peças",
    "recebeu garantia por escrito": "recebeu informação sobre a garantia do fabricante nos equipamentos e peças",
    "Recebeu garantia do fabricante nos equipamentos e peças": "Recebeu informação sobre a garantia do fabricante nos equipamentos e peças",
    "Clarificou garantia (tempo e cobertura)": "Clarificou a garantia do fabricante nos equipamentos e peças",
    "Clarificou garantia": "Clarificou a garantia do fabricante nos equipamentos e peças",
    "Sempre exigir garantia escrita": "Exigir a garantia do fabricante nos equipamentos e peças",
    "instalação, garantia, suporte técnico": "instalação e suporte técnico",
    "Instalação profissional, garantia, suporte técnico.": "Instalação profissional e suporte técnico.",
    "Instalação profissional, garantia, suporte técnico": "Instalação profissional e suporte técnico",
    "segurança, legalidade e garantia": "segurança e legalidade",
    "Preços transparentes ✅ Garantia do fabricante nos equipamentos e peças ✅ Trabalho seguro e legal": "Preços transparentes ✅ Os equipamentos e peças têm a garantia do fabricante.",
    "Garantias aparelhos (se problema aparelho)": "Garantia do fabricante dos aparelhos (se problema aparelho)",
    "garantia sobre o serviço executado": WARRANTY,
    "garantia do serviço prestado": WARRANTY,
    "garantia do trabalho realizado": WARRANTY,
    "garantia do fabricante em todos os serviços": WARRANTY,
    "garantia do arranjo": WARRANTY,
    "garantia do serviço": WARRANTY,
    "garantia 2 anos mão-de-obra + peças": WARRANTY,
    "a garantia aplicável é indicada por escrito": "a garantia dos equipamentos e peças é a do fabricante",
    "A garantia aplicável é indicada por escrito.": WARRANTY,
    "**Sim, 12 meses.**": WARRANTY,
    "**Sim, 12 meses**": WARRANTY,
    "Diagnóstico rápido, arranjo garantida.": "Diagnóstico e orçamento por escrito.",
    "Diagnóstico rápido, arranjo garantida": "Diagnóstico e orçamento por escrito",
    "Contacte-nos já para arranjo rápida e garantida.": "Contacte-nos para orçamento por escrito.",
    "garantida. Projeto personalizado sem compromisso.": "Projeto personalizado, com orçamento.",
    "como garantir instalação 100% segura": "como prevenir acidentes elétricos",
    "Choque elétrico = Emergência extrema. garantida. .": "Choque elétrico = Emergência extrema.",
    "Incêndio garantido": "Incêndio",
    "incêndio garantido": "incêndio",
    "fixação segura garantida": "orçamento por escrito",
    "Limpeza Garantida": "Limpeza",
    "garantida. Proteja equipamentos antes tempestade.": "Proteja os equipamentos antes de uma tempestade.",
    "trabalho garantido": "trabalho",
    "recomendação personalizada": "recomendação personalizada",
    "garantida. Recomendação personalizada + orçamento.": "Recomendação personalizada + orçamento.",
    "garantimos acompanhamento personalizado do diagnóstico à fatura final":
        "acompanhamos o processo do diagnóstico à fatura final",
    "Verificar e Garantir": "Verificar",
    "garantir compatibilidade": "verificar a compatibilidade",
    "garantir que a instalação é segura": "assegurar a segurança da instalação",
    "Garantia e Seguros": "Garantias do fabricante e seguros",
    "As Nossas Garantias": "Garantias do fabricante",
    "Que garantia e documentos recebo?": "Que documentos e garantia do fabricante recebo?",
    "Oferecem garantia?": "Qual é a garantia dos equipamentos e peças?",
    "Dão garantia em arranjos noturnos?": "Que garantia têm os equipamentos e peças?",
    "Dão garantia nos arranjos ao domingo?": "Que garantia têm os equipamentos e peças?",
    "Garantia cobre o quê exatamente?": "O que cobre a garantia do fabricante?",
    "Definiu forma pagamento (não 100% adiantado)": "Definiu a forma de pagamento",
    "Quer garantia de instalação": "Quer garantia do fabricante nos equipamentos e peças",
    "quer garantia de segurança": "quer garantia do fabricante nos equipamentos e peças",
    "Quer garantia profissional": "Quer garantia do fabricante nos equipamentos e peças",
    "quer garantia profissional": "quer garantia do fabricante nos equipamentos e peças",
    "Sem garantia profissional": "Sem indicação da garantia do fabricante nos equipamentos e peças",
    "sem garantia profissional": "sem indicação da garantia do fabricante nos equipamentos e peças",
    "garantia, suporte técnico": "suporte técnico",
    "(1-2 horas, com garantia)": "(1-2 horas, com fatura e garantia do fabricante nos equipamentos e peças)",
    "recomendada (segurança + garantia)": "recomendada (segurança + garantia do fabricante)",
    "certificado e garantia (sob orçamento)": "fatura e garantia do fabricante (sob orçamento)",
    "certificado e garantia (€120-300)": "fatura e garantia do fabricante (sob orçamento)",
    "arranjo com garantia escrita": "arranjo com fatura e garantia do fabricante nos equipamentos e peças",
    "garantia e documentos que vamos emitir (Ficha + Termo)":
        "garantia do fabricante nos equipamentos e peças e documentos que vamos emitir (Ficha + Termo)",
    "prazo, garantia e documentos": "prazo, documentos e garantia do fabricante nos equipamentos e peças",
    "garantia escrita": MANUFACTURER,
    "Garantia escrita": MANUFACTURER,
    "garantia por escrito": MANUFACTURER,
    "Garantia por escrito": MANUFACTURER,
    "troque em garantia": "troque ao abrigo da garantia do fabricante",
    "dentro garantia": "dentro da garantia do fabricante",
    "Verifique garantia": "Verifique a garantia do fabricante",
    "garantia equipamentos": "garantia do fabricante dos equipamentos",
    "Garantia equipamentos": "Garantia do fabricante dos equipamentos",
    "Garantia serviço": "Garantia do fabricante nos equipamentos e peças",
    "Garantia arranjo": "Garantia do fabricante nos equipamentos e peças",
    "**Sim: 12 meses**": WARRANTY,
    "Ideal: Material + mão obra": "Ideal: Material",
    "excelente qualidade, garantia do fabricante (5 anos)": "excelente qualidade; garantia do fabricante (5 anos)",
    "muito boa, garantia do fabricante (3 anos)": "muito boa; garantia do fabricante (3 anos)",
    "proteger você e sua casa": "proteger si e a sua casa",
    "PROTEGER você!": "PROTEGER si!",
    "Você também leva choque": "Pode também sofrer um choque elétrico",
    "Você liga:": "Ligue para:",
    "Você decide:": "Decide:",
    "Você recebe SMS:": "Recebe uma SMS:",
    "Você aprova:": "Aprova:",
    "Você Mesmo": "o próprio trabalho",
    "você mesmo": "o próprio trabalho",
    "Disjuntor dispara, você religa, dispara novamente.":
        "O disjuntor dispara, é religado e volta a disparar.",
    "Se só você SEM corrente:": "Se só a sua instalação estiver SEM corrente:",
    "Precos fixos, tudo incluido.": "Preços publicados, IVA incluído.",
    "Resposta rápida": "Atendimento telefónico",
    "Resposta rápida:": "Atendimento telefónico:",
    "Piquete 24h, resposta rápida": "Atendimento telefónico 24h/24, 7 dias por semana",
}


def trim_changed_trailing(before: str, after: str) -> str:
    """Retire les blancs ajoutés, pas ceux des lignes inchangées."""
    old = before.splitlines(keepends=True)
    new = after.splitlines(keepends=True)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=old, b=new).get_opcodes():
        if tag == 'equal':
            continue
        for index in range(j1, j2):
            content = new[index].rstrip('\r\n')
            new[index] = content.rstrip(' \t') + new[index][len(content):]
    return ''.join(new)


def scope(root: Path):
    yield from sorted(root.glob("*.html"))
    yield from sorted(root.glob("*/*.html"))
    yield from sorted(root.glob("blog/*.md"))


def transform(source: str) -> str:
    source = re.sub(r"multibanco", "Multibanco", source, flags=re.I)
    for old, new in sorted(WHOLE.items(), key=lambda item: len(item[0]), reverse=True):
        source = source.replace(old, new)
    source = re.sub(r"pre[çc]os fixos", "Preços publicados", source, flags=re.I)
    source = re.sub(r"Faça Você Mesmo", "Faça o próprio trabalho", source, flags=re.I)
    source = re.sub(
        r'"paymentAccepted"\s*:\s*"[^"]*"',
        '"paymentAccepted": "' + PAYMENT_METHODS + '"', source,
    )
    # Une garantie de travaux n'est jamais une garantie Norte.
    labor = re.compile(
        r"\bgarantia\b\s*:?\s*(?:de\s+)?(?:mínim[ao]\s+)?\d*\s*(?:anos?|meses?)?\s*"
        r"(?:(?:(?:de|n[oa])\s+)?(?:m[ãa]o[\s-]*de[\s-]*obra|trabalho|serviço|arranjo|instalação|actuação|atuação)\b|"
        r"materia(?:l|is)\s*(?:\+\s*)?m[ãa]o[\s-]*de[\s-]*obra\b)",
        re.I,
    )
    source = labor.sub(lambda match: WARRANTY[:-1] if source[match.end():match.end() + 1] == '.' else WARRANTY, source)
    temporal = re.compile(
        r"\b([Gg])arantia\b(?P<lead>\s*(?:[:\-–—]\s*)?(?:mínim[ao]|de)?\s*)"
        r"(?P<number>\d+(?:\s*[-–]\s*\d+)?)\s*(?P<unit>anos?|meses?)"
        r"(?P<tail>\([^)]*\))?", re.I,
    )

    def attribute(match):
        prefix = re.split(r'[.;{}"<>=\n]', source[max(0, match.start() - 220):match.start()])[-1]
        product = re.search(r"Philips|Osram|Ledvance|Plexo|Kidde|material(?:es)?|equipamento|aparelho|ventilador|lâmpada|quadro|disjuntor", prefix[-150:] + ' ' + (match['tail'] or ''), re.I)
        label = ("Garantia" if match[1].isupper() else "garantia") + " do fabricante"
        if ":" in match['lead']:
            label += ': '
        if product:
            number = re.sub(r"\s+", " ", match["number"])
            return f"{label} ({number} {match['unit'].lower()})"
        return label

    source = temporal.sub(attribute, source)
    suffix = re.compile(r"\b(\d+(?:\s*[-–]\s*\d+)?)\s*(anos?|meses?)\s+garantia\b", re.I)

    def attribute_suffix(match):
        prefix = source[max(0, match.start() - 220):match.start()]
        if BRANDS.search(prefix[-150:]):
            return f"{MANUFACTURER} ({match[1]} {match[2].lower()})"
        return MANUFACTURER

    source = suffix.sub(attribute_suffix, source)
    # Noms et verbes de promesse restants, sans introduire de nouveau fait.
    for old, new in {
        "Garantias :": "Garantias dos fabricantes",
        "garantias :": "garantias dos fabricantes",
        "Garantia:": "Garantia do fabricante:",
        "garantia:": "garantia do fabricante:",
    }.items():
        source = source.replace(old, new)
    for old, new in WHOLE.items():
        source = source.replace(old, new)
    return source.replace(
        "excelente qualidade, garantia do fabricante", "excelente qualidade; garantia do fabricante"
    ).replace("muito boa, garantia do fabricante", "muito boa; garantia do fabricante")


def findings(source: str):
    checks = {
        "garantiz": r"garantiz",
        "resposta rápida": r"resposta rápida",
        "garantia écrite non attribuée": r"garantia (?:escrita|por escrito)(?![^\n]{0,80}fabricante)",
        "garantie mão de obra": r"garantia (?:de )?\d* ?(?:anos? )?m[ãa]o[\s-]*de[\s-]*obra",
        "IVA isento": r"IVA isento",
        "prix fixe": r"pre[çc]os fixos",
        "période non attribuée": r"\d+\s+(?:anos?|meses?)\s+garantia(?![^\n]{0,70}fabricante)",
        "PT-BR": r"\b(?:você|celular|geladeira|banheiro|encanador|caminhão|pia)\b",
    }
    return [name for name, pattern in checks.items() if re.search(pattern, source, re.I)]


def self_test():
    for old, new in WHOLE.items():
        actual = transform(old)
        assert findings(actual) == [], (old, findings(actual))
        assert transform(actual) == actual, old
    actual = transform("Philips: 5 anos garantia. Osram: 3 anos garantia.")
    assert "garantia do fabricante (5 anos)" in actual, actual
    assert "garantia do fabricante (3 anos)" in actual, actual
    actual = transform("Garantia de 2 anos no serviço. Garantia 2 anos.")
    assert actual == WARRANTY + " Garantia do fabricante.", actual
    actual = transform('"paymentAccepted":"MB WAY"')
    assert actual == '"paymentAccepted": "' + PAYMENT_METHODS + '"', actual
    assert 'tel:+351932321892' in transform('<a href="tel:+351932321892">932 321 892</a>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    self_test()
    files = list(scope(root))
    assert len(files) == len(set(files))
    changed = Counter()
    residuals = Counter()
    examples = []
    for path in files:
        before = path.read_text(encoding="utf-8")
        after = trim_changed_trailing(before, transform(before))
        bad = findings(after)
        for item in bad:
            residuals[item] += 1
            if len(examples) < 50:
                examples.append(f"{path.relative_to(root)}: {item}")
        if before != after:
            kind = "html" if path.suffix == ".html" else "md"
            changed[kind] += 1
            if args.apply:
                path.write_text(after, encoding="utf-8")
    print(f"population={len(files)} fichiers modifiés={sum(changed.values())} html={changed['html']} md={changed['md']}")
    print(f"résidus=" + str(dict(residuals)))
    for example in examples:
        print(example)
    return 1 if residuals else 0


if __name__ == "__main__":
    raise SystemExit(main())
