# GATES.md — EU : déclarer les pages service racine dans le sitemap (2026-12-01)

BASE: 31fa0bbeabd8605106fdd82a824ac8e2fe9bd95d
HEAD: 00c834ca3fd3e45ea2d716fed83162bb71847062
FILES_SHA256: e9c9b3e83b5a8e121791860174f10dfa577eb3e89be38456a1eb772c23c15c6f
POPULATION: 2127
BRANCH: seo/eu-sitemap-services-20261201

## Objectif mesurable (1 ligne)

Les 9 pages service racine servies, auto-canoniques, index,follow et déjà liées entrent dans `sitemap.xml` (0 → 9), sans doublon, sans page noindex, sans alias canonicalisé et sans URL 410 ; XML valide et chaque URL répond 200 en local.

## Source active (preuve chemin:ligne)

`sitemap.xml` (745 `<url>` avant, format `<url><loc>…</loc><lastmod>…</lastmod><priority>…</priority></url>`), `sitemap-extra.xml` (305, inchangé), pages HTML statiques (`outputDirectory: "."`). Canonical/robots lus dans chaque page (`<link rel="canonical">`, `<meta name="robots">`). Inventaire : `_audit/2026-12-01-eu-sitemap/analyse.json`.

## Gate

- **Motif exact** : présence `<loc>` des 9 pages service dans les sitemaps — motif défini uniquement dans `run_gate_sitemap.sh`.
- **Attendu (résiduel)** : 9 (base : 0) — le compte est la preuve de présence ; complété par `verify_sitemap.py` (XML, doublons, noindex, alias, 410, 200 local).
- **Contexte autorisé (`--allow-ctx`)** : aucun.
- **Périmètre du lot** : `scope-manifest-sitemap.json` (aucun invariant HTML attendu : le lot ne touche que `sitemap.xml` et `GATES.md`).
- **Témoins positifs** : 7 kinds en `kind=valeur` (voir `run_gate_sitemap.sh`).
- **Témoin négatif légitime** : `<loc>https://eletricista-urgente.pt/eletricista-urgente-alij</loc>` (page village, hors lot).
- **Invariants protégés** : pages HTML inchangées (canonical, robots, title, H1, prix, tel).
  **Exceptions autorisées** : aucune.
- **Régénération** : `python3 /Users/admin/work/Sites/_audit/2026-12-01-eu-sitemap/verify_sitemap.py <regen-cwd>` (idempotent, n'écrit rien).

## Décision de périmètre (arbitrage documenté)

Ajoutés (9) : `curto-circuito`, `falha-energia`, `tomada-queimada`, `quadro-disjuntor-dispara`, `aumento-de-potencia`, `carregador-veiculo-eletrico`, `ficha-eletrotecnica`, `termo-de-responsabilidade`, `certiel-dgeg`.
Exclus (5, motif) : `falha-de-energia` (canonical → `/falha-energia`, alias), `falha-energia-hoje` (titre quasi identique à `falha-energia`), `quem-pode-emitir-ficha-eletrotecnica` (doublon d'intention + 0 lien entrant), `guia-eletricista-tras-os-montes` (doublon de `guia-eletricidade` + 0 lien entrant), `fundo-ambiental-carregador-ve` (0 lien entrant — à lier avant de déclarer).

## Chaîne de preuve visée

source + HTTP local (`python3 -m http.server` + `curl`), production NON VÉRIFIÉE.

## STOP autorisés

valeur métier manquante · conflit de PR · changement de base · population instable · rate limit · preview inaccessible · résultat non déterministe · périmètre dépassé
