# Documentation Hermes Local

Principe directeur : **Hermes (NOUS) comme interface**, tout le travail récurrent s'exécute **en local**, **gratuit** et **sécurisé** (rien ne quitte la machine, sauf escalade explicite vers l'API Mistral en dernier recours). L'espace de travail est organisé en **espace professionnel** et **espace privé**.

## Sommaire

- [01 — Espaces pro / privé](01-espaces-pro-prive.md) : organisation des deux espaces, chemins, CLI et exemples concrets
- [02 — Pipelines et fallback](02-pipelines.md) : chaînes de fallback telles qu'implémentées dans le code (génération, traduction, embeddings, RAG)
- [03 — Prototype local (PC)](03-prototype-local.md) : cartographie entre le prototype installé sur le PC (`ia/`, `ia.sh`, ChromaDB, Ollama, MCP) et les modules de ce dépôt
- [04 — Vigilance et sécurité](04-vigilance-securite.md) : règles non négociables (chemins Windows, iCloud, isolation des environnements, secrets, mémoire Hermes)
- [05 — Prototype PC : fonctionnement détaillé](05-prototype-fonctionnement-detail.md) : lecture complète des 51 fichiers `.py` + `ia.sh` sur le PC (traduction, RAG, orchestrateur, MCP, maintenance KB)
- [06 — Intégration du prototype dans le dépôt](06-integration-prototype.md) : `prototype/` (miroir du dossier `ia/` du PC + lanceur `ia.sh`) + fonctionnalités portées dans le cœur propre (cache flou, `--dry-run`/`--simulate`, `hermes_local/securite/privacy.py`)
- [07 — Complément Office](07-addin-office.md) : volet « Hermes » dans Word/Excel/PowerPoint 2019 (Office.js, sideload du manifeste, consigne sur la sélection du document, 100 % local via `hermes_local/interfaces/server.py` loopback)
- [Plan de développement](plan-developpement.md) : chantiers, priorisation, dépendances, risques et critères de validation issus de la compilation des 5 audits
- Spécifications techniques par chantier (Lots 1-2) : [C1 cache chiffré](spec-C1-cache-donnees-sensibles.md), [C3 injection de prompt](spec-C3-injection-prompt.md), [C4 sandbox (P0)](spec-C4-sandbox-base.md), [C5 clés/sauvegardes](spec-C5-cles-sauvegardes.md), [C6 rétention/suppression](spec-C6-retention-suppression.md), [C16 doctor/observabilité](spec-C16-doctor-observabilite.md), [C15 tests/CI](spec-C15-tests-ci.md), [C17 install signée](spec-C17-installation-securisee.md), [C7/C8 refactoring](spec-C7-c8-refactoring.md), [C13 mémoire](spec-C13-memoire-unifiee.md), [C14 RAG](spec-C14-rag-qualite.md), [C12 orchestrateur](spec-C12-orchestrateur.md), [C18 UI](spec-C18-ui-web.md), [C9/C19/C20 plateforme](spec-C9-C19-C20-plateforme.md), [C10/C11 skills/ADR](spec-C10-C11-skills-adr.md)

## Règle de vérité

Toute affirmation sur un état (fichier, service, base de données, modèle) doit être appuyée par une sortie d'outil réelle. Les chiffres décrivant la machine locale (nombre de chunks, état d'une migration, remplissage mémoire) sont marqués comme **état déclaré sur le PC** quand ils ne sont pas vérifiables depuis ce dépôt.
