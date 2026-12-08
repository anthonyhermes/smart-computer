# Instructions projet (AGENTS.md)

> Lu automatiquement par les agents de code (Vibe Code, Claude Code, Codex) à la racine du dépôt.
> Contenu repris de `copilot-instructions.md` (racine) et miroir de `.github/copilot-instructions.md` (GitHub Copilot) : en cas de mise à jour, modifier d'abord `copilot-instructions.md` à la racine, puis recopier le contenu ici.

---

## Commandes utiles

- Lancer les tests : `python -m pytest tests/ -q` (tournent sans Ollama ni ChromaDB)
- Smoke test (CI) : `python tests/smoke_test.py`
- Vérification de l'installation : `./scripts/verify.sh`
- Mises à jour : `./scripts/update.sh` (check par défaut), `./scripts/update.sh --apply` pour appliquer
- CLI unifiée : `python cli.py status` (inclut les ressources machine, l'état du benchmark et les stats hits/misses du cache), `python cli.py ressources` (CPU/RAM/disque + recommandations), `python cli.py <commande> --help`

---

## Contexte du dépôt

**Hermes Local** - Système d'intégration intelligente entre Hermes (NOUS) et l'exécution locale d'IA.

Pipelines IA personnels d'Anthony Palairet avec **fallback automatique** :

- **Génération** : Cache SQLite → Ollama local (qwen3.5) → API Mistral (dernier recours)
- **Traduction** : Cache exact SQLite par SHA-256 → réutilisation floue (fuzzy) → Argos Translate local → Ollama local → API Mistral en dernier recours.
- **Embeddings** : Cache SQLite → Ollama (bge-m3) local
- **Knowledge Base (RAG)** : ingestion PDF → extraction PyMuPDF → chunks → embedding `bge-m3` → ChromaDB local.
- **Lanceur unifié** : `ia/07_tools/ia.sh <script.py>` (compatible avec le système existant)

**Architecture Hermes Local** :
- `hermes_local/core/ia_local.py` : Module principal de gestion IA avec fallback intelligent
- `hermes_local/core/hermes_integration.py` : Pont entre Hermes et l'exécution locale
- `hermes_local/knowledge/knowledge_base.py` : Base de connaissances RAG locale (ChromaDB si dispo, sinon vector store SQLite maison, embeddings bge-m3 via Ollama)
- `hermes_local/espaces/taches.py` : Gestionnaire de tâches de l'espace privé (JSON local dans `<smart-computer>/.hermes_local/espace_prive/taches/`)
- `hermes_local/securite/crypto.py` : Chiffrement local Fernet/AES (`cryptography`), clé maître `Config.MASTER_KEY_FILE` (défaut `.hermes_local/.master_key`, chmod 600/ACL, jamais commitée ; keyring OS avec HERMES_KEYRING=1 ; HERMES_MASTER_KEY_FILE pour déplacer le fichier) ou mot de passe PBKDF2 ; binaires (PDF/images) chiffrés avec préfixe HBIN (rétrocompatible texte), clair recréé en 600 ; accès à la demande : `cli.py decrypt --fichier x.enc --stdout` (aucun fichier créé) et `cli.py grep-enc "terme" [--dossier ...]` (recherche dans les .enc, déchiffrement en mémoire, aucun clair écrit) ; pour travailler sur un ensemble : `cli.py decrypt-dir --dossier X [--sortie DIR]` (dossier de travail temporaire 0700, fichiers 0600) puis `cli.py encrypt-dir --dossier DIR [--supprimer-clair]` pour rechiffrer — formats ouverts (JSON/CSV/texte + Fernet, clé locale) : aucun enfermement propriétaire
- `cli.py` : CLI unifiée (`python cli.py status|init|espaces|classer|scan|chat|translate|analyse|kb|taches|notes|encrypt|decrypt`)
- `hermes_local/interfaces/server.py` : API HTTP **loopback uniquement** (127.0.0.1, refus de 0.0.0.0) avec token (`<smart-computer>/.hermes_local/.api_token`, chmod 600), contrôle Host/Origin, pas de CORS, écriture désactivée par défaut (`Config.LOCAL_API_ALLOW_WRITE=False`) + mini UI web sur `GET /`
- `hermes_local/espaces/memoire.py` : mémoire long terme (JSON + collection KB `hermes_memoire`), injectée via `chat --memoire`
- `hermes_local/espaces/sessions.py` : sessions de chat persistantes (`chat --session <id>`)
- `hermes_local/knowledge/recherche.py` : recherche globale unifiée (kb, mémoire, tâches, notes, agenda, contacts, projets)
- `hermes_local/espaces/scheduler.py` : rappels/réccurences/échéances locaux (JSONL de notifications) ; action récurrente `hermes_local/espaces/veille` (params {cible: all|sources|sujet_id, ...}, exécutée in-process, aucun script) ; + action `surveillance_ressources` (fréquences horaire/quotidien/hebdo : mesure réelle historisée via `ressources.saturation_persistante()`, notifie une fois par épisode de saturation permanente en proposant le modèle léger — `cli.py ressources surveiller` ; auto-pilote opt-in `HERMES_AUTO_PILOTE=1` : télécharge alors le modèle léger via l'API locale pour une bascule immédiate, jamais de suppression)
- `hermes_local/espaces/skills.py` : registre de skills appelables (écriture gérée par `write` + `allow_write`)
- `hermes_local/interfaces/office_addin.py` + `addins/` : complément Office.js (task pane Word/Excel/PowerPoint 2019, sideload via `cli.py addin manifest`) servi par `hermes_local/interfaces/server.py` sur `/addin/*` (statique, loopback, sans token Bearer) ; consigne sur la sélection du document via `POST /api/office/assist` (token) + skill `office_assist` ; insertion dans le document côté client (`setSelectedDataAsync`) ; `cli.py addin office-js` télécharge office.js en local (volet hors-ligne) — voir `docs/07-addin-office.md`
- `hermes_local/securite/sandbox.py` : exécution de code Python en subprocess isolé (réseau bloqué, timeout, env sans secrets)
- `hermes_local/interfaces/web.py` : fetch/résumé de pages web — réseau UNIQUEMENT sur appel explicite (`--local-only` refuse tout réseau)
- `hermes_local/espaces/agenda.py` : agenda JSON + export/import iCalendar ; `hermes_local/espaces/projets.py` : kanban/jalons/budget ; `hermes_local/espaces/contacts.py` : CRM léger
- `hermes_local/knowledge/ner.py` : entités (regex dates/montants/emails/téls/URLs + IA locale) ; `hermes_local/knowledge/vision.py` : modèle vision Ollama local ; `hermes_local/knowledge/diff_docs.py` : comparaison de documents ; `hermes_local/knowledge/generation_docs.py` : templates + export PDF (reportlab) ; `hermes_local/knowledge/mails.py` : lecture .eml/mbox locale
- `hermes_local/securite/vault.py` : mots de passe chiffrés au repos (LocalCrypto) ; `hermes_local/securite/backup.py` : sauvegarde chiffrée octet par octet + manifest SHA-256 + restauration
- `hermes_local/espaces/finances.py`, `hermes_local/espaces/habitudes.py` (+ journal chiffré `.enc`), `hermes_local/espaces/veille.py` (sources de veille dans un fichier JSON de données éditable à la main `sources.json`, indépendantes des sujets : `cli.py veille source add|list|rm|run` ; sujets de veille internet : littérature arXiv/Crossref, actus web+RSS, documents filetype:pdf téléchargés en local, `cli.py veille sujet add|list|rm` + `veille run|chercher` + `veille planifier <all|sources|id> --frequence quotidien` -> job scheduler action "veille" exécuté in-process, aucun script ; résultats -> KB ; + RSS + signets -> KB), `hermes_local/interfaces/voix.py` (whisper/espeak-ng/piper si présents), `hermes_local/knowledge/imports.py` (Obsidian/Todoist/CSV), `hermes_local/espaces/dashboard.py`, `hermes_local/knowledge/relecture.py`
- `hermes_local/core/config.py` : Configuration centralisée (inclut `MASTER_KEY_FILE`)
- `hermes_local/systeme/catalogue_modeles.py` : catalogue vivant des modèles Ollama (candidats par rôle : taille, qualité 1-5, contexte) ; `meilleur_modele()` choisit selon le budget RAM (min(75 % libre, 40 % totale) − marge `Config.RAM_HEADROOM_GO` (défaut 1 Go), filtre sur la RAM estimée `taille × Config.RAM_RUNTIME_FACTOR` (défaut 1,3 — couvre le cache KV), tri qualité puis perf mesurée puis légèreté) ; `draft_pour()` génère le Modelfile `DRAFT` (décodage spéculatif Ollama) ; `cli.py ressources catalogue [--actualiser|--renouveler]` vérifie le registre Ollama et (`--renouveler`) découvre les nouveautés de l'offre (familles suivies `HERMES_CATALOGUE_FAMILLES`, >= génération du catalogue, hors familles spécialisées, <= `HERMES_CATALOGUE_TAILLE_MAX` Go) (registry.ollama.ai, réseau explicite uniquement) et met en cache tailles réelles/existence dans `Config.CATALOGUE_MODELES_FICHIER` — pour proposer une nouvelle génération (ex. qwen10) il suffit d'ajouter une entrée au catalogue ; nouveautés découvertes : score LIVE via la validation communautaire Hugging Face (`scores_live.py` : téléchargements -> 1-5, échec -> heuristique par taille, champ `source_score`)
- `hermes_local/systeme/benchmark.py` : benchmark local réel de TOUS les modèles de génération installés (tok/s via /api/generate, MÉDIANE de `Config.BENCH_RUNS` runs (défaut 3), RAM via /api/ps, prompt de référence température 0) ; cache horodaté `Config.BENCH_MODELES_FICHIER`, périmé au-delà de `Config.BENCH_MAX_AGE_JOURS` jours (défaut 7 — `bench_perime()`/`infos_bench()`, état et conseil affichés dans `cli.py ressources`) ; `cli.py ressources bench [--runs N] [--si-perime]` — à qualité égale, le plus rapide MESURÉ gagne dans la sélection ; le setup le lance en fin d'étape 5
- `hermes_local/systeme/ressources.py` : ressources machine (CPU, RAM, disque, psutil optionnel) : profil léger/standard/confort, GPU/VRAM détecté (nvidia-smi/rocm-smi/Apple Silicon/vulkaninfo/CIM Windows `Win32_VideoController`/HERMES_VRAM_GO — budget VRAM pris en compte pour le choix), modèle de génération conseillé (`chat --model auto`, `cli.py ressources modele [--tache <t>] [--draft]` — également utilisé par `setup_hermes.sh` pour télécharger le modèle adapté à l'installation ; `--tache` route les tâches légères (résumé, NER, classification...) vers le modèle léger si la machine est modeste, `--draft` affiche le Modelfile DRAFT de décodage spéculatif), limites OCR — exposé via `cli.py ressources` et la section `machine` de `cli.py status` ; + surveillance de saturation : les mesures réelles sont historisées (`Config.SATURATION_HISTOIRE_FICHIER`) à chaque `chat --model auto` ET par le scheduler, et après `Config.SATURATION_CONSECUTIFS_MIN` contrôles saturés consécutifs, la saturation est "permanente" et un conseil propose de basculer durablement sur `Config.MODELE_GENERATION_LEGER` ; `HERMES_AUTO_PILOTE_CONFIG=1` : l'auto-pilote écrit en plus la recommandation dans `<smart-computer>/.hermes_local/config_local.py`
- `tests/` : Tests unitaires pytest (tournent sans Ollama ni ChromaDB)
- `examples/` : Exemples concrets pour espace pro et privé

## Environnement (règles strictes)

- **OS** : Windows 11, shell bash (git-bash/MSYS). Syntaxe POSIX uniquement dans les scripts.
- **Deux environnements Python strictement isolés** :
  - Interpréteur système « Hermes » : Python 3.14, **sans** dépendances pipeline. Ne jamais l'utiliser pour exécuter les scripts du projet.
  - **Venv projet** : `C:/Users/antho/iCloudDrive/ia/.venv` (Python 3.12, toutes les dépendances pipeline). Tout script passe par `ia.sh`.
- **Gestionnaire de paquets** : `uv` récent (>= 0.9 ; dernière connue 0.13.7, nov. 2026 — mise à jour via `uv self update`). **`pip` est absent** du venv pipeline : utiliser `uv pip install <pkg>` ou `uv add <pkg>`.
- **Chemins** : les outils Python natifs exigent des chemins Windows (`C:/...`). **Jamais** de chemin MSYS (`/c/...`) dans un appel Python natif. `ia.sh` convertit automatiquement `/c/...` en `C:/...`.

## Exécution des scripts

### Nouveau système (Hermes Local)

```bash
# Depuis le dépôt smart-computer
python3 cli.py status  # tester (services + ressources machine)
python3 examples/professionnel/traduction_document.py --fichier document.txt --lang fr-en
python3 examples/prive/organisateur_notes.py --dossier ~/Notes --tout
```

### Mises à jour

```bash
./scripts/update.sh           # check : versions actuelles + mises à jour disponibles, sans rien modifier
./scripts/update.sh --apply   # applique uv, deps Python, modèles Ollama (Config.OLLAMA_MODELS_REQUIRED), puis scripts/verify.sh
```

### Système existant (compatible)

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
5. **Nouveau code** : tout nouveau code doit suivre l'architecture Hermes Local (`hermes_local/core/ia_local.py` + `hermes_local/core/hermes_integration.py`, et les modules dédiés `hermes_local/knowledge/knowledge_base.py`, `hermes_local/espaces/taches.py`, `hermes_local/securite/crypto.py`, `cli.py`)
6. **Chiffrement** : les données sensibles de l'espace privé passent par `hermes_local/securite/crypto.py` ; jamais de clé maître, mot de passe ou `.env` commité (`.gitignore` couvre `.hermes_local/`, `*.key`, `config_local.py`, `.env`)
7. **Tests** : toute évolution de pipeline est accompagnée de tests dans `tests/` (`python -m pytest tests/ -q`) ; les tests ne doivent pas dépendre d'Ollama/ChromaDB (utiliser des embeddings simulés et le backend SQLite)
8. **CLI** : les nouvelles fonctionnalités doivent être exposées dans `cli.py` (sous-commandes) en plus de leur module
9. **Mises à jour non bloquantes** : lancer `./scripts/update.sh` (mode check par défaut, `--apply` pour appliquer) en début de session ; **jamais de pin `==` dans `requirements.txt`** (planchers `>=` uniquement, test `tests/test_requirements.py`) ; reproductibilité via `requirements.lock` (généré par `uv pip compile --generate-hashes`, vérifié en CI avec pip-audit) ; la CI vérifie la résolution des dépendances à chaque PR ; uv/git/Ollama se mettent à jour via leurs canaux officiels

## Intégrations externes

- **Ollama (local)** : `http://127.0.0.1:11434`, binaire `C:\Users\antho\AppData\Local\Programs\Ollama\ollama.exe` (v0.40.16, nov. 2026). Modèles : `qwen3.5:2b` (génération), `glm-ocr` (vision/OCR documents, 0,9B), `bge-m3` (embedding, appelé via API HTTP avec `requests`, **pas** de module Python `ollama`). Le service est souvent arrêté par l'updater : vérifier avec `curl http://127.0.0.1:11434/api/tags`, sinon relancer `ollama.exe serve` en arrière-plan.
- **API Mistral** : payante, dernier recours uniquement dans la chaîne de fallback. Ne jamais l'appeler en premier.
- **OmegaT 6.1.1** : intégration prévue des services Mistral ; outil batch séparé : `bulk_translate.py`.

## Pipelines de référence

### Génération de texte (Nouveau)

```
Prompt utilisateur → Cache SQLite → Ollama local → API Mistral (secours) → Mise à jour cache
```

### Traduction (Nouveau)

```
Texte source → Cache exact (SHA-256) → Cache fuzzy (par chunk, seuil 0.97, scan borné FUZZY_SCAN_LIMIT + éviction LRU FUZZY_MAX_ENTRIES) → Ollama local → Argos Translate → API Mistral (secours, opt-in) → Mise à jour cache ; documents longs découpés en chunks (~2000 car., IAManager.translate_document) ; `cli.py translate --sensible` = local-only sans cache
```

### Knowledge Base (RAG)

- **Nouveau module** : `hermes_local/knowledge/knowledge_base.py` dans ce dépôt (ingestion → `chunk_text` → embeddings `bge-m3` via `hermes_local/core/ia_local` → ChromaDB local, fallback `SQLiteVectorStore`). La CLI expose `python cli.py kb add|search|ask|stats|dedup`.
- **Ancien pipeline** (hors dépôt) : ChromaDB local :
  - `C:/ia_runtime/00_lourd/kb/vector_db/kb_public` — 124 836 chunks (docs publics)
  - `kb_prive` — vide (docs internes)
  - `kb_technique` — base de repli
- **Routage** : `ia/cas_usages/knowledge_base/code/kb_router.py`.
- **Migration** : `kb_migrate_bgem3.py` (LOT=8, ~62 h). Ne pas relancer si un lot est en cours.

## Conventions de code

- Code pipeline compatible **Python 3.12** (version du venv) ; pas de syntaxe postérieure.
- **Nouveau code** : utiliser les modules `hermes_local/core/ia_local.py` et `hermes_local/core/hermes_integration.py`
- Dépendances venv : `requests`, `python-docx`, `bs4`, `pypdf`, `python-pptx`, `reportlab`, `argostranslate`, `chromadb`, `pymupdf`, `rapidocr-onnxruntime` (OCR par défaut, pack latin ONNX), `pytesseract` (fallback OCR), `cryptography` (chiffrement), `pytest` (tests).
- **Nouveaux paquets** : `uv add <pkg>` ou `uv pip install <pkg>`
- Interdire toute dépendance à `pip` ou au module `ollama` dans le code.
- Fichiers `.sh` en POSIX strict, sans extensions bashismes Windows.
- Toute PR/commit qui modifie un pipeline doit inclure la preuve d'exécution (`--dry-run` ou `--simulate`) dans la description.

## Points de vigilance (rappel)

- Jamais de chemins `/c/...` pour Python natif.
- Jamais de fabrication de données : toute validation vient d'une sortie d'outil réelle.
- Jamais de déplacement iCloud sans SHA-256 vérifié.
- Isolation stricte Hermes (3.14) ↔ venv pipeline (3.12).
- **Nouveau** : Toujours utiliser le pattern de fallback (local → API) dans les nouveaux développements.
- **RAG** : l'ingestion de documents passe par `hermes_local/knowledge/knowledge_base.py` (`kb.add_file` → chunks 800 car. + overlap → embeddings bge-m3 → ChromaDB/SQLite) ; ne jamais réimplémenter un vector store ailleurs.
- **Chiffrement** : pour tout fichier sensible de l'espace privé, chiffrer avec `crypto.LocalCrypto` (clé maître locale par défaut).

## Architecture Hermes Local

### Modules principaux

1. **`hermes_local/core/ia_local.py`** :
   - `IAConfig` : Configuration centralisée
   - `IACache` : Cache SQLite pour réponses et embeddings
   - `OllamaClient` : Client HTTP pour Ollama
   - `ArgosTranslateClient` : Client pour Argos Translate
   - `MistralAPIClient` : Client pour API Mistral
   - `IAManager` : Gestionnaire principal avec fallback automatique

2. **`hermes_local/core/hermes_integration.py`** :
   - `TaskType` : Types de tâches (GENERATION, TRADUCTION, EMBEDDING, CHAT, CUSTOM)
   - `TaskPriority` : Niveaux de priorité
   - `TaskConfig` : Configuration des tâches
   - `TaskResult` : Résultat des tâches
   - `HermesLocalBridge` : Pont entre Hermes et l'exécution locale
   - `HermesWorkflow` : Gestion de workflows multi-étapes

3. **`hermes_local/knowledge/knowledge_base.py`** (RAG local) :
   - `KnowledgeBase` : `add_file`/`add_text`/`search`/`ask`/`deduplicate`/`stats`/`list_documents`/`delete_document`/`clear`
   - `SQLiteVectorStore` : fallback si ChromaDB absent (cosinus en pur Python, signatures par buckets pour la dédup)
   - `chunk_text`, `extract_text_from_file`, `cosine_similarity`, `text_signature`
   - Backend ChromaDB si installé, sinon SQLite dans `Config.VECTOR_DB_DIR`

4. **`hermes_local/espaces/taches.py`** (espace privé) :
   - `TaskManager` : `add`/`list`/`get`/`update`/`set_statut`/`complete`/`delete`/`extract_from_text`/`export_markdown`/`stats`
   - `Tache`, `Statut` (a_faire/en_cours/faite/annulee), `Priorite` (haute/moyenne/basse)
   - Stockage JSON : `Config.PRIVE_TACHES_DIR/taches.json`

5. **`hermes_local/securite/crypto.py`** (chiffrement local) :
   - `LocalCrypto` : `encrypt_text`/`decrypt_text`, `encrypt_file`/`decrypt_file` (`.enc`, chmod 600), `is_encrypted_file`, `generate_key`
   - Clé maître : argument > `HERMES_MASTER_KEY` > `Config.MASTER_KEY_FILE` ; alternative mot de passe PBKDF2 (sel dans l'en-tête `HPWD`)
   - Dépendance : `cryptography` (Fernet)

6. **`cli.py`** (point d'entrée unifié) :
   - Sous-commandes : `status`, `chat`, `translate`, `analyse`, `kb add|search|ask|stats|list|rm|dedup|clear`, `taches add|list|done|rm|extract|export|stats`, `notes`, `encrypt`, `decrypt`
   - `python cli.py <commande> --help` pour le détail

7. **`hermes_local/core/config.py`** :
   - Configuration centralisée avec valeurs par défaut
   - Support des variables d'environnement (`BASE_DIR`, `OLLAMA_HOST`, `MISTRAL_API_KEY`, `HERMES_MASTER_KEY`, `LOG_LEVEL`)
   - Chemins pour espace pro et privé, `VECTOR_DB_DIR`, `MASTER_KEY_FILE`

### Exemples

- `examples/professionnel/traduction_document.py` : Traduction avec fallback
- `examples/professionnel/analyser_document.py` : Analyse complète de documents
- `examples/prive/organisateur_notes.py` : Organisation de notes personnelles
- `examples/prive/gestionnaire_taches.py` : Gestion de tâches personnelles (ajout, extraction IA, export Markdown)

### Intégration avec Hermes

Pour utiliser depuis Hermes :

```python
# Dans un script appelé par Hermes
from hermes_local.core.hermes_integration import hermes_chat, hermes_translate, hermes_generate

# Chat
result = hermes_chat(messages, model="qwen3.5:2b")

# Traduction
result = hermes_translate(text, from_lang="fr", to_lang="en")

# Génération
result = hermes_generate(prompt, temperature=0.7)
```
- Garde-fou anti-fuite : `HERMES_LOCAL_ONLY=1` (Config.LOCAL_ONLY / IAConfig.LOCAL_ONLY) désactive l'API Mistral partout et refuse tout réseau (web/veille) ; `--local-only` par commande, `--sensible` sur `chat`/`kb ask` (no-cache + session non persistée)
- `hermes_local/knowledge/ingestion.py` : section TRI avec entrée unique `<smart-computer>/.hermes_local/tri/input` (Config.INGEST_DIR ; l'ancienne `<smart-computer>/.hermes_local/inbox` est migrée auto), `cli.py ingest` scanne le CONTENU (OCR si PDF scanné, aperçu limité aux `Config.OCR_PREVIEW_MAX_PAGES` premières pages ; l'indexation KB relit tout le document) pour classer pro/privé, déplacer et indexer (KB par espace) ; sensibles (fiscal/banque/paie/médical) : mode `fichier` (défaut, Config.SENSIBLE_MODE) -> .enc chiffré au repos, non indexé, jamais en clair ; mode `dossier` (historique, `cli.py ingest --mode-sensible dossier` / HERMES_SENSIBLE_MODE=dossier) -> `espace_prive/verrouille/<categorie>/` verrouillé chmod 700 / ACL, fichiers EN CLAIR et indexés KB privée ; règles de classement = REGLES par défaut + règles perso prioritaires dans `<BASE_DIR>/regles_classement.json` (jamais committé), `cli.py classer <fichiers>` prévisualise sans déplacer, `cli.py classer --regles` liste les règles actives, `hermes_local/espaces/espaces.py` crée aussi les dossiers des catégories perso ; si aucune règle ne matche, rapprochement avec les entités Hermes connues via le moteur de tri strict (tri._candidats_entites, seuils TRI_MIN_CONFIDENCE_AXE / TRI_MIN_SCORE_GAP, doute pro/privé niveau 1) AVANT l'IA locale : match clair -> catégorie existante projets/clients ; doute -> fichier INTACT dans le sas tri/attente/validation/ avec sidecar `.tri.json` au format tri strict (source `ingest-entites`, candidats + scores + propositions), visible par `cli.py tri attente` et tranché par `cli.py tri valider` (indexé exactement une fois) ; ordre complet : règles > entités > IA > défaut
- `hermes_local/knowledge/scan.py` : scan LECTURE SEULE du disque (racine par défaut = dossier utilisateur ; exclusions : dossiers/fichiers cachés, .git, node_modules, venvs, AppData, `<smart-computer>/.hermes_local` lui-même) pour trouver les fichiers utiles : usage "kb" (documents indexables, avec indicateur "déjà indexé KB"), "suivi" (todo/notes/journal/budget... repérés par le nom), "chiffre" (.enc listés sans être lus) ; classement espace/catégorie par les mêmes règles que l'ingestion (par le nom, ou par le contenu avec `--contenu`) ; catalogue persisté dans `Config.SCAN_FILE` (`<smart-computer>/.hermes_local/scan/scan.json`) pour rendre `--nouveaux` incrémental ; exposé via `cli.py scan [--dossier ...] [--usage tous|kb|suivi|chiffre] [--ext pdf,md] [--profondeur N] [--taille-max Mo] [--contenu] [--nouveaux] [--no-kb] [--no-sauvegarde] [--copier-inbox] [--json] [--rapport F]` ; le scan ne déplace/supprime JAMAIS rien, et `--copier-inbox` ne fait que COPIER (shutil.copy2) les fichiers trouvés vers Config.INGEST_DIR (originaux conservés, même sur clé USB/disque externe)
- `hermes_local/knowledge/tri.py` : tri STRICT (`cli.py tri analyser|traiter|attente|valider|categorie`) en complément de `ingest` — point d'entrée Hermes pour créer/valider catégories et sous-catégories (l'IA ne crée jamais de dossier) ; seuils `Config.TRI_MIN_CONFIDENCE` (0.75) / `TRI_MIN_SCORE_GAP` (0.15) -> état `a_valider` ; arbitrage Projet > Personne > Thème pour le chemin physique (autres axes en tags) ; sas verrouillé `tri/attente/validation/` (états `a_valider`/`nouvelle_categorie`/`attente`, non indexés, scheduler `ingest_dossier` + `{"tri_strict": true}`) ; sensibles protégés dès le sas (verrouille/ ou .enc) ; nommage `AAAA-MM-JJ_Categorie_Emetteur.ext` ; sous-dossiers Personne Identite/Banque_Fiscal/Sante/Paie ; dédup SHA-256 (`tri/indexes.json`, indexation exactement une fois) (compléments : décision pro/privé explicite au niveau 1 avec les mêmes seuils ; seuils par axe TRI_MIN_CONFIDENCE_AXE + log des scores tri/scores.jsonl pour calibration ; sensibilité découplée TRI_SENSIBLE_MIN_SCORE ; TTL du sas TRI_ATTENTE_TTL_JOURS + `tri purger` ; stabilité avant hash TRI_FICHIER_STABLE_S ; doublon = copie + doublon_de ; audit tri/decisions.jsonl ; boucle de retour `tri reclasser` + règles perso ; renommage uniquement au placement final, collision _02, date_source document/ingestion)
- `hermes_local/espaces/espaces.py` : arborescence des espaces pro/privé avec section `[tri]` en tête (`tri/input/` + destinations), `cli.py init` la crée sous `<smart-computer>/.hermes_local` (et verrouille `espace_prive/verrouille/` en 700, migre l'ancienne inbox), `cli.py espaces` l'affiche (destinations du tri avec fichiers triés/ingérés en vert si terminal couleur) + collections KB séparées par espace (`hermes_kb_pro` / `hermes_kb_prive`, `kb ... --espace pro|prive` ; `ingest` y route par défaut, `--collection` force une collection unique)
