# GATES.md — EU : purge des pages thin et du bleed plomberie (2026-12-01)

BASE: d7bb28325
HEAD: a-remplir
FILES_SHA256: a-remplir
POPULATION: 0
BRANCH: chore/eu-purge-20261201

## Objectif mesurable (1 ligne)

0 URL supprimée encore présente dans un sitemap, dans un lien interne ou dans `vercel.json` ; 0 occurrence de « fossa séptica » ; 0 page plomberie servie.

## Source active (preuve chemin:ligne)

Pages HTML statiques (`outputDirectory: "."`, aucun build, aucun générateur) + `sitemap.xml`, `sitemap-extra.xml`, `vercel.json` (281 redirects + 4 rewrites).

## Gate

- **Motif exact** : `fossa s[ée]ptica` (LOT 5), complété par `scripts/verify_purge.py` qui contrôle les 5 lots.
- **Attendu (résiduel)** : 0
- **Témoins positifs** : 7 kinds en `kind=valeur`, valeurs présentes dans la base (voir `run_gate_purge.sh`).
- **Témoin négatif légitime** : `Canalizações` (mot présent dans le contenu légitime).
- **Invariants protégés** : title, H1, meta, canonical, robots, JSON-LD, tel, WhatsApp, CTA, GA4, Consent Mode, prix des pages conservées.
  **Exceptions autorisées** : aucune.
- **Régénération** : `python3 scripts/verify_purge.py` (idempotent, n'écrit rien).

## Chaîne de preuve visée

source uniquement (réseau bloqué : HTTP, DOM, Preview, Production NON VÉRIFIÉS).

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · résultat non déterministe · périmètre dépassé
