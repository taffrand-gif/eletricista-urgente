# GATES.md — EU : conformité périmètre + canoniques (2026-12-01)

BASE: 3d60dabfee7c8757b07d1384a8ca4ee796f6453f
HEAD: 6d3be1b05f54e8db6936d04743f86402b0767d16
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

- **Motif exact** : `rel="canonical" href="https://eletricista-urgente.pt/eletricista-urgente-<slug contenant un caractère non-ASCII>"`
- **Attendu (résiduel)** : 0
- **Témoins positifs** :
  - visible : `eletricista-urgente-abaças.html` → canonical `https://eletricista-urgente.pt/eletricista-urgente-abacas`
  - meta : `distritos/douro.html` ne contient plus `Autoclismo`, `Desentupimento`, `Fugas de água`, `torneiras`, `tubagens`
  - accent : `eletricista-urgente-alijó.html` → canonical `/eletricista-urgente-alijo`
  - sous-dossier : `indice-a-z.html` ne contient plus `eletricista-andavas`
  - robots : `eletricista-andavas.html` contient `<meta name="robots" content="noindex, follow">`
- **Témoin négatif légitime** : `eletricista-urgente-abacas.html` (ASCII) garde la même canonical et le même contenu ; `distritos/douro.html` conserve ses items électricité et son `<title>`.
- **Invariants protégés** : `title`, `H1`, `meta description`, `og:*`, JSON-LD, `tel:`, WhatsApp, CTA, GA4/Consent Mode, prix 70/100 + 30/50, numéro 932 321 892, séparation des métiers.
- **Régénération** : aucune. Ces pages n'ont pas de générateur actif. Contrôle par script de population, rejoué 2 fois, résultat identique.

## Chaîne de preuve visée

source → HTTP → DOM → production : **source uniquement**.
Réseau bloqué dans cette session (`Could not resolve host`), donc HTTP, DOM, Preview et Production restent NON VÉRIFIÉS.

## STOP autorisés (/loop continue sinon)

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · résultat non déterministe · périmètre dépassé

## Commande de clôture

```
python3 ~/agents/done-gate/done-gate.py --repo /Users/admin/work/Sites/_worktrees/eu-menage-fix-20261201 \
  --base 3d60dabfee7c8757b07d1384a8ca4ee796f6453f --ref <HEAD> --gates GATES.md \
  --pattern 'eletricista-urgente-[^"]*[^\x00-\x7F]' --witness eletricista-urgente-abaças.html \
  --neg-witness eletricista-urgente-abacas.html --expect 0
```
