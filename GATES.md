# GATES.md — EU : réintégrer /eletricista-moimenta au sitemap (2026-12-01)

BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: 2a2a8f8484c6cac160e1c6eb0ec30a7e9d7b5f84
FILES_SHA256: e9c9b3e83b5a8e121791860174f10dfa577eb3e89be38456a1eb772c23c15c6f
POPULATION: 2127
BRANCH: fix/eu-sitemap-moimenta-20261201

## Objectif mesurable (1 ligne)

`sitemap.xml` déclare `/eletricista-moimenta` (1 URL, priorité 0.8, lastmod 2026-11-18) ; 745 → 746 URL ; XML valide ; la page reste 200, self-canonical, sans noindex ; aucun autre changement.

## Source active (preuve chemin:ligne)

- Page `eletricista-moimenta.html` présente sur `origin/main`, canonical `https://eletricista-urgente.pt/eletricista-moimenta`, aucune balise robots noindex (grep).
- Doctrine : `_governance/20-BUSINESS-FACTS.json` → `coverage/moimenta_da_beira_decision_2026_11_23/not_to_confuse` : Moimenta (freguesia de Vinhais, 75,6 km) = DANS la couverture, pages `eletricista-moimenta` indexables ; Moimenta da Beira (Viseu, 131,3 km) = hors zone, noindex + hors sitemap.
- `data/localidades.json` : Moimenta listée dans le concelho de Vinhais ; Vinhais est à ~50 km par route de Macedo de Cavaleiros.

## Gate

- **Motif exact** : URL de la page dans le sitemap (motif défini uniquement dans `run_gate_moimenta.sh`).
- **Attendu (résiduel)** : 1 (base : 0)
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir runner).
- **Témoin négatif légitime** : URL de Moimenta da Beira (hors zone, ne doit jamais être déclarée).
- **Invariants** : `sitemap` déclaré dans `scope-manifest-moimenta.json` (aucun HTML touché).
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-geo/verify_moimenta.py <regen-cwd>` (idempotent).

## Chaîne de preuve visée

source + XML parse (`xml.etree`) + HTTP local (`curl -s /sitemap.xml | grep`), production NON VÉRIFIÉE.

## Audit Vinhais/Bragança (même lot, sans modification)

- Purge #585 : 0 page de localité Vinhais/Bragança supprimée (162 suppressions vérifiées, 0 match).
- 58 autres pages de freguesias Vinhais/Bragança existent, self-canonical, sans noindex, absentes du sitemap — pré-existant (batch 2026-11-18), NON ajoutées ici : à mesurer (GSC) avant déclaration, décision séparée. Détail `_audit/2026-12-01-eu-geo/RAPPORT-MOIMENTA-SITEMAP.md`.

## STOP autorisés

conflit de PR · changement de base · population instable · périmètre dépassé
