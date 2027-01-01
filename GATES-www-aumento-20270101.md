# GATES — www → apex + head aumento-de-potencia EU (2027-01-01)
Demande Filipe 2027-01-01 14:26 UTC : « tu peux t'occuper deumento-de-potencia et de la redirection svp ». Branche : `lot-www-20270101` (depuis origin/main `36dfb9b3f8`).
## Constats mesurés (14:26 UTC)
- `www.eletricista-urgente.pt/` → 200 (canonical apex) : doublon d'hôte indexable.
- `aumento-de-potencia.html` (noindex, follow — modèle des socles EU, ex. carregador-veiculo-eletrico) : head cassé depuis #713 (2026-12-25) — `<meta name="description">` non fermée fusionnée avec un fragment `canonical" href="…">` (pas de `<link rel="canonical">` réel) ; `og:description` non fermée fusionnée avec `og:url`. Contenu (70 €/h + 30 € / 100 €/h + 50 €, DGEG TRIESP 90062) conforme à `_governance/20-BUSINESS-FACTS.json`.
## Changements
1. `vercel.json` : règle `has host www.eletricista-urgente.pt` → 301 apex.
2. `aumento-de-potencia.html` : description fermée et complétée, `<link rel="canonical">` réel, `og:description` fermée, `og:url` en balise propre. Title/emoji/twitter (charte socles EU), robots noindex, H1, corps : INCHANGÉS.
## Checks (écrits avant le code)
| ID | CHECK | EXPECT | Preuve |
|---|---|---|---|
| W1 | JSON valide, 0 doublon | json.load OK | script |
| A1 | description 110-155 car., PT-PT, faits grille | OK | script |
| A2 | exactement 1 `<link rel="canonical">` + 1 `og:url`, href apex | 1/1 | html.parser |
| A3 | 0 fragment orphelin `"canonical" href` / `feriados<meta` | 0 | grep |
| A4 | corps (après `</head>`) identique | 0 diff | git diff |
| A5 | garde statique | 0 problème | `python3 scripts/ci/check_static.py` |
| A6 | idempotence script | 2e run 0 changement | script |
## Hors périmètre
Indexation de la page (noindex conservé — GO Filipe si indexer), emoji H1 (charte EU), autres socles.

## Constat corrigé (14:29 UTC)
Les 3 vercel.json contenaient DÉJÀ des règles `has host www` (`/(.*)` l.817/3146/2491, `/:path*`) : prod mesurée → tous les chemins www = 308 apex SAUF la racine `www.x.pt/` (et `/#…`) = 200. Changement réduit à une règle racine `"/"` explicite en 1re position.
