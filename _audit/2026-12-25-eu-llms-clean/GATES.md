# GATES — EU llms reliquats obsolètes (2026-12-25)

| CHECK | EXPECT | Commande |
|---|---|---|
| CH1 llms.txt servi = racine à jour | prod == llms.txt (racine) | curl -s https://eletricista-urgente.pt/llms.txt \| cmp - llms.txt |
| CH2 grille obsolète absente du repo | 0 | git grep -cE "65 ?€\|Z[1-6]" -- '*llms*' → exit 1 |
| CH3 fichier mort supprimé | absent | git ls-files client/public/llms.txt client/public/llms-full.txt → vide |
| CH4 aucune ref build | 0 (hors scripts one-shot) | git grep -nE "client/public/llms" -- ':!scripts' → vide |
| CH5 racine inchangée | 0 diff | git diff origin/main -- llms.txt llms-full.txt → vide |
