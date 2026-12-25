# GATES — EU : FAQPage JSON-LD sur les pages indexables sans FAQ
<!-- Contrôles établis AVANT le code, 2026-12-25. -->
BASE: f479462d19694ce37bc509c5efc5708a332403f7
HEAD: PENDING_AFTER_SINGLE_COMMIT
FILES_SHA256: PENDING_AFTER_SINGLE_COMMIT
POPULATION: 37 pages indexables de l'audit EU 2026-12-25
BRANCH: lot/eu-faqpage-20261225

## Objectif mesurable
Ajouter un bloc FAQPage valide et une FAQ visible de 4 questions sur chacune des 37 URL du JSON, avec mêmes Q/R, sans modifier les 100 pages EU déjà conformes ni les surfaces hors FAQ.

## Source active
- Population exacte : `/Users/admin/norte-concurrents-2026-12-25/faqpage_gaps_20261225.json`, clé EU ; copie locale `_audit/2026-12-25-eu-faqpage/faqpage_gaps.json`.
- Audit prod : `audit_4sites_20261225.py`, lignes 45–83 : HTTP 200, robots sans noindex ; sitemap racine unique.
- Contenu concelhos : `data/refonte/<slug>.md`, section « Perguntas frequentes » ; texte visible déjà rendu dans `concelhos/<slug>.html`.
- Pattern existant : `scripts/rewrite_villages_eu_20261217.py:103–106,175–179` : `section` + `details/summary/p`, JSON-LD séparé `@context/@type/mainEntity`.
- Hub : `concelhos/index.html:70–85` et maillage ci-dessous ; blog : `blog/index.html` H1, contacts et liste d'articles.
- Post-traitements existants : `scripts/inject_hub_maillage.py` et `scripts/fix_titles_eu_brand_20261225.py`. Rejeu de `gen_concelhos_refonte.py` contrôlé le 2026-12-25 : 39 écarts de marque/maillage sur 40 pages ; ne pas écraser les post-traitements. Arbitrage : injecteur ciblé idempotent `fix_faqpage_eu_20261225.py` après ces générateurs, pas de nouveau rendu de page.
- F0 : `scripts/f0_blog_index.py` reconstruit le contenu du blog depuis le hub ; conserver et régénérer ses FAQ afin que `--check` reste cohérent.

## CHECK / EXPECT par page
| CHECK — URL | EXPECT |
|---|---|
| https://eletricista-urgente.pt/concelhos | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/alfandega-da-fe | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/alijo | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/almeida | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/amarante | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/armamar | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/boticas | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/braganca | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/carrazeda-de-ansiaes | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/figueira-de-castelo-rodrigo | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/freixo-de-espada-a-cinta | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/lamego | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/macedo-de-cavaleiros | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/meda | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/mesao-frio | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/miranda-do-douro | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/mirandela | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/mogadouro | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/montalegre | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/murca | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/penedono | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/peso-da-regua | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/pinhel | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/ribeira-de-pena | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/sabrosa | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/santa-marta-de-penaguiao | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/sao-joao-da-pesqueira | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/sernancelhe | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/tarouca | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/torre-de-moncorvo | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/trancoso | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/vila-flor | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/vila-nova-de-foz-coa | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/vila-real | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/vimioso | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/concelhos/vinhais | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |
| https://eletricista-urgente.pt/blog | FAQPage=1 ; FAQ visible=4 ; Q/R JSON-LD = visible ; mots/réponse 40–80 |

## Gate et témoins
- Motif exact : absence de `FAQPage` dans les scripts JSON-LD des 37 URL ; pas absence de FAQ visible (36 sections concelho existent déjà, hub/blog n'en ont pas).
- Attendu : 37 pages complètes / 0 gap ; 4 questions / 37 pages = 148 Q/R appariées ; zéro réponse hors 40–80 mots.
- Témoins positifs : 37 scripts FAQPage ; 37 sections FAQ ; 148 `details/summary/p` ; noms concelho issus du H1, questions locales conservées ; témoins JSON-LD incorporé à un `@graph` existant et script indépendant selon source.
- Témoins négatifs : pages noindex inchangées ; page `contactos.html` sans FAQPage inchangée ; texte témoin hors FAQ conservé octet pour octet.
- Invariants : title, description et miroirs OG/Twitter ; H1/H2 hors FAQ, canonical, robots, liens, CTA tel/WhatsApp et onclick, prix, services, compteurs, GA4, Consent Mode, RGPD et bandeau inchangés. Diff brut hors FAQ identique à HEAD, ordre des sections préservé.
- Langue/rédaction : 4–6 Q/R par page, 40–80 mots par réponse, PT-PT, aucun emoji ajouté, zéro `garantiz`, `resposta rápida`, `O ÚNICO`, `Preços Fixos`, avis, concurrent, adresse locale ou nouveau fait métier. Faits dérivés du contenu existant et `20-BUSINESS-FACTS.json`.
- JSON : tous les blocs existants + ajout parsables, Q/R exactes entre JSON-LD et HTML, un seul FAQPage par page.
- Idempotence : `--check` sans écriture et exit 0 sur les 37 pages conformes ; `--check` exit 1 si une page redevient incomplète ; `--apply` 2× stable. Tests de témoins négatifs et limite de mots 39/81 rejetés.
- Build : site statique sans Vite ; compilation Python, tests repo, `f0_blog_index.py --check`, validateur local des 37 pages, contrôle servi `cleanUrls`, diff/HEAD.
- Régénération : `python3 scripts/f0_blog_index.py` puis `python3 scripts/fix_faqpage_eu_20261225.py --apply`, rejoué 2× ; concelhos conservent les post-traitements de titres/maillage.

## Chaîne de preuve visée
source audit + Markdown existant → scripts → HTML statique → build/validations → HTTP local → diff HEAD / idempotence.
NON VÉRIFIÉ : Preview Vercel, production, recrawl et indexation Google ; aucune production autorisée dans ce lot.
FINI attendu : PASS_SOURCE + PASS_BUILD local, non PASS_PRODUCTION.

## STOP autorisés
Valeur métier absente/ambiguë · conflit de PR/réservation · changement de base · population instable · périmètre dépassé · non-déterminisme · hook ou invariant non corrigible sans exception.

## Commande de clôture
```sh
python3 scripts/fix_faqpage_eu_20261225.py --check
python3 scripts/fix_faqpage_eu_20261225.py --self-test
python3 -m unittest tests.test_audit_eu_p0_legacy_tariffs
node --test tests/test-render-blog-md.js
python3 scripts/f0_blog_index.py --check
python3 ~/agents/done-gate/done-gate.py --help
```
Arbitrage : modifications massives autorisées exclusivement en branche / PR draft par mandat explicite Filipe 2026-12-25 ; merge interdit sans GO nommé Filipe. Rollback avant merge : `git revert <COMMIT_UNIQUE>` sur branche ou fermeture PR sans merge ; aucune action destructrice exécutée.
