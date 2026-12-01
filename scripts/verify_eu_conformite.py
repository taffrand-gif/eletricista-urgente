#!/usr/bin/env python3
"""Rejeu idempotent du lot conformité EU (site statique : la source EST la page).

Vérifie, sans rien écrire :
  1. 0 canonical non-ASCII sur les fichiers HTML à nom non-ASCII (doublons accentués) ;
  2. 0 service de plomberie dans le bloc services des 5 pages distritos/ ;
  3. eletricista-andavas.html en noindex, follow et absent de indice-a-z.html ;
  4. les 165 jumeaux ASCII existent bien (pas de canonical pointant dans le vide).
Exit 0 = conforme, 1 = défaut.
"""
import glob, os, re, sys, unicodedata

os.chdir(sys.argv[1] if len(sys.argv) > 1 else ".")
fails = []

accent = 0
for f in glob.glob("*.html"):
    if all(ord(c) < 128 for c in f):
        continue
    t = open(f, encoding="utf-8").read()
    m = re.search(r'<link rel="canonical" href="([^"]+)"', t)
    if not m:
        fails.append("sans canonical: " + f)
        continue
    u = m.group(1)
    if any(ord(c) > 127 for c in u):
        accent += 1
        fails.append("canonical non-ASCII: " + f)
    slug = u.rsplit("/", 1)[-1]
    if not os.path.isfile(slug + ".html"):
        fails.append("jumeau ASCII absent: %s -> %s" % (f, slug))

PLOMB = ["Desentupimento", "Fugas de \u00e1gua", "Autoclismo", "torneiras e tubagens"]
for f in sorted(glob.glob("distritos/*.html")):
    t = open(f, encoding="utf-8").read()
    for w in PLOMB:
        if w in t:
            fails.append("bleed plomberie %s dans %s" % (w, f))

and_ = open("eletricista-andavas.html", encoding="utf-8").read()
if 'name="robots" content="noindex, follow"' not in and_:
    fails.append("Andavias sans noindex")
if "eletricista-andavas" in open("indice-a-z.html", encoding="utf-8").read():
    fails.append("Andavias encore lie dans indice-a-z")

print("canoniques non-ASCII=%d | defauts=%d" % (accent, len(fails)))
for x in fails[:10]:
    print("  -", x)
sys.exit(1 if fails else 0)
