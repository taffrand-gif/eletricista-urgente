# GATES — EU titles/brand/descriptions — 2026-12-25

BASE: ec44e5179
HEAD: ec44e5179 (HEAD initial ; le manifeste sera complété après la régénération)
FILES_SHA256: À COMPLÉTER après le diff base..HEAD
POPULATION: 137 pages de l’audit EU_pages indexables ; 2 119 HTML hors audit non modifiés
BRANCH: lot/eu-titles-brand-20261225

## Objectif mesurable
Faire passer de 84 à 0 les titres indexables de l’audit sans « Norte Reparos », et de 3 à 0 les descriptions hors [80,160], en ne modifiant que six métadonnées du head.

## Source active
Pages HTML statiques : `/tmp/eu-audit-wt-20261225/**/*.html` ; corpus figé `/Users/admin/norte-concurrents-2026-12-25/audit_4sites_20261225.json:EU_pages` (137 entrées `status=200`, `noindex=false`). Faits et statut TRIESP : `/Users/admin/work/Sites/_governance/20-BUSINESS-FACTS.json`. Le générateur `scripts/gen_problema_eu_20261225.py` conserve déjà un title marque, desc 148–160 et ses fallbacks ; les six nouvelles pages tomada sont dans le même corpus audit. Référence de périmètre : `/tmp/cu-titles-wt-20261225/scripts/fix_titles_cu_20261225.py`, sans reprise du H1 ni des scripts CU.

L’audit EU_pages est un sous-ensemble du sitemap principal à la base (137/152 URL ; toutes ses URL figurent dans les sitemaps). Les 15 URL du sitemap principal absentes de l’audit, les 156 URL du sitemap-extra, la home et les autres pages indexables hors audit restent hors correction. Le résultat zéro concerne strictement les 137 pages mesurées ; il ne prétend pas corriger tous les villages ou toutes les autres pages servies.

## Gate
- Motif exact : title sans `Norte Reparos`, longueur >65, description absente ou hors [80,160]. Parseur HTML : attributs indépendants de leur ordre ; entités décodées.
- Attendu résiduel : audit 0 title sans marque, 0 title >65, 0 description hors [80,160] ; primary sitemap 152/152 conformes ; audit 137/137 conformes à la seconde exécution ; changed=0 à la deuxième exécution.
- Témoins positifs : `eletricista-urgente-cerva`, `eletricista-urgente-ervedosa-do-douro`, `quadro-disjuntor-dispara`, `preco-eletricista-urgente-chaves-2026`, `eletricista-urgente-santa-marinha-do-zezere` ; accents `Alijó`, `Bragança`, `Carrazeda de Ansiães`, `Freixo de Espada à Cinta`, `São João da Pesqueira` ; chemin `/concelhos/*` et `/blog/lampada-pisca` ; cas `<meta content="…" name="description"/>` ; titres ≤65 devant garder le nom local existant.
- Témoins négatifs légitimes : toutes les pages noindex, les pages audit déjà conformes, les pages hors audit et tous les sous-dossiers non modifiés doivent rester octet pour octet identiques.
- Invariants protégés : tout hors six attributs/textes de `<title>`, `<meta name="description">`, `og:title`, `og:description`, `twitter:title`, `twitter:description` doit rester identique, notamment body, H1, robots, canonical, JSON-LD, tel/WhatsApp, GA4, Consent Mode et RGPD. Aucune exception.
- Interdits métier : emoji, « Preços Fixos », « garantiz », « resposta rápida », « resposta prioritária », « O ÚNICO », avis, concurrents. Aucun prix/ville/délai nouveau. Seul TRIESP 90062 peut être utilisé selon la source métier ; la correction ne crée aucun claim.
- Régénération : `python3 scripts/fix_titles_eu_brand_20261225.py --apply` deux fois ; deuxième passage `changed 0` ; `--check` = 0 défaut résiduel sur la population audit et primary sitemap. Rejeu indépendant depuis une copie extraite de BASE par `git archive`, avec le script final ajouté, puis comparaison HEAD octet pour octet.

## Arbitrage
Réécriture minimale sur la sortie statique parce que ces pages n’ont pas de générateur actif unique et que l’instruction limite les modifications au head. Les pages noindex et hors audit sont préservées. Le code sera versionné dans `norte-tools` au commit de clôture pour permettre la traçabilité ; aucune suppression de générateur, de robots ou de canonical.

## Chaîne de preuve visée
Audit prod 137 pages → source HEAD locale → correction head-only rejouée → diff ciblé échantillon + invariants population → HTTP local échantillon représentatif. PREVIEW/PRODUCTION NON VÉRIFIÉES ; aucun merge ni push main. done-gate peut rester bloqué par les invariants de métadonnées volontairement changés ; aucun waiver sans décision écrite de Filipe.

## Exceptions
Aucune. Population hors audit explicitement NON VÉRIFIÉE et inchangée. Domaine prod non resondé dans ce sous-lot.

## STOP autorisés
Valeur métier absente · conflit de PR · base changée · population instable · source ambiguë · périmètre dépassé · résultat non déterministe.

## Commande de clôture
`python3 scripts/fix_titles_eu_brand_20261225.py --check` ; deuxième `--apply` changed 0 ; vérification des invariants et du diff par git ; commit unique sur la branche, PR draft, « merge = GO Filipe ».
