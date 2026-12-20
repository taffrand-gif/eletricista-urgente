#!/usr/bin/env python3
"""Pages ville de la refonte (pilote EU, PLAN-REFONTE §5 ; porté depuis CU).

Source : data/refonte/<slug>.md (brouillons relus, faits sourcés dans
_audit/2026-12-07-refonte/pilote-eu/data/). Le <head> technique (consentement,
GA4 différé, JSON-LD) et les scripts de fin de page (bandeau RGPD, cta-stack)
sont repris de la page existante concelhos/<slug>.html ; seuls le titre, la
description, le canonical, le robots et le contenu visible sont remplacés.
gen_concelhos.py est retiré (SystemExit) et n'écrit plus ces pages.
Idempotent.
"""
import glob, html, json, os, re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(REPO, "data", "refonte")
OUT = os.path.join(REPO, "concelhos")
BASE = "https://eletricista-urgente.pt"
TAIL_MARK = '<script data-rgpd-marker="RGPD-t_639f45fd-BANNER'
REF_TAIL = "macedo-de-cavaleiros"  # page conforme (bandeau RGPD + cta-stack)

STYLE = """ <style>
 body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 800px; margin: 0 auto; padding: 2rem 1rem; line-height: 1.7; color: #333; }
 h1 { color: #c2410c; border-bottom: 3px solid #c2410c; padding-bottom: .5rem; }
 h2 { color: #c2410c; margin-top: 2.5rem; }
 a { color: #9a3412; }
 table { border-collapse: collapse; width: 100%; margin: 1rem 0; }
 th, td { border: 1px solid #fed7aa; padding: .5rem .7rem; text-align: left; }
 th { background: #fff7ed; }
 .lead { background: #fff7ed; padding: 1.2rem 1.5rem; border-radius: 8px; border-left: 4px solid #c2410c; }
 .cta-row { margin: 1.2rem 0; }
 .cta-row a { display: inline-block; background: #c2410c; color: #fff; font-weight: 700; padding: .7rem 1.2rem; border-radius: 6px; text-decoration: none; margin: .2rem .4rem .2rem 0; }
 .cta-row a.wa { background: #075e54; }
 </style>"""

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)
    return s

def cta_row(line):
    links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", line)
    out = []
    for label, href in links:
        if href.startswith("tel:"):
            out.append(f'<a href="{href}" onclick="window.trackTelClick&&trackTelClick(\'{href[4:]}\')">📞 {html.escape(label)}</a>')
        else:
            out.append(f'<a class="wa" href="{href}" onclick="window.trackWhatsAppClick&&trackWhatsAppClick(\'concelho\')">💬 {html.escape(label)}</a>')
    return '<p class="cta-row">' + "".join(out) + "</p>"

def md_to_html(md):
    lines = [l for l in re.sub(r"<!--.*?-->", "", md, flags=re.S).split("\n")]
    out, i, lead_done = [], 0, False
    while i < len(lines):
        l = lines[i].rstrip()
        if not l: i += 1; continue
        if l.startswith("# "):
            out.append(f'<div class="eu-bandeau" aria-hidden="true"></div><h1>{inline(l[2:])}</h1>')
        elif l.startswith("## "):
            out.append(f"<h2>{inline(l[3:])}</h2>")
        elif l.startswith("[Ligar"):
            out.append(cta_row(l))
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not set("".join(r)) <= set("-: ")]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
            t += "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(t + "</tbody></table>"); continue
        elif re.match(r"^(- |\d+\. )", l):
            tag = "ol" if l[0].isdigit() else "ul"; items = []
            while i < len(lines) and re.match(r"^(- |\d+\. )", lines[i]):
                items.append(re.sub(r"^(- |\d+\. )", "", lines[i].rstrip())); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>"); continue
        else:
            para = [l]
            while i + 1 < len(lines) and lines[i+1].strip() and not re.match(r"^(#|\||- |\d+\. |\[Ligar)", lines[i+1]):
                i += 1; para.append(lines[i].rstrip())
            cls = ' class="lead"' if not lead_done and para[0].startswith("**") else ""
            lead_done = lead_done or bool(cls)
            out.append(f"<p{cls}>" + "<br>".join(inline(p) for p in para) + "</p>")
        i += 1
    return "\n".join(out)

def meta(md, key):
    m = re.search(rf"<!-- {key}[^:]*: (.+?) -->", md)
    if not m: raise SystemExit(f"meta {key} absente")
    return m.group(1).strip()

def fix_ld(raw, title, url):
    """JSON-LD hérité : retirer FAQPage/HowTo (ancien contenu, km), aligner WebPage/Service sur la page."""
    d = json.loads(raw)
    g = d.get("@graph", [d])
    g = [x for x in g if x.get("@type") not in ("FAQPage", "HowTo")]
    for x in g:
        if x.get("@type") == "WebPage":
            x["name"] = title; x["url"] = url; x.pop("speakable", None)
        if x.get("@type") == "Service":
            x["name"] = title
        if x.get("@type") == "LocalBusiness":  # pas de coordonnées ni de bureau par ville (Filipe 2026-12-08)
            x.pop("geo", None); x["name"] = "Norte Reparos — Eletricista Urgente"
    if "@graph" in d: d["@graph"] = g
    else: d = g[0]
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))

def build(slug):
    md = open(os.path.join(SRC, slug + ".md"), encoding="utf-8").read()
    old = open(os.path.join(OUT, slug + ".html"), encoding="utf-8").read()
    title, desc, url = meta(md, "title"), meta(md, "meta description"), f"{BASE}/concelhos/{slug}"
    head = old.split("</head>")[0]
    head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title, quote=False)}</title>", head, flags=re.S)
    for attr in ('name="description"', 'property="og:description"'):
        head = re.sub(rf'<meta {attr} content="[^"]*">', f'<meta {attr} content="{html.escape(desc)}">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(title)}">', head)
    head = re.sub(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{html.escape(title)}">', head)
    head = re.sub(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{html.escape(desc)}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', head)
    head = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', head)
    head = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', lambda m: m.group(1) + fix_ld(m.group(2), title, url) + m.group(3), head, flags=re.S)
    # call-tracking.js et eu-look.css restent APRÈS le <style> inline (eu-look gagne la cascade).
    trail = re.findall(r'<script src="/call-tracking\.js" defer></script>|<link rel="stylesheet" href="/eu-look\.css">', head)
    head = re.sub(r'\n?(?:<script src="/call-tracking\.js" defer></script>|<link rel="stylesheet" href="/eu-look\.css">)', "", head)
    head = re.sub(r"\s*<style>.*?</style>", "", head, flags=re.S) + "\n" + STYLE + "".join("\n" + t for t in trail) + "\n"
    # Pages sans bandeau RGPD (GA4 chargé sans consentement) : retirer le chargeur
    # statique et reprendre le bandeau + cta-stack d'une page conforme.
    head = re.sub(r'\n?<script async src="https://www\.googletagmanager\.com/gtag/js\?id=[^"]+"></script>',
                  "\n<!-- GA4 gtag.js : chargé seulement après consentement explicite (bandeau RGPD, applyChoice) -->", head)
    if TAIL_MARK not in old:
        ref = open(os.path.join(OUT, REF_TAIL + ".html"), encoding="utf-8").read()
        old = old.replace("</body>", ref[ref.index(TAIL_MARK):].split("</body>")[0] + "</body>", 1)
    tail = old[old.index(TAIL_MARK):]
    body = md_to_html(md)
    nav = (' <nav role="navigation" style="font-size:.85rem;color:#666;margin-bottom:1rem">'
           '<a href="/" style="color:#c2410c;text-decoration:none">Início</a> » Concelhos » '
           + html.escape(re.search(r"^# .*? (?:em|no|na|nos|nas) (.+)$", md, re.M).group(1)) + "</nav>")
    page = f"{head}</head>\n<body>\n{nav}\n<main>\n{body}\n</main>\n{tail}"
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(page)
    return slug

if __name__ == "__main__":
    done = [build(os.path.basename(p)[:-3]) for p in sorted(glob.glob(os.path.join(SRC, "*.md")))]
    print("refonte écrites:", len(done), done)
