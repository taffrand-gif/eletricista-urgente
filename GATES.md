# GATES.md — EU : purge des pages thin et du bleed plomberie (2026-12-01)

BASE: d7bb283259aee23c960043833bb3d9fba7548ea5
HEAD: 2ac55ae281f897fcc555555535ad95ee91b8765c
FILES_SHA256: 70897b53e4f0d54b64ab01d2822efa7fa899988a10324c7bb3788ef90e412776
POPULATION: 2127
BRANCH: chore/eu-purge-20261201

## Objectif mesurable (1 ligne)

0 URL supprimée encore présente dans un sitemap, dans un lien interne ou dans `vercel.json` ; 0 occurrence du motif interdit du LOT 5 ; 0 page plomberie servie.

## Source active (preuve chemin:ligne)

Pages HTML statiques (`outputDirectory: "."`, aucun build, aucun générateur) + `sitemap.xml`, `sitemap-extra.xml`, `vercel.json` (284 redirects dont 159 retargetées vers `/`, 4 rewrites).

## Gate

- **Motif exact** : motif LOT 5 (service interdit) défini uniquement dans `run_gate_purge.sh`, jamais recopié ici ; complété par `verify_purge.py` qui contrôle les 5 lots.
- **Attendu (résiduel)** : 0
- **Contexte autorisé (`--allow-ctx`)** : `canalizador-fossa-septica|prototype CNR fossa-septica` — 3 mentions du prototype d'un autre site dans `JOURNAL.md` (fichier inchangé par ce lot), jamais du contenu EU.
- **Périmètre du lot** : `scope-manifest-purge.json` (changements d'invariants `links` admis sur les pages dont on retire des liens vers les pages supprimées).
- **Témoins positifs** : 7 kinds en `kind=valeur`, valeurs présentes dans la base (voir `run_gate_purge.sh`).
- **Témoin négatif légitime** : `Canalizações` (mot présent dans le contenu légitime).
- **Invariants protégés** : title, H1, meta, canonical, robots, JSON-LD, tel, WhatsApp, CTA, GA4, Consent Mode, prix des pages conservées.
  **Exceptions autorisées** : aucune.
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-purge/verify_purge.py <regen-cwd>` (idempotent, n'écrit rien).

## Chaîne de preuve visée

source uniquement (réseau bloqué : HTTP, DOM, Preview, Production NON VÉRIFIÉS).

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · résultat non déterministe · périmètre dépassé
