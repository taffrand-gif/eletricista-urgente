# GATES.md — EU : llms.txt cite l'URL du site irmão (2026-12-01)

BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: 3a5c667d3438e9bae4314cb2e1234add4fc3965c
FILES_SHA256: 734af844ae1b8cab31bebd273023978f8d859e5198e9dc3d358f24834b81038a
POPULATION: 2127
BRANCH: fix/eu-llms-irmao-20261201

## Objectif mesurable (1 ligne)

Dans `llms.txt`, le bloc « Site irmão (canalização) » contient l'URL `https://canalizador-urgente.pt/` avec la mention « outro ofício — não é um serviço deste domínio » ; le reste du fichier (87 lignes) inchangé.

## Source active (preuve chemin:ligne)

`llms.txt:84-87` : bloc `## Site irmão (canalização)` sans URL. Constat : `_audit/geo/RAPPORT-GEO-BASELINE.md` (llms ligne 111).

## Gate

- **Motif exact** : URL du site irmão dans ce bloc (motif défini uniquement dans `run_gate_llms.sh`).
- **Attendu (résiduel)** : 1 (base : 0)
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir runner).
- **Témoin négatif légitime** : `## Site irmão (canalização)` seul (titre, ne prouve pas l'URL).
- **Invariants** : `llms` invariant déclaré dans `scope-manifest-llms.json`.
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-geo/verify_geo.py <regen-cwd> llms` (idempotent).

## Chaîne de preuve visée

source + HTTP local (`curl -s /llms.txt | grep canalizador-urgente.pt/`), production NON VÉRIFIÉE (réseau).

## STOP autorisés

conflit de PR · changement de base · population instable · périmètre dépassé
