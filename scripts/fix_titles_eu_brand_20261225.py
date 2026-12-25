#!/usr/bin/env python3
"""EU 2026-12-25 — marque/title/description des 137 pages audit indexables.

Population : audit-EU.json, figé depuis EU_pages (status=200, noindex=false).
Seuls six textes de <head> sont modifiés : title, description et leurs miroirs
Open Graph/Twitter. Body, H1, robots, canonical, JSON-LD et pages noindex inchangés.
Textes factuels dérivés du contenu existant ; aucun ville/prix/délai inventé.
Usage : script.py (dry-run), --apply, --check, --self-test.
Options : --root CHEMIN --audit CHEMIN (rejeu isolé). Dépendances : stdlib.
"""
import argparse
import hashlib
import html as H
import json
import re
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent.parent
AUDIT = ROOT / "_audit/2026-12-25-eu-titles-brand/audit-EU.json"
BRAND = "Norte Reparos"
SURFACES = {
    "description": ("name", "description"),
    "og:title": ("property", "og:title"),
    "og:description": ("property", "og:description"),
    "twitter:title": ("name", "twitter:title"),
    "twitter:description": ("name", "twitter:description"),
}
FORBIDDEN = re.compile(r"Preços Fixos|garantiz|resposta rápida|resposta prioritária|O ÚNICO", re.I)
EXCLUDED = {"scripts", "tools", "_audit", "_archive", "node_modules", "client", "public", "api"}


def fail(message):
    raise ValueError(message)


def normalize(value):
    value = unicodedata.normalize("NFKD", value)
    value = "".join(c for c in value if not unicodedata.combining(c)).casefold()
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def has_emoji(value):
    return any(unicodedata.category(c) in {"So", "Sk", "Cs", "Cf"} for c in value)


def clean_title(value):
    value = "".join(c for c in H.unescape(value)
                    if unicodedata.category(c) not in {"So", "Sk", "Cs", "Cf"})
    value = re.sub(r"\s+", " ", value).strip(" -–—|·")
    value = re.sub(r"\s*[|·]\s*Norte Reparos(?:\s*[|·]?.*)?$", "", value).strip()
    return value


def location_key(url):
    slug = unquote(urlsplit(url).path).strip("/").rsplit("/", 1)[-1]
    for prefix in ("preco-eletricista-urgente-", "eletricista-urgente-",
                   "eletricista-avaria-eletrica-", "eletricista-quadro-eletrico-",
                   "eletricista-iluminacao-led-", "eletricista-iluminacao-exterior-",
                   "eletricista-fuga-corrente-", "eletricista-"):
        if slug.startswith(prefix):
            location = re.sub(r"-2026$", "", slug[len(prefix):])
            location = location.split("-24h-", 1)[0]
            return normalize(location)
    return None


def retains_location(value, key):
    return key is None or key in normalize(value)


def tidy_shortened(value):
    value = re.sub(r"\s*\([^)]*$", "", value).strip()
    previous = None
    while value != previous:
        previous = value
        value = re.sub(r"\s+\b(?:Onde|Que|Como|Para|Por|Com|Sem|Pro|de|do|da|dos|das|no|na|nos|nas|em|e|o|a|os|as)$", "", value, flags=re.I)
    value = value.rstrip(" -–—|·+:").strip()
    return value


def make_title(original, url):
    if BRAND in H.unescape(original) and len(original) <= 65 and not has_emoji(original):
        return original
    base = clean_title(original)
    if not base:
        fail(f"title vide : {url}")
    key = location_key(url)
    tail_separators = [m.start() for m in re.finditer(r"\s+[|·—–-]\s+", base)]
    for pos in reversed(tail_separators):
        shortened = base[:pos].rstrip(" -–—|·")
        if len(shortened + " | " + BRAND) <= 65 and retains_location(shortened, key):
            base = shortened
    if re.search(r"\bPro$", base, re.I):
        base = base.rsplit(":", 1)[0].strip()
    candidate = base + " | " + BRAND
    fillers = (r"\bUrgente\b\s*", r"\bProfissional\b\s*",
               r"\bElétric[oa]\b\s*", r"\bExterior\b\s*",
               r"\bde\s+Corrente\b\s*")
    if len(candidate) > 65:
        for pattern in fillers:
            shortened = re.sub(pattern, "", base, flags=re.I).strip()
            if len(shortened + " | " + BRAND) <= 65 and retains_location(shortened, key):
                base = shortened
    candidate = base + " | " + BRAND
    if len(candidate) > 65:
        words = base.split()
        for end in range(len(words), 0, -1):
            shortened = tidy_shortened(" ".join(words[:end]))
            if len(shortened + " | " + BRAND) <= 65 and retains_location(shortened, key):
                candidate = shortened + " | " + BRAND
                break
    if len(candidate) > 65:
        fail(f"title >65 impossible sans perdre la ville : {url} / {candidate}")
    if BRAND not in candidate or has_emoji(candidate) or FORBIDDEN.search(candidate):
        fail(f"title interdit : {url} / {candidate}")
    return candidate


def finish_sentence(value):
    return value.rstrip(" ,;:—–-") + ("" if value.rstrip().endswith((".", "?", "!")) else ".")


def make_description(existing, title, h1, url):
    if 80 <= len(existing) <= 160:
        return existing
    value = re.sub(r"\s+", " ", H.unescape(existing)).strip()
    if len(value) > 160:
        shortened = value[:161]
        sentence_ends = [m.end() for m in re.finditer(r"[.!?](?=\s|$)", shortened)]
        if sentence_ends and sentence_ends[-1] >= 80:
            value = finish_sentence(value[:sentence_ends[-1]])
        else:
            word_end = max((m.end() for m in re.finditer(r"\S+", shortened)
                            if len(finish_sentence(value[:m.end()])) <= 160), default=0)
            value = finish_sentence(value[:word_end])
    # Repli robuste sur deux champs déjà présents dans la page ; pas de claim nouveau.
    if len(value) < 80:
        sources = [clean_title(title), re.sub(r"\s+", " ", H.unescape(h1)).strip()]
        for text in sources:
            if not text or text in value:
                continue
            value = finish_sentence((value + " " + text).strip())
            if len(value) >= 80:
                break
    if not 80 <= len(value) <= 160:
        fail(f"description non dérivable du contenu : {url} / {len(value)}")
    return value


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_head = False
        self.in_title = False
        self.in_h1 = False
        self.in_script = False
        self.title = ""
        self.h1 = ""
        self.meta = []

    def handle_starttag(self, tag, attrs):
        if tag == "head":
            self.in_head = True
        if tag == "script":
            self.in_script = True
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.in_h1 = True
        if tag == "meta" and self.in_head and not self.in_script:
            self.meta.append({k.lower(): v or "" for k, v in attrs})

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "h1":
            self.in_h1 = False
        if tag == "head":
            self.in_head = False
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_h1:
            self.h1 += data


def meta_attrs(tag):
    parser = PageParser()
    parser.feed("<head>" + tag + "</head>")
    return parser.meta


def is_noindex(raw):
    parser = PageParser()
    parser.feed(raw)
    robots = " ".join(m.get("content", "") for m in parser.meta
                      if m.get("name", "").lower() == "robots")
    return bool(re.search(r"\bnoindex\b", robots, re.I))


def inspect(raw):
    parser = PageParser()
    parser.feed(raw)
    titles = re.findall(r"(<title\b[^>]*>)(.*?)(</title>)", raw, re.S | re.I)
    if len(titles) != 1 or "<" in titles[0][1]:
        fail("title absent ou invalide")
    if H.unescape(titles[0][1]) != parser.title:
        fail("title décodé incohérent")
    descriptions = [m for m in parser.meta if m.get("name", "").lower() == "description"]
    if len(descriptions) != 1:
        fail(f"description : {len(descriptions)} balise(s)")
    return parser, descriptions[0].get("content", ""), is_noindex(raw)


def replace_attr(tag, attribute, value):
    if next(iter(meta_attrs(tag)), {}).get(attribute) == value:
        return tag
    pattern = re.compile(r"(\b" + re.escape(attribute) + r"\s*=\s*)(?:\"[^\"]*\"|'[^']*'|[^\s>]+)", re.I)
    matches = list(pattern.finditer(tag))
    if len(matches) != 1:
        fail(f"attribut {attribute} ambigu : {tag}")
    escaped = H.escape(value, quote=True)
    return pattern.sub(lambda m: m.group(1) + '"' + escaped + '"', tag, count=1)


def head_only(before, after):
    def split(raw):
        if len(re.findall(r"</head\s*>", raw, re.I)) != 1 or len(re.findall(r"<head\b", raw, re.I)) != 1:
            fail("head absent/ambigu")
        pos = raw.lower().index("</head>")
        if "<body" in raw[:pos].lower():
            fail("body dans head")
        return raw[:pos], raw[pos:]
    old_head, old_tail = split(before)
    new_head, new_tail = split(after)
    if old_tail != new_tail:
        fail("body ou frontière head modifié")

    def untouched_meta(value):
        tags = []
        for tag in re.findall(r"<meta\b[^>]*>", value, re.I):
            attrs = next(iter(meta_attrs(tag)))
            if not any(attrs.get(attribute, "").lower() == expected
                       for attribute, expected in SURFACES.values()):
                tags.append(tag)
        return tags
    if untouched_meta(old_head) != untouched_meta(new_head):
        fail("métadonnée hors allow-list modifiée")
    if re.sub(r"<title\b[^>]*>.*?</title>|<meta\b[^>]*>", "", old_head, flags=re.S | re.I) != \
            re.sub(r"<title\b[^>]*>.*?</title>|<meta\b[^>]*>", "", new_head, flags=re.S | re.I):
        fail("surface hors allow-list modifiée")


def patch(raw, url):
    parser, desc, noindex = inspect(raw)
    if noindex:
        return raw
    head, tail = raw.split("</head>", 1)
    old_title = re.search(r"<title\b[^>]*>(.*?)</title>", head, re.S | re.I).group(1)
    title = make_title(old_title, url)
    desc = make_description(desc, old_title, parser.h1, url)
    head = re.sub(r"(<title\b[^>]*>)(.*?)(</title>)",
                  lambda m: m.group(1) + H.escape(title, quote=False) + m.group(3),
                  head, count=1, flags=re.S | re.I)
    for key, (attribute, expected) in SURFACES.items():
        value = title if key.endswith(":title") else desc
        head = re.sub(r"<meta\b[^>]*>", lambda m: replace_attr(m.group(0), "content", value)
                      if next(iter(meta_attrs(m.group(0))), {}).get(attribute, "").lower() == expected else m.group(0),
                      head, flags=re.I)
    new = head + "</head>" + tail
    head_only(raw, new)
    # Attributs/positions conservés : seules les valeurs des six surfaces changent.
    canonical = re.search(r"<link\b[^>]*rel=[\"']canonical[\"'][^>]*>", raw, re.I)
    if canonical and canonical.group(0) not in new:
        fail(f"canonical modifié : {url}")
    ld = re.findall(r"<script\b[^>]*type=[\"']application/ld\+json[\"'][^>]*>.*?</script>", raw, re.S | re.I)
    if any(block not in new for block in ld):
        fail(f"JSON-LD modifié : {url}")
    return new


def stats(rows):
    return {
        "pages": len(rows),
        "sans_marque": sum(r["sans_marque"] for r in rows),
        "title_gt65": sum(len(r["title"]) > 65 for r in rows),
        "description_hors_80_160": sum(not 80 <= len(r["description"]) <= 160 for r in rows),
    }


def path_for_url(root, url):
    rel = unquote(urlsplit(url).path).strip("/")
    candidate = root / (rel + ".html") if rel else root / "index.html"
    if not candidate.is_file() and (root / rel / "index.html").is_file():
        candidate = root / rel / "index.html"
    if not candidate.is_relative_to(root) or not candidate.is_file():
        fail(f"page audit absente : {url}")
    return candidate


def all_html(root):
    return [p for p in root.rglob("*.html") if not set(p.relative_to(root).parts) & EXCLUDED]


def self_test():
    assert make_title("⚡ Quadro / Disjuntor Dispara · 70€/h", "/quadro-disjuntor-dispara").endswith(" | Norte Reparos")
    t = make_title("Eletricista Profissional em Arrabalde de Santo António",
                   "/eletricista-arrabalde-de-santo-antonio")
    assert len(t) <= 65 and "Arrabalde de Santo António" in t
    t = make_title("Candeeiro Caiu e Fez Curto: Diagnóstico e orçamento por escrito", "/blog/candeeiro-caiu-curto")
    assert len(t) <= 65 and " | Norte Reparos" in t and not t.startswith("Candeeiro Caiu e Fez Curto: Diagnóstico e |")
    assert retains_location("Bragança", "braganca")
    assert not retains_location("Brag", "braganca")
    long = "Motivo factual apresentado com detalhe suficiente para conservar uma frase completa. " + "palavra " * 20
    d = make_description(long, "Titre", "Question locale", "/test")
    assert 80 <= len(d) <= 160 and d.endswith(".")
    short = make_description("Descrição factual existente na página com informações úteis", "Titre présent", "Question déjà presente", "/test")
    assert 80 <= len(short) <= 160
    tag = '<meta name="description" content="ancien">'
    assert 'name="description"' in replace_attr(tag, "content", "nouveau") and 'content="nouveau"' in replace_attr(tag, "content", "nouveau")
    fixture = '<!doctype html><html><head><title>Eletricista em Bragança</title><meta content="Description existante assez longue pour être conservée sans réécriture et sans invention de faits." name="description"><link rel="canonical" href="https://example/test"><meta name="robots" content="index,follow"><script type="application/ld+json">{"name":"Bragança"}</script></head><body><h1>Bragança</h1></body></html>'
    new = patch(fixture, "https://example/test")
    assert patch(new, "https://example/test") == new
    assert fixture[fixture.index("</head>"):] == new[new.index("</head>"):]
    assert 'content="Description existante' in new
    noidx = fixture.replace("index,follow", "noindex,follow")
    assert patch(noidx, "https://example/test") == noidx
    try:
        make_title("Eletricista em " + "a" * 60, "/eletricista-" + "a" * 60)
    except ValueError:
        pass
    else:
        fail("témoin title trop long non détecté")
    print("SELF-TEST OK : 8 contrôles + témoins positifs/négatifs ; aucun fichier écrit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--audit", type=Path, default=AUDIT)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--apply", action="store_true")
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    root, audit = args.root.resolve(), args.audit.resolve()
    if not audit.is_file():
        fail(f"audit absent : {audit}")
    rows = json.loads(audit.read_text())
    if any(row.get("status") != 200 or row.get("noindex") for row in rows):
        fail("population audit contient noindex/non-200")
    files = {path_for_url(root, row["url"]): row["url"] for row in rows}
    if len(files) != len(rows):
        fail("doublon de page dans l’audit")
    before = {path: path.read_text(encoding="utf-8") for path in all_html(root)}
    old_rows, new_rows, changes = [], [], []
    for path, url in sorted(files.items(), key=lambda item: str(item[0])):
        raw = before[path]
        info, desc, noindex = inspect(raw)
        if noindex:
            fail(f"noindex inattendu : {path.relative_to(root)}")
        old_rows.append({"title": info.title, "description": desc, "sans_marque": BRAND not in info.title})
        new = patch(raw, url)
        new_info, new_desc, _ = inspect(new)
        new_rows.append({"title": new_info.title, "description": new_desc,
                         "sans_marque": BRAND not in new_info.title})
        if FORBIDDEN.search(new_info.title) or has_emoji(new_info.title):
            fail(f"title interdit : {path.relative_to(root)}")
        if new != raw:
            changes.append((path, new))
        if args.check:
            for attribute, expected in SURFACES.values():
                old_count = sum(m.get(attribute, "").lower() == expected for m in info.meta)
                new_count = sum(m.get(attribute, "").lower() == expected for m in new_info.meta)
                if old_count != new_count:
                    fail(f"ensemble de balises modifié : {path} / {expected}")
    current = stats(old_rows)
    after = stats(new_rows)
    remaining = sum(row["sans_marque"] + (len(row["title"]) > 65) + (not 80 <= len(row["description"]) <= 160)
                    for row in new_rows)
    outside = [(path, raw) for path, raw in before.items() if path not in files]
    noindex_count = sum(is_noindex(raw) for _, raw in outside)
    print(f"SOURCE {audit}")
    print(f"BRANCH root={root} pages={len(rows)} ; apply={args.apply} check={args.check}")
    print(f"AVANT {json.dumps(current, ensure_ascii=False)}")
    print(f"APRÈS_PROJETÉ {json.dumps(after, ensure_ascii=False)}")
    print(f"CHANGED {len(changes)} pages ; RESIDU_AUDIT {remaining}")
    print(f"NOINDEX_NON_AUDIT {noindex_count} ; HORS_AUDIT_PRESERVES {len(outside)} (non vérifiés SEO)")
    for path, new in changes[:5]:
        print(f"TEMOIN {path.relative_to(root)} : {len(files[path])} ; {new.count('Norte Reparos')} mentions de marque")
    for path, new in changes:
        info, _, _ = inspect(new)
        print(f"CHANGE {path.relative_to(root)} title={len(info.title)} desc={len(next(m.get('content','') for m in info.meta if m.get('name','').lower()=='description'))}")
    if args.apply:
        for path, new in changes:
            path.write_text(new, encoding="utf-8")
        after_files = {path: path.read_text(encoding="utf-8") for path in before}
        if any(after_files[path] != raw for path, raw in outside):
            fail("page hors audit modifiée")
        for path, raw in before.items():
            if path in files and after_files[path] != raw:
                head_only(raw, after_files[path])
        print("APPLY_WRITES", len(changes), "fichiers ; HORS_AUDIT_PRESERVES", len(outside))
        print("SHA256", hashlib.sha256("\n".join(str(path) + ":" + hashlib.sha256(text.encode()).hexdigest()
                                           for path, text in sorted(after_files.items())).encode()).hexdigest())
    else:
        print("AUCUN_FICHIER_ECRIT")
    if args.check and (remaining or changes):
        print("CHECK FAIL : corriger puis rejouer --check")
        return 1
    if args.check:
        print("CHECK OK : 0 résiduel dans la population audit ; 0 modification")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, ET.ParseError) as exc:
        print("STOP:", exc)
        sys.exit(1)
