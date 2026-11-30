# IA workspace
Stockage de travail synchrone iCloud pour le pipeline de traduction et les expériences IA.

## Structure
- scripts/ : pipelines et utilitaires Python
- configs/ : config.json, glossary.txt, exemples
- data/ : raw/, processed/, input/, experiments/
- outputs/ : logs/, reports/, models/
- tools/ : exécutables portables si nécessaire

## Conventions
- Ne pas stocker de binaires lourds ici si la synchro iCloud est lente.
- Les SQLite / caches d'écriture continue sont mieux en local.
- Chemins attendus par les scripts : relire scripts/bulk_translate.py avant exécution.
