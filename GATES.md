# GATES.md — EU : purge des pages hors zone (concelhos non desservis) 2026-12-01
BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: 691c02274bd0bd1770c3204afa6ab419539e9f6f
FILES_SHA256: a67b8f8830beec6af5fce2883cffa03e221e042224415684edb8ab195739c274
POPULATION: 2085
BRANCH: fix/eu-zones-20261201

## Objectif mesurable (1 ligne)
Supprimer 43 pages dont le concelho réel n'est pas l'un des 33 concelhos servis (39 localités mal rattachées + 4 pages de concelhos non desservis : Amarante, Felgueiras, Aguiar da Beira), avec 43 règles 410 `destination: "/"`, 0 lien interne résiduel, `data/localidades.json` purgé des 40 entrées fautives, sitemap 745 → 744 URL et phrase de disponibilité doctrine sur la homepage.

## Source active (preuve chemin:ligne)
- Audit zones 2026-12-01 (Nominatim + OSRM depuis Macedo de Cavaleiros 41.5386,-6.9600) : 39 localités rattachées au mauvais concelho, tableau complet dans `_audit/2026-12-01-eu-zones/affected.py` et `census.json`.
- Doctrine `_governance/20-BUSINESS-FACTS.json` → `coverage` : 130 km max par route, PT uniquement, `public_wording_pt_pt` = « A disponibilidade é confirmada conforme a localização e a situação operacional. », concelhos non desservis (Amarante, Felgueiras, Trancoso, Aguiar da Beira, Fornos de Algodres, Castro Daire, Guarda, Moimenta da Beira) jamais indexables.
- Grille desloc 15–65 € : hors périmètre de ce lot (invariant `prices` protégé) — lot dédié `_audit/2026-12-01-eu-grille`, méthode « retrait pur » (aucun total recalculé).
- GSC 90 j (`gsc90-pages.json`, 2026-12-01) : 0 clic et 0 impression pour les 50 pages candidates (43 retenues après arbitrage anti-cannibalisation) → aucune 301 de préservation nécessaire (GO suppression du 01/12 10:22).
- `data/localidades.json` : 33 concelhos servis, entrées fautives listées dans `apply_zones.py` (`AFFECTED`).
- `vercel.json` : 460 redirects, 167 règles 410 avec destination (règle infra #587).

## Gate
- **Motif exact** : lien interne résiduel vers une des 43 pages supprimées (motif défini uniquement dans `run_gate_zones.sh`).
- **Attendu (résiduel)** : 0 (base : 104 fichiers porteurs, `links.json`).
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir runner), construits sur une page supprimée.
- **Témoin négatif légitime** : `/eletricista-moimenta` (freguesia de Vinhais, DANS la zone) ne doit jamais matcher.
- **Invariants** : HTML modifiés uniquement par retrait de liens internes et ajout de la phrase doctrine (voir manifeste `scope-manifest-zones.json`).
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-zones/verify_zones.py <regen-cwd>` (idempotent, exit 0 = conforme).

## Chaîne de preuve visée
source (fichiers absents, vercel.json JSON valide, localidades.json JSON valide, sitemap XML valide) + régénération rejouée + témoins 7 kinds, production NON VÉRIFIÉE.

## Contrôles de sortie (verify_zones.py)
1. 43 fichiers HTML absents.
2. `vercel.json` : 43 règles 410 source `/eletricista-<slug>` destination `/`, 0 doublon.
3. 0 référence `href` vers les 43 slugs dans tout le dépôt.
4. `data/localidades.json` : 0 entrée `(concelho, nom)` fautive ; 33 concelhos conservés.
5. `data/localidades-hors-zone.json` : 40 localités documentées (nom, concelho réel, km, page).
6. `sitemap.xml` : 744 URL, XML valide, 0 doublon, 0 URL des 43 pages.
7. `index.html` : phrase doctrine présente 1 fois.
8. Grille desloc 15–65 € : hors périmètre de ce lot (invariant `prices`), traité dans un lot dédié.
9. `eletricista-moimenta.html` et `eletricista-lamas-de-olo.html` présents (témoins négatifs).

## STOP autorisés
conflit de PR · changement de base · population instable · périmètre dépassé · source inconnue
