# 03 — Prototype local (PC) et correspondance avec ce dépôt

Cette page met en correspondance le prototype installé sur le PC Windows (`C:\Users\antho\...`, hors dépôt) et les modules versionnés ici. Les éléments du PC ne sont **pas dans ce dépôt** : ils restent exécutés via le lanceur `ia/07_tools/ia.sh` et le venv projet `C:/Users/antho/iCloudDrive/ia/.venv` (Python 3.12).

## Cartographie

| Prototype PC (hors dépôt) | Équivalent dans ce dépôt |
|---|---|
| `ia/07_tools/ia.sh <script.py>` (lanceur venv 3.12, convertit `/c/...` en `C:/...`) | Exécution directe avec le Python du projet (`python cli.py ...`) ; `install.sh` crée le venv |
| `bulk_translate.py` (`--config`, `--dry-run`, `--simulate`, `--local-only`) | `cli.py translate --fichier ... --local-only` + `ia_local.py` (`IAManager.translate`) ; découpage par chunks dans `examples/professionnel/traduction_document.py` |
| `ia/cas_usages/knowledge_base/code/kb_router.py` (routage `kb_public` / `kb_prive` / `kb_technique`) | `knowledge_base.py` + option `--collection` de `cli.py kb` (une collection par espace) |
| ChromaDB `C:/ia_runtime/00_lourd/kb/vector_db` | `Config.VECTOR_DB_DIR` (`~/.hermes_local/kb/vector_db`), backend ChromaDB si installé, sinon `SQLiteVectorStore` |
| `kb_migrate_bgem3.py` (migration embeddings, LOT=8) | Incrémental : chaque `kb add` embarque via `bge-m3` avec cache SQLite ; pas de script de migration dédié |
| Ollama `http://127.0.0.1:11434`, modèles `qwen2.5:3b-instruct-q4_K_M`, `qwen2.5vl:3b`, `bge-m3` | `Config.OLLAMA_HOST` + `Config.OLLAMA_MODELS_REQUIRED` (mêmes modèles), appels HTTP via `requests` dans `ia_local.py` (`OllamaClient`) — aucun module Python `ollama` |
| API Mistral (dernier recours payant) | `MistralAPIClient` (`ia_local.py:477`), activé seulement si `MISTRAL_API_KEY` est défini |
| OmegaT 6.1.1 (CAT, GUI projets) | Hors périmètre code ; le lot batch est couvert par la CLI `translate` |

## État déclaré sur le PC (non vérifiable depuis ce dépôt)

Ces valeurs viennent du poste local et doivent être revérifiées sur la machine avant toute décision :

- `kb_public` : 124 836 chunks ; `kb_prive` : vide ; `kb_technique` : secours
- Migration `bge-m3` : LOT=8, durée estimée ~62 h — ne pas relancer si un lot est en cours
- Mémoire persistante Hermes : ~2 122 / 2 200 caractères utilisés

## Commandes de vérification à lancer sur le PC

```bash
# Ollama (souvent arrêté par l'updater : relancer `ollama serve` si besoin)
curl http://127.0.0.1:11434/api/tags

# Base ChromaDB du prototype
ls C:/ia_runtime/00_lourd/kb/vector_db/

# Scripts pipeline existants, en simulation d'abord (toujours via le lanceur)
ia/07_tools/ia.sh cas_usages/traduction/code/bulk_translate.py --dry-run
ia/07_tools/ia.sh cas_usages/knowledge_base/code/kb_router.py --help

# Ce dépôt, vérification locale
python cli.py status
python -m pytest tests/ -q        # tests sans Ollama ni ChromaDB (backend SQLite, embeddings simulés)
./verify.sh
```

## Correspondance des espaces

| Besoin | Prototype PC | Ce dépôt |
|---|---|---|
| Espace pro (documents, traduction, analyse) | `ia/cas_usages/traduction`, `.../travail` | `cli.py translate/analyse`, `examples/professionnel/`, collection `kb_pro` |
| Espace privé (tâches, notes, sensibles) | `ia/cas_usages/...` personnels | `taches.py`, `cli.py taches/notes`, `crypto.py`, collection `kb_prive` |
| Connaissance locale partagée | ChromaDB `kb_public` (124 836 chunks déclaré) | `knowledge_base.py` (`kb add/search/ask`), `Config.VECTOR_DB_DIR` |
