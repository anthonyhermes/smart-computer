# Plan de développement Hermes Local

Issu de la compilation des 5 audits et propositions de développement. Ce document transforme l'inventaire des propositions en plan actionnable : chantiers, matrice de priorisation, dépendances, risques, critères de validation. Aucune proposition originale n'est perdue : la section 8 en assure la traçabilité.

Principes directeurs (non négociables, issus des règles du dépôt) :

- **Local par défaut** : aucune donnée ne quitte la machine sans opt-in explicite.
- **Sécurité par défaut** : `FALLBACK_TO_API=False`, chiffrement des sensibles, confinement dans `<smart-computer>`.
- **Compatibilité** : l'interface CLI existante ne casse pas pendant les refactorings.
- **Vérité vérifiée** : toute affirmation sur un état s'appuie sur une sortie d'outil réelle.

## 1. Chantiers

| ID | Chantier | Contenu principal |
|---|---|---|
| C1 | Cache & données sensibles | Chiffrement automatique du cache (Fernet/.master_key), `HERMES_CACHE_POLICY=clear\|encrypted\|ephemeral` (encrypted par défaut), couplage `privacy.py` avant écriture cache, détection PII/IBAN/SIRET, détection documents de `verrouille/`, option SQLCipher |
| C2 | Fallback API Mistral | Double autorisation (env + `--allow-api`), blocage physique pour `espace_prive/` et documents confidentiels, écran de consentement + coût estimé, interrupteur global, journal `espace_prive/veille/api_calls.jsonl`, compteur journalier + alerte dashboard |
| C3 | Prompt injection & séparation lecture/action | Documents = données, jamais instructions ; aucune action (écriture/suppression/commande/envoi/config) déclenchée par une réponse LLM sans autorisation explicite + confirmation humaine ; chunks tagués source/confiance ; isolation par espace ; politique de sortie anti-divulgation (vault, clés, chemins, prompt système) |
| C4 | Sandbox renforcée | `resource.setrlimit` (RLIMIT_AS/CPU), bwrap/nsjail (Linux), Job Object/AppContainer (Windows), sandbox-exec (macOS), fallback sur sandbox actuelle ; validation AST légère (blocage ctypes/socket/subprocess) ; `SANDBOX_LEVEL=basic\|strict`, strict requis pour code LLM |
| C5 | Clés & sauvegardes | Rotation clé maître, `backup --verify` (restauration à blanc), tests réguliers de restauration, contrôle permissions, intégrité dans `hermes doctor` |
| C6 | Rétention & suppression | Propagation de la suppression (fichier, chunks, embeddings, cache, sauvegardes, logs, index RAG) ; TTL cache flou (14 j), `cache purge --fuzzy`, `purge --age 365d --espace prive`, dry-run par défaut, réutilisation de `backup.py` |
| C7 | Découpage `cli.py` (~3 500 lignes) | CLI = couche mince ; modules par domaine (`chat.py`, `kb.py`, `espaces.py`, `eaux.py`, `systeme.py`, `vault.py`, `backup.py`, `scheduler.py`, `pro.py`, `prive.py`, `securite.py`) sous `hermes_local/cli/` avec `register(subparsers)`, racine ~100 lignes |
| C8 | Découpage `ia_local.py` (1 017 lignes) | `core/router.py` (fallbacks), `core/cache.py` (SQLite + flou), `core/providers/{ollama,mistral,argos}.py` ; testable composant par composant |
| C9 | Package métier « eaux » isolé | Cœur générique + plugin/package indépendant (56+ skills), facilitant évolutions, tests, audit et autres domaines métier |
| C10 | Formalisation des skills | Manifeste YAML, entrypoint, permissions déclarées, I/O typées, tests obligatoires, versionnage, registre à écriture contrôlée, `skill pack` / `skill verify`, signature Ed25519, dépôt `hermes-skills` séparé |
| C11 | ADR | `docs/adr/` : ChromaDB vs SQLiteVectorStore, Fernet vs libsodium, 4 couches, containment, cache, fournisseurs IA |
| C12 | Orchestrateur central | `core/orchestrateur.py` : planificateur, routeur, exécuteur, vérificateur, superviseur ; hybride IA (comprendre/organiser) + Python (calculer/exécuter) ; 3 niveaux d'autonomie (autonome / supervisé / validation obligatoire) avec historique, résultat vérifiable, annulation |
| C13 | Mémoire unifiée | 4 types (conversationnelle, projet, permanente, documentaire) ; détection importance, dédoublonnage, obsolescence, contradictions, source/date/fiabilité conservées ; tâche scheduler d'archivage vers RAG `memoire/` près du budget ~2 000 car. ; séparation pro/privé (mémoire, caches, recherches) |
| C14 | Qualité du RAG | Chunking sémantique (titres/sections) en complément des 800 car. ; recherche hybride BM25 + vectorielle + reranking local ; citations (document, chemin, page, passage, date, score) dans `ask` ; jeu fixe Q/R + benchmarks de régression (précision, rappel) |
| C15 | Tests & CI | Extras `pyproject.toml` (`eaux`, `rag`, `voice`, `dev`) ; jobs CI minimal/full/nightly (Ollama en conteneur, ChromaDB, Argos, RapidOCR, phreeqpython) ; `pytest-xdist` + marqueur `slow`, boucle < 30 s ; SQLite `:memory:` ; tests sécurité (90 % couv. sur crypto/sandbox/server/tri), mutation testing, tests dégradation (Ollama arrêté, disque plein, cache corrompu...), parité backends vectoriels `parametrize(sqlite,chroma)` ; benchmarks latence/tok/s/traduction/tri/RAG |
| C16 | Observabilité | `hermes doctor` (Ollama, modèles, ChromaDB, master key, permissions, ports, disque, intégrité backups ; sortie JSON + lisible) ; logs structurés (commande, espace, source, durée, contexte, décision tri, trace_id propagé) ; dashboard santé ; `/metrics` Prometheus sur loopback avec token ; journal d'audit hashé chaîné (tri, vault, restauration, sandbox, fallback API) |
| C17 | Installation & distribution | Lockfile versionné + install figé en CI, `pip-audit`, scan secrets (gitleaks), échec CI sur vuln critique ; manifeste signé SHA-256 par release + provenance CI ; profils d'installation (cœur + OCR/voix/RAG/eaux/Office) |
| C18 | UI web unifiée & doc utilisateur | `ui/app.py` : recherche unifiée, historique sessions, sources RAG, tâches planifiées, skills, validations en attente ; onboarding 5 min ; doc non technique (premiers pas, sécurité, sauvegarde, restauration, dépannage) |
| C19 | Parcours métier « eaux » | Parcours complets (ex. rejet industriel Excel → vérification → paramètres → moyennes/max → flux → comparaison réglementaire datée → anomalies → tendances → livrables Excel/graphiques/Word) ; calculs déterministes testés, jamais confiés au LLM ; profils prêts à l'emploi avec jeux de démo |
| C20 | Multi-utilisateur & connecteurs (long terme) | Profils séparés, chiffrement indépendant, contrôles d'accès, versions documentaires ; connecteurs locaux contrôlés (calendrier, fichiers, e-mail lecture seule, navigateur) avec permissions granulaires + audit |
| C21 | SECURITY.md & modèle de menace | Actifs, adversaires (malware local, LLM hostile, dépendance compromise, exfiltration), limites (accès physique, root, side-channels), procédure de divulgation, modèle de menace 1 page |

## 1b. Ajustements validés (revues du plan)

- Développement par **lots avec validation entre lots** : Lot 1 données (C1, C2, C3, protections de base C4, C5, C6) → Lot 2 vérifiabilité (C15 socle CI, C16, C17) → Lot 3 architecture (C7, C8, C11) → Lot 4 connaissance (C13, C14, C10) → Lot 5 assistant métier (C9, C19, C12, C18) → Lot 6 plateforme (C20, signature skills, sandbox stricte C4).
- **C4 scindé** : P0 = limites CPU/RAM, timeout, interdiction des commandes dangereuses, aucune exécution implicite ; P2 = confinement OS strict (bwrap/nsjail/Job Object/sandbox-exec). L'AST n'est jamais considérée comme une frontière de sécurité.
- **C20 scindé** : P2 = étude d'architecture + prototype de séparation des profils ; P3 = multi-utilisateur et connecteurs opérationnels (connecteurs d'abord en **lecture seule**, permissions granulaires).
- **C1** : chiffrement des valeurs sensibles au niveau champ d'abord (Fernet) ; SQLCipher/base entière = décision ultérieure via ADR.
- **C2** : l'interdiction d'appel API pour `espace_prive/` et documents confidentiels est **technique et absolue**, indépendante de toute configuration utilisateur.
- **C3** : l'autorisation des actions est imposée **côté exécuteur**, indépendamment des décisions du LLM.
- **C15** : la couverture à 90 % ne garantit pas la sécurité ; compléter par des tests ciblés sur scénarios d'attaque et propriétés de sécurité.
- **C16** : le chaînage de hachages détecte les altérations mais ne les empêche pas ; prévoir protection des clés et copie d'audit séparée.
- **C5/C6** : définir délais de rétention, exceptions et **preuve de suppression**.
- **Indicateur transversal ajouté** : aucune régression fonctionnelle sur les commandes existantes (référence CLI + tests de compatibilité + comparaison sorties/codes de retour avant/après, période de compatibilité avant toute suppression d'interface) — critique pour C7/C8.
- Spécifications détaillées disponibles : [C1 — cache et données sensibles](spec-C1-cache-donnees-sensibles.md), [C3 — injection de prompt](spec-C3-injection-prompt.md), [C4 niveau P0 — sandbox](spec-C4-sandbox-base.md), [C5 — clés et sauvegardes](spec-C5-cles-sauvegardes.md), [C6 — rétention et suppression](spec-C6-retention-suppression.md), [C16 — doctor et observabilité](spec-C16-doctor-observabilite.md), [C15 — tests/CI](spec-C15-tests-ci.md), [C17 — installation signée](spec-C17-installation-securisee.md), [C7/C8 — refactoring](spec-C7-c8-refactoring.md), [C13 — mémoire unifiée](spec-C13-memoire-unifiee.md), [C14 — RAG](spec-C14-rag-qualite.md), [C12 — orchestrateur](spec-C12-orchestrateur.md), [C18 — UI web](spec-C18-ui-web.md), [C9/C19/C20 — plateforme](spec-C9-C19-C20-plateforme.md), [C10/C11 — skills/ADR](spec-C10-C11-skills-adr.md).

## 2. Matrice de priorisation

Critères : **Impact sécurité/utilisateur**, **Effort**, **Risque de régression**. Priorité P0 = 0–30 j, P1 = 1–3 mois, P2 = 3–6 mois, P3 = long terme.

| Priorité | Chantiers | Justification |
|---|---|---|
| P0 | C1, C2, C3, C5, C6, C16 (doctor + logs structurés), C15 (boucle rapide + lockfile CI), C17 (lockfile, pip-audit, gitleaks) | Risques de fuite de données et d'appels externes non consentis ; socle de confiance et de maintenabilité |
| P1 | C7, C8, C14 (évaluation + citations), C13, C10 (forme, sans signature d'abord), C18 | Dette technique et fiabilité du RAG ; découvrabilité |
| P2 | C4 (niveau strict), C9, C12, C19, C21, C11, C15 (jobs full/nightly, parité backends) | Autonomie supervisée et valeur métier, après socle solide |
| P3 | C10 (signature Ed25519, dépôt externe), C20 | Écosystème et multi-utilisateur |

Les cinq classements proposés par les retours sont cohérents avec cette matrice : tous placent la sécurité immédiate en tête ; les divergences portent sur l'ordre relatif du refactoring (C7/C8), de l'observabilité et de l'orchestrateur (C12), résolu ici en mettant C12 en P2 (il dépend de C7/C8/C13).

## 3. Dépendances entre chantiers

```
C1 (cache chiffré) ──► C16 (métriques cache, alertes)
C2 (fallback API) ───► C16 (compteur appels externes, alerte dashboard)
C3 (injection) ──────► C12 (orchestrateur : politique d'autorisation des actions)
C5/C6 (clés, purge) ─► C16 (doctor vérifie intégrité backups et rétention)
C15 (CI/xdist) ─────► C14 (benchmarks RAG reproductibles), C7/C8 (refactoring testé vite)
C7 + C8 ─────────────► C12 (orchestrateur sur cœur modulaire)
C13 (mémoire) ───────► C12 (contexte projet/mémoire pour les missions)
C14 (RAG fiable) ────► C12, C19 (parcours métier s'appuient sur des sources citées)
C9 (package eaux) ───► C19 (parcours métier packagés)
C10 (skills formalisés) ► C9, C19, C12 (sélection de compétences fiable)
C16 (doctor) ────────► C17 (profils d'installation vérifiés)
C21 (SECURITY.md) ───► C10 (signature), C20 (multi-utilisateur)
```

## 4. Phases proposées (consolidation des 4 feuilles de route)

Les retours proposent 4 calendriers différents ; la consolidation suivante respecte leurs chevauchements.

### Phase 0–30 jours — Sécuriser le socle (P0)
- C1 : mode sensible par défaut, `HERMES_CACHE_POLICY`, PII avant écriture cache.
- C2 : double opt-in API, blocage `espace_prive/`, journal `api_calls.jsonl`.
- C3 : séparation lecture/action, confirmation humaine actions sensibles.
- C5/C6 : rotation clé, `backup --verify`, purge dry-run par défaut.
- C16 : `hermes doctor` + logs structurés + métriques de santé.
- C15/C17 : `pytest-xdist` + marqueur `slow` (< 30 s), lockfile vérifié en CI, `pip-audit`, scan secrets, suppression complète documentée (RAG + cache).

### Phase 1–3 mois — Industrialiser (P1)
- C7 : découpage `cli.py` sans casser l'interface CLI.
- C8 : découpage `ia_local.py`.
- C15 : jobs CI full/nightly, tests de dégradation, tests sécurité (90 % sur les 4 fichiers), parité ChromaDB/SQLite.
- C14 : citations RAG + jeu d'évaluation fixe + chunking sémantique.
- C13 : archivage automatique mémoire persistante → RAG `memoire/`.
- C10 (forme) : manifeste skills + registre contrôlé.
- C18 : UI locale unifiée + doc non technique.

### Phase 3–6 mois — Différencier (P2)
- C12 : orchestrateur hybride + 3 niveaux d'autonomie.
- C19 : profils métier prêts à l'emploi (démarrage « eaux »).
- C9 : package eaux isolé.
- C4 : `SANDBOX_LEVEL=strict` pour code LLM.
- C21 : SECURITY.md + modèle de menace + procédure divulgation.
- C11 : ADR.
- C20 : amorçage multi-utilisateur/profils + connecteurs contrôlés.

### Long terme (P3)
- C10 : signature Ed25519 des skills, dépôt `hermes-skills`.
- C20 : mode multi-utilisateur léger, SDK de skills, registre signé.

## 5. Risques et mitigations

| Risque | Signal | Mitigation (chantier) |
|---|---|---|
| Évolution d'Ollama | Tags/modèles évolutifs, `qwen3.5:2b` peut être déprécié | Matrice de 2–3 modèles testés par profil (C15, `systeme/`) |
| ChromaDB | `Collection.query` potentiellement incompatible | Garder `SQLiteVectorStore`, testé en CI même avec ChromaDB (C15) |
| Coût Mistral accidentel | Fallback activé involontairement | Double opt-in + blocage espace privé + compteur + alerte (C2) |
| Dépendance à un seul mainteneur | Connaissance concentrée | ADR, SECURITY.md, CONTRIBUTING, good first issues (C11, C21) |
| Prompt injection | Instructions malveillantes dans PDF/DOCX/web | C3 : documents = données ; tests documents malveillants (C15) |
| Cache sensible en clair | Confidentiel stocké non chiffré | C1 : chiffrement auto + PII + `HERMES_CACHE_POLICY` |
| Saturation ressources | Code généré gourmand en RAM/CPU | C4 : rlimits + sandbox strict pour code LLM |
| Régression CLI pendant refactoring | Interface cassée | C7/C8 : compatibilité CLI préservée, boucle de tests < 30 s (C15) |

## 6. Critères de validation (indicateurs de réussite proposés)

| Indicateur | Objectif | Chantier |
|---|---|---|
| Actions sensibles sans validation humaine | 0 | C3, C12 |
| Fuites entre espaces pro/privé | 0 | C1, C3, C13 |
| Appels externes en mode local strict | 0 | C2 |
| Appels API journalisés | 100 % dans `api_calls.jsonl` | C2 |
| Restaurations de sauvegardes testées | 100 % de réussite | C5 |
| Couverture des 4 fichiers de sécurité (crypto, sandbox, server, tri) | ≥ 90 % | C15 |
| Boucle de tests rapide avant commit | < 30 s | C15 |
| Réponses RAG avec citations complètes | 100 % | C14 |
| Tâches complètes réussies par l'orchestrateur | ≥ 90 % | C12 |
| Résultats métier non vérifiables (calculs eaux) | 0 | C19 |
| Onboarding utilisateur | 5 min | C18 |

## 7. Décisions restant ouvertes (à trancher avant démarrage)

- **Produit** : assistant personnel chiffré ou plateforme métier extensible ? Public prioritaire ? Place de l'atelier eaux dans le cœur ?
- **Fournisseurs IA** : l'API Mistral reste un fallback technique ou une fonctionnalité explicite ? Niveau de consentement requis ?
- **Cache/chiffrement** : Fernet vs SQLCipher ? Valeurs chiffrées vs base entière ? Cache désactivé ou chiffré pour les sensibles ? Politique de rotation de clé ?
- **Sandbox** : basic vs strict ? Solutions par OS ? Niveau de confinement pour le code LLM ?
- **RAG** : ChromaDB vs SQLiteVectorStore ? Recherche hybride et reranking ? Stratégie de chunking ? Jeu de référence d'évaluation ?
- **Architecture** : découpage exact de `cli.py` / `ia_local.py` ? Degré d'indépendance du package eaux ? Format du manifeste skills ?
- **Automatisation** : degré d'autonomie par niveau ? Quelles actions exigent confirmation ? Annulation/reprise après interruption ?

## 8. Traçabilité des propositions originales

Toutes les propositions de la compilation sont rattachées à un chantier : sections 2.1–2.6 → C1–C6 ; 3.1–3.5 → C7–C11 ; 4.1–4.3 → C12 ; 5.1–5.3 → C13 ; 6.1–6.4 → C14 ; 7.1–7.6 → C15 ; 8.1–8.5 → C16 ; 9.1–9.5 → C17 ; 10.1–10.5 → C18 ; 11.1–11.3 → C19 ; section 12 → C20 ; section 13 → C21 ; risques (section 14) → section 5 ci-dessus ; indicateurs (section 18) → section 6 ci-dessus. Les feuilles de route des retours (15.1–15.4) sont consolidées à la section 4 ; les classements de priorités (section 16) fondent la matrice de la section 2.
