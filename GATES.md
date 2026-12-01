# GATES.md — EU : doublon /eletricista-mirandela → 301 directe (2026-12-01)

BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: fdb2c624fb57b540297b61615f211b89158a0434
FILES_SHA256: 5f268f1f3c8c274746731d1903abef5eee3fcdfc9cfd40ae4ab479df4f77aa2a
POPULATION: 2126
BRANCH: fix/eu-mirandela-301-20261201

## Objectif mesurable (1 ligne)

`eletricista-mirandela.html` supprimé ; une règle 301 `/eletricista-mirandela` → `/eletricista-urgente-mirandela` en tête des `redirects` de `vercel.json` (461 règles, JSON valide, destination 200 existante) ; zéro page servie sans redirection.

## Source active (preuve chemin:ligne)

`eletricista-mirandela.html` (canonical vers `/eletricista-urgente-mirandela`, 0 entrée sitemap) ; liens entrants depuis `concelhos/mirandela.html` et `eletricista-*-mirandela.html` conservés (la 301 les gère). Constat : `_audit/geo/RAPPORT-GEO-BASELINE.md` (doublon ligne 143).

## Gate

- **Motif exact** : règle de redirection de l'ancienne URL (motif défini uniquement dans `run_gate_mirandela.sh`).
- **Attendu (résiduel)** : 1 (base : 0)
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir runner).
- **Témoin négatif légitime** : `"/eletricista-urgente-mirandela.html"` (page cible, 200, ne doit pas être redirigée).
- **Invariants** : `links`/`canonical` des pages qui pointaient vers l'ancienne URL admis dans `scope-manifest-mirandela.json` (aucune suppression de lien exigée).
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-geo/verify_geo.py <regen-cwd> mirandela` (idempotent).

## Chaîne de preuve visée

source + HTTP local (simulation via `python3 -m http.server` : la 301 n'est pas émulée localement → contrôle JSON `vercel.json` + destination 200 servie), production NON VÉRIFIÉE.

## STOP autorisés

conflit de PR · changement de base · population instable · périmètre dépassé
