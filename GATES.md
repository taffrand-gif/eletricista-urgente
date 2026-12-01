# GATES.md — EU : audit global 2026-12-01 (garantie, PT-PT, SEO, rendu, cookies)
BASE: de13d2ccd9164bdd0dc62f947f1472e63d9d9d95
HEAD: 92155fd3225c6976da34131c8bd7d976fbac70a3
FILES_SHA256: 64062e2da5e58f9e61b58ff956c1a8d0cd644f1f67268ce1d227f173c6f402b2
POPULATION: 2393
BRANCH: fix/eu-audit-global-20261201

## Objectif mesurable (1 ligne)
Sur les pages HTML de `origin/main` : retirer la garantie commerciale « 1 ano » (badge footer 1 094 pages + `termos-condicoes.html`), les 3 promesses de délai chiffré, les 24 « você », les 1 002 titres >65 et 37 doublons, les 1 082 descriptions >165, compléter `contactos.html` ; convertir le markdown brut des pages blog, le 2e H1 de la page Bragança, le texte corrompu (« por formal », « na documento », « documento com número fiscal »), la stat d'ancienneté, la page « Casa do Povo » (410) et le recouvrement bandeau cookies / CTA ; noindex inchangé (1 page).

## Source active (preuve chemin:ligne)
- Rapport routeur 2026-12-01 17:07 : audit réel `origin/main` (2 299 pages, `git archive origin/main`) — 1 095 « garantia 1 ano », 34 délais, 18 « você », 1 002 titres >65, 37 doublons, 1 noindex.
- Mesures locales `_audit/2026-12-01-eu-audit/measure.py` + `analyze3.py` sur worktree `de13d2ccd` : badge `🛡️ Garantia<br><small style="color:#666">1 ano</small>` sur 1 094 pages (+1 lien simple), `termos-condicoes.html` « 1 ano em mão de obra », 24 occurrences « você » sur 14 pages, 1 002 titres >65, 37 titres dupliqués (272 pages), 1 082 descriptions >165, 1 titre vide + 1 description absente (`contactos.html`), 1 noindex.
- Doctrine `_governance/20-BUSINESS-FACTS.json` : garantie fabricant uniquement (pas de garantie commerciale Norte), pas de délai chiffré, PT-PT, grille 70/30 et 100/50 TTC inchangée.
- Passe rendu réel Playwright 2026-12-01 17:33 (16 pages markdown, 2 H1 Bragança, bandeau/CTA) ; complément corruption 17:36 ; décision ancienneté 17:38.
- Mesures locales finales (`verify_audit.py` + `verify_lotBCD.py`) : 14 + 13 PASS, 0 FAIL.

## Écarts audit → mesure (à documenter dans le rapport)
- « 1 095 garantia » = 1 094 badge + 1 lien simple `/garantia.html` sans mention « 1 ano » ; badge corrigé, page `garantia.html` déjà conforme (« Garantia do fabricante »).
- « 34 délais » : seuls 3 claims positifs reproductibles (`cabo-eletrico-danificado-arranjar` « menos de 2h », `melhores-eletricistas-braganca-como-escolher` « 15-90 min », `urgencia-eletrica-o-que-fazer-antes` « 15-90 minutos ») ; les autres mentions sont des négations explicites (« não usa ETA absoluto ("chegamos em 30 minutos") ») ou des durées de travaux/DIY — conservées.
- « 18 você » : 24 occurrences sur 14 pages mesurées ; toutes corrigées.
- « 106 sans description » : 1 seule page sans description mesurée (`contactos.html`), corrigée.
- Cannibalisation (canonical massif vers pilier) : non traitée — action à fort impact, GO nommé requis ; documentée dans le rapport.
- Liens cassés (248) : hors lot, documentés.
- « Casa do Povo » : 1 page + entrée erronée dans `data/localidades.json` (concelho penedono) + lien `indice-a-z` + URL indexnow.

## Périmètre
- Inclus : badge garantie fabricant, délais, você, titres/descriptions, contactos head ; markdown blog (7 pages), H1 Bragança, bandeau cookies/CTA (2 042 pages), corruption PT-PT, stat ancienneté `imprensa.html`, suppression `eletricista-casa-do-povo-e-sede-da-junta-de-freguesia.html` + 410 destination "/".
- Exclus (documentés dans le rapport) : cannibalisation (canonical massif vers pilier — GO nommé requis), 248 liens cassés, correction de la source génératrice externe (introuvable dans le dépôt : aucun script ne produit « formal »/« documento »), claims des pages blog « 20 anos » (durée de vie produit, pas ancienneté d'entreprise).

## Gate
- **Motif exact** : badge lien footer « 🛡️ Garantia » + `<br>` + small « 1 ano » + `</a>` (chaîne complète dans `run_gate_audit.sh`, non recopiée ici pour ne pas matcher la doc).
- **Attendu (résiduel)** : 0 ; base : 1 094 occurrences (mesurées).
- **Témoins positifs** : 7 kinds (visible, meta, jsonld, accents, subdir, snapshot, source).
- **Témoin négatif** : `Garantia<br><small style="color:#666">do fabricante</small>` (texte légitime après correction) ne doit pas matcher.
- **Invariants** : titres/meta modifiés déclarés au manifeste (`invariant_changes`, from→to exacts) ; prix retirés des titres/descriptions déclarés (`price_changes`) ; corps/prix/équipement inchangés.
- **Régénération** : `python3 _audit/2026-12-01-eu-audit/verify_gate.py <regen-cwd>` (rejoue verify_audit.py + verify_lotBCD.py, idempotent, exit 0 = conforme).

## Contrôles de sortie (verify_audit.py + verify_lotBCD.py)
1. Population : 2 298 pages HTML (page Casa retirée ; hors node_modules/.git/.worktrees).
2. Badge `1 ano` : 0 page ; « Garantia 1 ano » / « garantia de 1 ano » / « 1 ano em mão de obra » : 0.
3. Promesses de délai : 0 occurrence des 3 chaînes corrigées.
4. « você » (regex `\bvoc[eê]s?\b`) : 0 occurrence.
5. Titres : 0 vide, 0 >65 caractères, 0 dupliqué ; descriptions : 0 absente, 0 >165 ; `contactos.html` titre + description.
6. Corruption PT-PT : 0 « por formal », « formal antes », « na documento », « documento com número fiscal ».
7. Markdown brut (`**gras**`, `](http`) : 0 page ; `eletricista-disjuntor-disparar-braganca.html` : 1 H1.
8. Bandeau : 2 042 pages avec masquage `.sticky-call` tant que le bandeau est ouvert + `max-height:45vh`.
9. Ancienneté : 0 « Anos de experiência » ; page Casa absente, 0 lien HTML, règle 410 destination "/".
10. noindex : 1 page (inchangé).

## STOP autorisés
conflit de PR · changement de base · population instable · périmètre dépassé · source inconnue · invariant non déclarable
