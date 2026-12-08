# Audit comparatif technique — projets externes vs Smart Computer

Date : 2026-04. Méthode : examen du **code réellement disponible** (clones superficiels des dépôts
au HEAD), et non des seules annonces des README. Dépôts examinés :

| Projet | Dépôt | Licence | Périmètre audité |
|---|---|---|---|
| Khoj | `khoj-ai/khoj` | AGPL-3.0 | P1 — indexation, RAG, recherche |
| Letta | `letta-ai/letta` (+ SDK `letta-python`) | Apache-2.0 (SDK) | P1 — mémoire structurée, contexte |
| Sentient | `existence-master/Sentient` | AGPL-3.0 | P2 — consolidation mémoire |
| Thoth | `siddsachar/Thoth` | Apache-2.0 | P2 — graphe de connaissances |
| MIRA | `Vexillon-ai/MIRA` | AGPL-3.0 | P3 — sécurité, audit, architecture |

Référence interne : Smart Computer est sous licence **MIT** (`pyproject.toml`).

## 1. Khoj (P1) — Indexation, RAG hybride, recherche documentaire

**Code examiné** : `src/khoj/search_type/text_search.py`, `src/khoj/processor/embeddings.py`,
`src/khoj/routers/helpers.py` (`execute_search`, `generate_online_subqueries`).

| Élément | Smart Computer (code actuel) | Khoj (code actuel) |
|---|---|---|
| Chunking | `knowledge/knowledge_base.py` : chunking sémantique par sections Markdown, overlap fixe | `text_search.py` : chunking + métadonnées par type de source (PDF, MD, Org, GitHub, Notion, image) |
| Embeddings | bge-m3 via Ollama, cache SQLite SHA-256 | Multi-modèles (HF local, OpenAI), cache dédié |
| Recherche vectorielle | ChromaDB ou fallback SQLite (cosinus pur Python) | Recherche vectorielle + dédup (`collate_results`) |
| Rerank | `knowledge/recherche.py:rerank_local` — **rerank lexical/mots-clés uniquement** | `cross_encoder_score` — **rerank par cross-encoder** (bi-encodeur local ou serveur d'inférence) |
| Requête | Requête directe | **Expansion de requête / sous-requêtes** (`generate_online_subqueries`), filtres structurés (`DateFilter`, `WordFilter`, `FileFilter` défiltrés avant encodage) |
| Cache requêtes | Cache de génération (prompt → réponse) | Cache de résultats de recherche (query → hits) |

**Constat** : Smart Computer couvre le pipeline de base (ingest → chunks → embeddings →
recherche → génération). Les vrais écarts sont : (1) le **rerank cross-encoder**, absent côté
Smart Computer ; (2) l'**expansion de requête** ; (3) les **filtres structurés** ; (4) le cache
de résultats de recherche.

**Licence / compatibilité** : AGPL-3.0 — **incompatible avec une intégration par copie de code**
dans un projet MIT sans relicencier. Interopérable uniquement en service séparé (API locale).

**Modules concernés côté Smart Computer** : `hermes_local/knowledge/knowledge_base.py`,
`hermes_local/knowledge/recherche.py`, `hermes_local/cli_kb.py`.

**Décision** : **S'inspirer** (réimplémenter cross-encoder rerank + expansion de requête en
Python local, derrière l'interface `cli_kb.py`). Ne pas ingérer le code Khoj (AGPL).

## 2. Letta (P1) — Mémoire structurée et gestion du contexte

**Code examiné** : le dépôt `letta-ai/letta` (branche `main`) ne contient plus que la
documentation et les SDK (`letta-python`, Apache-2.0) — **le code serveur open source n'y est
plus exposé au HEAD actuel** (historiquement AGPL). L'audit porte donc sur l'architecture
documentée et le SDK.

| Élément | Smart Computer | Letta |
|---|---|---|
| Mémoire long terme | `espaces/memoire.py:MemoireManager` — faits clé/valeur, `fusionner_doublons(seuil=0.9)`, `archive_vers_rag` | **Blocs de mémoire** (core memory) éditables + mémoire **archiviale** (recall) vs mémoire de travail |
| Gestion du contexte | `recall` + `context_for(query)` injecte top-k dans le prompt | **Gestion explicite du budget de fenêtre de contexte**, compaction/archivage du passé |
| Persistance | SQLite local + archivage vers le RAG | Persistance structurée par blocs avec historique |

**Constat** : Smart Computer a déjà une mémoire persistante avec déduplication. L'apport Letta
est conceptuel : séparer **mémoire de travail (contexte)** et **mémoire archivée (recherche)**,
avec un budget de tokens explicite.

**Décision** : **S'inspirer**. Le code serveur n'étant plus public, aucune intégration directe
n'est possible ; réimplémenter la séparation contexte/archivage dans `espaces/memoire.py`.

## 3. Sentient (P2) — Consolidation automatique de la mémoire

**Code examiné** : `sentient/memory/dreaming.py` (702 lignes, `DreamingService`), `sentient/memory/facts.py`.

Le « rêve nocturne » est réellement implémenté : `DreamingService._execute` enchaîne des étapes
**merge** (union-find sur similarité + overlap de mots, `similar_pairs`), **résolution de
contradictions**, **promotion** des faits fréquemment rappelés, **expiration** des faits
périmés, **journal** de chaque run, avec budget de appels modèle et respect des scopes
(pro/privé ne se mélangent pas — cohérent avec l'identité de Smart Computer).

| Élément | Smart Computer | Sentient |
|---|---|---|
| Dédup mémoire | `MemoireManager.fusionner_doublons` (manuel, seuil fixe) | Fusion **automatique nocturne** avec union-find + LLM de merge |
| Contradictions | Non géré | Étape dédiée `contradictions` avec journal |
| Expiration / promotion | Non géré | `purge_expired`, `promote_recalled` |
| Journal | Non | Journal Markdown par run + notification |

**Licence** : AGPL-3.0 (licence non standard avec clause commerciale sur les distributions
officielles).

**Décision** : **S'inspirer**. Le pattern « consolidation planifiée (scheduler) + merge +
contradictions + journal » est directement applicable à `espaces/memoire.py` via le
`scheduler.py` existant. Pas de copie de code (AGPL).

## 4. Thoth (P2) — Graphe de connaissances

**Code examiné** : `src/row_bot/knowledge_views.py` (1574 lignes), `src/row_bot/application/knowledge_relations.py`,
`src/row_bot/memory_extraction.py`, `src/row_bot/dream_cycle.py`, `src/row_bot/wiki_vault.py` (1794 lignes).

Graphe de connaissances réel : entités + **relations typées** stockées en SQLite,
rappel sémantique via **FAISS** (`faiss-cpu`) + `sqlite-vec` + `networkx`, **dream cycle**
(journal + raffinement), export wiki compatible Obsidian.

| Élément | Smart Computer | Thoth |
|---|---|---|
| Graphe entités/relations | **Absent** — mémoire = faits plats + RAG vectoriel | Graphe SQLite + FAISS + networkx, relations typées avec revue |
| Extraction de mémoire | Ingestion documentaire (`knowledge/ingestion.py`) | Extraction de faits depuis les conversations (`memory_extraction.py`) |
| Export | Non | Wiki Obsidian |

**Licence** : Apache-2.0 — **compatible MIT**, code réutilisable légalement.

**Décision** : **S'inspirer / composant réutilisable**. Le graphe est la brique la plus
lourde (dépendances FAISS, networkx, sqlite-vec). Intégrer d'abord un graphe léger
entités-relations en SQLite pur (pas de FAISS) derrière `cli_kb.py`, en s'inspirant de
`knowledge_relations.py`.

## 5. MIRA (P3) — Sécurité, modularité, architecture

**Code examiné** : `src/agent/audit.rs` (`AuditStore` avec `verify_chain` — **journal d'audit
chaîné par hash vérifiable**), `src/sandbox/linux.rs` + `src/sandbox/limits.rs` (sandbox Linux :
namespaces + rlimits + **seccomp-bpf allowlist**), `src/privhelper/` (daemon **least-privilege**
pour les opérations élevées), `src/guardian_sentinel.rs`.

| Élément | Smart Computer | MIRA |
|---|---|---|
| Audit | `securite/autorisation.py:ActionPolicy` — journal JSON des décisions d'autorisation | AuditStore chaîné par hash, vérifiable (`verify_chain`) |
| Sandbox code | `securite/sandbox.py` — validation AST, confinement, blocage sockets (Windows/Linux) | namespaces + seccomp allowlist + Pyodide/WASM pour Python |
| Élévation | Non | Helper privilégié least-privilege dédié |
| Langage | Python | Rust (~156k LOC) — non portabler tel quel |

**Licence** : AGPL-3.0.

**Décision** : **S'inspirer**. Le pattern « journal d'audit chaîné par hash » est petit et
hautement réutilisable en Python. **Mise à jour après audit du code interne** : ce pattern
existe déjà dans Smart Computer (`hermes_local/systeme/observabilite.py` : `log_event`
avec `prev`/`hash`, `verifier_chaine`, couvert par `tests/test_audit_chaine.py`) — aucune
brique à ajouter de ce côté. Le sandbox seccomp/namespaces est spécifique Linux/Rust ; le
sandbox Python existant (`securite/sandbox.py`) reste pertinent. Pas d'intégration de code
(AGPL + Rust).

## 6. Matrice de synthèse

| Projet | Apport principal | Licence | Modules Smart Computer concernés | Difficulté | Décision |
|---|---|---|---|---|---|
| Khoj | Rerank cross-encoder, expansion de requête, filtres | AGPL-3.0 (copyleft) | `knowledge/knowledge_base.py`, `knowledge/recherche.py`, `cli_kb.py` | Moyenne (réimplémenter) | **S'inspirer** |
| Letta | Blocs mémoire, séparation contexte/archivage, budget de contexte | Apache-2.0 (SDK seulement ; serveur non public au HEAD) | `espaces/memoire.py`, `cli_memoire.py` | Moyenne | **S'inspirer** |
| Sentient | Consolidation nocturne : merge, contradictions, expiration, journal | AGPL-3.0 | `espaces/memoire.py`, `espaces/scheduler.py` | Moyenne | **S'inspirer** |
| Thoth | Graphe de connaissances entités/relations, dream cycle | Apache-2.0 | `knowledge/`, `cli_kb.py` (nouveau module graphe) | Élevée | **S'inspirer / composant léger réutilisable** |
| MIRA | Audit chaîné par hash, sandbox seccomp, helper least-privilege | AGPL-3.0 | `securite/autorisation.py`, `securite/sandbox.py` | Faible (audit) à élevée (sandbox) | **S'inspirer** |

## 7. Plan d'intégration priorisé (sans réécrire le socle)

> **Mise à jour (intégration réalisée)** : les points 1, 2, 3 et 5 sont livrés —
> `rerank_cross_encoder()` dans `knowledge/recherche.py` (cross-encoder local via
> Ollama `/api/rerank`, repli `rerank_local` marqué `lexical_fallback`, exposé par
> `kb search --rerank cross`), `MemoireManager.consolider()` + job scheduler,
> `knowledge/graphe.py` (SQLite pur), `expansion_requete()`. La gestion explicite du
> budget de fenêtre de contexte conversationnelle est livrée à part dans
> `espaces/contexte.py` (commande CLI `contexte`) — tests : `tests/test_rerank_contexte.py`.

1. **P1 — Rerank cross-encoder local** derrière `cli_kb.py` : ajouter un rerank par
   cross-encoder (petit modèle HF local via Ollama/HF) dans `knowledge/recherche.py`, en
   complément du `rerank_local` lexical. Tests : pertinence sur un corpus de test avant/après.
2. **P1 — Consolidation planifiée de la mémoire** : ajouter un job scheduler
   (`espaces/scheduler.py`) qui appelle une nouvelle fonction
   `MemoireManager.consolider()` (merge doublons + expiration + journal) dans
   `espaces/memoire.py`. Tests : doublons fusionnés, faits expirés, journal écrit.
3. **P2 — Graphe léger** : nouveau module `knowledge/graphe.py` (entités + relations typées
   en SQLite pur, sans FAISS), exposé via `cli_kb.py graph`. Tests : extraction, requête,
   persistance.
4. **P2 — Audit chaîné par hash** : compléter `securite/autorisation.py` avec une chaîne de
   hash (style `AuditStore.verify_chain`). Tests : vérification d'intégrité, détection de
   modification.
5. **P3 — Expansion de requête** : sous-requêtes générées localement (Ollama) dans
   `knowledge/recherche.py` avant la recherche vectorielle. Tests : rappel amélioré sur
   requêtes ambiguës.

**Règle retenue** : aucun remplacement du socle Hermes Local ; aucune dépendance AGPL ingérée
(clause copyleft incompatible MIT) — uniquement des réimplémentations inspirées, intégrées
derrière les interfaces CLI existantes.
