#!/usr/bin/env python3
"""Lot service x localidade EU (2026-12-18, option A): rewrite the indexable eletricista-<servico>-<local> pages.

GO Filipe 2026-12-18 « go option A ». Same model as the EU village lot (#642): the ENR freguesias.ts
decides the concelho (homonym, unknown name, 125-135 km band and indexable twins are left out).
Data: scripts/servico_eu_data_20261218.json. Prices come from _governance/20-BUSINESS-FACTS.json
(pricing). No delay, no free offer, no base, no distance. Idempotent: body between cidade markers,
JSON-LD between cidade-ld markers.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

DATA = Path(__file__).with_name("servico_eu_data_20261218.json")
START, END = "<!-- cidade:start -->", "<!-- cidade:end -->"
LD_START, LD_END = "<!-- cidade-ld:start -->", "<!-- cidade-ld:end -->"
SITE = "https://eletricista-urgente.pt"
TEL = "+351932321892"
OR = "#C2410C"
RGPD_UI = "<!-- RGPD — Bandeau UI"

PRECO = ("70 €/hora + 30 € de deslocação em dias úteis (9h–18h); "
         "100 €/hora + 50 € de deslocação à noite, aos fins de semana e feriados (valores com IVA)")
ORC = "orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura"
JANELA = "A janela de chegada é confirmada por telefone e depende da situação operacional."

PROB = [
    ("/curto-circuito", "Curto-circuito",
     "Estalo, cheiro a queimado e o quadro desliga: isolamos o circuito em causa e reparamos."),
    ("/quadro-disjuntor-dispara", "Disjuntor ou diferencial que dispara",
     "O disjuntor não rearma ou o diferencial salta sem parar: procuramos a fuga ou a sobrecarga."),
    ("/tomada-queimada", "Tomada queimada",
     "Tomada escurecida, quente ou com faíscas: deixe de a usar e desligue o circuito no quadro."),
    ("/falha-energia", "Falha de energia em casa",
     "Sem luz em parte da casa ou na casa toda, quando os vizinhos têm corrente."),
]
DGEG = "Eletricista credenciado pela DGEG — Técnico Responsável de Instalações Elétricas, TRIESP n.º 90062. Execução em Baixa Tensão até 41,4 kVA."
FICHA = "Ficha eletrotécnica e Termos de responsabilidade: a partir de 350 € TTC, sob orçamento conforme o caso."

# Per service: H1/title label, lead sentence, the problem card shown first, FAQ, extra visible paragraph (never in JSON-LD).
SV = {
    "urgente": dict(t="Eletricista Urgente", h="Eletricista urgente em {n}", lead=None, first=None, faq=None, extra=None),
    "avaria-eletrica": dict(t="Avaria Elétrica", h="Avaria elétrica em {n}",
        lead="Sem luz, curto-circuito ou disjuntor que dispara em {w}: diagnóstico e reparação da avaria.",
        first=3, faq=("O que fazer quando fico sem luz em casa?",
        "Verifique se os vizinhos têm corrente. Se só a sua casa está sem luz, veja no quadro que disjuntor ou diferencial "
        "disparou. Se volta a disparar ao rearmar, deixe-o desligado e ligue-nos."), extra=None),
    "quadro-eletrico": dict(t="Quadro Elétrico", h="Quadro elétrico em {n}",
        lead="Disjuntor que não rearma, diferencial que dispara ou quadro antigo em {w}: reparação ou substituição do quadro.",
        first=1, faq=("Quando é preciso substituir o quadro elétrico?",
        "Quando o quadro é antigo, não tem diferencial, aquece ou dispara sem causa aparente. Avaliamos no local e damos "
        "o orçamento por escrito antes de qualquer intervenção."), extra=DGEG),
    "certificacao-eletrica": dict(t="Certificação Elétrica", h="Certificação elétrica em {n}",
        lead="Ficha eletrotécnica e termos de responsabilidade para a sua instalação em {w}.",
        first=None, faq=("Quem pode emitir a ficha eletrotécnica?",
        "Um técnico responsável credenciado pela DGEG. Verificamos a instalação e, se for preciso corrigir algo, "
        "damos o orçamento por escrito antes de qualquer intervenção."), extra=DGEG + " " + FICHA),
    "iluminacao-led": dict(t="Iluminação LED", h="Iluminação LED em {n}",
        lead="Substituição de lâmpadas e luminárias por LED e novos pontos de luz em {w}, sob orçamento por escrito.",
        first=3, faq=("Fazem a substituição da iluminação por LED?",
        "Sim. Substituímos lâmpadas e luminárias e instalamos novos pontos de luz. O material é orçamentado à parte e "
        "recebe o orçamento por escrito antes de qualquer intervenção."), extra=None),
    "iluminacao-exterior": dict(t="Iluminação Exterior", h="Iluminação exterior em {n}",
        lead="Luzes de jardim, fachada, garagem ou entrada em {w}: instalação e reparação, sob orçamento por escrito.",
        first=0, faq=("A luz exterior faz disparar o disjuntor: porquê?",
        "Muitas vezes é humidade numa luminária ou numa caixa de ligação exterior. Desligue esse circuito no quadro e "
        "ligue-nos: localizamos a fuga e reparamos."), extra=None),
}
SVN = {"urgente": "Eletricista urgente", "avaria-eletrica": "Avaria elétrica", "quadro-eletrico": "Quadro elétrico",
       "certificacao-eletrica": "Certificação elétrica", "iluminacao-led": "Iluminação LED",
       "iluminacao-exterior": "Iluminação exterior"}
CERT_LINKS = [("/quem-pode-emitir-ficha-eletrotecnica", "Quem pode emitir a ficha eletrotécnica"),
              ("/certiel-dgeg", "Certificação CERTIEL e DGEG")]

CARD = "background:#fff;padding:18px;border-radius:8px;border:1px solid #eee"
LINK = f"color:{OR};font-weight:bold;text-decoration:none"
SEC = "max-width:920px;margin:30px auto;padding:0 20px"
BTN = ("display:inline-block;padding:14px 26px;border-radius:50px;font-size:17px;"
       "font-weight:bold;text-decoration:none;margin:8px;color:#fff;white-space:nowrap")


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def where(c):
    return f"{c['name']} (concelho de {c['cname']})" if c["cname"] else c["name"]


def faq(c):
    n = c["name"]
    fr = [x[1] for x in c["freg"]][:6]
    cn = c["cname"] or (c["conc_name"] if c["conc_name"] != n else None)
    if fr and cn:
        lst = f"{', '.join(fr[:-1])} ou {fr[-1]}" if len(fr) > 1 else fr[0]
        a3 = f"Sim. Além de {n}, intervimos noutras localidades do concelho de {cn}, como {lst}, com a mesma tarifa de deslocação."
    elif cn:
        a3 = f"Sim. Além de {n}, intervimos nas outras localidades do concelho de {cn}, com a mesma tarifa de deslocação."
    else:
        a3 = (f"Sim. Intervimos em {n} e nas localidades vizinhas. A disponibilidade é confirmada conforme "
              "a localização e a situação operacional.")
    s = SV[c["svc"]]
    first = [s["faq"]] if s["faq"] else []
    return first + [
        (f"Quanto custa um eletricista em {n}?",
         f"Aplicamos a mesma grelha em toda a região: {PRECO}. Cada hora iniciada é devida e o material "
         "é orçamentado à parte. Fazemos sempre " + ORC + "."),
        (f"Atendem à noite e ao fim de semana em {n}?",
         "Sim. O atendimento telefónico funciona 24h/24, 7 dias por semana, incluindo feriados. "
         "À noite, aos fins de semana e feriados aplica-se 100 €/hora + 50 € de deslocação. " + JANELA),
        ("Também vêm às localidades à volta?", a3),
        ("O que devo fazer enquanto espero pelo eletricista?",
         "Se há cheiro a queimado, faíscas ou fumo, desligue o disjuntor geral e não volte a ligá-lo. "
         "Não toque em fios descarnados e nunca use água num problema elétrico. "
         "Anote que disjuntor disparou: ajuda no diagnóstico."),
        ("Que garantia e documentos recebo?",
         "Os equipamentos e peças têm a garantia do fabricante. A fatura é emitida com NIF."),
    ]


def body(c):
    n = c["name"]
    wa = "https://wa.me/351932321892?text=" + quote(f"Olá, preciso de um eletricista em {n}: {SVN[c['svc']].lower()}.", safe="")
    btns = (f'<a href="tel:{TEL}" style="{BTN};background:{OR}">📞 Ligar 932 321 892</a>\n'
            f'<a href="{wa}" style="{BTN};background:#15803d">💬 WhatsApp com fotos</a>')
    s = SV[c["svc"]]
    order = PROB if s["first"] is None else [PROB[s["first"]]] + [x for i, x in enumerate(PROB) if i != s["first"]]
    cards = "\n".join(
        f'<div style="{CARD}"><h3 style="margin:0 0 8px"><a href="{h}" style="{LINK}">{t}</a></h3>'
        f'<p style="margin:0;line-height:1.55">{d}</p></div>' for h, t, d in order)
    sec = []
    if c["sib"]:
        sec.append(f"""<section style="{SEC}">
<h2 style="color:{OR}">Outros serviços em {n}</h2>
<p style="line-height:1.9">""" + " · ".join(
            f'<a href="{h}" style="color:{OR};text-decoration:none">{SVN[k]} em {n}</a>' for h, k in c["sib"]) + """</p>
</section>""")
    cn = c["cname"] or (c["conc_name"] if c["conc_name"] != n else None)
    if c["freg"] or c["concelho"]:
        inner = []
        if c["freg"]:
            inner.append('<p style="line-height:1.9">' + " · ".join(
                f'<a href="{h}" style="color:{OR};text-decoration:none">Eletricista em {x}</a>'
                for h, x in c["freg"]) + "</p>")
        if c["concelho"]:
            inner.append(f'<p><a href="{c["concelho"]}" style="{LINK}">Eletricista no concelho de {c["conc_name"]}</a></p>')
        sec.append(f"""<section style="{SEC}">
<h2 style="color:{OR}">{"Outras localidades do concelho de " + cn if cn else "Localidades do concelho de " + n}</h2>
{chr(10).join(inner)}
</section>""")
    faqs = "\n".join(
        f'<details style="margin:10px 0;padding:15px;border:1px solid #ddd;border-radius:8px;background:#fafafa">'
        f'<summary style="font-weight:bold;cursor:pointer;color:{OR}">{q}</summary>'
        f'<p style="margin-top:10px;line-height:1.6">{a}</p></details>' for q, a in faq(c))
    if s["extra"]:
        cl = ""
        if c["svc"] == "certificacao-eletrica":
            cl = "\n<p>" + " · ".join(f'<a href="{h}" style="{LINK}">{x}</a>' for h, x in CERT_LINKS) + "</p>"
        sec.insert(0, f"""<section style="{SEC}">
<h2 style="color:{OR}">Técnico credenciado</h2>
<p style="line-height:1.6">{s["extra"]}</p>{cl}
</section>""")
    extra = "\n".join(sec)
    return f"""{START}
<div style="background:{OR};color:#fff;padding:12px 20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
<a href="/" style="color:#fff;font-weight:bold;text-decoration:none">⚡ Norte Reparos — Eletricista Urgente</a>
<a href="tel:{TEL}" style="color:#fff;font-weight:bold;text-decoration:none">📞 932 321 892</a>
</div>
<nav aria-label="Breadcrumb" style="max-width:920px;margin:12px auto 0;padding:0 20px;font-size:.85rem;color:#666"><a href="/" style="color:#666">Início</a> › {s["h"].format(n=n)}</nav>
<header style="max-width:920px;margin:0 auto;padding:10px 20px 0">
<div class="eu-bandeau{"" if c["svc"] == "urgente" else " eu-bandeau--" + c["svc"]}" aria-hidden="true"></div><h1 style="margin:10px 0 6px">{s["h"].format(n=n)}</h1>
<p style="margin:0;font-size:1.05rem">{(s["lead"] or "Sem luz, curto-circuito, disjuntor que dispara ou tomada queimada em {w}.").format(w=where(c))} Atendimento telefónico 24h/24, 7 dias por semana.</p>
</header>
<main>
<section style="background:{OR}10;border:2px solid {OR};border-radius:12px;padding:25px;margin:30px auto;max-width:920px">
<p style="font-size:17px;line-height:1.6;margin:0">A nossa equipa de eletricistas intervém em {n} e nas localidades vizinhas. Preços: {PRECO}. Cada hora iniciada é devida. Fazemos sempre {ORC}. {JANELA}</p>
<p style="margin:15px 0 0;text-align:center">
{btns}
</p>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">{"Avarias que tratamos em " + n if c["svc"] == "urgente" else "Também tratamos em " + n}</h2>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">
{cards}
</div>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Antes de chegarmos: segurança primeiro</h2>
<ul style="line-height:1.8">
<li>Cheiro a queimado, faíscas ou fumo: desligue o disjuntor geral no quadro.</li>
<li>Não toque em fios descarnados nem em aparelhos que dão choque.</li>
<li>Nunca use água num problema elétrico.</li>
<li>Anote que disjuntor disparou e tire fotos do quadro, se for seguro.</li>
</ul>
</section>
{extra}
<section style="{SEC}">
<h2 style="color:{OR}">Como funciona</h2>
<ol style="line-height:1.8">
<li>Ligue para o 932 321 892 ou envie fotos por WhatsApp.</li>
<li>Descreva a avaria: confirmamos por telefone a janela de chegada e a tarifa aplicável.</li>
<li>No local, recebe o orçamento por escrito antes de qualquer intervenção.</li>
<li>No fim, recebe a fatura com NIF.</li>
</ol>
</section>
<section style="{SEC}">
<h2 style="color:{OR}">Perguntas frequentes — {s["h"].format(n=n)[0].lower() + s["h"].format(n=n)[1:]}</h2>
{faqs}
</section>
<section style="background:{OR}15;border:2px solid {OR};padding:30px;border-radius:12px;margin:30px auto;max-width:920px;text-align:center">
<h2 style="color:{OR};margin-top:0">{s["h"].format(n=n)}?</h2>
<p>Atendimento telefónico 24h/24, 7 dias por semana. {ORC[0].upper() + ORC[1:]}.</p>
{btns}
</section>
</main>
{END}"""


def ld(c):
    n = c["name"]
    url = f"{SITE}{c['page']}"
    area = {"@type": "Place", "name": f"{n}, concelho de {c['cname']}" if c["cname"] else n}
    biz = {"@context": "https://schema.org", "@type": "Electrician", "name": "Norte Reparos — Eletricista Urgente",
           "url": url, "telephone": TEL, "areaServed": area, "priceRange": "€€",
           "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                          "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
                                                        "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}]}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": SV[c["svc"]]["h"].format(n=n), "item": url}]}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq(c)]}
    return LD_START + "\n" + "\n".join(
        '<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "</script>"
        for x in (biz, bc, fq)) + "\n" + LD_END


LD_RE = re.compile(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>\s*', re.S)


def fit(title, desc):
    """Lot 7 meta (2026-12-19) : title <= 65, description <= 160."""
    if len(title) > 65 and title.endswith(" | Norte Reparos"):
        title = title[:-len(" | Norte Reparos")]
    if len(desc) > 160 and desc.endswith(" 932 321 892."):
        desc = desc[:-len(" 932 321 892.")]
        if len(desc) > 160:
            desc = desc.replace("disjuntor que dispara", "disjuntor disparado")
    return title, desc


def fix(h, c):
    n = c["name"]
    s = SV[c["svc"]]
    title = f"{s['t']} em {n} · 24h/7 dias | Norte Reparos"
    desc = (f"{s['h'].format(n=n)}: " + ("sem luz, curto-circuito, disjuntor que dispara. " if s["lead"] is None else "eletricista 24h/7 dias. ") +
            "70 €/h + 30 € deslocação (dias úteis). Orçamento por escrito. 932 321 892.")
    title, desc = fit(title, desc)
    if START in h:
        h = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: body(c), h, count=1, flags=re.S)
    else:
        b = re.search(r"<body[^>]*>", h)
        if h.count("</main>") == 1:
            e = h.find("</main>")
            tail = h[e + len("</main>"):]
        else:
            # No <main>: stop before the footer / sticky-mobile.js / RGPD banner, whichever comes first,
            # so the footer and the scripts after the body are kept.
            cands = [i for i in (h.find("<footer"), h.find('<script src="/sticky-mobile'), h.find(RGPD_UI)) if i > 0]
            e = min(cands) if cands else -1
            tail = "\n" + h[e:]
        if not b or e < b.end() or h.count("</main>") > 1:
            raise SystemExit("anchor <body>..</main>|RGPD not found: " + c["page"])
        h = h[:b.end()] + "\n" + body(c) + tail
    # JSON-LD: rebuild the page blocks (CU pages carry no @graph block).
    if LD_START in h:
        h = re.sub(re.escape(LD_START) + r".*?" + re.escape(LD_END), lambda m: ld(c), h, count=1, flags=re.S)
    else:
        head_end = h.index("</head>")
        head, rest = h[:head_end], h[head_end:]
        head = LD_RE.sub(lambda m: m.group(0) if '"@graph"' in m.group(1) else "", head)
        h = head + ld(c) + "\n" + rest
    h = re.sub(r"<title>[^<]*</title>", lambda m: f"<title>{title}</title>", h, count=1)
    for attr, key, val in (("name", "description", desc), ("property", "og:title", title),
                           ("property", "og:description", desc), ("name", "twitter:title", title),
                           ("name", "twitter:description", desc)):
        h = re.sub(rf'(<meta {attr}="{key}" content=")[^"]*', lambda m: m.group(1) + val, h, count=1)
    return h


def fix_for(name, text, _data=None):
    """Interface for lot_manifest.py: name = repo-relative path."""
    data = _data or load()
    for c in data.values():
        if name == c["page"].lstrip("/") + ".html":
            return fix(text, c)
    return text


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    data = load()
    changed = 0
    for c in data.values():
        rel = c["page"].lstrip("/") + ".html"
        p = root / rel
        old = p.read_text(encoding="utf-8")
        new = fix_for(rel, old, data)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"changed {changed}/{len(data)}")


if __name__ == "__main__":
    main()
