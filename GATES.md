# GATES.md — EU : zones v2 (44 concelhos) + freguesias 2026-12-01
BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: ccab4916284c06a06dc7bfd9c1ebe2774b9a6932
FILES_SHA256: 4ead34181a3c118248be1aabd2e2c8866f349de8bdf42997f96964577d9384ca
POPULATION: 2394
BRANCH: fix/eu-zones-20261201-v2

## Objectif mesurable (1 ligne)
Porter la couverture EU de 33 à 44 concelhos ≤130 km (11 nouveaux indexables avec page), reclasser les 40 localités au bon concelho, supprimer seulement 2 pages réellement hors zone (Vila Garcia, Felgueiras) avec règles 410 destination `/`, lister les 711 freguesias des 44 concelhos dans les pages concelho, créer les 256 pages freguesias manquantes des concelhos ≤110 km, et mettre à jour les sitemaps (756 / 572 URL).

## Source active (preuve chemin:ligne)
- Liste Filipe 2026-12-01 14:52 : 44 concelhos ≤130 km, 11 manquants (Mêda 88,2 · Figueira de Castelo Rodrigo 99,2 · Pinhel 103,7 · Trancoso 104,9 · Tarouca 117,6 · Amarante 118,3 · Almeida 121,3 · Celorico da Beira 122,4 · Guarda 123,6 · Aguiar da Beira 125,0 · Fornos de Algodres 127,0 km), Mondim de Basto 129,3 buffer conservé.
- Fichiers joints : `CONCELHOS-ZONE-2026-12-01.md`, `FRECHESIAS-ZONE-2026-12-01.md` (708 freguesias déclarées, 711 parsées — 3 unions coupées par virgule, écart documenté), `STRATEGIE-SITES-2026-12-01.md`.
- Mesures OSRM/Nominatim : `_audit/2026-12-01-eu-zones/concelhos_mesures.json`, `localities_km.json`, `seats.json`.
- Doctrine `_governance/20-BUSINESS-FACTS.json` : 130 km route, PT seulement, grille 70/30 et 100/50 TTC, TRIESP 90062, BT ≤41,4 kVA, pas de délai chiffré, pas de GBP, ficha eletrotécnica/termos/wallbox = ENR.
- GSC 90 j (`gsc90-pages.json`) : 0 clic / 0 impression sur les pages candidates → aucune 301 de préservation nécessaire (GO suppression 01/12 10:22).
- `vercel.json` : toute suppression exige une règle 410 AVEC destination (règle infra #587).

## Gate
- **Motif exact** : lien interne résiduel vers `/eletricista-vila-garcia` ou `/eletricista-felgueiras` (motif défini dans `run_gate_v2.sh`).
- **Attendu (résiduel)** : 0 ; base : 4 occurrences dans 3 fichiers.
- **Témoins positifs** : 7 kinds (visible, meta, jsonld, accents, subdir, snapshot, source).
- **Témoin négatif** : `/eletricista-moimenta` (freguesia de Vinhais, dans la zone) ne doit jamais matcher.
- **Invariants** : pages existantes modifiées uniquement par étiquettes de concelho, tables de localités, section freguesias, lien district corrigé ; prix inchangés (grille 30/50/70/100/170).
- **Régénération** : `python3 _audit/2026-12-01-eu-zones/verify_v2.py <regen-cwd>` (idempotent, exit 0 = conforme).

## Contrôles de sortie (verify_v2.py)
1. `data/concelhos.json` : 44 concelhos triés par route_km, tous indexables, 11 nouveaux présents.
2. `concelhos/` : 44 pages, chacune avec section freguesias (≥1 freguesia).
3. `data/freguesias.json` : 44 concelhos, 711 freguesias, ≥540 avec URL.
4. 256 pages `villages/<conc>-<slug>.html` créées (git HEAD diff), canonical self, index,follow, TRIESP 90062, pas de PT-BR, pas de grille 15 €/TomTom.
5. Liens internes des 44 pages concelho + 256 pages freguesias résolus.
6. `sitemap.xml` 756 URL dont 44 concelhos ; `sitemap-extra.xml` 572 URL dont 44 concelhos + 256 freguesias ; XML valide.
7. `vercel.json` : 2 règles 410 destination `/` ; fichiers supprimés absents ; 0 lien résiduel.
8. `index.html` : phrase doctrine présente.
9. `data/localidades.json` : 47 clés, 655 localités, Vila Garcia absent.
10. Étiquettes des 40 pages reclassées conformes au nouveau concelho.
11. Liens `/distritos/bragana.html` corrigés (12 pages) — bug préexistant.

## STOP autorisés
conflit de PR · changement de base · population instable · périmètre dépassé · source inconnue · écart 711/708 non arbitré
