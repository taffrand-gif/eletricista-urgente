# GATES.md — EU : purge des pages hors zone (concelhos non desservis) 2026-12-01
BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: 0488923fbc6374cdec4e2bd56bcc842922de3aec
FILES_SHA256: a67b8f8830beec6af5fce2883cffa03e221e042224415684edb8ab195739c274
POPULATION: 2085
BRANCH: fix/eu-zones-20261201

## Objectif mesurable (1 ligne)
Supprimer 50 pages dont le concelho réel n'est pas l'un des 33 concelhos servis (39 localités mal rattachées + 11 pages de concelhos non desservis : Amarante, Felgueiras, Aguiar da Beira), avec 50 règles 410 `destination: "/"`, 0 lien interne résiduel, `data/localidades.json` purgé des 40 entrées fautives, sitemap 745 → 744 URL, phrase de disponibilité doctrine sur la homepage et grille de déplacement alignée 30 €/50 €.

## Source active (preuve chemin:ligne)
- Audit zones 2026-12-01 (Nominatim + OSRM depuis Macedo de Cavaleiros 41.5386,-6.9600) : 39 localités rattachées au mauvais concelho, tableau complet dans `_audit/2026-12-01-eu-zones/affected.py` et `census.json`.
- Doctrine `_governance/20-BUSINESS-FACTS.json` → `coverage` : 130 km max par route, PT uniquement, `public_wording_pt_pt` = « A disponibilidade é confirmada conforme a localização e a situação operacional. », concelhos non desservis (Amarante, Felgueiras, Trancoso, Aguiar da Beira, Fornos de Algodres, Castro Daire, Guarda, Moimenta da Beira) jamais indexables.
- `_governance/20-BUSINESS-FACTS.json` → prix : 70 €/h + 30 € (dias úteis 09:00–18:00), 100 €/h + 50 € (noite, fins de semana, feriados), TTC — remplace l'ancienne grille zonale 15–65 €.
- GSC 90 j (`gsc90-pages.json`, 2026-12-01) : 0 clic et 0 impression pour les 50 pages candidates → aucune 301 de préservation nécessaire (GO suppression du 01/12 10:22).
- `data/localidades.json` : 33 concelhos servis, entrées fautives listées dans `apply_zones.py` (`AFFECTED`).
- `vercel.json` : 460 redirects, 167 règles 410 avec destination (règle infra #587).

## Gate
- **Motif exact** : lien interne résiduel vers une des 50 pages supprimées (motif défini uniquement dans `run_gate_zones.sh`).
- **Attendu (résiduel)** : 0 (base : 104 fichiers porteurs, `links.json`).
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir runner), construits sur une page supprimée.
- **Témoin négatif légitime** : `/eletricista-moimenta` (freguesia de Vinhais, DANS la zone) ne doit jamais matcher.
- **Invariants** : HTML modifiés uniquement par retrait de liens internes et ajout de la phrase doctrine (voir manifeste `scope-manifest-zones.json`).
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-zones/verify_zones.py <regen-cwd>` (idempotent, exit 0 = conforme).

## Chaîne de preuve visée
source (fichiers absents, vercel.json JSON valide, localidades.json JSON valide, sitemap XML valide) + régénération rejouée + témoins 7 kinds, production NON VÉRIFIÉE.

## Contrôles de sortie (verify_zones.py)
1. 50 fichiers HTML absents.
2. `vercel.json` : 50 règles 410 source `/eletricista-<slug>` destination `/`, 0 doublon.
3. 0 référence `href` vers les 50 slugs dans tout le dépôt.
4. `data/localidades.json` : 0 entrée `(concelho, nom)` fautive ; 33 concelhos conservés.
5. `data/localidades-hors-zone.json` : 40 localités documentées (nom, concelho réel, km, page).
6. `sitemap.xml` : 744 URL, XML valide, 0 doublon, 0 URL des 50 pages.
7. `index.html` : phrase doctrine présente 1 fois.
8. Grille 15–65 € : 0 occurrence dans les pages servies (HTML + .md).
9. `eletricista-moimenta.html` et `eletricista-lamas-de-olo.html` présents (témoins négatifs).

## STOP autorisés
conflit de PR · changement de base · population instable · périmètre dépassé · source inconnue
