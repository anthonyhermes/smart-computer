# Documentation Hermes Local

Principe directeur : **Hermes (NOUS) comme interface**, tout le travail récurrent s'exécute **en local**, **gratuit** et **sécurisé** (rien ne quitte la machine, sauf escalade explicite vers l'API Mistral en dernier recours). L'espace de travail est organisé en **espace professionnel** et **espace privé**.

## Sommaire

- [01 — Espaces pro / privé](01-espaces-pro-prive.md) : organisation des deux espaces, chemins, CLI et exemples concrets
- [02 — Pipelines et fallback](02-pipelines.md) : chaînes de fallback telles qu'implémentées dans le code (génération, traduction, embeddings, RAG)
- [03 — Prototype local (PC)](03-prototype-local.md) : cartographie entre le prototype installé sur le PC (`ia/`, `ia.sh`, ChromaDB, Ollama) et les modules de ce dépôt
- [04 — Vigilance et sécurité](04-vigilance-securite.md) : règles non négociables (chemins Windows, iCloud, isolation des environnements, secrets, mémoire Hermes)

## Règle de vérité

Toute affirmation sur un état (fichier, service, base de données, modèle) doit être appuyée par une sortie d'outil réelle. Les chiffres décrivant la machine locale (nombre de chunks, état d'une migration, remplissage mémoire) sont marqués comme **état déclaré sur le PC** quand ils ne sont pas vérifiables depuis ce dépôt.
