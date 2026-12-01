# GATES.md — EU : retrait du bleed plomberie site-wide (2026-12-01)

BASE: 3d60dabfee7c8757b07d1384a8ca4ee796f6453f
HEAD: f56ed1db08ded1cb40e1dd62acdbba5550c16050
FILES_SHA256: 90fb83cab20819bc4e0e35b3b84fafebf2fea08b6d0a76b0de504b1fa1b0671f
POPULATION: 2428
BRANCH: fix/eu-bleed-sitewide-20261201

## Objectif mesurable (1 ligne)

0 page servie listant un service de plomberie dans le bloc « Serviços disponíveis em … ».

## Source active (preuve chemin:ligne)

Pages HTML statiques (`outputDirectory: "."`, aucun build, aucun template) : `eletricista-urgente-<ville>.html`, bloc `<h2>Serviços disponíveis em …</h2>` (ex. `eletricista-urgente-sao-juliao-de-palacios.html`, section « Serviços disponíveis »).

## Gate

- **Motif exact** : item de liste dont le texte commence par `Desentupimentos (sanita` dans le bloc services.
- **Attendu (résiduel)** : 0
- **Témoins positifs** : 7 kinds en `kind=valeur`, valeurs = items réellement présents dans la base ; aucune valeur littérale dans ce fichier (voir `run_gate_bleed.sh`).
- **Témoin négatif légitime** : `<li>Instalação elétrica </li>` (item conservé).
- **Invariants protégés** : title, H1, meta description, canonical, robots, JSON-LD, tel, WhatsApp, CTA, GA4, Consent Mode, liens, prix.
  **Exceptions autorisées** : aucune.
- **Régénération** : script de contrôle idempotent, rejoué 2 fois (voir `run_gate_bleed.sh`).

## Chaîne de preuve visée

source uniquement (réseau bloqué : HTTP, DOM, Preview, Production NON VÉRIFIÉS).

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · résultat non déterministe · périmètre dépassé

## Commande de clôture

voir `/Users/admin/work/Sites/_audit/2026-12-01-eu-menage/run_gate_bleed.sh`
