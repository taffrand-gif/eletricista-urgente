# GATES.md — EU : Organization.url du bloc DGEG = domaine EU (2026-12-01)

BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: 714cfde914e302ebcd9e957080733377b5623511
FILES_SHA256: 6743da275942796974429142189c553508748273b53e001f71d7148fb6717633
POPULATION: 2127
BRANCH: fix/eu-org-url-20261201

## Objectif mesurable (1 ligne)

Les 4 blocs JSON-LD `data-dgeg-cert` (index, precos, sobre, contactos) ne pointent plus vers `eletricista-norte-reparos.pt` : `Organization.url` = `https://eletricista-urgente.pt`, JSON-LD valide (2 nœuds), aucun autre changement sur ces 4 pages.

## Source active (preuve chemin:ligne)

`index.html:291`, `precos.html`, `sobre.html`, `contactos.html` : `<script type="application/ld+json" data-dgeg-cert>` (`@graph` : Person Filipe Bragança + Organization Norte Reparos). Constat : `_audit/geo/RAPPORT-GEO-BASELINE.md` §3.4 (baseline 67/100, point #3).

## Gate

- **Motif exact** : nœud Organization du bloc DGEG avec l'ancienne URL (motif défini uniquement dans `run_gate_org.sh`).
- **Attendu (résiduel)** : 0 (base : 1)
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir runner).
- **Témoin négatif légitime** : lien `<a href="https://eletricista-norte-reparos.pt">Site principal Norte Reparos</a>` (lien de marque légitime, hors bloc DGEG).
- **Invariants** : `jsonld` de la home déclaré dans `scope-manifest-org.json` (seul changement admis).
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-geo/verify_geo.py <regen-cwd> org` (idempotent, n'écrit rien).

## Chaîne de preuve visée

source (réseau non requis).

## STOP autorisés

conflit de PR · changement de base · population instable · périmètre dépassé
