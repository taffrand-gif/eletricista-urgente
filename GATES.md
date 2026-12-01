# GATES.md — EU : renforcement SEO/GEO/AEO (doctrine NORTE-GOVERNANCE §9) (2026-12-01)

BASE: 626196c1b09557f72db92ec0a2848249868b2766
HEAD: c35c76b6b23ad22c2ec1d05063f481364ae47d33
FILES_SHA256: 8dc2270463e9769d875e59e6308909693e9381e1d7a32eac996d417f269b7c9e
POPULATION: 2127
BRANCH: chore/eu-aeo-20261201

## Objectif mesurable (1 ligne)

7 pages service avec réponse directe de 40 à 60 mots ; 0 H2 générique restant sur les 2 pages diagnostique/pesquisa (10 → 0) ; 5 pages avec `Service` JSON-LD ; 0 URL supprimée dans `llms.txt`/`llms-full.txt` et date d'actualisation à jour.

## Source active (preuve chemin:ligne)

HTML statique servi tel quel (`outputDirectory: "."`), `llms.txt`, `llms-full.txt`, JSON-LD dans le HTML (jamais côté client). Doctrine : `NORTE-GOVERNANCE.md:103` (§9). Faits : `_governance/20-BUSINESS-FACTS.json` (70/30, 100/50 TTC, TRIESP 90062, 130 km, BT 41,4 kVA).

## Gate

- **Motif exact** : H2 creux des deux pages diagnostique/pesquisa, défini uniquement dans `run_gate_aeo.sh` (jamais recopié ici) ; complété par `verify_aeo.py` qui contrôle les 4 actions.
- **Attendu (résiduel)** : 0 (base : 10)
- **Contexte autorisé (`--allow-ctx`)** : aucun.
- **Périmètre du lot** : `scope-manifest-aeo.json` (changements d'invariants `links`/`canonical`/`robots` admis sur les pages du lot).
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir `run_gate_aeo.sh`).
- **Témoin négatif légitime** : `Custo típico de reparação` (texte réel, jamais un H2 creux).
- **Invariants protégés** : title, H1, meta, canonical, robots, tel, WhatsApp, CTA, GA4, Consent Mode, prix (70/100/30/50), TRIESP 90062, 41,4 kVA.
  **Exceptions autorisées** : aucune.
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-aeo/verify_aeo.py <regen-cwd>` (idempotent, n'écrit rien).

## Chaîne de preuve visée

source + HTTP local (`python3 -m http.server` + `curl | grep '@type'`), production NON VÉRIFIÉE (réseau bloqué).

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · résultat non déterministe · périmètre dépassé
