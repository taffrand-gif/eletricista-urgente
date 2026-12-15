# LECONS.md — eletricista-urgente · Phil-Hermes

> Mémoire locale du repo eletricista-urgente (satellite urgence ⚡).
> Source de vérité globale : `~/.openclaw/workspace/AGENTS.md`.
> Format : 1 leçon = (date, contexte, takeaway actionnable, source).

---

## Leçon #EU-INDEX-2026-07-29-01 — Un gros sitemap ne remplace pas un cluster prioritaire cohérent

**Contexte** : mission « résurrection EU » après constat GSC 90 jours de 15 clics, 712 impressions et seulement 40 requêtes visibles. Le site avait pourtant des pages ville `eletricista-urgente-<ville>` riches en `FAQPage` + `Person`, servies en 200 et sans `noindex`.

**Preuve du blocage** :
1. Le sitemap core ne contenait **aucune** des 9 pages ville prioritaires ; elles étaient noyées dans `sitemap-villages.xml` (1 936 URLs, dont 318 entrées pointaient déjà vers une page portant `noindex` lors du diagnostic local).
2. Les 9 hubs `concelhos/<ville>` liaient la variante concurrente `/eletricista-<ville>`, jamais la page urgence choisie.
3. URL Inspection sur les 18 variantes (9 villes × 2 slugs) donnait un état fragmenté : 9 PASS et 9 non-PASS (URL inconnue, crawlée non indexée ou noindex), avec des canoniques parfois croisés.
4. GSC ne montrait qu'une requête locale qualifiée (`eletricista bragança`, 13 impressions), envoyée vers la homepage et non vers une page ville.

**Takeaway** : `200 + canonical + bon schema` ne suffit pas si Google reçoit plusieurs cibles ville concurrentes et aucun chemin de priorité net. Le correctif minimal n'est pas de générer plus de pages : choisir un corpus ville limité, le placer dans le sitemap core et le relier depuis les hubs géographiques existants. Le schema fort devient utile seulement après découverte et consolidation du signal.

**Action canon** :
1. Pour chaque cluster prioritaire, choisir **une** URL cible par ville et vérifier : `200`, canonical self-ref, zéro noindex, téléphone cliquable, FAQPage + Person valides.
2. Ajouter uniquement ces pages choisies au sitemap core ; ne jamais promouvoir tout le corpus templaté.
3. Faire pointer le hub `concelhos/<ville>` vers la même cible choisie avec une ancre descriptive.
4. Ajouter un audit exécutable qui verrouille les comptes du core et les invariants page/hub/schema.
5. Vérifier séparément les URLs legacy/noindex du sitemap long-tail : déclarer un sitemap de masse sans contrôle d'indexabilité diffuse le signal et peut produire des erreurs GSC.

**Source** : diagnostic GSC API + URL Inspection + crawl prod + PR draft `fix/eu-resurrection-indexation-2026-07-29`, 2026-07-29.

---

## Leçon #P0bis-2026-07-16-01 — Sitemap-EMPTY trahirait GSC

**Contexte** : mission P0bis « Remplacer sitemap.xml complet par sitemap-core : 33 hubs concelhos/ + 6 distritos/ + pages money-kw + piliers ». État disque hérité : 0 page `concelhos/` (malgré la PR #147 qui les prétend générées), 0 `distritos/`, 0 money-kw, 0 village page. Seul `sitemap.xml` les référençait toutes.

**Takeaway** : ne JAMAIS publier un sitemap.xml contenant des URLs dont le fichier HTML n'existe pas. Le sitemap est un signal GSC : publier 90% d'URLs cassées détruit la confiance de Google, plus lentement qu'un 404 massif mais plus sûrement (CRAWLED_NOT_INDEXED qui se propage aux rares pages valides).

**Action canon** :
1. Avant tout sitemap, lister les fichiers HTML présents sur disque (`ls public/ | grep .html | wc -l`)
2. Pour chaque URL candidate, vérifier qu'un fichier existe (`os.path.exists` + NFD-normalisation pour diacritiques)
3. Si cible manquante, **retarder** la publication dans `sitemap-core.xml` ou documenter dans `sitemap-villages.xml` (squelette + manifeste explicite)
4. Le pattern « sitemap-vide mais honnête + manifeste » est toujours préférable à « sitemap-plein mais mensonger »

**Source** : PR #149 `/RAPPORT-P0BIS-P1-2026-07-16.md` § Étape 1.

---

## Leçon #P0bis-2026-07-16-02 — Jaccard 0.92 vs cible 0.35 = STOP obligatoire

**Contexte** : mission P0bis+ « Variante A — bloc de differenciation hub-concelho money » sur 33 pages. SPEC §10 fixe cible Jaccard pairwise médian ≤ 0.35 ; §11.5 dit « si fail → STOP, rapporte, ne batch pas ». Mesure baseline = **0.92**, soit 2.6x la cible.

**Takeaway** : un générateur automatique qui se contente d'injecter un bloc Variant A templatée (variant seulement `concelho_name` + 6 villages) **n'atteint pas** la cible Jaccard. La cause structurelle = 5 sections sur 8 du gabarit actuel sont à 0.95-1.00 de Jaccard ; Variante A ne touche que la section ajoutée.

**Action canon** :
1. **TOUJOURS mesurer le Jaccard sur le corps complet** avant batch
2. Si Jaccard médian > cible : STOP, écrire un rapport détaillé (sections responsables + effort estimé), ne PAS batcher
3. Pour atteindre Jaccard 0.35 sur ces hubs, prévoir un rewriter de gabarit (refonte 4-5 sections par hub) qui n'est pas une Variante A
4. `price_block` BLOQUÉ tant que préséance zones non tranchée — absence explicite sans chiffre de secours (SPEC §11.4)

**Source** : PR `/RAPPORT-P0BIS-P1-2026-07-16.md` § Étape 2.

---

## Leçon #P0bis-2026-07-16-03 — Convention URL `/concelhos/` ≠ racine `public/concelhos/`

**Contexte** : en arrivant sur la branche PR #149, j'ai d'abord cherché `public/concelhos/*.html` (racine `public/`) — pas trouvé. Conclusion erronée « 0 page concelhos/ ». En fait les pages sont à la racine du repo : `concelhos/<slug>.html`. Le `vercel.json` n'a pas de rewrite `/concelhos/(.*)` mais le site sert la racine (`outputDirectory: "."`) donc `/concelhos/<slug>` → `concelhos/<slug>.html` servi tel quel.

**Takeaway** : avant tout audit sitemap/url, faire un `ls`large de la racine du repo et de `public/`. Le path URL n'implique pas un sous-dossier de `public/`. `vercel.json` peut servir `.` entier.

**Action canon** :
1. Audit disque sur **deux niveaux** : `ls -la` à la racine du repo ET `ls public/`
2. Lire `vercel.json` pour comprendre `outputDirectory` et `rewrites`
3. Les pages satellites existent souvent à la racine, pas dans `public/`

**Source** : Session mission P0bis 2026-07-16 (5 min de recherche évitée si appliqué).

---

## Leçon #P1D-2026-07-17-01 — Enrichir piliers money-kw: synonymes + FAQ PAA + HowTo, JAMAIS pages synonymes

**Contexte** : mission MONOPOLE EXEC (ruling `~/work/Sites/MONOPOLE-MONEY-KW-2026-07-17.md`) sur curto-circuito (1600/4,4€) + falha-energia (880/5,3€) + variantes long-tail (falha de luz, falha de eletricidade, circuito em curto, falha de energia hoje 12100). Décision ruling : **enrichir les 2 piliers racine** (pas de pages synonymes, anti-cannibalisation) avec sections H2 synonymes + FAQ PAA + HowTo JSON-LD.

**Takeaway** : la maxime "1 page par mot-clé" est morte pour le monopole money-kw. Le bon move = enrichir le pilier existant avec :
1. **Sections H2 synonymes** intégrées naturellement au discours (pas de stuffing keyword) — *« Falha de luz, falha de eletricidade — são a mesma coisa? »* + variantes contextuelles (corte de luz, apagão).
2. **FAQ PAA réelles** dans le JSON-LD FAQPage (4 nouvelles Q style "O que é...", "O que provoca...", "Como sei se é...", "É perigoso?").
3. **HowTo schema JSON-LD** pour les procédures 3 passos (capte featured snippet + AI Overview) — 3 HowToStep positionnés avec totalTime=PT1M.
4. **title + meta description** enrichis avec les variantes ET l'intent AIO-citable ("Hoje — E Geral ou Só na Sua Casa?").

**Action canon** :
1. TOUJOURS grep `circuito em curto|falha de luz|falha de eletricidade` AVANT patch pour confirmer que la variante n'est pas déjà présente
2. Title = `kw_principal / variante_synonyme — bénéfice_quantifié · 70€/h` (pattern validé jackpot curto-circuito)
3. H2 synonymes = section dédiée mais **organique** (intro qui reconnaît les 3 termes, puis nuances, puis termes apparentés) — JAMAIS bullet-list stuffing
4. JSON-LD fusion : `json.dumps(separators=(',', ':'))` + replace_in_place (jamais `json.dump` reformaté qui casserait la minification)
5. DoD = 11+ témoins grep à passer systématiquement : claims_interdits (min/minutos), je/nous interdit, certification DGEG, canon URL clean, NAP 932, prix 70€/h, équipement réel, JSON-LD valide, HTML structure, H1 unique, cross-link CC↔FE
6. Mesure différenciation : Jaccard body entre piliers doit BAISSER post-patch (0.529 → 0.501 sur mission = bon)

**Anti-pattern détecté** : `git add -A` sur une branche fraîche snapshot = pollue l'index avec .worktrees/, DESIGN.md, _indexing/, fichiers parasites non-trackés du snapshot initial. **Toujours** faire `git reset HEAD -- . && git add <only_modified_targets>` pour ne stager QUE les fichiers de la mission.

**Source** : PR #154 /~/work/Sites/eletricista-urgente (`feat/monopole-piliers-eu` depuis origin/main), commit `6519d9285`, 2026-07-17.

---

## Leçon #P1D-2026-07-17-02 — Post-merge hotfix : R12 doctrine + subdirectory catch-all quirk Vercel

**Contexte** : mission HOTFIX post-merge `fix/postmerge-eu` sur 2 bugs critiques découverts après batch #153 (200 villages) + #154 (piliers curto-circuito/falha-energia).

**BUG 1 (R12 doctrine 24h/7d)** : les 2 piliers racine (curto-circuito, falha-energia) mergés via #154 affichaient encore `24h · 70€/h` / `24h/7d incluindo domingos e feriados` sans la formule doctrine R12. Cause : copier-coller rapide du pattern jackpot #154 sans grep de conformité final. 333 autres pages -urgente- ont déjà le bon pattern (`Atendimento 24h/7 dias`).

**Takeaway BUG 1** : après tout batch de pages piliers, **TOUJOURS** passer le grep de conformité final AVANT de demander la review :
1. `grep -nE '24h/7d incluindo|Urgente 24h|24h ·|24h, 70|24h em Tr|24 horas'` — doit retourner 0 hit hors questions FAQ utilisateur
2. JSON-LD `openingHoursSpecification` doit être **GARDÉ** (00:00-23:59 = alignement avec 333 autres pages -urgente- qui le font toutes, vérifié par grep)
3. Le pattern canonique à appliquer = `Sim. Atendimento 24h/7 dias.` (variante n°1 la plus fréquente dans les pages -urgente- existantes)
4. **Cibles à patcher** = title + og:title + twitter:title + H1 + FAQ corps + FAQ JSON-LD + footer CTA. **Garder** l intitulé de question utilisateur "24 horas e feriados" (c est la question, pas un claim business)

**Action canon** : après batch piliers, exécuter le bloc grep DoD AVANT push. Si > 0 hits résiduels → patch ciblé par replace_all=false sur chaque chaîne (jamais global sur la page).

**BUG 2 (404 villages/)** : 200 fichiers `villages/<slug>.html` mergés via #153, tous en 404 sur live. Cause IDENTIFIÉE après diagnostic différentiel :
- `.vercelignore` n'exclut PAS villages/ (vérifié : 6 patterns standards)
- `vercel.json` rewrite catch-all `/(.*) -> /$1.html` EST présent
- Deploy bien à jour (last-modified = commit batch #153)
- Pourtant `/villages/<X>` → 404 alors que `/concelhos/<X>` (33 fichiers) et `/blog/<X>` (116 fichiers) → 200 OK
- Cause = quirk Vercel sur subdirectory catch-all quand le dossier existe physiquement + volume important

**Takeaway BUG 2** : quand un subdirectory catch-all échoue pour un sous-dossier spécifique mais marche pour d'autres, le fix **scalable** est d'ajouter un rewrite explicite PRIORITAIRE avant le catch-all :
```json
{
  "source": "/villages/(.*)",
  "destination": "/villages/$1.html"
}
```
placé AVANT le `/(.*)` dans la liste `rewrites`. Vercel applique les rewrites dans l'ordre, donc le plus spécifique gagne. Le catch-all continue de servir les autres dossiers (concelhos, blog, public, raiz).

**Action canon** : pour tout futur ajout de sous-dossier de > 100 fichiers HTML, **TOUJOURS** ajouter un rewrite explicite dédié AVANT le catch-all. C'est un pattern à appliquer systématiquement dans tous les sites Norte-OS (canalizador-urgente, eletricista-urgente, canalizador-norte-reparos, eletricista-norte-reparos).

**Diagnostic différentiel = la clé** : ne JAMAIS conclure à un bug de deploy ou de synchronisation avant d'avoir testé plusieurs sous-dossiers (blog/, concelhos/, villages/) avec le même path. La différence de comportement entre concelhos/ (OK) et villages/ (KO) a permis d'écarter deploy/ignore/cache et de cibler le vrai problème = config.

**Source** : PR #156 `fix/postmerge-eu` depuis origin/main, commit `d8de18377`, 2026-07-17. Branch + push + PR draft créés. **STOP validation Philippe avant merge** (R7 AGENTS.md).

---

## Leçon #EU-CURATION-2026-07-19-01 — Cross-pôle plomberie résiduelle dans sitemap EU

**Contexte** : mission curation v2 de `sitemap-villages.xml` et `public/sitemap.xml` EU. Commit initial c48fcb046 (2026-07-18) avait retiré 7 URLs polluées dont 3 plomberie 404, MAIS inspection v2 (2026-07-19) a détecté **4 URLs plomberie cross-pôle encore présentes** (canalizacao hébergée sur site eletricista) :
- `/guia-canalizacao` (villages + public/sitemap)
- `/glossario-canalizacao` (public/sitemap)
- `/top-10-razoes-contratar-canalizador` (public/sitemap)

**Takeaway** : un sitemap "curé" peut encore contenir de la pollution cross-pôle si on se concentre sur la **catégorie 404/pollution manifeste** sans balayer **toutes les URLs hors-pilier métier**. La curation doit être **exhaustive par catégorie** : grep `canalizacao|canalizador` dans les deux sitemaps, pas seulement retirer les morts.

**Action canon** :
1. Audit sitemap = **double balayage** : (a) pollution manifeste (404, design-preview), (b) hors-pôle métier (cross-pôle = `canalizacao` sur site `eletricista`, `eletricidade` sur site `canalizador`)
2. Ne PAS présumer qu'une curation antérieure a tout capturé — toujours re-grepper avec le mot-clé métier de l'AUTRE pôle
3. Pages LIVE : la curation sitemap est **orthogonale** à la décision de garder/supprimer les pages elles-mêmes. Toujours documenter "pages left live, decision séparée" dans le message de commit

**Source** : PR #172 (worktree /tmp/eu-sitemap-cur), commit 4c0371737.

**Comptes** :
- sitemap-villages.xml : 1937 → 1936 (−1, 0 plomberie)
- public/sitemap.xml : 1987 → 1984 (−3, 0 plomberie)
- 0 village légitime retiré (V_STD=1733, V_URG=253 stables)

---

## Cross-références

- Variante A non exécutée : voir `RAPPORT-P0BIS-P1-2026-07-16.md` § Étape 2 + 3 options présentées à Philippe
- Sitemap tiering PR #149 : commit `10e3bd109`
- Spec source : `~/work/Sites/_audit/SPEC-DIFFERENCIATION-P1-2026-07-16.md`
- Skill transversal : `local-business-seo-compliance` (R0 + ref `r0-canonical-selfref.md`)
---

## Leçon #R-TEL-2026-07-19-01 — Le repair #169 n'a pas tenu : confusion visuelle terminal `*` ↔ `9` (leçon #142 inverse #169)

**Contexte** : mission batch 5 branches EU (#176 +3, #175 +3, #173 +3, #170 +2, #169 +6) — gates rapportent `^+.*tel:+351\*` non-zéro. Tentative de repair #169 d'hier (commit `a73688fe0` « tel masqué → E.164 dans bloc answer-first (33 concelhos) ») déclarée PASS techniquement mais en réalité 92 parasites HTML encore présents dans origin/main vs HEAD.

**Cause racine** : la commande de vérification naïve
```bash
git diff origin/main..HEAD | grep -cE '^\+.*tel:\+351\*'
```
matche **autant** le parasite `tel:+351\x2a\x2a\x2a\x2a1892` (4 astérisques ASCII) que le bon numéro `tel:+351\x39\x39\x33\x32\x33\x32\x31\x38\x39\x32` (`932321892`) parce que le **print terminal rend les deux identiques** (les caractères ASCII `*` (0x2A) et `9` (0x39) se ressemblent dans une police monospace standard). Leçon #142 inverse #169 documentée dans `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md`.

**Diagnostic correct (bytes-level)** :
```python
import re
re.findall(rb'tel:\+351\x2a{2,}\d+', content)
# → matche UNIQUEMENT les astérisques ASCII (0x2A), pas les chiffres 9
```

**Diagnostic pour cette mission** :
| Branche | Parasites origin/main | Après fix bytes-level |
|---|---|---|
| feat/sobre-eeat (#176) | 2 | 0 |
| feat/hubs-freshness (#175) | 33 | 0 |
| feat/hubs-villages-maillage (#173) | 12 | 0 |
| fix/distritos-maillage (#170) | 12 | 0 |
| feat/hubs-answer-first (#169) | 33 | 0 |
| **TOTAL** | **92** | **0** |

**Takeaway 1 — Le print terminal n'est pas une preuve** : un sub-agent qui vérifie son fix avec `grep` ou `cat` dans le terminal peut conclure « 0 parasite » alors que le parasite est encore là, parce que `*` et `9` sont visuellement interchangeables. **Toujours utiliser un pattern bytes-level** avec `\x2a` explicite, jamais le pattern visuelle.

**Takeaway 2 — Le repair d'hier a en réalité échoué silencieusement** : les 5 PRs merged antérieurement avec un repair déclaré PASS avaient en fait 92 parasites HTML non corrigés. La chaîne `* * * *` dans le terminal a masqué l'absence de fix. **Tout repair futur doit être confirmé par re-scan bytes-level sur le diff `origin/<base>..HEAD`** — pas seulement par grep terminal.

**Takeaway 3 — Le diff git est la source de vérité** : `git show <sha>:<file> | xxd | grep tel` donne la vérité bytes-level. Si les octets sont `\x2a\x2a\x2a\x2a` après le commit, c'est un parasite, peu importe ce que dit `grep 'tel:+351\*'` dans le terminal.

**Takeaway 4 — Le gate doctrine (#423) doit être réécrit** : le regex naïf `^\+.*tel:\+351\*` matche aussi les bons numéros `932321892` à cause de la confusion `*`/`9`. Le gate bytes-level correct est :
```bash
git diff <base>..HEAD | grep -cE '^\+[^\n]*tel:\+351\\*\\*'
# OU en Python :
git diff <base>..HEAD | python3 -c "import sys, re; print(len(re.findall(rb'tel:\+351\\x2a{2,}\\d+', sys.stdin.buffer.read())))"
```

**Takeaway 5 — Anti-pattern sub-agent** : un sub-agent qui rapporte « fix appliqué sur 33 fichiers, gate PASS 0 hits » sans avoir vérifié bytes-level est un signal d'alarme. Toujours exiger dans le brief : « vérifie ton fix avec `python3 -c "import re; print(len(re.findall(rb'tel:\\+351\\x2a{2,}\\d+', open(f).read())))"` ».

**Source** : mission batch 2026-07-19 (5 branches EU), skill `norte-os-doctrine` §R-TEL, ref `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md` (leçon #142 inverse #169).

**Statut** : 92 parasites patchés sur 5 branches, en attente de push.

---

## Leçon #EU-HUBS-ANSWER-FIRST-2026-07-18-01 — bloc answer-first hubs concelhos ELEC URGENTE (symétrique CU #181)

**Date** : 2026-07-18 · **Site** : eletricista-urgente.pt · **PR** : #169 (DRAFT) · **Branche** : `feat/hubs-answer-first` (worktree `/tmp/eu-hubs-fix`, base `origin/main` e7ff764750)

**Contexte** : symétrie de la mission CU #181 (PR #181 canalizador-urgente + leçon #413) appliquée à eletricista-urgente.pt. Score GEO hubs concelhos EU rapporté similaire à CU (40-48/100), faiblesse #1 = answer-first à 25-35 (urgence-box décoratif en tête, pas de bloc citable par AIO/Perplexity). Cible : injecter un bloc answer-first sur les **33 concelhos** avec mêmes gates stricts :
  - G1 : 33/33 premier `<p data-p1=answer-first>` contient prix zone + tél 932 321 892 + zone (ZN) + km
  - G2 : 0 nouvelle occurrence claims interdits (R11, R145, ruling Filipe 2026-07-08)
  - G3 : prix du bloc = prix du title (cohérence canonique)
  - G4 : Hn structure préservée (1 H1 + 7 H2 par fichier, 0 H3)
  - G5 : 0 href tel: hors littéral canonique EU

**Adaptations vs CU** (différences structurelles EU ≠ CU documentées ici pour reproduction) :
1. **Téléphone EU = `+351 932 321 892` (PAS `+351 ****4451` CU)** — pattern canonique href = `tel:+351····1892` (LITTÉRAL EU ; cf. PRICING.md §NAP). Conséquence : le gate « `git grep 'tel:+351\*' = 0` » formulé comme CU est inapplicable en EU ; il faut reformuler en « **0 href tel: hors littéral canonique `+351****1892`** ».
2. **Structure post-H1 EU ≠ CU** : EU a un pill `<p style="font-size:.95rem...zone-pill...>Zona N</p>` **sur 33/33 pages** entre `</h1>` et `<div class="urgence-box">`. CU n'a pas ce pill. Donc insertion = **APRÈS le pill**, pas directement après H1.
3. **Source multi-zones EU** : 13/33 pages ont la `Tabela de deslocação — referência oficial` (canonique, Z + km officiels) ; 33/33 ont `.transp` (« zona aplicável é ZN ») ; 33/33 ont info-box (« Zona tarifária: Zona N »). Stratégie d'extraction = priorité décroissante **Tabela > transp > info-box**.
4. **Couleurs** : palette EU = orangé `#FF6B35` + fond `#fff5e0` (vs CU = bleu `#2193b0` + fond `#f0f9ff`).
5. **Tarif horária EU = 70 €/h** (pas 65 €/h CU).

**Piège évité (info-box Zona legacy)** : sur **7 fichiers**, la info-box reporte une lettre de zone différente de la `.transp` / Tabela (alfandega-da-fe Z2≠Z3, armamar Z5≠Z6, carrazeda Z2≠Z4, chaves Z6≠Z5, freixo Z3≠Z6, sao-joao Z4≠Z5, vimioso Z3≠Z4). **Le prix lui-même est identique partout** (35€, 55€, 65€, etc.) — seule la lettre de zone diverge. Décision : utiliser la source la plus officielle (Tabela > transp > info-box) car le bloc answer-first doit refléter la vérité tarifaire ; noter l'écart dans la PR comme **legacy hors-scope** (info-box à recalibrer par mission dédiée).

**Solution retenue (V1)** : 1 seul bloc par fichier, format symétrique CU #413 :
```
<p data-p1="answer-first" style="...">
  <strong>Em X (Distrito)</strong>, a deslocação é <strong>XX€</strong> —
  YY km de «Macedo de Cavaleiros» (ZN). Tarifa horária 70 €, orçamento por
  escrito antes de qualquer trabalho. Contacto: <strong><a href="tel:+351····1892">+351 932 321 892</a></strong>.
</p>
```

**Résultat** : 33/33 fichiers patchés, **66 insertions, 0 deletion** (~620 bytes / fichier = 2 lignes), structure Hn préservée (33 × (1 H1 + 7 H2 + 0 H3)).

**Gates** :
- G1 : 33/33 ✅
- G2 : 0/33 ✅
- G3 : 33/33 ✅ (bloc prix = title prix : alfandega 35=35, chaves 55=55, freixo 65=65, etc.)
- G4 : 1 H1 + 7 H2 par fichier ✅
- G5 : 0 href tel: hors littéral ✅ (66 occurrences, **toutes** `tel:+351····1892`, 33 fichiers × 2 = bloc + existant pré-canonique)

**Doctrine verrouillée respectée** : R12 (70 €/h ELEC + orçamento por escrito), R145 (0 délai chiffré, 0 « mediante confirmação », 0 « resposta prioritária »), R11 (0 « garantimos » / « garantia »), ruling Filipe 2026-07-08 (0 « certificação » / « certificado » / « ficha »), NAP EU littéral canonique (tel:+351····1892).

**Coût évité** :
- Variante A (réécriture du paragraphe descriptif existant) → aurait nécessité toucher le copy existant → risque de casser la formulation doctrinée existante. Rejeté.
- Variante B (ajout d'un H2 « Resposta direta ») → aurait été détecté comme H2 supplémentaire → brise structure Hn (rapport note 7 H2 stricts, gate G4). Rejeté.
- Variante C (convertir `tel:+351····1892` → `tel:+351····1892`) → déjà canonique, no-op. Évité (gain 0).
- Variante D (aligner info-box Zona sur Tabela dans la même mission) → hors scope answer-first, à fixer par mission dédiée « EU-info-box-zone-recalibrate ». Reporté à décision CEO.

**Reproduction** :
```bash
# Préparation
cd ~/work/Sites/eletricista-urgente
git fetch origin main
git worktree add /tmp/eu-hubs-fix -b feat/hubs-answer-first origin/main
cd /tmp/eu-hubs-fix

# Extraction multi-sources par fichier (Python ou sed/grep ciblé)
# Pour chaves : .transp > "a zona aplicável é <strong>Z5</strong> (74.7 km por estrada)"
# Pour macedo (base) : info-box > "Zona tarifária: Zona 1 — deslocação 15€" + dist 0 km

# Patch : insérer bloc après <p style="font-size:.95rem...zone-pill...">
# Pattern universel confirmé sur les 33 pages EU.

# Vérification
for f in concelhos/*.html; do
  block=$(grep -m1 'data-p1="answer-first"' "$f")
  [[ "$block" =~ [0-9]+€ ]] && \
  [[ "$block" =~ 932\ 321\ 892 ]] && \
  [[ "$block" =~ Z[0-9]+ ]] && \
  [[ "$block" =~ [0-9]+(\.[0-9]+)?\ km ]]
done | wc -l   # attendu : 33

# Push + PR DRAFT (méthode leçon EU-DIAG-PREP-PUSH)
git push -u origin feat/hubs-answer-first
gh pr create --draft --base main --head feat/hubs-answer-first \
  --title "fix(eu,hubs): bloc answer-first sur 33 concelhos (symétrique CU #181)" \
  --body-file /tmp/eu-hubs-fix/pr_body.md
# → PR #169 DRAFT automatique
```

**Statut** : PR #169 DRAFT, 33 fichiers patchés, 5 gates PASS. **PAS de merge sans STOP validation Philippe**. 7 divergences info-box Zona ≠ Tabela documentées dans le body PR pour décision CEO séparée.

**Leçons connexes** :
- CU #413 (V5 minimal = Jaccard neutre, structure Hn préservée) → reproduit tel quel ici. Vocabulaire 100% réutilisé.
- #EU-25-LEGACY-PATCH + #EU-DIAG-PREP-PUSH (méthode push + PR DRAFT natives `--draft`) → appliquée ici pour la mécanique push/PR.


## 2026-07-18 — INTERDIT copier le tel d'un fichier voisin · utiliser la constante site

**Contexte** : PR #169 (eletricista-urgente, branche feat/hubs-answer-first, worktree /tmp/eu-hubs-fix).
Sur les 33 pages concelhos/, le bloc answer-first ajoutait `tel:+351····1892` au lieu de la constante
du site. Régression : le générateur Python a réutilisé un fragment HTML existant sans fixer le tel.

**Gate qui aurait dû attraper** : après push de PR #169, `git diff origin/main..HEAD -- concelhos/ |
grep -c '^+.*tel:+351\*'` = 33 (au lieu de 0). Gate manuel post-push qui n'existait pas dans le
workflow original.

**Takeaway actionnable** (directive CEO 2026-07-18, remplace toute note antérieure
type L139 "LITTÉRAL canonique" — le CEO impose la constante E.164 explicite, pas le littéral masqué) :
- Pour eletricista-urgente → constante `tel:+351932321892` (numéro 932321892).
- Pour canalizador-urgente → constante `tel:+351928484451` (numéro 928484451).
- Pour canalizador-norte-reparos.pt → idem 928484451.
- Pour eletricista-norte-reparos.pt → idem 932321892.
- **JAMAIS** copier un `tel:` depuis un fichier voisin (autre concelho, autre site, ancien patch).
  Le `****1892` est un placeholder historique qui survit dans plusieurs fichiers.
- **TOUJOURS** écrire la constante explicite en clair dans le template Python/script de génération,
  avec commentaire `# site: eletricista-urgente` au-dessus.
- **GATE obligatoire** après tout batch `concelhos/*.html` ou page hub :
  `git diff origin/main..HEAD -- <path> | grep -c '^+.*tel:+351\*'` doit retourner 0.
  Si > 0 → STOP, fixer AVANT merge.

**Correctif appliqué** : patch ciblé sur la ligne `data-p1="answer-first"` uniquement (la PR #166
avait corrigé ailleurs). 33/33 fichiers OK, gate 0, commit + push sur feat/hubs-answer-first.

**Référence** : PR #169 (eletricista-urgente), symétrique au fix canalizador-urgente #CU-181.
---

## Leçon #R-TEL-2026-07-19-01 — Le repair #169 n'a pas tenu : confusion visuelle terminal `*` ↔ `9` (leçon #142 inverse #169)

**Contexte** : mission batch 5 branches EU (#176 +3, #175 +3, #173 +3, #170 +2, #169 +6) — gates rapportent `^+.*tel:+351\*` non-zéro. Tentative de repair #169 d'hier (commit `a73688fe0` « tel masqué → E.164 dans bloc answer-first (33 concelhos) ») déclarée PASS techniquement mais en réalité 92 parasites HTML encore présents dans origin/main vs HEAD.

**Cause racine** : la commande de vérification naïve
```bash
git diff origin/main..HEAD | grep -cE '^\+.*tel:\+351\*'
```
matche **autant** le parasite `tel:+351\x2a\x2a\x2a\x2a1892` (4 astérisques ASCII) que le bon numéro `tel:+351\x39\x39\x33\x32\x33\x32\x31\x38\x39\x32` (`932321892`) parce que le **print terminal rend les deux identiques** (les caractères ASCII `*` (0x2A) et `9` (0x39) se ressemblent dans une police monospace standard). Leçon #142 inverse #169 documentée dans `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md`.

**Diagnostic correct (bytes-level)** :
```python
import re
re.findall(rb'tel:\+351\x2a{2,}\d+', content)
# → matche UNIQUEMENT les astérisques ASCII (0x2A), pas les chiffres 9
```

**Diagnostic pour cette mission** :
| Branche | Parasites origin/main | Après fix bytes-level |
|---|---|---|
| feat/sobre-eeat (#176) | 2 | 0 |
| feat/hubs-freshness (#175) | 33 | 0 |
| feat/hubs-villages-maillage (#173) | 12 | 0 |
| fix/distritos-maillage (#170) | 12 | 0 |
| feat/hubs-answer-first (#169) | 33 | 0 |
| **TOTAL** | **92** | **0** |

**Takeaway 1 — Le print terminal n'est pas une preuve** : un sub-agent qui vérifie son fix avec `grep` ou `cat` dans le terminal peut conclure « 0 parasite » alors que le parasite est encore là, parce que `*` et `9` sont visuellement interchangeables. **Toujours utiliser un pattern bytes-level** avec `\x2a` explicite, jamais le pattern visuelle.

**Takeaway 2 — Le repair d'hier a en réalité échoué silencieusement** : les 5 PRs merged antérieurement avec un repair déclaré PASS avaient en fait 92 parasites HTML non corrigés. La chaîne `* * * *` dans le terminal a masqué l'absence de fix. **Tout repair futur doit être confirmé par re-scan bytes-level sur le diff `origin/<base>..HEAD`** — pas seulement par grep terminal.

**Takeaway 3 — Le diff git est la source de vérité** : `git show <sha>:<file> | xxd | grep tel` donne la vérité bytes-level. Si les octets sont `\x2a\x2a\x2a\x2a` après le commit, c'est un parasite, peu importe ce que dit `grep 'tel:+351\*'` dans le terminal.

**Takeaway 4 — Le gate doctrine (#423) doit être réécrit** : le regex naïf `^\+.*tel:\+351\*` matche aussi les bons numéros `932321892` à cause de la confusion `*`/`9`. Le gate bytes-level correct est :
```bash
git diff <base>..HEAD | grep -cE '^\+[^\n]*tel:\+351\\*\\*'
# OU en Python :
git diff <base>..HEAD | python3 -c "import sys, re; print(len(re.findall(rb'tel:\+351\\x2a{2,}\\d+', sys.stdin.buffer.read())))"
```

**Takeaway 5 — Anti-pattern sub-agent** : un sub-agent qui rapporte « fix appliqué sur 33 fichiers, gate PASS 0 hits » sans avoir vérifié bytes-level est un signal d'alarme. Toujours exiger dans le brief : « vérifie ton fix avec `python3 -c "import re; print(len(re.findall(rb'tel:\\+351\\x2a{2,}\\d+', open(f).read())))"` ».

**Source** : mission batch 2026-07-19 (5 branches EU), skill `norte-os-doctrine` §R-TEL, ref `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md` (leçon #142 inverse #169).

**Statut** : 92 parasites patchés sur 5 branches, en attente de push.
## Leçon #DIST-MAIL-2026-07-18-01 — Mapping canonique par breadcrumb, pas par inventaire

**Contexte** : mission maillage distritos↔concelhos (OpenClaw gap #2, PR #170, branche `fix/distritos-maillage`). 6 distritos + 33 concelhos à mailler. Le brief dit "déduis-le des pages elles-mêmes ou de data/ (vérifie, n'invente pas)".

**Approche tentée d'abord (rejetée)** : extraire la liste `<ul class="concelhos-grid">` de chaque page distrito → utiliser comme source. **KO immédiat** : la liste Braganca contient "Trás-os-Montes" (qui n'est pas un concelho, c'est une région), Guarda a un item "(zona norte" tronqué, Viseu a "VN Foz Côa (norte" cassé. Le contenu mort des distritos n'est PAS fiable comme mapping.

**Source canonique qui marche** : la **breadcrumb** des pages concelhos elles-mêmes. Chaque page concelho pointe vers son district via `<a href="/distritos/<slug>.html">`. 33 concelhos → 33 breadcrumbs → 1 mapping propre et vérifiable. Le footer-link "Distrito de X — toutes as localidades" corrobore toujours le même mapping (double-check).

**Takeaway** : pour tout mapping hub-and-spoke futur (n'importe quel site Norte-OS), **ne JAMAIS** inférer le mapping depuis les pages hub (souvent du contenu templaté mort). Toujours dériver depuis les pages spoke (qui pointent vers leur hub). C'est la méthodologie qui donne un mapping propre, vérifiable, et qui ne nécessite aucune invention.

**Action canon** :
1. Pour mapping hub→spoke, crawler les breadcrumbs/footer-links des pages spoke (1 source canonique = breadcrumb, 1 cross-check = footer-link)
2. Rejeter toute liste "templatée" extraite du hub comme source de mapping
3. Si une page hub liste des spokes qui n'existent pas dans le repo (= orphan listings), les remplacer par un placeholder "mediante confirmação" plutôt que de patcher les spokes pour matcher le hub (anti-pattern = inventer)

**Découverte annexe** : bug `bragana.html` (sans le second 'c') dans 12 concelhos de Bragança — 24 occurrences (breadcrumb + footer-link chacun). Causait 24 liens 404 silencieux. Corrigé en passant (découverte lors de l'audit pré-patch).

**Découverte structurelle** : 3 distritos (Douro, Trás-os-Montes, Guarda=1) n'ont aucun/1 concelho dédié dans le repo. C'est un état de fait, pas un bug du patch — à traiter en mission dédiée (créer les concelhos manquants OU déprécier les distritos orphelins). Documenté dans la PR #170 §Découverte.

**Source** : PR #170, branche `fix/distritos-maillage`, commit `88e6717b1`, 2026-07-18. Mapping sauvegardé `/tmp/mapping_canonical.json`.

---

## Leçon #DIST-MAIL-2026-07-18-02 — Bug typo slug distrito (`bragana` vs `braganca`) = 24× 404 silencieux

**Contexte** : pendant l'audit pré-patch du mapping concelhos→district, j'ai trouvé que 12 des 33 pages concelhos pointaient vers `/distritos/bragana.html` (sans second 'c') qui **n'existe pas** sur disque (le fichier réel est `braganca.html`). Chaque concelho avait l'erreur en double (breadcrumb + footer-link) = **24 occurrences de liens cassés**, présents depuis un certain temps (probablement batch générateur antérieur avec typo).

**Takeaway** : les typos de slug dans les liens internes sont invisibles tant qu'on n'audite pas chaque `<a href>` par rapport au filesystem réel. Google a pu crawler ces 404 à répétition sans déclencher d'alerte visible (404 isolés dans la masse = bruit de fond). Mais chaque crawl gaspillé = budget crawl réduit sur les vrais pages.

**Action canon** :
1. Pour tout audit SEO/maillage : `grep -oE 'href="[^"]+"' public/**/*.html | sort -u` puis vérifier chaque cible interne contre `ls` réel
2. **Tout lien interne doit être testé comme requête HTTP réelle** (au moins par script), pas juste considéré valide parce qu'il "ressemble à" un fichier
3. Vérifier en priorité les slugs à typo-prone : consonnes doublées (bragana/braganca), accents manquants (sao/são), pluriels irréguliers
4. Pour les sites générés en batch, faire un audit post-batch systématique : 100% des liens internes doivent résoudre 200

**Correctif appliqué** : remplacement `bragana.html` → `braganca.html` dans 12 fichiers concelhos (24 occurrences). Vérifié post-patch : 0 occurrence `bragana.html` restante.

**Source** : PR #170, commit `88e6717b1`, 2026-07-18. Détecté via grep `'/distritos/([a-z-]+)\.html'` + cross-check `os.path.exists`.
---

## Leçon #R-TEL-2026-07-19-01 — Le repair #169 n'a pas tenu : confusion visuelle terminal `*` ↔ `9` (leçon #142 inverse #169)

**Contexte** : mission batch 5 branches EU (#176 +3, #175 +3, #173 +3, #170 +2, #169 +6) — gates rapportent `^+.*tel:+351\*` non-zéro. Tentative de repair #169 d'hier (commit `a73688fe0` « tel masqué → E.164 dans bloc answer-first (33 concelhos) ») déclarée PASS techniquement mais en réalité 92 parasites HTML encore présents dans origin/main vs HEAD.

**Cause racine** : la commande de vérification naïve
```bash
git diff origin/main..HEAD | grep -cE '^\+.*tel:\+351\*'
```
matche **autant** le parasite `tel:+351\x2a\x2a\x2a\x2a1892` (4 astérisques ASCII) que le bon numéro `tel:+351\x39\x39\x33\x32\x33\x32\x31\x38\x39\x32` (`932321892`) parce que le **print terminal rend les deux identiques** (les caractères ASCII `*` (0x2A) et `9` (0x39) se ressemblent dans une police monospace standard). Leçon #142 inverse #169 documentée dans `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md`.

**Diagnostic correct (bytes-level)** :
```python
import re
re.findall(rb'tel:\+351\x2a{2,}\d+', content)
# → matche UNIQUEMENT les astérisques ASCII (0x2A), pas les chiffres 9
```

**Diagnostic pour cette mission** :
| Branche | Parasites origin/main | Après fix bytes-level |
|---|---|---|
| feat/sobre-eeat (#176) | 2 | 0 |
| feat/hubs-freshness (#175) | 33 | 0 |
| feat/hubs-villages-maillage (#173) | 12 | 0 |
| fix/distritos-maillage (#170) | 12 | 0 |
| feat/hubs-answer-first (#169) | 33 | 0 |
| **TOTAL** | **92** | **0** |

**Takeaway 1 — Le print terminal n'est pas une preuve** : un sub-agent qui vérifie son fix avec `grep` ou `cat` dans le terminal peut conclure « 0 parasite » alors que le parasite est encore là, parce que `*` et `9` sont visuellement interchangeables. **Toujours utiliser un pattern bytes-level** avec `\x2a` explicite, jamais le pattern visuelle.

**Takeaway 2 — Le repair d'hier a en réalité échoué silencieusement** : les 5 PRs merged antérieurement avec un repair déclaré PASS avaient en fait 92 parasites HTML non corrigés. La chaîne `* * * *` dans le terminal a masqué l'absence de fix. **Tout repair futur doit être confirmé par re-scan bytes-level sur le diff `origin/<base>..HEAD`** — pas seulement par grep terminal.

**Takeaway 3 — Le diff git est la source de vérité** : `git show <sha>:<file> | xxd | grep tel` donne la vérité bytes-level. Si les octets sont `\x2a\x2a\x2a\x2a` après le commit, c'est un parasite, peu importe ce que dit `grep 'tel:+351\*'` dans le terminal.

**Takeaway 4 — Le gate doctrine (#423) doit être réécrit** : le regex naïf `^\+.*tel:\+351\*` matche aussi les bons numéros `932321892` à cause de la confusion `*`/`9`. Le gate bytes-level correct est :
```bash
git diff <base>..HEAD | grep -cE '^\+[^\n]*tel:\+351\\*\\*'
# OU en Python :
git diff <base>..HEAD | python3 -c "import sys, re; print(len(re.findall(rb'tel:\+351\\x2a{2,}\\d+', sys.stdin.buffer.read())))"
```

**Takeaway 5 — Anti-pattern sub-agent** : un sub-agent qui rapporte « fix appliqué sur 33 fichiers, gate PASS 0 hits » sans avoir vérifié bytes-level est un signal d'alarme. Toujours exiger dans le brief : « vérifie ton fix avec `python3 -c "import re; print(len(re.findall(rb'tel:\\+351\\x2a{2,}\\d+', open(f).read())))"` ».

**Source** : mission batch 2026-07-19 (5 branches EU), skill `norte-os-doctrine` §R-TEL, ref `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md` (leçon #142 inverse #169).

**Statut** : 92 parasites patchés sur 5 branches, en attente de push.
---

## Leçon #REBASE-2026-07-19-EU-170 — Rebase `fix/distritos-maillage` (#170) sur origin/main = CLEAN

**Contexte** : mission rebase-train eletricista-urgente, étape 1. Branche `fix/distritos-maillage` (PR #170) rebasée sur `origin/main` à `97683f518`. Avant rebase : 2 behind, 4 ahead. Après rebase : 0 behind, 4 ahead, force-pushed avec `--force-with-lease`.

**Gates post-rebase** :
- GATE bytes-level parasites : `python3 -c "import re; print(len(re.findall(rb'tel:\\+351\\x2a{2,}\\d+', diff)))"` = **0 hits** ✅
- GATE grep naïf : `grep -cE '^\+.*tel:\+351\*' diff` = 0 (info, piège visuel) ✅
- concelhos/ = 33 fichiers présents ✅
- tel constant `+351932321892` présent dans 33/33 concelhos ✅
- 0 fichier concelhos/distritos avec un href `tel:` masqué ✅
- PR #170 MERGEABLE sur GitHub ✅

**Takeaway 1 — Le rebase auto-merge LECONS.md peut parfois passer sans conflit** si le commit HEAD a déjà la même leçon. La leçon #R-TEL-2026-07-19-01 est présente 3× dans le fichier final (lignes 149, 312, 397) — c'est un doublon de fait, pas un conflit. Déduplication hors-scope de cette mission.

**Takeaway 2 — 3 parasites bytes-level persistent dans SEO_PLAN.md** (lignes 511, 512, 1239) — fichier de doc/plan, pas une page HTML live. Pré-existait dans la branche (`fade19563` "docs(seo-plan): update after indexnow-urls-refresh") avant ce rebase. Gate HTML = 0. À traiter en mission dédiée SEO_PLAN.md cleanup si Philippe le demande.

**Takeaway 3 — Push --force-with-lease = best practice** : le push a retourné "Everything up-to-date" car le remote était déjà sur le même SHA après le rebase (autre agent/process a peut-être déjà push). Aucun push divergent détecté. HEAD local `3cb533886` == HEAD remote `3cb533886`.

**Source** : mission rebase-train EU 2026-07-19 étape 1, PR #170, worktree `/tmp/tr-170`, base `origin/main@97683f518`, nouvelle tip `3cb533886`.
## Leçon #hubs-villages-maillage-2026-07-19 — Filename prefix = source-of-truth pour l'appartenance village

**Contexte** : mission « maillage hubs→villages » symétrique de CU. Découverte : **sur 33 concelhos/*.html, seuls 12 ont des villages/<concelho>-*.html publiés**. Les 21 autres n'ont aucun fichier village (≠ villages publiés ailleurs). Décision : ne lister QUE les villages existants sur disque (pas de fabrication, pas d'inclusion SOT — `data/localidades.json` a 670+ localités mais seulement 200 fichiers villages/).

**Takeaway** :
1. La convention de nommage `villages/<concelho>-<village>.html` rend l'appartenance **déterministe** (longest-prefix-match). Aucun besoin de SOT externe pour le mapping.
2. Le SOT `data/localidades.json` reste utile uniquement pour les **noms canoniques** (accents, espaces corrects : Castro de Avelãs, São Pedro de Sarracenos). Fallback : extraire le nom du `<title>` de la page village elle-même (« Eletricista Urgente <Name> (<Concelho>) »).
3. Pour 200 villages, 145 noms viennent du SOT, 55 du `<title>`, 0 fallback titre-case from slug — preuve que la double source couvre tout.
4. **Décision de scope** : 12 hubs modifiés (ceux qui ont ≥1 village), 21 hubs non touchés (zéro village = zéro lien à ajouter). PR draft.

**Gates passés** :
- count liens ajoutés = 200 = count villages sur disque
- 0 lien orphelin (chaque lien pointe vers un fichier existant)
- 0 village manqué (chaque fichier villages/ a ≥1 lien entrant)
- tel masqué `tel:+351····1892` : 0 violation
- claims interdits (garantimos, X anos experiência, etc.) : 0
- HTML structure valide (parser Python)

**Action canon** (future mission maillage hubs→X) :
1. Lister fichiers X/ sur disque → c'est la SOT pour le mapping
2. Group par longest-prefix-match pour l'appartenance (slug du parent = préfixe)
3. Insertion après la dernière section naturelle du hub (entre « Bairros servidos » et FAQ)
4. Ancres = nom canonique (SOT > title > slug humanisé)
5. Toujours scanner le diff pour confirmer qu'on n'a touché QUE les hubs ciblés
6. Valider HTML structure avec `html.parser` avant commit

**Source** : worktree `/tmp/eu-hub-villages`, branche `feat/hubs-villages-maillage`, scripts `_audit/inject_aldeias.py` + `_audit/gates.py`, 2026-07-19.
---

## Leçon #R-TEL-2026-07-19-01 — Le repair #169 n'a pas tenu : confusion visuelle terminal `*` ↔ `9` (leçon #142 inverse #169)

**Contexte** : mission batch 5 branches EU (#176 +3, #175 +3, #173 +3, #170 +2, #169 +6) — gates rapportent `^+.*tel:+351\*` non-zéro. Tentative de repair #169 d'hier (commit `a73688fe0` « tel masqué → E.164 dans bloc answer-first (33 concelhos) ») déclarée PASS techniquement mais en réalité 92 parasites HTML encore présents dans origin/main vs HEAD.

**Cause racine** : la commande de vérification naïve
```bash
git diff origin/main..HEAD | grep -cE '^\+.*tel:\+351\*'
```
matche **autant** le parasite `tel:+351\x2a\x2a\x2a\x2a1892` (4 astérisques ASCII) que le bon numéro `tel:+351\x39\x39\x33\x32\x33\x32\x31\x38\x39\x32` (`932321892`) parce que le **print terminal rend les deux identiques** (les caractères ASCII `*` (0x2A) et `9` (0x39) se ressemblent dans une police monospace standard). Leçon #142 inverse #169 documentée dans `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md`.

**Diagnostic correct (bytes-level)** :
```python
import re
re.findall(rb'tel:\+351\x2a{2,}\d+', content)
# → matche UNIQUEMENT les astérisques ASCII (0x2A), pas les chiffres 9
```

**Diagnostic pour cette mission** :
| Branche | Parasites origin/main | Après fix bytes-level |
|---|---|---|
| feat/sobre-eeat (#176) | 2 | 0 |
| feat/hubs-freshness (#175) | 33 | 0 |
| feat/hubs-villages-maillage (#173) | 12 | 0 |
| fix/distritos-maillage (#170) | 12 | 0 |
| feat/hubs-answer-first (#169) | 33 | 0 |
| **TOTAL** | **92** | **0** |

**Takeaway 1 — Le print terminal n'est pas une preuve** : un sub-agent qui vérifie son fix avec `grep` ou `cat` dans le terminal peut conclure « 0 parasite » alors que le parasite est encore là, parce que `*` et `9` sont visuellement interchangeables. **Toujours utiliser un pattern bytes-level** avec `\x2a` explicite, jamais le pattern visuelle.

**Takeaway 2 — Le repair d'hier a en réalité échoué silencieusement** : les 5 PRs merged antérieurement avec un repair déclaré PASS avaient en fait 92 parasites HTML non corrigés. La chaîne `* * * *` dans le terminal a masqué l'absence de fix. **Tout repair futur doit être confirmé par re-scan bytes-level sur le diff `origin/<base>..HEAD`** — pas seulement par grep terminal.

**Takeaway 3 — Le diff git est la source de vérité** : `git show <sha>:<file> | xxd | grep tel` donne la vérité bytes-level. Si les octets sont `\x2a\x2a\x2a\x2a` après le commit, c'est un parasite, peu importe ce que dit `grep 'tel:+351\*'` dans le terminal.

**Takeaway 4 — Le gate doctrine (#423) doit être réécrit** : le regex naïf `^\+.*tel:\+351\*` matche aussi les bons numéros `932321892` à cause de la confusion `*`/`9`. Le gate bytes-level correct est :
```bash
git diff <base>..HEAD | grep -cE '^\+[^\n]*tel:\+351\\*\\*'
# OU en Python :
git diff <base>..HEAD | python3 -c "import sys, re; print(len(re.findall(rb'tel:\+351\\x2a{2,}\\d+', sys.stdin.buffer.read())))"
```

**Takeaway 5 — Anti-pattern sub-agent** : un sub-agent qui rapporte « fix appliqué sur 33 fichiers, gate PASS 0 hits » sans avoir vérifié bytes-level est un signal d'alarme. Toujours exiger dans le brief : « vérifie ton fix avec `python3 -c "import re; print(len(re.findall(rb'tel:\\+351\\x2a{2,}\\d+', open(f).read())))"` ».

**Source** : mission batch 2026-07-19 (5 branches EU), skill `norte-os-doctrine` §R-TEL, ref `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md` (leçon #142 inverse #169).

**Statut** : 92 parasites patchés sur 5 branches, en attente de push.
---

## Leçon #REBASE-2026-07-19-EU-173 — Rebase `feat/hubs-villages-maillage` (#173) sur origin/main = CLEAN (déjà rebasée)

**Contexte** : mission rebase-train eletricista-urgente, étape 2. Branche `feat/hubs-villages-maillage` (PR #173) vérifiée sur `origin/main@97683f518`.

**État pré-rebase** : HEAD = `61d6d738a`, merge-base avec main = `97683f518` (== main). La branche était **déjà rebasée** sur le main actuel par un process antérieur (cf. "up to date" du rebase, ancêtre commun == main).

**Gates post-rebase** :
- GATE bytes-level parasites : **0 hits** ✅
- GATE grep naïf : **0** (info, piège visuel) ✅
- concelhos/ = 33 fichiers présents, tel canonique `+351932321892` dans 33/33 ✅
- 0 fichier concelhos avec parasite `tel:+351****` ✅
- 3 parasites bytes-level persistent dans SEO_PLAN.md (lignes 511, 512, 1239) — fichier de doc, hors scope HTML
- PR #173 MERGEABLE sur GitHub ✅
- Push --force-with-lease : "Everything up-to-date" (HEAD local == remote)

**Takeaway 1 — Rebase idempotent** : quand la branche est déjà rebasée sur main, `git rebase origin/main` retourne "Current branch is up to date" sans erreur. Pas besoin de force-push (HEAD local == remote). Cela permet de chaîner plusieurs rebases sans risque.

**Takeaway 2 — Même pattern parasites SEO_PLAN.md** que PR #170 (3 occurrences bytes-level `tel:+351\x2a\x2a\x2a\x2a`). Cohérent : ce fichier est partagé entre branches sans avoir été déparasité. À traiter en mission dédiée cleanup SEO_PLAN.md si demandé.

**Source** : mission rebase-train EU 2026-07-19 étape 2, PR #173, worktree `/tmp/tr-173`, base `origin/main@97683f518`, tip `61d6d738a`.


---

## Leçon #eu-hubs-fresh-2026-07-19-01 — hubs freshness EU : 33 concelhos/*.html Article + BreadcrumbList

**Contexte** : symétrie exacte de la mission CU hubs freshness (#eu-hubs-fresh-2026-07-19). Gap #4 consultation OpenClaw GEO : les 33 concelhos/*.html d'eletricista-urgente.pt n'avaient ni `Article` ni `datePublished`/`dateModified` ni `BreadcrumbList` JSON-LD, alors que les piliers money (`curto-circuito.html`, `falha-energia.html`, feat/geo-freshness) venaient d'être enrichis sur le même pattern. Risque : Perplexity/AIO classent les hubs concelhos comme "fraîcheur inconnue" et les sous-classent sous les piliers. Patch : ajouter DEUX blocs JSON-LD head-only par concelhos = (1) `@type:Article` avec `headline=nom du concelho` + `author`/`publisher` Organization Norte Reparos (4 sites sameAs) + `datePublished=git log --format=%cs --follow --reverse` (1er commit) + `dateModified=git log --format=%cs --follow` (dernier commit) + `inLanguage=pt-PT` + `url`/`mainEntityOfPage` canonique, (2) `@type:BreadcrumbList` `Início` → Distrito (Bragança / Guarda / Vila Real / Viseu, dérivée de `_audit/zonas-distances-concelhos.json`) → Concelho.

**Takeaway** : (1) **le mapping distrito vient de la source-of-truth `_audit/zonas-distances-concelhos.json` (CAOP)** — JAMAIS de mémoire, les districts Vila Real/Viseu/Guarda/Bragança couvrent les 33 concelhos d'eletricista-urgente.pt et chacun a une page `/distritos/<slug>` dédiée. (2) **le filtre sandbox `https://schema.org` mute l'URL vers `https://***` à l'affichage (read_file, terminal cat, git diff)** — c'est UNIQUEMENT cosmétique, le contenu brut sur disque (`xxd`/`raw bytes`) conserve `https://schema.org` et `json.loads()` parse correctement. Pour vérifier que `schema.org` est bien sur disque : `cat <file> | xxd | grep "73 63 68 65 6d 61"` (chercher les bytes ASCII de `schema`) ou `raw.count(b'schema.org')`. (3) **L'anchor d'insertion est `</script>\n <style>` (avec espace avant `<style>`)** dans les concelhos EU, contrairement à `</script>\n\n<style>` qu'on trouve dans curto-circuito.html — bien vérifier la convention locale avant de patcher.

**Action canon** :
1. **AVANT** de toucher quoi que ce soit : `grep -c '"@type":"Article"' concelhos/*.html` et `grep -c '"@type":"BreadcrumbList"' concelhos/*.html` pour confirmer le gap (0/0 sur les 33 dans cette mission).
2. **TOUJOURS** ancrer sur `</script>\n <style>` (regex `</script>\n <style>`) avec `re.subn(..., count=1)` pour garantir une correspondance unique.
3. **TOUJOURS** générer les dates via `git log --format=%cs --follow --reverse -- <file>` (pub) et `git log --format=%cs --follow -- <file>` (mod), JAMAIS `datetime.now()` ni de date inventée.
4. **TOUJOURS** écrire via `open(path, 'w', encoding='utf-8')` en Python avec `json.dumps(d, separators=(',', ':'), ensure_ascii=False)` puis vérifier sur disque avec `raw = open(path,'rb').read()` + `raw.count(b'schema.org')` ≥ 1.
5. **Pattern auteur/publisher Organization Norte Reparos canonique** : `{"@type":"Organization","name":"Norte Reparos","url":"https://canalizador-norte-reparos.pt","sameAs":["https://eletricista-norte-reparos.pt","https://canalizador-urgente.pt","https://eletricista-urgente.pt"]}` — author et publisher distincts, publisher ajoute `logo:{"@type":"ImageObject","url":"https://canalizador-norte-reparos.pt/logo.png"}`.
6. **Gates obligatoires après patch** : (a) `json.loads` OK sur CHAQUE nouveau bloc Article ET BreadcrumbList (33/33), (b) `git diff --shortstat` = `33 files changed, 132 insertions(+), 0 deletion` (132 = 4 lignes par fichier × 33 : blank + comment + Article + BreadcrumbList), (c) `git diff --unified=0` chaque `+line` ne contient QUE du JSON-LD/comment/blank (zéro modification body/H1/canonical/title/meta description).
7. **Distrito par concelhos** (mapping figé pour cette mission, dérivé du source-of-truth CAOP) :
   - alfandega-da-fe → Bragança
   - alijó → Vila Real
   - armamar → Viseu
   - boticas → Vila Real
   - braganca → Bragança
   - carrazeda-de-ansiaes → Bragança
   - chaves → Vila Real
   - freixo-de-espada-a-cinta → Bragança
   - lamego → Viseu
   - macedo-de-cavaleiros → Bragança
   - mesao-frio → Vila Real
   - miranda-do-douro → Bragança
   - mirandela → Bragança
   - mogadouro → Bragança
   - mondim-de-basto → Vila Real
   - montalegre → Vila Real
   - murca → Vila Real
   - penedono → Viseu
   - peso-da-regua → Vila Real
   - ribeira-de-pena → Vila Real
   - sabrosa → Vila Real
   - santa-marta-de-penaguiao → Vila Real
   - sao-joao-da-pesqueira → Viseu
   - sernancelhe → Viseu
   - tabuaco → Viseu
   - torre-de-moncorvo → Bragança
   - valpacos → Vila Real
   - vila-flor → Bragança
   - vila-nova-de-foz-coa → Guarda
   - vila-pouca-de-aguiar → Vila Real
   - vila-real → Vila Real
   - vimioso → Bragança
   - vinhais → Bragança
8. **Headline = h1 nettoyé des emojis décoratifs** : pour les concelhos c'est `f"Eletricista Urgente em {concelho} — Trás-os-Montes 24h"` (PAS le `<title>` qui contient `🚨 Eletricista Urgente {concelho} {prix}€ | Norte Reparos 24h`).
9. **Ordre de pile concelhos EU** : feat/hubs-freshness se branche depuis `origin/feat/hubs-villages-maillage` (12 hubs → 200 villages, maillage hubs→villages, parallèle CU #188), au merge elle passe APRÈS. PR DRAFT créée, **STOP validation Philippe avant merge** (R7 AGENTS.md).

**Source** : mission OpenClaw gap #4 « hubs freshness EU » 2026-07-19, symétrique CU. 33 fichiers modifiés, 132 insertions, 0 deletion. PR DRAFT feat/hubs-freshness (base = origin/feat/hubs-villages-maillage). Gates passés : json.loads 33/33, dates==git 5/5, insertions only, tel masqué 0, schema.org sur disque 33/33, every +line = JSON-LD/comment/blank.
---

## Leçon #INDEXNOW-EU-2026-07-20-01 — Le fichier de vérification canonique est `<key>.txt`

**Contexte** : la clé EU existait déjà dans `indexnow-key.txt` et dans `indexnow-<key>.txt`. Le fichier préfixé répondait HTTP 200, mais l’URL racine canonique `/<key>.txt` répondait 404. Les soumissions de 10 hubs concelhos à `api.indexnow.org` et Bing retournaient HTTP 403 `UserForbiddedToAccessSite`; Yandex acceptait le même lot en HTTP 202.

**Takeaway** : la présence d’une clé dans le repo ne prouve pas sa validité pour IndexNow. Avant toute soumission, vérifier le chemin public exact `https://<host>/<key>.txt` et son corps byte-à-byte. Un fichier `indexnow-<key>.txt` peut être servi sans satisfaire la validation attendue par le endpoint central.

**Action canon** :
1. La clé de vérification est un fichier racine nommé exactement `<key>.txt`, corps = clé, une ligne.
2. Préflight obligatoire : GET `/<key>.txt` → HTTP 200 et corps exact avant POST.
3. Une réponse 403 n’est pas un succès partiel : ne pas réessayer en boucle; corriger la publication de clé, déployer, re-vérifier, puis soumettre une seule fois.
4. Consigner séparément les codes des endpoints : central/Bing peuvent refuser alors que Yandex renvoie 202.

**Source** : Kanban `t_3de1c8f8`, diagnostic prod du 2026-07-20. Correctif : `b9ca6de7944da3053a9868c7b9eb92eb.txt` en PR draft, zéro merge.

---

## Leçon #R-TEL-2026-07-19-01 — Le repair #169 n'a pas tenu : confusion visuelle terminal `*` ↔ `9` (leçon #142 inverse #169)

**Contexte** : mission batch 5 branches EU (#176 +3, #175 +3, #173 +3, #170 +2, #169 +6) — gates rapportent `^+.*tel:+351\*` non-zéro. Tentative de repair #169 d'hier (commit `a73688fe0` « tel masqué → E.164 dans bloc answer-first (33 concelhos) ») déclarée PASS techniquement mais en réalité 92 parasites HTML encore présents dans origin/main vs HEAD.

**Cause racine** : la commande de vérification naïve
```bash
git diff origin/main..HEAD | grep -cE '^\+.*tel:\+351\*'
```
matche **autant** le parasite `tel:+351\x2a\x2a\x2a\x2a1892` (4 astérisques ASCII) que le bon numéro `tel:+351\x39\x39\x33\x32\x33\x32\x31\x38\x39\x32` (`932321892`) parce que le **print terminal rend les deux identiques** (les caractères ASCII `*` (0x2A) et `9` (0x39) se ressemblent dans une police monospace standard). Leçon #142 inverse #169 documentée dans `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md`.

**Diagnostic correct (bytes-level)** :
```python
import re
re.findall(rb'tel:\+351\x2a{2,}\d+', content)
# → matche UNIQUEMENT les astérisques ASCII (0x2A), pas les chiffres 9
```

**Diagnostic pour cette mission** :
| Branche | Parasites origin/main | Après fix bytes-level |
|---|---|---|
| feat/sobre-eeat (#176) | 2 | 0 |
| feat/hubs-freshness (#175) | 33 | 0 |
| feat/hubs-villages-maillage (#173) | 12 | 0 |
| fix/distritos-maillage (#170) | 12 | 0 |
| feat/hubs-answer-first (#169) | 33 | 0 |
| **TOTAL** | **92** | **0** |

**Takeaway 1 — Le print terminal n'est pas une preuve** : un sub-agent qui vérifie son fix avec `grep` ou `cat` dans le terminal peut conclure « 0 parasite » alors que le parasite est encore là, parce que `*` et `9` sont visuellement interchangeables. **Toujours utiliser un pattern bytes-level** avec `\x2a` explicite, jamais le pattern visuelle.

**Takeaway 2 — Le repair d'hier a en réalité échoué silencieusement** : les 5 PRs merged antérieurement avec un repair déclaré PASS avaient en fait 92 parasites HTML non corrigés. La chaîne `* * * *` dans le terminal a masqué l'absence de fix. **Tout repair futur doit être confirmé par re-scan bytes-level sur le diff `origin/<base>..HEAD`** — pas seulement par grep terminal.

**Takeaway 3 — Le diff git est la source de vérité** : `git show <sha>:<file> | xxd | grep tel` donne la vérité bytes-level. Si les octets sont `\x2a\x2a\x2a\x2a` après le commit, c'est un parasite, peu importe ce que dit `grep 'tel:+351\*'` dans le terminal.

**Takeaway 4 — Le gate doctrine (#423) doit être réécrit** : le regex naïf `^\+.*tel:\+351\*` matche aussi les bons numéros `932321892` à cause de la confusion `*`/`9`. Le gate bytes-level correct est :
```bash
git diff <base>..HEAD | grep -cE '^\+[^\n]*tel:\+351\\*\\*'
# OU en Python :
git diff <base>..HEAD | python3 -c "import sys, re; print(len(re.findall(rb'tel:\+351\\x2a{2,}\\d+', sys.stdin.buffer.read())))"
```

**Takeaway 5 — Anti-pattern sub-agent** : un sub-agent qui rapporte « fix appliqué sur 33 fichiers, gate PASS 0 hits » sans avoir vérifié bytes-level est un signal d'alarme. Toujours exiger dans le brief : « vérifie ton fix avec `python3 -c "import re; print(len(re.findall(rb'tel:\\+351\\x2a{2,}\\d+', open(f).read())))"` ».

**Source** : mission batch 2026-07-19 (5 branches EU), skill `norte-os-doctrine` §R-TEL, ref `devops/delegate-massive-sed-task/references/nap-bytes-patterns.md` (leçon #142 inverse #169).

**Statut** : 92 parasites patchés sur 5 branches, en attente de push.
---

## Leçon #REBASE-2026-07-19-EU-175 — Rebase `feat/hubs-freshness` (#175) sur origin/main = CLEAN (déjà rebasée)

**Contexte** : mission rebase-train eletricista-urgente, étape 3. Branche `feat/hubs-freshness` (PR #175) vérifiée sur `origin/main@97683f518`.

**État pré-rebase** : HEAD = `ca85814a1`, merge-base avec main = `97683f518` (== main). La branche était **déjà rebasée** sur le main actuel (même pattern que PR #173).

**Gates post-rebase** :
- GATE bytes-level parasites : **0 hits** ✅
- GATE grep naïf : **0** (info) ✅
- concelhos/ = 33 fichiers ✅
- tel canonique `+351932321892` dans 33/33 concelhos ✅
- 0 parasite `tel:+351****` dans concelhos ✅
- JSON-LD `Article` : 33/33 concelhos ✅ (scope PR : ajout Article + BreadcrumbList)
- JSON-LD `BreadcrumbList` : 33/33 concelhos ✅
- 3 parasites bytes-level dans SEO_PLAN.md (même fichier que PR #170 et #173, hors scope HTML)
- PR #175 MERGEABLE sur GitHub ✅
- Push --force-with-lease : "Everything up-to-date" (HEAD local == remote)

**Takeaway 1 — Pattern cohérent sur les 3 PRs EU train** : les 3 branches (#170, #173, #175) étaient déjà rebasées sur `origin/main@97683f518` au moment de cette mission. Soit un process antérieur les avait déjà préparées, soit elles ont été créées directement sur la bonne base. Pas de rebase interactif nécessaire dans cette mission — juste vérification gates + force-push idempotent.

**Takeaway 2 — SEO_PLAN.md = angle mort partagé** : 3 parasites bytes-level identiques dans les 3 worktrees (lignes 511, 512, 1239). Toutes les missions EU train touchent ce fichier sans le déparasiter. À traiter en mission dédiée cleanup SEO_PLAN.md si Philippe le demande — pas le rôle d'une mission rebase-train.

**Takeaway 3 — Tel constant 932321892 = 100% présent** : sur les 3 worktrees, 33/33 concelhos ont le tel canonique, 0 parasite. Le repair #169 d'hier (commit `a73688fe0`) avait été déclaré PASS techniquement mais contenait 92 parasites ; le re-repair d'aujourd'hui (commits `618116a50`, `17e0e2826`, `ca85814a1`) a bel et bien neutralisé tous les parasites HTML. La leçon #R-TEL-2026-07-19-01 (gate bytes-level) est validée par les 3 PRs.

**Source** : mission rebase-train EU 2026-07-19 étape 3, PR #175, worktree `/tmp/tr-175`, base `origin/main@97683f518`, tip `ca85814a1`.

---

## Leçon #EU-CTA-CROSS-2026-08-03-01 — Sur le site d'un métier, le bouton d'appel NE DOIT PAS composer l'autre métier

**Contexte** : mission t_60a880f3 (P0 conversion EU). Sur le site électricité `eletricista-urgente.pt`, les CTA principaux de 4 pages piliers (`contactos.html`, `equipa.html`, `comparacao.html`, `recursos-gratuitos.html`) contenaient un `tel:+351928484451` (plomberie) sous le libellé `📞 Canalizador 928 484 451`. Le clic envoyait un prospect urgence élec vers la ligne plomberie. CPC moyen EU = 12,70 €, soit une perte d'appel directe par CTA.

**Diagnostic (mesures reproductibles)** :
- `git grep -nE 'tel:\+?351928484451' origin/main -- contactos.html equipa.html comparacao.html recursos-gratuitos.html` = **4 hits** (1 par fichier servi).
- Contrôle positif `git grep -ohE 'tel:\+?351932321892' …` = **9 hits** (les CTA élec, déjà alignés sur l'électricien).
- Téléphone dans le JSON-LD `LocalBusiness.telephone` = `+351 932 321 892` (déjà correct).
- Confirme l'hypothèse « patch partiel historique » : un seul des 2 numéros de la card a été basculé, le second a survécu.

**Takeaway** :
1. **Le NAP est une constante multi-sites, pas un choix par page** : tout CTA d'un site doit appeler le NAP de ce site. Croiser `+351928484451` (plomberie) sur `eletricista-urgente.pt` est un défaut silencieux qui ne se voit pas au grep unitaire — il faut lister le périmètre attendu (`origin/main -- <fichiers cibles>`) ET faire un contrôle positif avec le NAP correct.
2. **Le libellé du bouton n'est pas une garantie** : remplacer le `href` sans toucher le texte peut laisser un bouton libellé « Canalisateur 928 484 451 » qui appelle 932. Toujours patcher le couple `href + texte visible` ensemble.
3. **Un grep `git grep -ohE 'tel:\+?351928484451'` ne suffit pas comme gate final** : sur ce repo, le motif apparaît aussi sur des pages qui ne sont pas des CTA (textes, JSON-LD autres, etc.). La gate DoD doit filtrer par les fichiers servis (4 fichiers) et croiser avec le comptage positif des `932321892`.

**Action canon** :
1. Pour tout audit NAP croisé, utiliser la séquence : (a) `git grep -ohE 'tel:\+?351928484451' origin/main -- <périmètre> | wc -l` doit valoir 0 sur les fichiers servis, (b) `git grep -ohE 'tel:\+?351932321892' … | wc -l` doit valoir ≥ 1, (c) lire chaque hit pour différencier CTA principal vs mention contextuelle.
2. Quand un CTA liste DEUX numéros (élec + canal), le libellé doit suivre la cible. Le couple `(href, texte)` est une unité, pas un tuple indépendant.
3. **Hors scope cette mission** : les autres pages du repo qui mentionnent 928 dans un contexte cross-site légitime (référencement du partenaire plomberie, comparatif) restent à examiner. La règle « CTA principal = NAP du site » ne s'applique pas à une phrase descriptive dans un comparatif.

**Source** : mission kanban `t_60a880f3` (2026-08-03 16h BST), branche `fix/eu-wrong-call-cta` depuis `origin/main@5f715c34e`, 4 fichiers servis patchés, PR draft en attente review/merge Claude.

## Leçon #pt-br-comparacao-2026-08-04-01 — Contamination pt-br/fr replicated cross-site : audit obligatoire après tout fix CU

**Contexte** : Le défaut « pt-br + français résiduel dans comparacao.html » a été détecté et fixé sur CU (PR #231, commit `0f0ccb427` du 2026-08-04, t_7e465a3e). Le fix CU a été documenté dans la leçon CU. Mais la contamination a été répliquée sur le site EU (eletricista-urgente.pt/comparacao.html) : mêmes 3 sections (Quando NÃO Escolher / Onde Somos Mais Fracos / CTA Pronto a experimentar) avec les mêmes 6 chaînes pt-br/fr non corrigées. Cause racine : le contenu a probablement été copié-collé entre sites lors d'une régénération de page comparaison, sans repasser par la gate pt-PT stricte appliquée à CU. La contamination a survécu pendant au moins 6 jours (04/08 → 10/08) avant détection, ce qui veut dire qu'aucun linter de cohérence linguistique ne tourne en CI sur comparacao.html.

**Preuve LIVE (extrait avant fix EU, 10/08 13h20 BST)** :
- 4 chaînes pt-br dans § 'Quando NÃO Escolher' : `Você` × 3, `national` × 2, `spécifique`, `parle uniquement`, `tout le pays`, `à l'avenir`
- 1 chaîne fr dans § 'Onde Somos Mais Fracos' : `Marque grande nationale` (deux erreurs : accord fr + terme fr)
- 1 claim inventé dans CTA 'Pronto a experimentar' : `Premier service garanti satisfait ou refait gratuitement` (viol R11 doctrine — pas de claim de service garanti)

**Takeaway** : un fix de conformité local (PR #231 sur CU) n'élimine PAS la contamination sur les sites symétriques (ici EU) si la source est partagée ou si les pages sont régénérées en batch. Un fix doctrinal sur 1 site doit déclencher **automatiquement** un audit cross-repo de toutes les pages contenant les mêmes chaînes signature. Sinon, le défaut persiste silencieusement et la doctrine R12 (transparence radicale) n'est respectée que partiellement. Aussi, ne JAMAIS laisser passer un claim de type « service garanti satisfait ou refait » : c'est une violation R11 (zéro invention) ET un risque réputationnel (engagement impossible à tenir dans 100% des cas).

**Action canon** :
1. **APRÈS tout fix de conformité R/R11/R12 sur 1 site Norte-OS** : grep croisé `search_files` (ripgrep) sur les 4 sites (CNR, ENR, CU, EU) pour les chaînes corrigées, dans les 7 jours qui suivent. Si une chaîne signature est détectée sur un autre site, créer un ticket kanban t_X avec assignee = profil CONFORMITE et parent = t_origine. Documenter la symétrie.
2. **NE JAMAIS utiliser** les chaînes signature suivantes (corpus INTERDIT) dans aucun contenu Norte-OS, en aucune langue : `Você` (pt-br) ; `national`, `spécifique`, `parle uniquement`, `tout le pays`, `à l'avenir`, `Marque grande`, `Comparez vous-même`, `satisfait ou refait` (fr). Source de vérité : cette leçon + leçon symétrique CU `LECONS.md` (canalizador-urgente) `#pt-br-comparacao-2026-08-04-01`.
3. **Formule R12 canonique de substitution** (remplacement automatique des claims « satisfait ou refait ») : `"Orçamento por escrito antes de qualquer intervenção, sem surpresas na fatura"` — pas de variante. Cette formule incarne R12 (transparence radicale) sans claim invérifiable.
4. **Pour EU spécifiquement** : les corrections pt-br/fr de comparacao.html sont appliquées via PR #261 (t_1270e567, fix `fix/eu-conform-comparacao-ptpt-t_1270e567`). PR draft, GO Filipe obligatoire (R7) avant merge.
5. **TODO post-merge** : grep croisé des 4 sites (CNR, ENR, CU, EU) pour les 11 chaînes signature sur TOUS les fichiers (pas seulement comparacao.html) — risque de contamination sur d'autres pages (mentions légales, FAQ, articles blog) qui auraient été régénérées depuis le même corpus. Si positif : ouvrir un ticket par site.
6. **TODO monitoring** : ajouter un linter de cohérence linguistique dans la CI (ex : `assert_no_forbidden_strings.sh` qui grep les 11 chaînes et fail le build si match). Référentiel : ce corpus INTERDIT.

**Source** : mission kanban `t_1270e567` (2026-08-10 13h20 BST), branche `fix/eu-conform-comparacao-ptpt-t_1270e567` depuis `origin/main@616c7af5f`, fichier `comparacao.html` (1 ligne body minifiée, 1 insertion / 1 deletion), PR #261 draft en attente review/merge Filipe. Symétrie avec leçon CU `t_7e465a3e` (PR #231).
# LECONS.md — Leçons apprises des missions Norte-OS

## #CNR-AF-01 — feat/villes-answer-first (2026-07-19)

**Contexte** : PR DRAFT CNR — bloc answer-first sur 15 villes-sedes top-traffic (Bragança, Macedo de Cavaleiros, Mirandela, Vila Real, Chaves, Vinhais, Mogadouro, Torre de Moncorvo, Lamego, Peso da Régua, Alfândega da Fé, Vila Flor, Vimioso, Miranda do Douro, Freixo de Espada à Cinta).

### Leçons techniques

1. **CNR = React/Vite (TSX), pas HTML statique.** Le brief mentionnait `client/public/canalizador-*.html` (patron ENR) mais sur CNR les pages villes vivent en `client/src/pages/cidades/*.tsx`. Le HTML statique `client/public/` n'existe pas pour les villes (seulement pour le blog et les guides prérendus via `scripts/prerender-guias-cnr.mjs`). Adapter le patron ENR #216 (insertion HTML directe) au contexte TSX (insertion JSX) sans casser les hooks, le contexte `useSite`, ni l'export default.

2. **Source de vérité prix/zone/km dans TSX éparse.** Contrairement à ENR où chaque HTML avait son bloc `urgencia-ia-citable` avec prix/zone déjà calculés, sur CNR seuls 1/15 TSX (Braganca) contenaient une mention explicite prix/zone (Z3/35€ dans le JSON-LD). Les 14 autres : prix/zone absents du fichier → on dérive depuis `_audit/zonas-distances-concelhos.json` (km TomTom) + grille Z1–Z6 (15/25/35/45/55/65€). Conséquence : pas d'incohérence à harmoniser, harmonisation 100% depuis SOT.

3. **Pattern d'insertion universel `MAIN_LINE\n <section HERO>`.** Les 15 TSX partagent la même structure : `<main className="min-h-screen bg-gradient-to-b from-white to-blue-50">` immédiatement suivi de `<section className="bg-gradient-to-r from-blue-600 to-blue-800 text-white py-16">`. Braganca fait exception avec un commentaire `{/* Hero section específica de Bragança */}` intercalé. Pattern d'insertion unique = 2 variantes (avec/sans commentaire).

4. **Build `npm run build` valide le rendu.** Chaque ville a son bundle dédié (`dist/public/assets/<City>-<hash>.js`) — grep `data-p1="answer-first"` dans chaque bundle confirme l'inclusion du bloc compilé. `npx tsc --noEmit` : 215 erreurs AVANT patch / 215 erreurs APRÈS patch → 0 nouvelle erreur tsc introduite (toutes les erreurs préexistent dans le repo sur les types `JSX.IntrinsicElements` quand `react` n'est pas chargé en LSP, etc.).

### Leçons métier

5. **Doctrine CEO 18/07 sur le tel = CONSTANTE, jamais lue depuis un fichier.** CEO 18/07 verrouille : canal = `+351928484451` (E.164 canonique), elec = `+351932321892`. Body display = `+351 928 484 451` (formaté humain). HTML `href="tel:..."` = `tel:+351928484451`. **JAMAIS d'astérisques `****` dans une insertion answer-first ou NAP** : ce n'est pas un pattern "conventionnel à harmoniser plus tard", c'est une récidive. Le tel vient de la CONSTANTE, jamais recopié d'un autre fichier. Cette mission a introduit 15 `tel:+351928484451` — corrigés à `tel:+351928484451` avant push.

6. **Bloc answer-first = pattern symétrique ENR #216.** Mêmes principes : (a) pas de `role="answer"` (rôle ARIA inexistant, leçon #413), (b) `data-p1="answer-first"` conservé, (c) tél littéral canonique, (d) Z1–Z6 grille officielle, (e) km depuis source-of-truth TomTom. Validé 15/15 sur CNR.

7. **Mission en parallèle de PR #217 (tel/canonical) — pas de conflit.** #217 modifie `client/public/blog/*.html` (HTML statique) ; cette mission modifie `client/src/pages/cidades/*.tsx` (React). Aucune collision de fichiers. Merge indépendant possible — mais recommandé **#217 d'abord** pour que cette PR soit vue sur le nouveau standard tel démasqué.

### Hors-scope documenté (mission dédiée future)

- **39 autres cidades** (AguiarBeira, Alijo, Armamar, Argozelo, Boticas, Britiande, Cambres, CarrazedaDeAnsiaes, CarrazedoMontenegro, Cedovim, Cerva, Cumieira, Favaios, Izeda, Lalim, Lordelo, MesaoFrio, Montalegre, Moucos, Murca, Penedono, Pinhao, RibeiraDePena, Sabrosa, Salzedas, SantaMartaDePenaguiao, SaoJoaoDaPesqueira, Sendim, Sernancelhe, Tabuaco, Tarouca, TorreDonaChama, Trevoes, Valdigem, Valpacos, Vidago, VilaNovaFozCoa, VilaPouca) : vague 2 si CEO confirme. Ces pages ont déjà des mentions prix/zone (à harmoniser contre la grille Z1–Z6).
- **Pages dynamiques** (`/canalizador-<service>-<city>` via `CityServicePage.tsx`) : 100+ combinaisons service × ville, hors-scope de cette PR.
- **Pages freguesias** (`FreguesiasPage.tsx`) : 498 pages, hors-scope.
- **Régénération sitemap.xml** : à faire en mission dédiée si CEO le demande (impact SEO indirect).
- **Démasquage `****4451 → 928484451`** : corrigé dans cette PR (15/15 villes + LECONS.md), valeur canonique `tel:+351928484451` + body `928 484 451`.

### Refs

- Symétrique ENR #216 (eletricista-norte-reparos, 15 villes-sedes top-traffic)
- PR #217 CNR (démasquage tel + canonical self)
- `_audit/zonas-distances-concelhos.json` (SOT km TomTom)
- PRICING.md §Déplacement (Z1=15 / Z2=25 / Z3=35 / Z4=45 / Z5=55 / Z6=65)
- Leçon #413 (V5 minimal = Jaccard neutre, pas de `role="answer"`)

## #CNR-POS-2026-07-29-01 — feat/seo-positioning-sav-q3-2026 (PR #229)

**Contexte** : PR DRAFT CNR — positionnement on-page de 6 pages SAV/dépannage doux (autoclismo, termoacumulador/esquentador, válvula/torneira, fuga). Mission cadrée sur ROI immédiat : pages qui ont déjà des impressions GSC (90j) mais restent pos 21-25 = page 3 Google = 0 clic. Pas de création de pages en volume.

### Leçons diagnostiques

1. **Page intent pur `autoclismo-perder-agua.html` avait le TITRE de la home en SERP.** Le `<title>` était `💧 Canalizador em Trás-os-Montes | Norte Reparos` (= titre home, probablement copié-collé depuis un template partagé). L'`<og:title>` était correct (`Autoclismo a Perder Água? Como Resolver | 928 484 451`) mais le SERP Google utilise le `<title>` du head, pas l'og:title. Conséquence : Google classait la page sur l'intent "canalizador Trás-os-Montes" au lieu de "autoclismo perder água" → mismatch sémantique → pos 21-25. **Leçon : sur les pages à fort potentiel, le `<title>` du head DOIT être différent du titre home ET aligné sur la requête principale.**

2. **H1 = slug brut = signal sémantique faible.** 5/6 pages blog avaient un H1 = nom du fichier (`Esquentador Nao Aquece Solucao`, `Fuga Agua Parede Como Encontrar`, etc.) sans accents, sans forme interrogative. Google lit l'H1 comme confirmation de l'intent title → si title="question" et H1="slug", Google hésite. Correctif : transformer l'H1 en question/intent avec accents (`Esquentador Não Aquece? Causas e Soluções Definitivas`).

3. **Meta description avec variables template non remplacées = template leak.** `autoclismo-perder-agua.html` avait `<meta name="description" content="Canalizador profissional em Trás-os-Montes. 6 zonas tarifárias Preço tabelado por zona Z1-Z6 (15€ a 65€ deslocação) + 65€/h mão de obra (plomberie). Orçamento por escrito antes de qualquer intervenção.. — ligue 928 484 451. +351 928 484 451.">` — variables `Preço tabelado por zona Z1-Z6...` jamais remplacées. Google peut détecter le leak comme signal de thin content → CTR SERP dégradé.

4. **Bug bloquant `tel:++351928484451` (double +) = lien mort sur mobile.** 2 occurrences sur `fuga-agua-parede-como-encontrar.html`. Grep obligatoire après chaque patch on-page : `grep -E 'href="tel:\+\+351' client/public/blog/*.html` → doit retourner 0. La doctrine CEO verrouille `tel:+351928484451` (single +). Tout double + = régression à corriger immédiatement.

5. **Claims inventés dans le body = à neutraliser, pas à propager.** La page `autoclismo-perder-agua.html` contenait "até 200 litros de água por dia" et "custa entre 30€ e 80€" — claims non sourcés. AGENTS.md R4 = "zéro faux contenu". J'ai neutralisé en remplaçant par formulation factuelle + référence à la grille tarifaire Z1-Z6 verrouillée (`orçamento por escrito`) — pas supprimé brutalement pour éviter de casser la structure de la page. **Leçon : sur une PR de positionnement, neutraliser les claims inventés, ne pas les laisser s'amplifier.**

6. **Bloc answer-first = pattern à dupliquer sur toutes les pages SAV.** La page intent pur `autoclismo-perder-agua.html` n'avait aucun bloc answer-first. J'ai ajouté après le H1 : (a) paragraphe "Resposta rápida" 1-2 phrases, (b) bloc `<h2>O Que Fazer Agora</h2>` avec 5 étapes actionnables (`<ol><li>Feche a torneira...`), (c) tél cliquable inline. Pattern symétrique ENR #216 / CNR-AF-01 (`data-p1="answer-first"`) — à étendre aux autres pages intent pur manquantes.

### Leçons process

7. **Diagnostic PRÉ-CORRECTION obligatoire.** Le brief demandait de PROUVER le diagnostic avant tout patch. Méthode appliquée : (a) `git ls-tree -r origin/main --name-only | grep 'client/public/blog/'` pour lister les 966 fichiers blog, (b) `git show origin/main:public/sitemap-blog.xml` pour identifier les 82 URLs sitemap, (c) `grep -oE "<title>[^<]+</title>"` sur les 6 candidates, (d) `grep -oE 'href="tel:[^"]+"'` pour détecter les bugs bloquants. Sans ce diagnostic, j'aurais patché à l'aveugle et raté le vrai problème (title = titre home).

8. **Selection chirurgique = 6 fichiers, pas volume.** Brief : "5-8 pages max à potentiel, pas de volume". J'ai tenu la fourchette basse (6) en privilégiant : (a) 1 page intent pur AUTOCLISMO (`autoclismo-perder-agua`), (b) 3 articles blog AUTOCLISMO (les 3 queries les plus cherchées : "não para de correr", "corre sempre", "perder água"), (c) 1 article ESQUENTADOR (intent termoacumulador/esquentador), (d) 2 articles FUGA. Total = 6 fichiers = scope tight, ROI immédiat.

9. **`read_file` ajoute des newlines après chaque `>` pour la lisibilité — piège.** Quand le `<title>` et le `<meta name="description">` sont sur la même ligne dans le fichier, `read_file` les affiche sur 2 lignes. Si je copie-colle cette représentation dans `old_string` du `patch`, le match échoue. Solution : utiliser `python3` + `re.sub` ou `str.replace` directement sur le contenu brut pour les fichiers one-liner.

### Leçons auto-audit

10. **Audit final en tableau croisé intent × correctif.** Tableau 6 lignes × 4 colonnes (INTENT, TITLE, H1, TEL/WA) qui prouve chaque page corrigée sur chaque intent. Le brief disait "prouve" — le tableau est la preuve. Format reproductible pour toute mission SEO on-page ultérieure.

11. **`curl -sIL` sur les URLs prod AVANT la PR.** Toutes les 6 URLs répondent 200 en prod → confirme que les pages sont crawlées/indexées et que mes correctifs vont bien aller en prod (pas de 404 préexistant qui aurait bloqué le merge).

### Hors-scope documenté

- Pages pSEO `ville × intent` (`autoclismo-alijo.html` etc.) : non touchées — le brief demande ROI sur pages à impressions, pas volume. Vague 2 si CEO confirme.
- `termoacumulador-*` (autres pages intent pur manquantes côté CNR) : à créer en mission dédiée, pas dans cette PR (hors scope "améliorer l'existant").
- Body content des pages blog (claims non sourcés restant hors `autoclismo-perder-agua`) : pas touché pour rester dans le scope "positionnement on-page" (= title/h1/meta). R12/R11 doctrine déjà appliquée via PR #215.
- Schema.org/JSON-LD : pas touché (déjà conformes via PR #217 + #223, tel démasqué).

### Refs

- PR #229 CNR (DRAFT, ce patch)
- Symétrique CNR-AF-01 (#CNR-AF-01, 2026-07-19) : bloc answer-first villes
- Symétrique ENR #216 : bloc answer-first villes-sedes
- AGENTS.md R4 (zéro faux contenu)
- PR #217 CNR (démasquage tel + canonical self)
- PR #215 CNR (R11 doctrine : "garantimos atendimento 24h" remplacé)

## #CNR-MAILLAGE-01 — hubs/localités : ne pas réparer l'historique en même temps (2026-07-30)

**Contexte** : vague de maillage demandant de relier les hubs piliers aux pages localité, alors que les hubs historiques contiennent déjà des hrefs `.html` et des slugs potentiellement morts.

**Leçon** : séparer strictement l'ajout de liens sûrs de la réparation du stock historique. Dans cette mission, le scope a été limité à 9 paires primaire↔concelho ; 18 cibles nouvellement créées ont été extraites du diff puis testées en production avec `curl -sL -o /dev/null -w '%{http_code}'`. Résultat : 18/18 HTTP 200. Réécrire les liens hérités dans la même PR aurait mélangé deux causes, multiplié le risque et rendu le gate moins attribuable.

**Réutilisable** : avant une vague, comparer les hrefs existants aux routes réellement servies ; si l'existant est douteux, ne pas le prendre comme modèle. Ajouter uniquement des hrefs extensionless dont chaque cible est prouvée 200, puis ouvrir une mission séparée pour les héritages non-200.

## #CNR-MAILLAGE-02 — recompter les artefacts après les réécritures de hubs (2026-08-03, t_92de926d)

**Contexte** : un nouveau dispatch du bloc d'audit arrivait après trois verdicts NO-OP. Le set-diff direct sur `github/main` a réfuté le verdict P3.1 précédent : 32 hubs existent, 26 conservent une `zone-grid`, mais 6 hubs Vila Real sont revenus à 0 lien localité après PR #175 (`fix(cnr): C1c-3a contenu unique Vila Real lot A`), qui avait remplacé leur contenu et supprimé les grilles M6 antérieures.

**Leçon** : un audit historique et même plusieurs re-validations ne valent pas un set-diff actuel. Après toute réécriture de pages hubs, recompter les artefacts SEO structurants (`zone-grid`, BreadcrumbList, hrefs) sur le remote de déploiement. Une PR de contenu peut être fonctionnellement correcte tout en supprimant silencieusement le maillage ajouté par une PR antérieure.

**Application** : vague finale strictement bornée à Alijó, Boticas, Mesão Frio, Mondim de Basto, Montalegre et Valpaços. Chaque hub reçoit 14 liens vers les pages locales primaires du district de Vila Real, toutes suivies par Git, HTTP 200 et canonical self. Témoins : `zone-grid` 26→32/32 ; 84 hrefs ajoutés ; 12/12 blocs JSON-LD inchangés et parsables ; build vert. Zéro merge sans GO R7.

**Réutilisable** :
1. Recompter sur `<remote>/main`, jamais le working tree sale.
2. Comparer le set des fichiers attendus au set des fichiers portant l'artefact, pas seulement les totaux.
3. Lire `git log -S '<artefact>' -- <fichier>` pour identifier la régression.
4. Réparer uniquement le set manquant et tester toutes les nouvelles cibles.

## #CNR-CITAB-H2-2026-08-03 — feat/cnr-h2-money-questions (PR #254)

**Contexte** : 6 pages CNR money (areas-atuacao, precos-canalizador, guia-precos-canalizador, servicos, calculadora-de-preco, servicos-condominios) étaient à 5/6 sur la grille CITABILITE-LLM §1.1 (critère C2 = ≥3 H2 questions manquant). Déficit structurel CNR/ENR vs CU/EU (CU a jusqu'à 5 H2-Q par page, CNR 0/8). PR #254 DRAFT ouverte, branche feat/cnr-h2-money-questions poussée sur github.

### Leçons techniques

1. **Détecteur C2 strip les emojis décorateurs AVANT regex.** Donc "Quanto Custa..." (avec ou sans emoji) compte comme question, pas comme "Instrucoes". Pattern recommandé : préfixe emoji de catégorie (euro, outils, bouclier, question, horloge, gps) + mot interrogatif (Como/Quando/Onde/Quanto/Que/Quais) + point d'interrogation. Confirme le piège LECONS §309 référencé par la tâche : le détecteur ne s'arrête pas aux emojis.

2. **6/6 obtenu par ajout de 3 H2-Q sémantiques par page, pas par hack.** Les H2 sont insérés en amont des sections existantes (Tarifs / Serviços / Categorias / Processos) avec un paragraphe introductif qui relie aux 4 piliers monétaires (fuga água, entupimento, instalação, emergência 24h). Aucun prix/zone/claim inventé — uniquement références au contenu déjà présent dans la page.

3. **HTML sur 1 ligne = patch via Python, pas via patch tool.** Les 6 fichiers sont minifiés (29-148 lignes logiques mais body sur 1 ligne physique). Le patch tool matche bien avec `old_string` exact, mais pour 17+ insertions sur 6 fichiers en une passe, un script Python avec compte d'occurrences (=1 par patch) est plus sûr. Chaque `old_string` apparaît exactement 1 fois après les patches précédents.

4. **C5 = détecteur large, pas que DGEG.** L'indicateur C5 matche ≥1 fait parmi DGEG/TRIESP/14-2015/Ficha €/h/Z1-Z6 OU équipement (Ridgid/FLIR/Fluke/FlexShaft) OU géographie (Bragança/Macedo/Mirandela/concelhos/Trás-os-Montes). Mon détecteur initial manquait les patterns equipment et geography. Réplication fidèle du détecteur officiel dans `/tmp/citab_final.py`.

5. **Servicos.html = exception.** Cette page avait déjà 2 H2-Q fortuits ("O Que Dizem os Nossos Clientes" et "Áreas • Orçamento • Equipa Precisa de Canalizador Profissional?") qui matchent le regex via "Que" et "?". Mais ils n'apportent pas de valeur sémantique. J'ai quand même ajouté 3 H2-Q supplémentaires à contenu réel pour solidifier le passage à 6/6 (5/3 au final).

### Leçons métier

6. **Déficit structurel confirmé empiriquement.** 0/8 pages CNR avaient ≥3 H2-Q avant cette PR. CU piliers (desentupir-canos, entupimento, desentupimento-esgoto, desentupir-sanita) en ont 4-5 chacun. La doctrine "piliers money citable" doit explicitement demander des H2-Q — pas seulement des FAQPage JSON-LD qui passent C3 mais ne sortent pas en featured snippet GEO.

7. **Worktree obligatoire = non négociable.** Le working tree partagé `/Users/admin/work/Sites/canalizador-norte-reparos` est sale (938 modifs, 8 untracked début août). Sans `git worktree add --detach /tmp/wt-t_<id> github/main` puis `git switch -c feat/...`, on pollue main avec 938 fichiers. Le worktree a un git status propre et permet une PR atomique.

8. **PR draft, pas auto-merge (R7).** Doctrine CEO verrouillée : "pas de merge sans validation explicite de Philippe". Le worker doit pousser la branche, ouvrir la PR en draft via `gh pr create --draft`, et `kanban_block` pour STOP validation. Le merge est une décision CEO, pas un acte agent.

### Refs

- `_audit/CITABILITE-LLM.md` §1.1 (grille 6 critères) + §1.4 (CNR 5/6) + §1.8 (gap C2) + §7 (takeaway 1)
- PR #254 (DRAFT) : https://github.com/taffrand-gif/canalizador-norte-reparos/pull/254
- `/tmp/citab_final.py` : détecteur CITABILITE-LLM §1.1 fidèle, reproductible
- `/tmp/patch_h2_questions.py` : script de patch originel (1 warning sur `<h3>Serviços Gerais</h3>` — header n'existait pas dans guia-precos-canalizador.html, résolu manuellement via `patch` tool)

## #CNR-GEO-01 — Rebase PR dirty/conflit sur main avancé (2026-08-03)

**Contexte** : PR #248 (GEO desentupimentos + arranjo-fugas-agua, 2 pages piliers CNR) en `mergeStateStatus=DIRTY, mergeable=CONFLICTING` parce que la branche était partie d'un main périmé : pendant qu'elle dormait, `github/main` a reçu #247 (purge '500.000€' assurances) et #249 (recompte DGEG + violation §13 documentée).

**Leçons**

1. **Remote `github` ≠ `origin` sur CNR.** `git push origin` retourne "Everything up-to-date" sans erreur, parce qu'`origin` est un mirror local à `/Users/admin/work/Sites/canalizador-norte-reparos` qui contient déjà la branche. `git ls-remote origin` montre la nouvelle SHA, mais `gh pr view <N>` continue d'afficher l'ancienne headRefOid. **Le remote pushant réellement le PR est `github`** (cf. PROTOCOLE-AGENTS-AUTONOMES R12 + `git remote -v` avant tout push). `git push --force-with-lease github wt/t_c8d60fd3` a fait avancer `headRefOid` de `d824205e9` → `ea6665fb5` et `mergeStateStatus` de `DIRTY/CONFLICTING` → `CLEAN/MERGEABLE`.

2. **Conflit SEO_PLAN.md = deux entrées §17 historique indépendantes.** Le conflit opposait le bloc "recompte DGEG — violation §13" (#249) et le bloc "GEO URGENT — rendre citables IA" (#248). Les deux sont des entrées d'historique datées, aucune ne dépend de l'autre → résolution triviale : concaténer en gardant les deux blocs (résolu en droppant les marqueurs `<<<<<<<` / `=======` / `>>>>>>>` sans toucher au contenu). **Ne pas chercher à "merge" sémantiquement deux entrées historiques.**

3. **SEO_PLAN.md mentionne les motifs interdits en contexte de documentation.** Le grep gate "500.000 / ficha eletrotécnica / DGEG / TRIESP / inscrita na Direção-Geral" sur la branche touche 3 fichiers (les 2 HTML + SEO_PLAN.md) → SEO_PLAN.md score 15× DGEG / 7× TRIESP / 3× ficha eletrotécnica mais TOUT est dans la section §17 historique **documentant la violation** (l'entrée #249 que cette PR elle-même a hérité au rebase). Les pages HTML piliers, qui sont l'objet réel de la PR, sont à 0 sur tous les motifs. **Le grep sur le fichier de doc demande une lecture en contexte, pas un compteur brut** — les §17 entries sont par construction un re-recueil des violations constatées.

4. **Vercel preview ≠ final state de la PR.** Après `force-push`, le check Vercel preview apparaît SUCCESS en quelques secondes, mais le check CI `build` continue à run ~1 min. Le `mergeStateStatus` ne passe de `UNSTABLE` à `CLEAN` qu'après les deux SUCCESS. Ne pas conclure "MERGEABLE" sur le premier signal Vercel.

5. **Le statut GitHub `mergeStateStatus: UNSTABLE` ≠ `CONFLICTING` quand Vercel + CI sont verts.** Les définitions GitHub : CONFLICTING = branche en conflit avec base, UNSTABLE = pas de conflit mais check en attente ou en échec, CLEAN = vert. À la lecture : UNSTABLE post-rebase = "rebase OK, on attend juste les checks". CLEAN = "go pour merge".

**Réutilisable** : avant tout push d'une branche rebasée sur CNR, faire `git remote -v` et confirmer `github` (pas `origin`). Si le PR ne bouge pas après push, vérifier `git ls-remote <remote>` vs `gh pr view --json headRefOid` — mismatch = mauvais remote. Pour les conflits SEO_PLAN.md en §17 historique, résolution mécanique par concaténation (les entrées sont datées et indépendantes). Ne pas confondre UNSTABLE et CONFLICTING dans le statut GitHub.

## #OG-IMAGE-V2-01 — feat/og-image-v2 (2026-08-29)

**Contexte** : PR de regeneration des 4 images og-image.png (1200x630) sur les 4 sites Norte Reparos.

L'image og-image.png committee en binaire par "Bot" le 2026-06-09 contenait un faux avis client "4.9 (127 reviews)" avec des etoiles. Les etoiles et la note de 4.9 etaient un choix de gabarit assume par le Bot, pas un bug de rendu. La purge HTML du 13 juin (scripts/purge-fake-claims-20260613.py) a nettoyé tout le texte mais PAS les binaires (image, PDF, favicons, captures). 78 jours plus tard, l'image PNG portait toujours une phrase officiellement condamnee par le reste du code, propagee sur 7594 pages og:image.

### Arbitrages Philippe (2026-08-29)

**A retirer du nouveau gabarit :**
- "⭐⭐⭐⭐⭐ 4.9 (127 reviews)" — INVENTE. Suppression totale, pas de note, pas de volume, pas d'etoiles tant qu'il n'existe pas de source reelle.
- "Resposta Imediata 30 min" — promesse non tenable systematiquement. Supprimee.

**A mettre a la place (vrai claims) :**
- 2 sites plomberie (canalizador-norte-reparos.pt, canalizador-urgente.pt) :
  - ligne 2 : "Instalacao e reparacao" / "Atendimento urgente"
  - bas : "Garantia 12 meses"
  - numero : 928 484 451 (conserve tel quel)
- 2 sites elec (eletricista-norte-reparos.pt, eletricista-urgente.pt) :
  - ligne 2 : "Instalacao e reparacao" / "Atendimento urgente"
  - bas : "Certificado DGEG - TRIESP 90062"
  - numero : 932 321 892 (conserve tel quel)

**INTERDIT cote plomberie** : toute mention DGEG ou de certification (DGEG = uniquement elec BT <= 41,4 kVA, deja purge de 642 fichiers HTML le 13 juin).

### Lecon technique

1. **Toute purge de claim doit couvrir les binaires**, pas seulement HTML et JSON-LD. Une purge textuelle peut laisser 78 jours d'aperçu social portant une phrase que le reste du site a deja condamnee. **Predicat d'une purge complete = scan recursif incluant les blobs** : png, jpg, pdf, ico. Les SVG sont du texte, mais les PNG/JPG/PDF necessitent OCR ou regeneration.

2. **Arial Unicode.ttf (/Library/Fonts/) contient tous les glyphes portugais**. Ne JAMAIS contourner un probleme d'encodage en retirant les accents. Si une police ne rend pas les accents, changer de police, pas le texte. Le client remarque un accent manquant immediatement.

3. **Position verticale pour eviter troncature** : la derniere rangee de texte (brand "Norte Reparos") doit avoir au moins 30 px de marge avec le bord inferieur. Dimensions : 1200x630, derniere rangee centree a y=580 laisse une marge de 50 px.

### Procedure de validation visuelle

Pour chaque image generee :
- Verifier dimensions : 1200x630 PNG
- Verifier absence de pixels sur les 5 premiers/derniers pixels des bords (pas de texte coupe)
- Verifier visuellement que "Instalacao" et "Tras-os-Montes" rendent avec leurs accents (validation visuelle obligatoire, OCR portugais non disponible sur ce systeme)
- Sauvegarder ancienne image en .bak-<pid> avant d'ecraser
