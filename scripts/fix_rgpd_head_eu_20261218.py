#!/usr/bin/env python3
"""Fix EU 2026-12-18 (GO Filipe « go corrige le RGPD en head sur EU »).

On eletricista-urgente-macedo-de-cavaleiros and -mirandela the RGPD banner script ran in <head>:
document.body was null, the banner never showed and a JS error was thrown. Move the script,
byte-identical, to just before </body>, inside the same « RGPD — Bandeau UI » comments as the
other EU pages. eletricista-urgente-braganca has the same defect but is a 301 source in
vercel.json (never served), so it is left out. Idempotent.
"""
import re
import sys
from pathlib import Path

PAGES = ["eletricista-urgente-macedo-de-cavaleiros.html", "eletricista-urgente-mirandela.html"]
MARK = "RGPD-t_639f45fd-" + "BANNER-eu-v1"  # split so this file does not match the residual pattern
BANNER = re.compile(r'<script data-rgpd-marker="' + MARK + r'">.*?</script>\n?', re.S)
OPEN = "<!-- RGPD — Bandeau UI (t_639f45fd, EU G-ZWNCKFYGRK) -->\n"
CLOSE = "<!-- /RGPD Bandeau UI -->\n"


def fix(h):
    body = re.search(r"<body[\s>]", h)
    m = BANNER.search(h)
    if not m or not body or m.start() > body.start():
        return h
    script = m.group(0).rstrip("\n") + "\n"
    h = h[:m.start()] + h[m.end():]
    i = h.rindex("</body>")
    return h[:i] + OPEN + script + CLOSE + h[i:]


def fix_for(name, text):
    """Interface for lot_manifest.py: name = repo-relative path."""
    return fix(text) if name in PAGES else text


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    changed = 0
    for rel in PAGES:
        p = root / rel
        old = p.read_text(encoding="utf-8")
        new = fix_for(rel, old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            changed += 1
    print(f"changed {changed}/{len(PAGES)}")


if __name__ == "__main__":
    main()
