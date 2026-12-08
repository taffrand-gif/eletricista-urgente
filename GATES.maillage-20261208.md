# GATES — EU maillage + mots-clés (2026-12-08)

BASE: 5c5339e197
HEAD: d925c1414b (commit de code du lot ; ce commit GATES suit)
BRANCH: feat/maillage-eu-20261208
Mesures : `_audit/2026-12-08-maillage-mots-cles/` (crawl.py DOM Playwright + routage vercel.json émulé ; analyze.py)

## Objectif mesurable
URLs des sitemaps (sitemap.xml + sitemap-extra.xml) orphelines (DOM, depuis /) : 172/235 → 0. Pages d'argent à profondeur > 3 : 41 → 0.

## Source active
Site statique servi à la racine. Nouvelle page hub `concelhos/index.html` (gabarit = concelhos/braganca.html : même head, RGPD, scripts ;
title/description/canonical/og/twitter remplacés, geo.* retirés, JSON-LD = BreadcrumbList seul), liée depuis l'accueil, déclarée dans sitemap.xml.
Bloc entre marqueurs écrit par `scripts/inject_hub_maillage.py` (non servi) depuis `data/hub-maillage.json` (non servi), produit par `~/agents/maillage/gen_hub.py`.

## Gate
- CHECK-1 régénération : `python3 scripts/inject_hub_maillage.py --check` → EXPECT `fichiers_a_changer=0`.
- CHECK-2 crawl : EXPECT `sitemap_orphelines = 0`, `money_profondeur_gt3 = 0`, `sitemap_non_200 = 0`.
- CHECK-3 diff : concelhos/{slug}.html : ajouts entre marqueurs seulement, 0 ligne supprimée ; index.html : +1 nav (1 lien).
- CHECK-4 : 0 lien du hub vers une URL non-200.
- Témoin positif : /concelhos à profondeur 1 ; /concelhos/braganca lie /eletricista-urgente-braganca.
- Témoin négatif : title, H1, meta, canonical, robots, JSON-LD, tel, WhatsApp, GA4/Consent des pages existantes inchangés.
- Invariants : aucun prix, délai ou zone ajouté dans la nouvelle page.

## Chaîne de preuve visée
source → DOM local (crawl) → Preview Vercel → production : NON (GO nommé Filipe).

## STOP
valeur métier manquante · 301 · conflit de PR · changement de base · périmètre dépassé.
