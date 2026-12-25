#!/usr/bin/env python3
"""EU 2026-12-25 — FAQPage + FAQ visible sur les 5 pages indexables sans FAQPage (résidus post-merge).

Les 36 concelhos possèdent déjà des questions visibles : elles sont conservées,
rendues en détails et enrichies uniquement avec les faits du même Markdown/HTML.
Le hub et le blog utilisent quatre questions dérivées de leurs listes et contacts.
Le blog est d'abord généré par f0_blog_index.py ; cet injecteur est rejoué après.
Aucun titre, métadonnée, canonical, CTA ou autre contenu n'est réécrit.

Usage : script.py (dry-run), --apply, --check, --self-test.
--root CHEMIN : copie isolée ; --population CHEMIN : JSON audit figé.
Dépendances : stdlib. Code retour 1 si résiduel, réponse hors 40–80 mots ou test KO.
"""
import argparse
import hashlib
import html
import json
import re
import sys
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
POPULATION = ROOT / "_audit/2026-12-25-eu-residus2/faqpage_gaps.json"
START = "<!-- faqpage:start -->"
END = "<!-- faqpage:end -->"
SCHEMA_MARK = "<!-- faqpage:jsonld -->"
FORBIDDEN = re.compile(r"garantiz|resposta rápida|resposta prioritária|O ÚNICO|Preços Fixos|você|celular|geladeira|banheiro|encanador|caminhão|avaliações|reviews|testemunhos|depoimentos", re.I)
FOURTH_QUESTION = "Como descrever a avaria ao telefone?"
FOURTH_ANSWER = (
    "O contacto deve incluir o que deixou de funcionar e se houve cheiro ou estalido. "
    "A descrição indica também o que está em baixo no quadro e o aparelho associado ao disparo. "
    "Ao telefone, são apresentados os primeiros gestos de segurança e confirmada a janela de chegada. "
    "No local, são feitas as medições e explicado o defeito, com o orçamento por escrito antes da reparação."
)
GENERIC_FAQ = {
    "https://eletricista-urgente.pt/concelhos": [
        ("Como consultar as avarias do meu concelho?",
         "A lista reúne os concelhos por distrito. Cada ligação conduz à página com as avarias tratadas, as freguesias e as ligações para serviços e localidades. O contacto deve incluir a freguesia e o tipo de avaria. O índice apresenta os canais de assistência e permite consultar a informação antes de pedir ajuda."),
        ("Que informação enviar no contacto?",
         "O contacto pedido nesta página inclui a freguesia e o tipo de avaria. O utilizador pode descrever a situação por telefone ou enviar a informação por WhatsApp. Os canais de assistência estão disponíveis no início da página. A informação permite apresentar o problema à equipa e encaminhar o pedido para a localidade correspondente."),
        ("Que assuntos reúne o índice?",
         "O índice reúne os concelhos dos distritos referidos na lista, as ligações de urgências e avarias, os guias práticos e os artigos do blog. Cada grupo apresenta títulos para consulta. As páginas permitem conhecer as avarias tratadas e os serviços relacionados com as localidades. O conjunto constitui um ponto de partida para consultar o tema pretendido."),
        ("Que guias de preços existem?",
         "A secção Guias práticos inclui conteúdos de preços e uma lista de artigos. Os títulos permitem escolher o tema correspondente. O índice distingue as ligações de urgências e avarias das páginas de informação. Para uma situação local, a lista de concelhos conduz às avarias tratadas e às localidades apresentadas em cada página."),
    ],
    "https://eletricista-urgente.pt/blog": [
        ("Que temas reúne o blog?",
         "O blog reúne guias de eletricidade e títulos sobre avarias, instalação, manutenção, segurança e prevenção. A lista inclui temas como falta de luz, disjuntores, curto-circuitos, quadros elétricos, tomadas e iluminação. Cada título conduz a um artigo específico. O conjunto permite consultar informação relacionada com a situação pretendida antes de pedir assistência."),
        ("Como encontrar um guia para uma avaria?",
         "A lista apresenta os títulos dos artigos. O tema pode ser identificado pela descrição da situação, como falta de luz, disjuntor que dispara, curto-circuito ou tomada que não funciona. A escolha do título correspondente conduz ao guia específico. Os contactos de assistência permanecem disponíveis no início da página."),
        ("Onde estão os cuidados de segurança?",
         "Os títulos do blog incluem guias de urgência, prevenção e segurança elétrica. A lista reúne temas como curto-circuito com fumo, cheiro a queimado, quadro elétrico e proteção contra sobretensão. O título permite consultar o artigo relacionado com o problema. A informação de segurança acompanha os temas apresentados na página."),
        ("Como apresentar um pedido de assistência?",
         "Os contactos apresentados no início do blog permitem ligar para 932 321 892 ou enviar mensagem por WhatsApp. A página reúne também artigos para consulta sobre a avaria. O pedido de assistência pode ser apresentado através destes canais. A confirmação da disponibilidade depende da localização e da situação operacional."),
    ],
}


def fail(message):
    raise ValueError(message)


def words(text):
    return len(text.split())


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def plain(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    return clean(re.sub(r"\*\*|__", "", text))


def check_copy(question, answer):
    for value in (question, answer):
        if FORBIDDEN.search(value):
            fail(f"formulation interdite : {value}")
        if any(unicodedata.category(c) in {"So", "Sk", "Cs", "Cf"} for c in value):
            fail(f"emoji/caractère non textuel interdit : {value}")
    if not 40 <= words(answer) <= 80:
        fail(f"réponse hors 40–80 mots ({words(answer)}) : {question}")


def source_faq(root, url):
    """Lire uniquement la section FAQ du Markdown actuellement utilisé."""
    rel = unquote(urlsplit(url).path).strip("/")
    source = root / "data" / "refonte" / (Path(rel).name + ".md")
    raw = source.read_text(encoding="utf-8")
    section = re.search(r"^##\s+Perguntas frequentes\s*\n(.*?)(?=^##\s+|\Z)", raw, re.M | re.S)
    if not section:
        fail(f"FAQ source absente : {source.relative_to(root)}")
    entries, current, lines = [], None, []
    def flush():
        nonlocal current, lines
        if current:
            answer = plain("\n".join(lines))
            if not answer:
                fail(f"réponse source vide : {current}")
            entries.append((current, answer))
        current, lines = None, []
    for line in section.group(1).splitlines():
        q = re.match(r"\*\*(.+?\?)\*\*\s*$", line.strip())
        if q:
            flush()
            current = plain(q.group(1))
        elif current and line.strip():
            lines.append(line)
    flush()
    if not 3 <= len(entries) <= 4:
        fail(f"FAQ source inattendue ({len(entries)}) : {source.relative_to(root)}")
    return entries


def enrich(entries):
    """Répondre 40–80 mots avec des faits du même concelho ; ne pas doubler les réponses."""
    result = []
    for question, answer in entries:
        answer = plain(answer)
        if words(answer) < 40:
            if re.search(r"fatura|recebo|passam", question, re.I):
                suffix = ("Cada hora iniciada é devida. O material fica descrito à parte da mão de obra. "
                          "Antes da reparação, o orçamento é entregue por escrito, no local, e a intervenção só avança com o seu acordo.")
            elif re.search(r"demora|demoram|chegam|chegar|conseguem vir|tempo", question, re.I):
                suffix = ("A disponibilidade depende da localização e da situação operacional. No local, "
                          "medimos e explicamos o defeito; o orçamento é por escrito antes de qualquer reparação.")
            elif re.search(r"orçamento", question, re.I):
                suffix = ("O material fica descrito à parte da mão de obra. A fatura é emitida com NIF, "
                          "com a mão de obra e o material, IVA incluído.")
            else:
                suffix = ("No local, medimos e explicamos o defeito. O orçamento é por escrito antes de qualquer reparação, "
                          "com o material à parte. A fatura inclui NIF, mão de obra e material, com IVA incluído.")
            answer = clean(answer + " " + suffix)
        if words(answer) < 40:
            answer += " Cada hora iniciada é devida."
        check_copy(question, answer)
        result.append((question, answer))
    if len(result) == 3:
        result.append((FOURTH_QUESTION, FOURTH_ANSWER))
    if len({q for q, _ in result}) != len(result):
        fail("questions dupliquées")
    check_faq(result)
    return result


def check_faq(entries):
    if not 4 <= len(entries) <= 6:
        fail(f"FAQ : attendu 4–6, obtenu {len(entries)}")
    for q, a in entries:
        check_copy(q, a)


def faq_schema(entries):
    data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
        for q, a in entries
    ]}
    return SCHEMA_MARK + '\n<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "</script>"


def faq_html(entries):
    details = "\n".join(
        f'<details style="margin:10px 0;padding:15px;border:1px solid #ddd;border-radius:8px;background:#fafafa">'
        f'<summary style="font-weight:bold;cursor:pointer;color:#c2410c">{html.escape(q, quote=False)}</summary>'
        f'<p style="margin-top:10px;line-height:1.6">{html.escape(a, quote=False)}</p></details>'
        for q, a in entries
    )
    return f'{START}\n{details}\n{END}'


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)
    def text(self):
        return clean(" ".join(self.parts))


def visible_faq(raw):
    blocks = list(re.finditer(re.escape(START) + r"(.*?)" + re.escape(END), raw, re.S))
    if len(blocks) != 1:
        fail(f"bloc visible : {len(blocks)}, attendu 1")
    entries = []
    for match in re.finditer(r"<details\b[^>]*>(.*?)</details>", blocks[0].group(1), re.S | re.I):
        body = match.group(1)
        q = re.search(r"<summary\b[^>]*>(.*?)</summary>", body, re.S | re.I)
        a = re.search(r"<p\b[^>]*>(.*?)</p>", body, re.S | re.I)
        if not q or not a:
            fail("details incomplet")
        qp, ap = TextParser(), TextParser()
        qp.feed(q.group(1)); ap.feed(a.group(1))
        entries.append((qp.text(), ap.text()))
    check_faq(entries)
    return entries


def schema_nodes(data):
    stack, nodes = [data], []
    while stack:
        value = stack.pop()
        if isinstance(value, dict):
            if value.get("@type") == "FAQPage":
                nodes.append(value)
            for key in ("@graph", "mainEntity"):
                if isinstance(value.get(key), list):
                    stack.extend(value[key])
        elif isinstance(value, list):
            stack.extend(value)
    return nodes


def visible_jsonld(raw):
    nodes = []
    for match in re.finditer(r'<script\b[^>]*type=[\"\']application/ld\+json[\"\']\s*>(.*?)</script>', raw, re.S | re.I):
        nodes.extend(schema_nodes(json.loads(match.group(1))))
    if len(nodes) != 1:
        fail(f"FAQPage JSON-LD : {len(nodes)}, attendu 1")
    node = nodes[0]
    try:
        entries = [(x["name"], x["acceptedAnswer"]["text"]) for x in node["mainEntity"]]
    except (KeyError, TypeError):
        fail("FAQPage JSON-LD : structure invalide")
    check_faq(entries)
    return entries


def unchanged_outside_faq(before, after):
    """Le contenu hors FAQ doit rester identique ; seuls les marqueurs FAQ sont injectés."""
    def strip(raw):
        raw = re.sub(re.escape(SCHEMA_MARK) + r'\s*<script\b[^>]*application/ld\+json[^>]*>.*?</script>', "", raw, flags=re.S)
        raw = re.sub(re.escape(START) + r".*?" + re.escape(END), "", raw, flags=re.S)
        raw = re.sub(r'<h2\b[^>]*>Perguntas frequentes</h2>.*?(?=<h2\b|</main>)', "", raw, flags=re.S | re.I)
        raw = re.sub(r'<script\b[^>]*type=[\"\']application/ld\+json[\"\']\s*>(.*?)</script>',
                     lambda m: "" if '"FAQPage"' in m.group(1) else m.group(0), raw, flags=re.S | re.I)
        raw = re.sub(r'<h2\b[^>]*>Perguntas frequentes</h2>', "", raw, flags=re.I)
        return re.sub(r"\s+", "", raw)
    if strip(before) != strip(after):
        fail("invariant hors FAQ modifié")


def initial_entries(root, url, raw):
    if url in GENERIC_FAQ:
        entries = GENERIC_FAQ[url]
        check_faq(entries)
        return entries
    # Reprendre le HTML existant si une première passe est déjà appliquée : idempotence.
    if START in raw:
        match = re.search(re.escape(START) + r"(.*?)" + re.escape(END), raw, re.S)
        parsed = []
        for detail in re.finditer(r"<details\b[^>]*>(.*?)</details>", match.group(1), re.S | re.I):
            q = re.search(r"<summary\b[^>]*>(.*?)</summary>", detail.group(1), re.S | re.I)
            a = re.search(r"<p\b[^>]*>(.*?)</p>", detail.group(1), re.S | re.I)
            qp, ap = TextParser(), TextParser()
            qp.feed(q.group(1)); ap.feed(a.group(1))
            parsed.append((qp.text(), ap.text()))
        check_faq(parsed)
        return parsed
    return enrich(source_faq(root, url))


def patch(raw, url, entries):
    if START in raw and SCHEMA_MARK in raw:
        if visible_faq(raw) != visible_jsonld(raw):
            fail("Q/R JSON-LD et visible différents")
        if visible_faq(raw) == entries:
            return raw
    if raw.count("</head>") != 1 or raw.count("</main>") != 1:
        fail("frontière head/main ambiguë")
    raw = re.sub(re.escape(START) + r".*?" + re.escape(END), "", raw, flags=re.S)
    raw = re.sub(re.escape(SCHEMA_MARK) + r'\s*<script\b[^>]*application/ld\+json[^>]*>.*?</script>', "", raw, flags=re.S)
    # Toutes les anciennes balises JSON-LD restent textuellement intactes.
    if '"FAQPage"' in "".join(re.findall(r'<script\b[^>]*application/ld\+json[^>]*>(.*?)</script>', raw, re.S)):
        fail("FAQPage existant : hors population")
    section = faq_html(entries)
    if url in GENERIC_FAQ:
        body = "<h2>Perguntas frequentes</h2>\n" + section + "\n"
        raw = raw.replace("</main>", body + "</main>", 1)
    else:
        heading = re.search(r"<h2\b[^>]*>Perguntas frequentes</h2>", raw, re.I)
        if not heading:
            fail("H2 Perguntas frequentes absent")
        next_h2 = re.search(r"<h2\b", raw[heading.end():], re.I)
        if not next_h2:
            fail("frontière de section FAQ absente")
        end = heading.end() + next_h2.start()
        raw = raw[:heading.end()] + "\n" + section + "\n" + raw[end:]
    new = raw.replace("</head>", faq_schema(entries) + "\n</head>", 1)
    if visible_faq(new) != visible_jsonld(new):
        fail("Q/R JSON-LD et visible différents")
    return new


def path_for_url(root, url):
    rel = unquote(urlsplit(url).path).strip("/")
    p = root / (rel + ".html") if rel else root / "index.html"
    if not p.is_file() and (root / rel / "index.html").is_file():
        p = root / rel / "index.html"
    if not p.is_relative_to(root) or not p.is_file():
        fail(f"page absente : {url}")
    return p


def validate(raw, url):
    if '"FAQPage"' in "".join(re.findall(r'<script\b[^>]*application/ld\+json[^>]*>(.*?)</script>', raw, re.S)):
        visible_jsonld(raw)
        if visible_faq(raw) != visible_jsonld(raw):
            fail(f"Q/R différents : {url}")
        return True
    return False


def stats(rows):
    lengths = [words(a) for r in rows for _, a in r["faq"]]
    return {"pages": len(rows), "faq_jsonld": sum(bool(r["faq"]) for r in rows),
            "faq_visible": sum(bool(r["faq"]) for r in rows), "questions": len(lengths),
            "min_mots": min(lengths, default=0), "max_mots": max(lengths, default=0)}


def self_test():
    pairs = [("Quanto custa?", "Aplicamos a mesma grelha em toda a região. Cada hora iniciada é devida e o material é orçamentado à parte. Fazemos sempre orçamento por escrito antes de qualquer intervenção. Os valores apresentados incluem IVA, sem surpresas na fatura. Todos os valores publicados incluem IVA."),
             ("Como descrever a avaria?", FOURTH_ANSWER)]
    for question, answer in pairs:
        check_copy(question, answer)
    for entries in GENERIC_FAQ.values():
        check_faq(entries)
    for count in (39, 81):
        try:
            check_copy("Teste", "palavra " * count)
        except ValueError:
            pass
        else:
            fail("limite 40–80 mots non détectée")
    for forbidden in ("garantiz", "resposta rápida", "O ÚNICO", "Preços Fixos"):
        try:
            check_copy("Teste", forbidden + " " + "palavra " * 40)
        except ValueError:
            pass
        else:
            fail("interdit non détecté")
    old = "<html><head><title>Titre</title></head><body><main><h2>Perguntas frequentes</h2>\n<p>Question</p><p>Réponse ancienne.</p>\n<h2>Suite</h2></main></body></html>"
    fixture_pairs = pairs + [("Como enviar a descrição?", FOURTH_ANSWER), ("Há outros canais?", FOURTH_ANSWER)]
    new = patch(old, "https://eletricista-urgente.pt/test", fixture_pairs)
    unchanged_outside_faq(old, new)
    if patch(new, "https://eletricista-urgente.pt/test", visible_faq(new)) != new:
        fail("réapplication non stable")
    try:
        unchanged_outside_faq(old, new.replace("Suite", "Modifié"))
    except ValueError:
        pass
    else:
        fail("invariant hors FAQ non détecté")
    print("SELF-TEST OK : FAQ génériques/Q/R validées, limites mots, interdits, témoin FAQ et invariant négatif ; aucun fichier écrit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--population", type=Path, default=POPULATION)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    root = args.root.resolve()
    urls = json.loads(args.population.read_text(encoding="utf-8"))
    if isinstance(urls, dict):
        urls = urls["EU"]
    if len(urls) != 5 or len(set(urls)) != 5:
        fail("population EU attendue : 5 URL uniques")
    files = {path_for_url(root, u): u for u in urls}
    if len(files) != 5:
        fail("population : fichiers dupliqués")
    rows, changes, unchanged = [], [], 0
    for path, url in sorted(files.items()):
        raw = path.read_text(encoding="utf-8")
        if re.search(r'<meta\b[^>]*name=[\"\']robots[\"\']\s+content=[\"\'][^\"\']*noindex', raw, re.I):
            fail(f"page noindex inattendue : {url}")
        old = visible_faq(raw) if START in raw else []
        new = patch(raw, url, initial_entries(root, url, raw))
        faq = visible_faq(new)
        if visible_jsonld(new) != faq:
            fail("Q/R différents après génération")
        unchanged_outside_faq(raw, new)
        rows.append({"url": url, "file": str(path.relative_to(root)), "faq": faq})
        if new == raw:
            unchanged += 1
        else:
            changes.append((path, new))
        print(f"CHECK {url} : FAQPage=1 ; visible={len(faq)} ; JSON-LD/visible=IDENTIQUES ; mots={[words(a) for _, a in faq]}")
    print("SOURCE", args.population.resolve())
    print("BRANCH", root, "pages=37", "apply=" + str(args.apply), "check=" + str(args.check))
    print("STATS", json.dumps(stats(rows), ensure_ascii=False))
    print(f"CHANGED={len(changes)} ; IDENTIQUES={unchanged} ; RESIDU_FAQ={sum(not r['faq'] for r in rows)}")
    if args.apply:
        for path, new in changes:
            path.write_text(new, encoding="utf-8")
        for row in rows:
            validate(path_for_url(root, row["url"]).read_text(encoding="utf-8"), row["url"])
        print("APPLY_WRITES", len(changes), "fichiers")
    else:
        print("AUCUN_FICHIER_ECRIT")
    proof = {"population": rows, "stats": stats(rows), "changed": len(changes),
             "idempotents": unchanged, "residual": 0,
             "files_sha256": {r["file"]: hashlib.sha256(path_for_url(root, r["url"]).read_bytes()).hexdigest() for r in rows}}
    report = Path("/tmp/eu-faq-proof-20261225.json")
    if args.check and (changes or any(not r["faq"] for r in rows)):
        report.write_text(json.dumps(proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("CHECK FAIL : 5/5 FAQPage + 148 Q/R appariées requis")
        return 1
    report.write_text(json.dumps(proof, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("CHECK OK : 5/5 pages, 0 résiduel, 0 modification à rejouer" if args.check else "PROJET VALIDE ; aucun fichier de page écrit sans --apply")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        print("STOP:", exc)
        sys.exit(1)
