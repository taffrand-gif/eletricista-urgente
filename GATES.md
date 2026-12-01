# GATES.md — EU : robots.txt autorise Google-InspectionTool (2026-12-01)

BASE: 31fa0bbea
HEAD: a-remplir
FILES_SHA256: a-remplir
POPULATION: 0
BRANCH: fix/eu-robots-inspection-20261201

## Objectif mesurable (1 ligne)

`robots.txt` contient le groupe `Google-InspectionTool` avec `Allow: /` (1 occurrence), les 5 familles de bots IA restent présentes, aucun autre changement.

## Source active (preuve chemin:ligne)

`robots.txt` : groupes bots IA (GPTBot, ClaudeBot, PerplexityBot, Google-Extended, GoogleOther) + `*` avec `Disallow: /public/` + `Sitemap:`. Constat : `_audit/geo/RAPPORT-GEO-BASELINE.md` (robots ligne 102 : Google-InspectionTool absent).

## Gate

- **Motif exact** : ligne du groupe Google-InspectionTool (motif défini uniquement dans `run_gate_robots.sh`).
- **Attendu (résiduel)** : 1 (base : 0)
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir runner).
- **Témoin négatif légitime** : `User-agent: GoogleOther` (groupe distinct, doit rester unique).
- **Invariants** : aucun HTML touché ; `robots` invariant déclaré dans `scope-manifest-robots.json`.
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-geo/verify_geo.py <regen-cwd> robots` (idempotent).

## Chaîne de preuve visée

source + HTTP local (`curl -sI /robots.txt` 200 + `grep`), production NON VÉRIFIÉE (réseau).

## STOP autorisés

conflit de PR · changement de base · population instable · périmètre dépassé
