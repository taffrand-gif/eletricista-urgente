# GATES.md — EU : audit global 2026-12-01 (garantie, délais, você, titres, descriptions)

BASE: de13d2ccd9164bdd0dc62f947f1472e63d9d9d95
HEAD: 0000000000000000000000000000000000000000
FILES_SHA256: 0000000000000000000000000000000000000000000000000000000000000000
POPULATION: 0
BRANCH: fix/eu-audit-global-20261201

## Objectif mesurable (1 ligne)
Sur les 2 299 pages HTML de `origin/main` : retirer la garantie commerciale « 1 ano » du badge footer (1 094 pages) et de `termos-condicoes.html`, retirer les 3 promesses de délai chiffré identifiées, passer les 24 occurrences « você » en PT-PT (14 pages), ramener les titres >65 caractères à ≤65 et supprimer les 37 titres dupliqués (272 pages), ramener les descriptions >165 à ≤165, compléter `contactos.html` (titre vide + description absente) ; noindex inchangé (1 page).

## Source active (preuve chemin:ligne)
- Rapport routeur 2026-12-01 17:07 : audit réel `origin/main` (2 299 pages, `git archive origin/main`) — 1 095 « garantia 1 ano », 34 délais, 18 « você », 1 002 titres >65, 37 doublons, 1 noindex.
- Mesures locales `_audit/2026-12-01-eu-audit/measure.py` + `analyze3.py` sur worktree `de13d2ccd` : badge `🛡️ Garantia<br><small style="color:#666">1 ano</small>` sur 1 094 pages (+1 lien simple), `termos-condicoes.html` « 1 ano em mão de obra », 24 occurrences « você » sur 14 pages, 1 002 titres >65, 37 titres dupliqués (272 pages), 1 082 descriptions >165, 1 titre vide + 1 description absente (`contactos.html`), 1 noindex.
- Doctrine `_governance/20-BUSINESS-FACTS.json` : garantie fabricant uniquement (pas de garantie commerciale Norte), pas de délai chiffré, PT-PT, grille 70/30 et 100/50 TTC inchangée.

## Écarts audit → mesure (à documenter dans le rapport)
- « 1 095 garantia » = 1 094 badge + 1 lien simple `/garantia.html` sans mention « 1 ano » ; badge corrigé, page `garantia.html` déjà conforme (« Garantia do fabricante »).
- « 34 délais » : seuls 3 claims positifs reproductibles (`cabo-eletrico-danificado-arranjar` « menos de 2h », `melhores-eletricistas-braganca-como-escolher` « 15-90 min », `urgencia-eletrica-o-que-fazer-antes` « 15-90 minutos ») ; les autres mentions sont des négations explicites (« não usa ETA absoluto (“chegamos em 30 minutos”) ») ou des durées de travaux/DIY — conservées.
- « 18 você » : 24 occurrences sur 14 pages mesurées ; toutes corrigées.
- « 106 sans description » : 1 seule page sans description mesurée (`contactos.html`), corrigée.
- Cannibalisation (canonical massif vers pilier) : non traitée — action à fort impact, GO nommé requis ; documentée dans le rapport.
- Liens cassés (248) : hors lot, documentés.

## Gate
- **Motif exact** : `Garantia<br><small style="color:#666">1 ano</small>` (badge footer).
- **Attendu (résiduel)** : 0 ; base : 1 094 occurrences (mesurées).
- **Témoins positifs** : 7 kinds (visible, meta, jsonld, accents, subdir, snapshot, source).
- **Témoin négatif** : `🛡️ Garantia<br><small style="color:#666">do fabricante</small>` (texte légitime après correction) ne doit pas matcher.
- **Invariants** : titres/meta modifiés déclarés au manifeste (`invariant_changes`, from→to exacts) ; prix du corps inchangés (titles peuvent perdre des tokens € → `price_changes` déclarés par le manifeste) ; équipement inchangé.
- **Régénération** : `python3 _audit/2026-12-01-eu-audit/verify_audit.py <regen-cwd>` (idempotent, exit 0 = conforme).

## Contrôles de sortie (verify_audit.py)
1. Population : 2 299 pages HTML (hors node_modules/.git/.worktrees).
2. Badge `1 ano` : 0 page ; « Garantia 1 ano » / « garantia de 1 ano » / « 1 ano em mão de obra » : 0.
3. Promesses de délai : 0 occurrence des 3 chaînes corrigées.
4. « você » (regex `\bvoc[eê]s?\b`) : 0 occurrence.
5. Titres : 0 titre vide, 0 titre >65 caractères, 0 titre dupliqué.
6. Descriptions : 0 page sans description, 0 description >165 caractères.
7. noindex : 1 page (inchangé).
8. `contactos.html` : titre non vide ≤65 et description présente.

## STOP autorisés
conflit de PR · changement de base · population instable · périmètre dépassé · source inconnue · invariant non déclarable
