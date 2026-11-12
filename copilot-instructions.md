# Instruction projet (à placer dans `.github/copilot-instructions.md`)

> Copier ce fichier tel quel dans le dépôt GitHub, sous `.github/copilot-instructions.md`.
> Si tu utilises aussi Claude Code / Codex, dupliquer le même contenu dans `CLAUDE.md` / `AGENTS.md` à la racine.

---

## Contexte du dépôt

Pipelines IA personnels d'Anthony Palairet :

- **Traduction** : `bulk_translate.py` (racine + version dans `ia/cas_usages/traduction/code/`). Chaîne de fallback : cache exact SQLite par SHA-256 → réutilisation floue (fuzzy) → Argos Translate local → API Mistral en dernier recours.
- **Knowledge Base (RAG)** : ingestion PDF → extraction PyMuPDF → chunks → embedding `bge-m3` → ChromaDB local.
- **Lanceur unifié** : `ia/07_tools/ia.sh <script.py>`.

## Environnement (règles strictes)

- **OS** : Windows 11, shell bash (git-bash/MSYS). Syntaxe POSIX uniquement dans les scripts.
- **Deux environnements Python strictement isolés** :
  - Interpréteur système « Hermes » : Python 3.14, **sans** dépendances pipeline. Ne jamais l'utiliser pour exécuter les scripts du projet.
  - **Venv projet** : `C:/Users/antho/iCloudDrive/ia/.venv` (Python 3.12, toutes les dépendances pipeline). Tout script passe par `ia.sh`.
- **Gestionnaire de paquets** : `uv 0.6.14`. **`pip` est absent** : utiliser `uv pip install <pkg>` ou `uv add <pkg>`.
- **Chemins** : les outils Python natifs exigent des chemins Windows (`C:/...`). **Jamais** de chemin MSYS (`/c/...`) dans un appel Python natif. `ia.sh` convertit automatiquement `/c/...` en `C:/...`.

## Exécution des scripts

Toujours via le lanceur :

```bash
ia/07_tools/ia.sh cas_usages/traduction/code/bulk_translate.py --config
```

Options fréquentes de `bulk_translate.py` : `--config`, `--dry-run`, `--simulate`, `--local-only`. Préférer `--dry-run` / `--simulate` avant toute exécution réelle.

## Règles de conduite (non négociables)

1. **État réel vérifié** : toute affirmation sur un état (fichier, service, données, résultat) doit être appuyée par une sortie d'outil réelle. Pas de fabrication plausible, jamais.
2. **Paralléliser** les opérations indépendantes ; sérialiser uniquement quand un appel dépend du résultat du précédent.
3. **iCloud** : `shutil.move` échoue silencieusement sur `C:\Users\antho\iCloudDrive\...` (iCloud restaure le fichier). Pour tout déplacement : copier → vérifier SHA-256 fichier par fichier → supprimer la source.
4. **Isolation** : ne jamais installer de dépendances pipeline dans l'environnement Hermes, ni l'inverse.

## Intégrations externes

- **Ollama (local)** : `http://127.0.0.1:11434`, binaire `C:\Users\antho\AppData\Local\Programs\Ollama\ollama.exe` (v0.40.14). Modèles : `qwen2.5:3b-instruct-q4_K_M` (génération), `qwen2.5vl:3b` (vision), `bge-m3` (embedding, appelé via API HTTP avec `requests`, **pas** de module Python `ollama`). Le service est souvent arrêté par l'updater : vérifier avec `curl http://127.0.0.1:11434/api/tags`, sinon relancer `ollama.exe serve` en arrière-plan.
- **API Mistral** : payante, dernier recours uniquement dans la chaîne de traduction. Ne jamais l'appeler en premier.
- **OmegaT 6.1.1** : intégration prévue des services Mistral ; outil batch séparé : `bulk_translate.py`.

## Pipelines de référence

### Traduction

```
Document brut → Extraction texte (PyMuPDF / python-docx / python-pptx)
→ SHA-256 par segment → Cache exact SQLite → Fuzzy → Argos Translate (local)
→ API Mistral (secours) → Écriture fichier traduit + mise à jour cache
```

### Knowledge Base (RAG)

- **Ingestion** : PDF → PyMuPDF → chunks → embedding `bge-m3` (Ollama, API HTTP).
- **Vector store** : ChromaDB local :
  - `C:/ia_runtime/00_lourd/kb/vector_db/kb_public` — 124 836 chunks (docs publics)
  - `kb_prive` — vide (docs internes)
  - `kb_technique` — base de repli
- **Routage** : `ia/cas_usages/knowledge_base/code/kb_router.py`.
- **Migration** : `kb_migrate_bgem3.py` (LOT=8, ~62 h). Ne pas relancer si un lot est en cours.

## Conventions de code

- Code pipeline compatible **Python 3.12** (version du venv) ; pas de syntaxe postérieure.
- Dépendances venv : `requests`, `python-docx`, `bs4`, `pypdf`, `python-pptx`, `reportlab`, `argostranslate`, `chromadb`, `pymupdf`, `pytesseract`.
- Interdire toute dépendance à `pip` ou au module `ollama` dans le code.
- Fichiers `.sh` en POSIX strict, sans extensions bashismes Windows.
- Toute PR/commit qui modifie un pipeline doit inclurer la preuve d'exécution (`--dry-run` ou `--simulate`) dans la description.

## Points de vigilance (rappel)

- Jamais de chemins `/c/...` pour Python natif.
- Jamais de fabrication de données : toute validation vient d'une sortie d'outil réelle.
- Jamais de déplacement iCloud sans SHA-256 vérifié.
- Isolation stricte Hermes (3.14) ↔ venv pipeline (3.12).
