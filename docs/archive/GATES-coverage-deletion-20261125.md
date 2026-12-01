# GATES.md — EU : conformité périmètre + canoniques (2026-12-01)

BASE: 3d60dabfee7c8757b07d1384a8ca4ee796f6453f
HEAD: 5ebb458b346097f4218b7201bee7f0bae841a2d7
FILES_SHA256: 2d47d4de0a96d4759f3275c2a6c9cfb87cf31109c264bdea5ef4efcc3b405a17
POPULATION: 2429
BRANCH: fix/eu-menage-conformite-20261201

## Objectif mesurable (1 ligne)

0 page auto-canonique portant un nom de fichier accentué ; 0 service de plomberie dans les listes de services des 5 pages `distritos/` ; 0 page de localité espagnole indexable.

## Source active (preuve chemin:ligne)

Pages HTML statiques, servies telles quelles (`outputDirectory: "."`, aucun build, aucun template). La source active est le fichier HTML lui-même :
- `eletricista-urgente-<slug accentué>.html`, ligne du `<link rel="canonical">`
- `distritos/{braganca,douro,guarda,tras-os-montes,vila-real}.html`, bloc `<h2>Serviços em todo o distrito</h2>`
- `eletricista-andavas.html`, `<head>` ; `indice-a-z.html`, ancre vers `/eletricista-andavas.html`

## Gate

- **Motif exact** : attribut rel=canonical dont l URL contient eletricista-urgente-<slug> avec au moins un octet non-ASCII
- **Attendu (résiduel)** : 0
- **Tmoins positifs** : 7 kinds en kind=valeur (visible, meta, jsonld, accents, subdir, snapshot, source), valeurs = anciennes canoniques exactes lues dans le manifeste scope-manifest-fix.json.
- **Témoin négatif légitime** : `rel="canonical" href="https://eletricista-urgente.pt/eletricista-urgente-abacas"` (ASCII, ne doit pas matcher).
- **Invariants protégés** : `title`, `H1`, `meta description`, `og:*`, JSON-LD, `tel:`, WhatsApp, CTA, GA4/Consent Mode, prix 70/100 + 30/50, numéro 932 321 892, séparation des métiers.
  **Exceptions autorisées** : aucune `--waive`. Les 167 changements d'invariants sont déclarés dans `scope-manifest-fix.json` (`invariant_changes` exacts avant→après + raison) : 165 canonical, 1 robots (Andavías), 1 links (indice-a-z).
- **Régénération** : aucune. Ces pages n'ont pas de générateur actif. Contrôle par script de population, rejoué 2 fois, résultat identique.

## Chaîne de preuve visée

source → HTTP → DOM → production : **source uniquement**.
Réseau bloqué dans cette session (`Could not resolve host`), donc HTTP, DOM, Preview et Production restent NON VÉRIFIÉS.

## STOP autorisés (/loop continue sinon)

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · résultat non déterministe · périmètre dépassé

## Commande de clôture

```
python3 ~/agents/done-gate/done-gate.py --repo /Users/admin/work/Sites/_worktrees/eu-menage-fix-20261201 \
  --base 3d60dabfee7c8757b07d1384a8ca4ee796f6453f --ref dfcef73c5b57b9f6297c05804eae7bbebdc52438 --gates GATES.md \
  --pattern <motif declare ci-dessus, voir run_gate_fix.sh> \
  --witness visible=... (7 kinds, voir run_gate_fix.sh) --neg-witness <canonique ASCII> \
  --expect 0 --scope-manifest /Users/admin/work/Sites/_audit/2026-12-01-eu-menage/scope-manifest-fix.json
```
