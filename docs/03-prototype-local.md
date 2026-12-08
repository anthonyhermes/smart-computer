# 03 — Prototype local (PC) et correspondance avec ce dépôt

Deux systèmes coexistent :

- **Le prototype PC** (`C:\Users\antho\iCloudDrive\ia\`, hors dépôt, exécuté via `ia/07_tools/ia.sh` + venv `C:/Users/antho/iCloudDrive/ia/.venv`, Python 3.12) : c'est le système **opérationnel**, décrit en détail dans [05-prototype-fonctionnement-detail.md](05-prototype-fonctionnement-detail.md) (source : lecture des 51 fichiers `.py` + `ia.sh` sur le PC — non vérifiable depuis ce dépôt).
- **Ce dépôt** (« Hermes Local ») : c'est la version **packagée et versionnée**, qui réimplémente les mêmes principes de façon autonome.

`copilot-instructions.md` documente d'ailleurs le prototype comme « système existant (compatible) ».

## Cartographie prototype PC ↔ dépôt

| Prototype PC (hors dépôt) | Ce dépôt |
|---|---|
| `ia/07_tools/ia.sh <script.py>` (lanceur venv 3.12, conversion `/c/...` → `C:/...`) | Exécution directe (`python cli.py ...`) ; venv créé par `scripts/install.sh` |
| `bulk_translate.py` (1088 l.) : cache exact sha256 → **fuzzy ≥ 0.97** → segments SQLite → Argos → Mistral ; chunks 3500 cars structurés ; CLI `--config/--dry-run/--simulate/--local-only` | `hermes_local/core/ia_local.py` `IAManager.translate` (`ia_local.py:624`) : cache → **Ollama** → Argos → Mistral, **sans fuzzy** (table `fuzzy_cache` créée `ia_local.py:108` mais inutilisée) ; `cli.py translate --local-only` ; chunks 2000 cars dans `examples/professionnel/traduction_document.py`. **Pas de `--dry-run`/`--simulate`/`--config` dans la CLI du dépôt** |
| `core/router.py` + `core/privacy.py` (backend local si PII/confidential, regex IBAN/SIRET/SIREN...) | Pas d'équivalent : le dépôt route tout par la chaîne de fallback, sans détection PII |
| `kb_router.py` : `pro/technique → kb_public`, `perso → kb_prive`, `pro/confidentiel → kb_prive` | `hermes_local/knowledge/knowledge_base.py` + `--collection` (`cli.py kb`), défaut `hermes_kb` ; pas de règles de routage par catégorie |
| Ingestion `ingest_pdf.py` / `ingest_document.py` : titres par ratio de police, tableaux Markdown, OCR pytesseract, chunks ~1000 cars par en-têtes, JSON `parsed_json/<sha256>.json` | `hermes_local/knowledge/knowledge_base.py` `extract_text_from_file` (`knowledge_base.py:74`, PDF/DOCX/PPTX/HTML/TXT/MD) + `chunk_text` 800 cars / recouvrement 100 (`knowledge_base.py:36-37`), sans OCR ni hiérarchie de titres |
| `embed_server.py` persistant `127.0.0.1:8082` + re-ranker CrossEncoder `bge-reranker-base` | Embeddings à la volée via Ollama (`ia_local.py:687`), mis en cache SQLite ; pas de serveur persistant ni de re-ranking |
| `answer_local.py` : llama.cpp `127.0.0.1:8081/v1/chat/completions`, sinon mode extractif | Génération via Ollama (`ia_local.py:556`), puis Mistral en secours |
| ChromaDB `C:/ia_runtime/00_lourd/kb/vector_db` (`kb_public` 124 836 chunks déclaré, `kb_prive` vide, `kb_technique` secours) + `kb_migrate_bgem3.py` (LOT=8) | `Config.VECTOR_DB_DIR` = `<smart-computer>/.hermes_local/kb/vector_db`, ChromaDB si installé sinon `SQLiteVectorStore` (`knowledge_base.py:261-273`) ; pas de script de migration dédié (le cache SQLite rend l'ingestion incrémentale idempotente) |
| `mcp_server.py` (280 l.) : 8 outils MCP exposés à Hermes (KB, traductions, feedback, vision, transcriptions) | `hermes_local/interfaces/mcp_server.py` : façade MCP stdio à 8 outils (2 méta-outils skills Patron A + `kb_recherche`, `kb_question`, `memoire_recall`, `memoire_remember`, `recherche_globale`, `contexte_prompt`) + `hermes_local/core/hermes_integration.py` : pont Hermes ↔ local (`hermes_chat/generate/translate/embeddings`, `HermesWorkflow`) ; synchro mémoire Hermes ↔ local via `memoire sync` (export/import JSON anti-doublon) |
| `orchestrator.py` + `dispatch.py` : surveillance de dossiers, inbox central `C:/ia_runtime/00_lourd/inbox`, `routes.json`, déplacements `copy2`+SHA-256+`unlink` | Pas d'équivalent (hors périmètre du dépôt) |
| `finance/` (`cash_flow_import.py`, `finance_ledger.py`, `finance_dashboard.py`, `finance.db`) | Pas d'équivalent ; côté dépôt, l'espace pro = documents/traduction/analyse (`cli.py analyse`, `examples/professionnel/`) |
| `vision_extract.py` (VLM `qwen2.5vl:3b`), `voice/process_inbox.py` (faster-whisper) | Modèle vision déclaré (`Config.DEFAULT_MODELS["vision"]`) mais pas de pipeline vision/voice dans le dépôt |
| Ollama `127.0.0.1:11434` (`qwen3.5:2b`, `bge-m3`, `qwen2.5vl:3b`), appels HTTP `requests` | Identique : `Config.OLLAMA_HOST`, `Config.OLLAMA_MODELS_REQUIRED`, `OllamaClient` (`ia_local.py:199`) |
| API Mistral = dernier recours payant | Identique : `MistralAPIClient` (`ia_local.py:477`), activé seulement si `MISTRAL_API_KEY` |
| OmegaT 6.1.1 (CAT GUI) | Hors périmètre code |

## Ce qui est identique des deux côtés

- Principe : Hermes (NOUS) comme interface, exécution locale gratuite et sécurisée, escalade API en dernier recours uniquement.
- Cache SQLite par SHA-256 en première couche de toutes les chaînes.
- Modèles Ollama identiques, même hôte `127.0.0.1:11434`, appels HTTP sans module `ollama`.
- Règles d'environnement : Windows 11 + git-bash, chemins natifs `C:/...`, isolation Python 3.14 (Hermes) vs 3.12 (venv), `uv` sans `pip`.
- Règle iCloud : jamais de `shutil.move` seul — `copy2` + SHA-256 + suppression de la source.

## État déclaré sur le PC (non vérifiable depuis ce dépôt)

`kb_public` : 124 836 chunks ; `kb_prive` : vide ; migration bge-m3 LOT=8 (~62 h estimée, checkpoints tous les 500 chunks) ; mémoire Hermes ~2 122/2 200 cars (96 %).

## Commandes de vérification à lancer sur le PC

```bash
# Ollama (souvent arrêté par l'updater : relancer `ollama serve` si besoin)
curl http://127.0.0.1:11434/api/tags

# Serveurs locaux du prototype
curl http://127.0.0.1:8082/health        # embed_server
curl http://127.0.0.1:8081/v1/models     # llama.cpp (answer_local)

# Base ChromaDB du prototype (hors iCloud)
ls C:/ia_runtime/00_lourd/kb/vector_db/

# Scripts pipeline, en simulation d'abord (toujours via le lanceur)
ia/07_tools/ia.sh cas_usages/traduction/code/bulk_translate.py --dry-run
ia/07_tools/ia.sh cas_usages/knowledge_base/code/kb_router.py --help

# Ce dépôt
python cli.py status
python -m pytest tests/ -q
./scripts/verify.sh
```

## Correspondance des espaces

| Besoin | Prototype PC | Ce dépôt |
|---|---|---|
| Espace pro (documents, traduction, analyse) | `cas_usages/traduction`, `cas_usages/travail`, `dispatch.py` | `cli.py translate/analyse`, `examples/professionnel/`, collection `kb_pro` |
| Espace privé (tâches, notes, sensibles) | `kb_prive` (routage `perso`/catégories privées), `hermes_local/securite/privacy.py` | `hermes_local/espaces/taches.py`, `cli.py taches/notes`, `hermes_local/securite/crypto.py`, collection `kb_prive` |
| Connaissance locale partagée | ChromaDB `kb_public` / `kb_prive` / `kb_technique` | `hermes_local/knowledge/knowledge_base.py` (`kb add/search/ask`), `Config.VECTOR_DB_DIR` |
| Pont vers Hermes | `mcp_server.py` (8 outils MCP) | `hermes_local/core/hermes_integration.py` + `cli.py` |
