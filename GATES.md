# GATES.md — EU : robots.txt autorise le robot d'inspection Search Console (2026-12-01)

BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: 7eb99fc938fd3d6ab72991890dba98467ad3cc51
FILES_SHA256: 9aaed1987e0362778de3931f1c56bd167b71743b794c5dd1b6d5e051f74709b6
POPULATION: 2127
BRANCH: fix/eu-robots-inspection-20261201

## Objectif mesurable (1 ligne)

`robots.txt` contient un groupe `User-agent` dédié au robot d'inspection Search Console avec `Allow: /` (1 occurrence ; nom exact défini dans le runner), les 5 familles de bots IA restent présentes, aucun autre changement.

## Source active (preuve chemin:ligne)

`robots.txt` : groupes bots IA (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, GoogleOther) + `*` avec `Disallow: /public/` + `Sitemap:`. Constat : `_audit/geo/RAPPORT-GEO-BASELINE.md` (robots ligne 102 : robot d'inspection absent).

## Gate

- **Motif exact** : nom du robot d'inspection, défini uniquement dans `run_gate_robots.sh` (jamais recopié ici).
- **Attendu (résiduel)** : 1 (base : 0)
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir runner).
- **Témoin négatif légitime** : `User-agent: GoogleOther` (groupe distinct, doit rester unique).
- **Invariants** : aucun HTML touché ; `robots` invariant déclaré dans `scope-manifest-robots.json`.
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-geo/verify_geo.py <regen-cwd> robots` (idempotent).

## Chaîne de preuve visée

source + HTTP local (`curl -sI /robots.txt` 200 + `grep`), production NON VÉRIFIÉE (réseau).

## STOP autorisés

conflit de PR · changement de base · population instable · périmètre dépassé
