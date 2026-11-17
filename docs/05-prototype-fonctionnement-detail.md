# 05 — Prototype PC : fonctionnement détaillé

> **Source** : lecture par l'utilisateur des 51 fichiers `.py` + `ia.sh` sur le PC (`C:\Users\antho\iCloudDrive\ia\`). Ce contenu est **déclaré sur le PC et non vérifiable depuis ce dépôt** — à revérifier sur la machine avant toute décision (commandes en fin de [03-prototype-local.md](03-prototype-local.md)).

## 1. Arborescence du prototype

```
C:\Users\antho\iCloudDrive\ia\
├── 07_tools\ia.sh                     # lanceur pipeline (venv 3.12, .venv/Scripts/python.exe)
├── 07_tools\healthcheck.py            # validation de l'environnement
├── 08_env\                            # env / chemins (non lu aujourd'hui)
├── METHODOLOGIE\registry_logger.py    # métriques d'exécution (reuse_rate, fallback_rate)
├── 09_backup\                         # sauvegardes heavy / kb avec SHA-256, rotation x3
├── 10_archive\                        # (vide)
├── orchestrator.py                    # surveillance de dossiers -> jobs (345 l.)
├── dispatch.py                        # inbox central -> routes.json (252 l.)
├── mcp_server.py                      # serveur MCP pour l'agent Hermes (280 l.)
├── cash_flow_import.py                # PDF -> finance.db (484 l.)
├── eval_embed_compare.py              # benchmark embeddings (455 l.)
├── finance_dashboard.py               # rapports financiers (228 l.)
├── kb_*.py                            # 11 scripts d'entretien / migration KB
├── 06_outputs\bench_*.py              # benchmarks (traduction réelle, fallback)
├── cas_usages\
│   ├── traduction\code\
│   │   ├── bulk_translate.py          # pipeline de traduction (1088 l.)
│   │   ├── core\router.py             # choix backend local / hermes
│   │   ├── core\privacy.py            # détection PII / confidentialité
│   │   └── tests\                     # 5 tests unitaires
│   ├── knowledge_base\code\
│   │   ├── kb_router.py               # routage public / privé (70 l.)
│   │   ├── ingest_pdf.py              # extraction structurée PDF (422 l.)
│   │   ├── ingest_document.py         # ingestion multi-format (362 l.)
│   │   ├── build_index.py             # indexation ChromaDB (99 l.)
│   │   ├── query_kb.py                # RAG + re-ranking (201 l.)
│   │   ├── ask_kb.py                  # recherche sans LLM (177 l.)
│   │   ├── answer_local.py            # réponse LLM local (183 l.)
│   │   ├── embed_server.py            # serveur d'embedding persistant (121 l.)
│   │   ├── eval_rag.py                # évaluation LLM-as-a-Judge (126 l.)
│   │   ├── route_email.py             # routage mails sans LLM (243 l.)
│   │   └── tests\                    # 2 tests
│   ├── knowledge_assistant\code\      # cli.py + core.py (moteur RAG 536 l.) + test_rag.py
│   ├── finance\finance_ledger.py      # SQLite comptes/transactions/positions (140 l.)
│   ├── vision\vision_extract.py       # VLM Ollama sur images (69 l.)
│   └── voice\process_inbox.py         # transcription vocale -> KB (62 l.)
```

## 2. Pipeline de traduction — `bulk_translate.py`

Traduction « brute-force par bloc » : extraction → découpage → chaîne de validation → stockage SQLite → feedback.

**Chaîne de validation** :

```
1. Cache exact (sha256)                -> hit -> retourner
2. Cache flou (ratio >= 0.97)          -> hit -> retourner
3. Recherche segments en base SQLite   -> hit -> retourner
4. Argos Translate (local)             -> traduire (ou laisser tel quel)
5. API Mistral                         -> traduire + comptabiliser l'appel API
```

- **Extraction** (`extract_text`) : `.txt/.md` (UTF-8/latin-1), `.html` (BeautifulSoup), `.docx` (`word/document.xml`), `.pptx` (`ppt/slides/*.xml`), `.pdf` (PyMuPDF, résidu pypdf).
- **Découpage** (`chunk_text`, max 3500 cars) : jamais à l'intérieur d'un bloc de code, d'une table Markdown ou d'un titre ; fallback par phrases si dépassement.
- **Détection de langue** (`detect_text_language`) : langdetect sur les 1000 premiers caractères.
- **Appel Mistral** : prompt + glossaire filtré + exemples de feedback, `temperature=0.2`, `max_tokens=4096`, 3 retries (429 -> `Retry-After` ou backoff exponentiel).
- **Validation** (`validate_translation`) : placeholders `{...}` préservés, unités/chiffres/dates conservés, équilibre des balises, alerte ratio longueur source/cible < 0.25 ou > 4.0.
- **Stockage SQLite** (WAL) : `documents` (source_file UNIQUE), `segments` (sha256 UNIQUE, order_idx, warnings), `feedback`, `input_cache` (source_text PK).
- **CLI** : `--config`, `--dry-run`, `--simulate`, `--local-only` (VERROU : aucun appel Mistral, Argos uniquement).

**Router** (`core/router.py` + `core/privacy.py`) : `choose_backend` -> `local` si flag confidential, chemin confidential, PII détecté ou flux métier ; sinon `hermes`. `hermes_local/securite/privacy.py` : regex PII (email, téléphone, IBAN, SIRET/SIREN, URL, n° de document), `redact_pii`, `is_confidential` (nom de fichier, extension, mots-clés).

## 3. Pipeline RAG — `cas_usages/knowledge_base/code/`

**Routage** (`kb_router.py`) :

| Appel | Collection |
|---|---|
| `route(scope='pro', category='technique')` | `kb_public` |
| `route(scope='perso', category='general')` | `kb_prive` |
| `route(scope='pro', category='confidentiel')` | `kb_prive` |

`CATEGORIES_PRIVEES = {confidentiel, interne, client, rh, finance, test}` ; `SCOPES_PUBLICS = {pro}`.

**Ingestion** : extraction structurée PyMuPDF (titres : ratio police >= 1.5, ou 1.25+/1.1+ gras ; tableaux en Markdown ; OCR pytesseract en fallback) -> chunking par en-têtes (~1000 chars) -> JSON intermédiaire `parsed_json/<sha256>.json` (idempotence) -> upsert ChromaDB (collection du router, batch 50-100).

**Requête** (`query_kb.py`, `ask_kb.py`) : `kb_public` et `kb_prive` interrogées en parallèle ; embedding via `embed_server.py` (`ThreadingHTTPServer` sur `127.0.0.1:8082`, `GET /health`, `POST /embed` batch, modèle chargé une fois en mémoire) ; re-ranking CrossEncoder (`bge-reranker-base`) ; résultat JSON (source, page, section_path, score, chunks).

**Réponse** (`answer_local.py`) : LLM local via llama.cpp (`http://127.0.0.1:8081/v1/chat/completions`) ; sinon mode extractif (chunks bruts) ; fallback silencieux si serveur indisponible.

**Évaluation** (`eval_rag.py`) : LLM-as-a-Judge (génération Q/R de référence ; juge sur groundedness et relevance 1-5).

## 4. Orchestrateur et dispatch

**`orchestrator.py`** surveille des dossiers (`orchestrator_config.json`) :

| Dossier surveillé | Action | Mode |
|---|---|---|
| `finance/input/` | `cash_flow_import.py --dry-run` | jamais `--apply` |
| `kb/raw_pdfs/` | `ingest_pdf.py <fichier> --scope pro` | AUTO |
| `kb/audio_inbox/` | `process_inbox.py` | AUTO |
| `traduction/inputs/` | `bulk_translate.py --dry-run` | jamais d'appel API |
| `travail/inbox/` | simple déplacement | aucun traitement |

Locks par fichier, logs JSONL, déplacement `shutil.copy2` + SHA-256. Lancé via `pythonw.exe` (sans console).

**`dispatch.py`** : inbox central `C:/ia_runtime/00_lourd/inbox`, routage par règles `routes.json` (mots-clés du nom de fichier + contenu extrait) vers `finance/`, `kb/`, `traduction/`, `travail/`, `voix/`, `archive/` ; déplacement `copy2` + SHA-256 vérifié (iCloud-safe).

## 5. Entretien / migration de la KB

- `kb_migrate_bgem3.py` : migration embeddings vers bge-m3 via Ollama (`/api/embed`), LOT=8, CPU > 85 % -> attente 20 s, checkpoint tous les 500 chunks avec reprise automatique ; **ne touche jamais `kb_technique` en production** (sortie dans `vector_db_bgem3/kb_technique_bgem3`) ; priorité aux textes anglais volumineux d'abord. États : `kb_migrate_state.json`, `kb_migrate_log.jsonl`.
- `kb_gros_ingest.py` : PDF > 40 Mo découpés en tranches de 300 pages (SHA par tranche).
- `kb_worker.py` : worker persistant (un seul process, modèle ONNX chargé une fois), verrou exclusif (protection HNSW), garde-fous RAM < 2,5 Go -> attente, > 40 Mo -> `gros_fichiers/`.
- `kb_split_collections.py` : scinde `kb_technique` -> `kb_public` / `kb_prive` en copiant les embeddings (pas de recalcul), source conservée en secours.
- `kb_nettoyage.py`, `kb_clean_chunks.py`, `kb_rebuild_index.py` : nettoyage des préfixes `[Section: ]` aberrants, suppression des fragments < 200 chars, dédoublonnage, reconstruction depuis `parsed_json` (source de vérité), vérification `count()`.
- `backup_heavy.py`, `backup_kb.py` : copie + SHA-256 + rotation (3 sauvegardes) ; SQLite via l'API backup de `sqlite3` (évite WinError 32).

## 6. Serveur MCP (`mcp_server.py`) — pont réel vers Hermes

Serveur unifié (ChromaDB + SQLite `translations.db`) exposé à l'agent Hermes :

| Outil MCP | Rôle |
|---|---|
| `search_knowledge_base` | recherche KB filtrée scope/category/section |
| `search_technical_docs` | extraits techniques |
| `lookup_exact_translation` | cache SHA-256 / `input_cache` |
| `search_translation_memory` | mémoire de traduction + corrections |
| `search_translation_memory_db` | `translations.db` exact |
| `add_translation_feedback` | synchronise une correction manuelle |
| `analyze_image_with_vision` | VLM Ollama `qwen2.5vl:3b` |
| `get_latest_transcripts` | transcriptions vocales |

## 7. Scripts annexes

- `cash_flow_import.py` : extraction PDF -> transactions (détection d'émetteur URSSAF/impôts/AXA/CIC..., classifieur à règles, filtres de bruit), `--apply` idempotent, `--generate-validation-csv`.
- `finance_dashboard.py` : rapports globaux/mensuels/annuels depuis `finance.db` + export CSV.
- `eval_embed_compare.py` : benchmark embeddings (golden FR<-EN, Hit Rate @1/@3/@5, MRR, verdict).
- `bench_translate_real.py`, `bench_fallback.py` : couverture des caches et bascule Argos -> Mistral.
- `registry_logger.py` : métriques dans `registry/`.
- `vision_extract.py` : images P&ID / plans via VLM local (JSON strict).
- `process_inbox.py` : transcription faster-whisper -> JSON, scope auto-détecté.
- `finance_ledger.py` : SQLite comptes/transactions/positions/snapshots (local uniquement).

## 8. Mémoire et journaux métier

- Mémoire Hermes (persistante ~2 200 cars, skills lazy, session courante) : voir [04-vigilance-securite.md](04-vigilance-securite.md).
- Journaux écrits par les scripts : `registry/` (ExecutionMetrics), `orchestrator_log.jsonl`, `kb_worker_log.jsonl`, `kb_batch_ingest_log.jsonl`, `kb_clean_log.jsonl`, `kb_migrate_log.jsonl`, `dispatch_log.jsonl`, `routes.json`.

## 9. Points de vigilance (validés par lecture du code)

- **Jamais de `shutil.move` sur iCloud** : tous les déplacements utilisent `copy2` + SHA-256 + `unlink` (`kb_worker.py move_verified`, `dispatch.py move_safe`, `orchestrator.py move_to_done`).
- **Isolation** : `ia.sh` exécute toujours le venv 3.12 ; l'environnement Hermes (3.14) n'a aucune dépendance pipeline.
- **Fail-safe** : `kb_migrate_bgem3.py` ne touche jamais `kb_technique` en production ; `kb_split_collections.py` conserve la source en secours.
- **SQLite hors iCloud** : les bases `.db` vivent dans `C:/ia_runtime/00_lourd` (hors cloud), pas sur iCloudDrive.
- **Chunking structuré** : jamais dans les blocs de code, tables, titres ; fallback par phrases.
- **Mémoire presque pleine** (96 %) : nettoyer/raccourcir avant toute nouvelle entrée.
