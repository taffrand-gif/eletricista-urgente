# EU — brand/title/descriptions audit — 2026-12-25

Les 84 titres sans « Norte Reparos » de la population audit passent à zéro. Les six surfaces restent limitées à title ≤65 caractères et descriptions 80–160. La correction porte sur 96 pages HTML, dont 12 avaient déjà un title marque mais des descriptions miroirs trop longues.

BASE : `ec44e5179a91b8d0706ba5a3b31708c9dbb2df86` (`origin/main`). Branche : `lot/eu-titles-brand-20261225`. Aucun merge, aucun push main.

## Chiffres mesurés

| Population | Title sans marque avant → après | Title >65 | Description principale hors [80,160] | Autres descriptions hors [80,160] |
|---|---:|---:|---:|---:|
| Audit indexable, 137 pages | 84 → 0 | 0 → 0 | 3 audit signalés → 0 | 15 → 0 |
| Sitemap principal, 152 URL | 94 → 10 | 0 → 0 | 2 → 0 | 16 → 1 |
| Site indexable, 271 HTML | 121 → 37 | 0 → 0 | 20 → 18 | 58 → 43 |
| Racine indexable, 149 HTML | 55 → 21 | 0 → 0 | 5 → 3 | 28 → 15 |

La description principale de `blog/lampada-pisca` était signalée absente dans l’audit : ses attributs sont inversés (`content` avant `name`). Le parseur ordre-indépendant la mesure à 136 caractères avant correction et 136 après. Les deux vraies descriptions principales trop longues sont `eletricista-urgente-santa-marinha-do-zezere` et `preco-eletricista-urgente-chaves-2026`. Le troisième diagnostic est un faux « absent », sans description manquante à ajouter.

Les 15 URL du sitemap principal absentes de l’audit restent inchangées. Le site conserve 37 titres sans marque et 18 descriptions principales hors seuil hors audit ; ils ne sont pas annoncés comme corrigés. Les 156 URL du sitemap-extra restent elles aussi hors correction.

## Préservation et régénération

`python3 scripts/fix_titles_eu_brand_20261225.py --self-test` : tests de ville, seuil title, ponctuation, emoji, séparateurs, description longue/absente, attributs inversés et noindex réussis.

`python3 scripts/fix_titles_eu_brand_20261225.py --check` : rc=0 sur les 137 pages ; 0 résiduel, 0 modification. La deuxième application écrit 0 fichier. Le premier passage a modifié 96 HTML ; le diff contient 238 insertions et 238 suppressions.

Le vérificateur indépendant relit les 2 099 HTML suivis depuis la base extraite par `git archive`. Il trouve 0 violation sur body, H1, robots, canonical, JSON-LD et métadonnées hors allow-list. Les 1 962 HTML hors audit sont identiques octet pour octet, y compris les 1 828 pages noindex. Tous les blocs JSON-LD restent valides. La preuve détaillée est `PREUVES.json`.

L’échantillon Git contient les titles et descriptions avant/après de Cerva, Ervedosa do Douro, Quadro/Disjuntor, Lampada Pisca et Chaves. Le diff de ces pages ne porte que sur les valeurs des six surfaces autorisées.

## Portée de la preuve

PASS_SOURCE : population audit 0 résiduel et invariants locaux vérifiés. PARTIEL pour l’ensemble du site : pages hors audit exclues et inchangées. PREVIEW/PRODUCTION NON VÉRIFIÉES dans ce sous-lot. Aucun waiver. Aucun claim métier nouveau, aucune ville/prix/délai inventé. Le correcteur utilise les champs existants ; les pages sans description dérivable de leur contenu provoquent un STOP.

Le dépôt local `norte-tools` demandé pour l’archivage n’est pas disponible dans cet environnement. Le script est donc versionné dans le lot EU ; aucun dépôt externe ni autre worktree n’a été modifié. GATES.md a été écrit avant le code ; ce rapport corrige l’arbitrage d’archivage et les attentes primary sitemap après mesure, sans nouvelle modification HTML.

## Reproduction

```bash
cd /tmp/eu-audit-wt-20261225
python3 scripts/fix_titles_eu_brand_20261225.py --self-test
python3 scripts/fix_titles_eu_brand_20261225.py --check
git diff --check
git diff --name-only -- '*.html' | wc -l
```

Attendu : SELF-TEST OK ; CHECK OK ; diff-check rc=0 ; 96 HTML. Le contrôle indépendant a été exécuté avec `/tmp/eu-brand-independent-verify.py`, une preuve temporaire non livrée comme script du dépôt.

**merge = GO Filipe**
