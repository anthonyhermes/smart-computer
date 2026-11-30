# Hermes Local - Intégration intelligente avec Hermes (NOUS)

**Hermes Local** est un système qui vous permet d'utiliser **Hermes (NOUS)** comme interface principale tout en exécutant le travail récurrent en local, avec une escalade automatique vers une API externe (gérée par Hermes) si nécessaire.

## 🎯 Objectifs

- ✅ **Conserver Hermes comme interface** : Continuer à utiliser l'interface conversationnelle de Hermes
- ✅ **Travail récurrent en local** : Exécuter les tâches courantes sur votre machine (gratuite, sécurisée, rapide)
- ✅ **Escalade automatique** : Si le local échoue, basculer automatiquement vers l'API externe
- ✅ **Cache intelligent** : Éviter de refaire les mêmes calculs
- ✅ **Connaissance locale** : Construire et maintenir une base de connaissances locale (RAG : ChromaDB, fallback SQLite)
- ✅ **Organisation pro/privé** : Tâches, notes et documents structurés via une CLI unifiée
- ✅ **Chiffrement local** : Protéger les fichiers sensibles (Fernet/AES) sans quitter la machine

## 🗺️ Architecture

```mermaid
flowchart TD
    HERMES["🧠 HERMES (NOUS)<br/>interface conversationnelle"]

    subgraph BRIDGE["HERMES LOCAL BRIDGE — points d'entrée"]
        CLI["💻 CLI unifiée<br/>python cli.py ..."]
        API["🔌 API loopback<br/>cli.py serve : 127.0.0.1 + token, écriture désactivée"]
        ADDIN["📎 Complément Office<br/>volet Word / Excel / PowerPoint 2019"]
    end

    subgraph ESPACES["Espaces pro / privé — données locales (~/.hermes_local)"]
        PRO["💼 Espace pro<br/>documents triés (ingest), projets, contacts, KB pro"]
        PRIVE["🔒 Espace privé<br/>tâches, agenda, notes, finances, habitudes, journal chiffré,<br/>mémoire long terme, sessions, veille, scheduler, skills"]
    end

    subgraph MOTEUR["Moteur IA — chaîne de fallback"]
        CACHE["💾 Cache SQLite (SHA-256)"]
        OLLAMA["🦙 Ollama local<br/>génération, traduction, embeddings bge-m3, vision"]
        MISTRAL["☁️ API Mistral<br/>opt-in explicite, dernier recours"]
        CACHE --> OLLAMA --> MISTRAL
    end

    subgraph STOCK["Stockage — connaissances et sécurité"]
        KB["📚 Base de connaissances RAG<br/>ChromaDB ou vector store SQLite"]
        SEC["🛡️ Chiffrement Fernet/AES, vault, backup chiffré,<br/>sandbox de code, détection PII (privacy)"]
    end

    HERMES --> BRIDGE
    BRIDGE --> ESPACES
    BRIDGE --> MOTEUR
    ESPACES --> KB
    MOTEUR --> KB
    ESPACES --- SEC
```

## 📦 Stratégie de Fallback

Le système utilise une **chaîne de fallback intelligente** :

### Pour la génération de texte :
1. **Cache** → Vérifie si la réponse est déjà en cache (SHA-256 du prompt)
2. **Ollama** → Utilise les modèles locaux (qwen3.5, etc.)
3. **API Mistral** → Dernier recours, **uniquement si opt-in explicite** (`HERMES_ALLOW_API_FALLBACK=1` + clé configurée). Désactivé par défaut : aucune donnée ne quitte la machine sans votre accord.

### Pour la traduction :
1. **Cache** → Vérifie si la traduction existe déjà
2. **Ollama** → Traduction via modèle local
3. **Argos Translate** → Traduction hors ligne (si installé)
4. **API Mistral** → Traduction via API externe (opt-in `HERMES_ALLOW_API_FALLBACK=1` uniquement)

### Pour les embeddings :
1. **Cache** → Vérifie si l'embedding existe
2. **Ollama** → Génération via bge-m3 local

## 💻 Machine modeste : le premium partout

La mission du projet : offrir une expérience **premium** (interface Hermes, base de connaissances locale, organisation pro/privé, chiffrement) **même sur du matériel qui ne l'est pas** — gratuitement, en local, sans envoyer de données au cloud (l'escalade vers l'API externe reste un opt-in explicite).

Le système mesure la machine (CPU, RAM, disque, GPU/VRAM) et choisit automatiquement le meilleur modèle local :

| RAM totale | Cœurs | Profil | Modèle conseillé (exemples) |
|---|---|---|---|
| < 16 Go | < 4 | `léger` | `qwen3.5:0.8b`, `qwen2.5:1.5b-instruct-q4_K_M` (repli `HERMES_MODELE_GENERATION_LEGER`) |
| 16–31 Go | ≥ 4 | `standard` | `qwen3.5:2b` / `qwen3.5:4b` |
| ≥ 32 Go | ≥ 8 | `confort` | `qwen3.5:9b` et au-delà selon le budget |
| GPU dédié | — | + VRAM | budget porté à 90 % de la VRAM (NVIDIA / AMD / Vulkan / CIM Windows) |

Commandes utiles :

- `python cli.py ressources modele` — modèle conseillé pour CETTE machine (`--json`, `--tache <tâche>` pour le routage léger/lourd, `--draft` pour le décodage spéculatif via Modelfile `DRAFT`)
- `python cli.py ressources bench` — benchmark réel (tok/s médian de plusieurs runs) de **tous** les modèles de génération installés ; la sélection s'appuie dessus (`--runs N`, `--si-perime`)
- `python cli.py chat --model auto "..."` — choisit le modèle selon la RAM réellement disponible à l'instant T (bascule sur le modèle léger sous `HERMES_RAM_LIBRE_MIN_GO`)
- Réglages fins : `HERMES_RAM_HEADROOM_GO` (marge OS déduite du budget, défaut 1 Go), `HERMES_RAM_RUNTIME_FACTOR` (RAM estimée = taille × facteur, défaut 1,3 pour couvrir le cache KV), `HERMES_BENCH_RUNS` (défaut 3), `HERMES_BENCH_MAX_AGE_JOURS` (défaut 7)

## 📱 Version iPhone (iOS, TestFlight)

Une app iOS **100 % locale** (SwiftUI, zéro dépendance tierce, zéro réseau) embarque le cœur de Hermes Local sur iPhone 14 : espaces pro/privé, tâches, notes, agenda, base de connaissances (recherche plein texte FTS5) et coffre chiffré AES-256-GCM (clé dans le Keychain). L'espace privé est chiffré au repos. Voir [`ios/README.md`](ios/README.md) pour l'architecture et la procédure TestFlight complète (compte Apple Developer, upload, testeurs).

## 🚀 Installation

### 1. Prérequis

- **Pour le lanceur `setup_hermes.exe` (recommandé) : aucun** — Windows 11 suffit. Le lanceur
  télécharge et installe tout le reste (Hermes, uv, Ollama + modèles, venv Python 3.12) ;
  s'il manque un shell POSIX, il extrait automatiquement PortableGit (voir section Windows).
- **Pour une installation manuelle** (scripts seuls) :
  - **Python 3.12+** (recommandé : Python 3.12)
  - **Ollama** (pour les modèles locaux) : [https://ollama.com](https://ollama.com)
  - **Git** (et Git Bash / `sh.exe` pour lancer `scripts/setup_hermes.sh` sous Windows)
  - **uv** (gestionnaire de paquets Python) : [https://github.com/astral-sh/uv](https://github.com/astral-sh/uv)

### 2. Installation rapide

#### Lanceur tout-en-un (recommandé)

Un seul exécutable télécharge tout ce qui est nécessaire — agent **Hermes** (Nous), **uv**,
**Ollama** + modèles (`bge-m3` et le modèle de génération adapté à la machine — profil léger/standard/confort, voir `cli.py ressources modele`), venv Python 3.12 + dépendances,
dossiers espace pro/privé — puis vous accompagne **pas à pas** pour renseigner les clés API
dans `~/.hermes/.env` (saisie masquée, fichier en `chmod 600`, valeurs jamais affichées) :

```bash
# Cloner le dépôt
git clone https://github.com/anthonyhermes/smart-computer.git
cd smart-computer

# Lancer l'installation guidée
chmod +x scripts/setup_hermes.sh
./scripts/setup_hermes.sh

# Voir exactement ce qui sera téléchargé/exécuté, sans rien faire :
./scripts/setup_hermes.sh --dry-run

# Dernières versions de chaque logiciel + vérification de compatibilité avec le projet, sans rien installer :
./scripts/setup_hermes.sh --check

# Sur un terminal, l'installation s'affiche dans une fenêtre avec une barre de
# progression par tâche (+ barre globale) ; --no-progress revient aux logs texte :
./scripts/setup_hermes.sh            # fenêtre TUI automatique si TTY
./scripts/setup_hermes.sh --no-progress   # logs texte seuls

# Configurer aussi Hermes (provider + modèle par défaut, sans interaction) :
./scripts/setup_hermes.sh --hermes-provider mistral --hermes-model mistral/mistral-small

# Toutes les options (--skip-keys, --skip-models, --with-vision, -y, ...) :
./scripts/setup_hermes.sh --help
```

#### Sous Windows 11 : lanceur PowerShell ou `.exe`

```powershell
# Sans rien compiler : lanceur natif PowerShell (Git Bash requis)
powershell -ExecutionPolicy Bypass -File .\scripts\windows\setup_hermes.ps1

# Pour obtenir un vrai exécutable `scripts/windows/setup_hermes.exe` (double-clic possible) :
powershell -ExecutionPolicy Bypass -File .\scripts\windows\build_exe.ps1   # installe ps2exe, puis compile
.\scripts\windows\setup_hermes.exe --help
```

> Prêt à l'emploi : `setup_hermes.exe` est aussi compilé automatiquement par le workflow
> `build-installer-exe` (à chaque tag `v*`, avec son SHA-256) et téléchargeable dans les
> [Releases GitHub](https://github.com/anthonyhermes/smart-computer/releases).

L'`.exe` généré embarque `scripts/windows/setup_hermes.ps1` et délègue à `scripts/setup_hermes.sh` via le `sh.exe`
de Git for Windows : **une seule source de vérité** (le script POSIX).

Deux modes :
- **Depuis le dépôt cloné** : placé dans `scripts/windows/`, l'exe lance le `scripts/setup_hermes.sh` du dépôt.
- **Autonome** (double-clic depuis n'importe où, **aucun prérequis**) : l'exe embarque une
  **archive zip du dépôt** (générée au build par `build_exe.ps1` via `git archive`) et l'extrait
  dans `%LOCALAPPDATA%/hermes-local/smart-computer` (surchargeable : `HERMES_SETUP_DIR`), puis lance
  l'installation depuis là — aucun accès réseau requis pour le code lui-même (le dépôt étant privé).
  Le shell POSIX (`sh.exe`) vient de **Git for Windows s'il est installé**, sinon **PortableGit est
  téléchargé et extrait automatiquement** dans `%LOCALAPPDATA%/hermes-local/PortableGit`
  (aucun droit administrateur requis ; `HERMES_FORCE_PORTABLE_GIT=1` force ce chemin).
  Si le `.ps1` est lancé brut (hors exe), c'est un clone git qui est utilisé à la place
  (`HERMES_REPO_URL`, `HERMES_BRANCH` — réservé aux collaborateurs ayant accès au dépôt).

#### Ce que le lanceur installe réellement (au-delà des téléchargements)

- venv Python 3.12 **isolé** + toutes les dépendances (`requirements.txt` via `uv`)
- **contrôle d'import des pipelines** avec le venv : `hermes_local/core/config`, puis `hermes_local/core/ia_local` + `hermes_local/core/hermes_integration`
- **méthodologie installée dans Hermes** : skill `~/.hermes/skills/hermes-local/SKILL.md`
  (chaîne local-first : cache → Ollama/`bge-m3` → Argos → API Mistral en dernier recours,
  commandes des pipelines, espaces pro/privé)
- arborescence `~/.hermes_local` complète (cache, logs, kb, `tri/input`, `espace_pro`, `espace_prive` dont `verrouille/` en 700) + `config_local.py`
- serveur Ollama démarré en arrière-plan si besoin, modèles téléchargés (`bge-m3`, `qwen3.5...`)
- clés API guidées pas à pas dans `~/.hermes/.env` (`chmod 600`, saisie masquée) + `./.env`
- en option : exécution de `./scripts/verify.sh` en fin d'installation

`scripts/install.sh` reste disponible pour une installation légère (venv + dépendances seules) :

```bash
chmod +x scripts/install.sh
./scripts/install.sh
```

#### Sur Windows 11 :

```powershell
# PowerShell natif (recommandé)
powershell -ExecutionPolicy Bypass -File .\scripts\windows\install.ps1
```

```bash
# Ou sous Git Bash (le script détecte Windows et utilise Scripts\activate)
bash scripts/install.sh
```

> **Console Windows** : définissez `PYTHONUTF8=1` (ou utilisez Windows Terminal en UTF-8) pour un affichage correct des caractères spéciaux (`✓`, accents).

### 3. Configuration manuelle

#### Installer Ollama et les modèles :

```bash
# Installer Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Démarrer Ollama
ollama serve

# Télécharger les modèles nécessaires
ollama pull qwen3.5:2b  # Pour la génération
ollama pull bge-m3                     # Pour les embeddings
ollama pull glm-ocr                    # Pour la vision / OCR de documents (0,9B, spécialisé)
```

#### Installer les dépendances Python :

```bash
# Créer un environnement virtuel
python3 -m venv .venv
source .venv/bin/activate  # Sur Linux/Mac
# .\.venv\Scripts\activate  # Sur Windows

# Installer les dépendances
uv pip install -r requirements.txt
```

### 4. Vérification

```bash
# Exécuter le script de vérification
chmod +x scripts/verify.sh
./scripts/verify.sh
```

### 5. Mises à jour (non bloquantes)

```bash
./scripts/update.sh           # mode check (défaut) : liste les mises à jour SANS rien modifier
./scripts/update.sh --apply   # applique : uv, dépendances Python, modèles Ollama, puis scripts/verify.sh
```

Politique de versions du projet :

- `requirements.txt` n'utilise que des **planchers `>=`** (jamais de pin `==`) : les mises à jour de dépendances ne bloquent jamais l'installation
- la CI vérifie à chaque PR que les dépendances se **résolvent sans conflit** (`pip install --dry-run -r requirements.txt`)
- **Python 3.12+** requis ; `uv`, `git` et **Ollama** se mettent à jour via leurs canaux officiels (voir `scripts/update.sh`)
- modèles Ollama : `ollama pull <tag>` met à jour le digest du tag (liste centralisée dans `hermes_local/core/config.py` : `OLLAMA_MODELS_REQUIRED`)
- un test (`tests/test_requirements.py`) garantit qu'aucun pin bloquant n'est réintroduit

## 🔧 Configuration

### Variables d'environnement

```bash
# Clé API Mistral (optionnelle, dernier recours)
export MISTRAL_API_KEY="votre_clé_api"

# Autoriser le fallback vers l'API externe (désactivé par défaut)
# export HERMES_ALLOW_API_FALLBACK="1"

# Hôte Ollama (par défaut : http://127.0.0.1:11434)
export OLLAMA_HOST="http://127.0.0.1:11434"

# Dossier de base (par défaut : ~/.hermes_local)
export BASE_DIR="chemin/vers/votre/dossier"

# Niveau de log (DEBUG, INFO, WARNING, ERROR)
export LOG_LEVEL="INFO"

# GARDE-FOU GLOBAL local-only : aucun appel API externe (Mistral) ni réseau (web/veille).
# Recommandé pour les données sensibles (fiscal, bancaire, médical...).
export HERMES_LOCAL_ONLY=1
```

> Les clés API de l'agent **Hermes** (Nous) se renseignent dans `~/.hermes/.env`
> (jamais dans `config.yaml`) — `./scripts/setup_hermes.sh` vous y guide pas à pas.
> Pour les charger dans votre shell courant : `set -a; . ~/.hermes/.env; set +a`

### Fichier de configuration

Copiez `hermes_local/core/config.py` en `config_local.py` et modifiez les paramètres :

```python
from hermes_local.core.config import Config

# Personnaliser les paramètres
Config.OLLAMA_HOST = "http://127.0.0.1:11434"
Config.MISTRAL_API_KEY = "votre_clé_api"
Config.BASE_DIR = "chemin/vers/votre/dossier"
Config.USE_CACHE = True
Config.FALLBACK_TO_API = False  # opt-in : laissez False pour rester 100% local
```

## 🛠️ Maintenance & opérations

Commandes ajoutées (toutes locales, testées) :

- `python cli.py maintenance` — stats du cache SQLite, `--purge-cache --ttl-jours N` (défaut 30), `--vacuum`, `--rebuild-registre`
- `python cli.py tri stats` — statistiques du journal de tri (`tri/decisions.jsonl` : totaux, etat/categorie/espace/methode, sensibles, doublons, 7 derniers jours)
- `python cli.py kb search "..." --ext pdf --since 2026-01-01 [--hybride --alpha 0.3]` — filtres métadonnées + recherche hybride BM25
- `python cli.py kb ask "..." --hybride` — RAG avec contexte hybride
- `python cli.py kb backup` — sauvegarde horodatée de la base vectorielle (`~/.hermes_local/backups/kb_<ts>/` + manifeste)
- `python cli.py kb rm --older-than 2025-01-01` — purge des documents anciens (file_mtime)
- `python cli.py tri traiter --ocr-workers 2` — OCR parallèle pour un run
- `python cli.py chat --session last` — reprendre la dernière session
- `python scripts/security_check.py` — audit sécurité du dépôt (secrets, .env, tests) ; exécuté aussi en CI
- `python scripts/gen_cli_doc.py` — régénère `docs/CLI.md`
- `HERMES_*` variables documentées dans `.env.example` ; logging JSON dans `~/.hermes_local/logs/hermes.log` (rotation 5 Mo × 3)

## 🧰 Scripts utilitaires (`scripts/`)

Tous en lecture seule ou à effet local documenté ; testés (voir `tests/test_iter*.py`) :

- `backup_chiffre.py` — snapshot chiffré GPG (AES256) de `~/.hermes_local`, rotation `--keep`, `--list`/`--verify`/`--dry-run`
- `bench_auto.py` — relance `ressources bench` si le cache a plus de `--max-jours` (défaut 7 j), log JSON
- `check_all.py` — porte one-command : pytest (sélection ou `--full`) + `security_check.py` + `gen_cli_doc.py --check` (+ `--with-releases`) ; `--quick` pour les boucles
- `gen_cli_doc.py` — génère `docs/CLI.md` depuis le parser (`--check` = vérification CI)
- `gen_releases.py` — `docs/RELEASES.md` depuis `git log` (groupé par date, UTF-8)
- `health_check.py` — alertes lecture seule RAM / disque C: / Ollama / température CPU / saturation HERMES récente (`--sat-depuis-min`), score_sante 0-100, `--historique` + `--sparkline`, `--check-env`, exit 0/1, `--log`
- `doctor.py` — diagnostic complet unifié (health + kb stats/health + tri stats), JSON, exit 1 si alerte (aussi via `hermes doctor`)
- `dashboard.py` — dashboard HTML statique auto-rafraîchi (score santé, sparkline RAM 30 j, stats KB/tri)
- `rapport_quotidien.py` — rapport quotidien JSON/JSONL (health + KB + tri + commits du jour), exit 1 si alerte
- `lint_md.py` — lint de `optimisations_pc.md` (règle HERMES : « Dernière mise à jour » datée, résultats de tests cités, pas de chiffres non vérifiés)
- `resume_hebdo.py` — résumé `git log` des N derniers jours (lecture seule)
- `kb_rapport.py` — rapport HTML statique d'une KB (stats, extensions, années, top récents)
- `rapport_hebdo.py` — dashboard HTML de l'état du PC (recaps + métriques live, `--no-live`)
- `reindex_metadonnees.py` — réindexe les métadonnées d'une KB en place, sans ré-embedding (`--dry-run`, `--max`)
- `security_check.py` — audit secrets/.env/tests du dépôt (`--json` en CI)

*(Section testée : chaque `scripts/*.py` doit y être listé — `tests/test_iter31.py`.)*

## 📂 Structure du projet

```
smart-computer/
├── cli.py                  # Point d'entrée unique (délègue à hermes_local/cli.py)
├── requirements.txt        # Dépendances Python (planchers >= uniquement)
├── README.md               # Cette documentation
├── AGENTS.md               # Instructions pour les agents de code (miroir de copilot-instructions.md)
├── copilot-instructions.md # À recopier dans .github/copilot-instructions.md
├── .github/                # CI (workflows) + copilot-instructions.md
├── addins/                 # Fichiers statiques du complément Office (office.js téléchargé en local, gitignoré)
├── docs/                   # Documentation détaillée (voir docs/README.md)
├── examples/               # Exemples concrets pro/privé (traduction, analyse, notes, tâches)
├── prototype/              # Miroir versionné du prototype PC (ia/) + lanceur 07_tools/ia.sh
├── scripts/
│   ├── install.sh          # Installation légère
│   ├── setup_hermes.sh     # Lanceur tout-en-un (téléchargements + méthodologie + clés API)
│   ├── verify.sh           # Vérification de l'installation (inclut les tests)
│   ├── update.sh           # Mises à jour non bloquantes (check par défaut, --apply pour appliquer)
│   └── windows/
│       ├── install.ps1         # Installation légère (PowerShell)
│       ├── setup_hermes.ps1    # Lanceur Windows natif (délègue à scripts/setup_hermes.sh via Git Bash)
│       └── build_exe.ps1       # Compile setup_hermes.ps1 en setup_hermes.exe (ps2exe)
├── hermes_local/           # Package principal : tout le code Python du projet
│   ├── cli.py              # CLI unifiée : toutes les commandes (voir ci-dessous)
│   ├── core/
│   │   ├── config.py           # Configuration centralisée (espaces pro/privé, chemins, API locale, profils machine)
│   │   ├── ia_local.py         # Moteur IA local (cache SQLite, Ollama, fallback) + statut machine
│   │   └── hermes_integration.py  # Pont Hermes <-> exécution locale (tâches, workflows)
│   ├── knowledge/
│   │   ├── knowledge_base.py   # Base de connaissances RAG locale (ChromaDB ou SQLite, OCR)
│   │   ├── ingestion.py        # Section tri : entrée unique tri/input + tri par contenu (OCR)
│   │   ├── scan.py             # Scan lecture seule du disque (catalogue ~/.hermes_local/scan/scan.json)
│   │   ├── recherche.py        # Recherche globale unifiée (kb, mémoire, tâches, notes, agenda...)
│   │   ├── ner.py              # Extraction d'entités (dates, montants, emails + IA locale)
│   │   ├── vision.py           # Vision locale (glm-ocr via Ollama, images 100 % locales)
│   │   ├── diff_docs.py        # Comparaison de deux documents (+ résumé IA des changements)
│   │   ├── relecture.py        # Correction/relecture de textes 100 % locale
│   │   ├── generation_docs.py  # Templates de documents + export PDF (reportlab)
│   │   ├── mails.py            # Lecture/résumé de mails locaux (.eml, mbox)
│   │   └── imports.py          # Import local Obsidian/Todoist/CSV
│   ├── espaces/
│   │   ├── espaces.py          # Arborescence des espaces pro/privé + collections KB séparées
│   │   ├── taches.py           # Tâches de l'espace privé (JSON local)
│   │   ├── agenda.py           # Agenda local + export/import iCalendar (.ics)
│   │   ├── projets.py          # Projets pro : kanban, jalons, budget
│   │   ├── contacts.py         # Contacts (CRM léger, espace pro)
│   │   ├── finances.py         # Finances personnelles (transactions, budget mensuel, CSV)
│   │   ├── habitudes.py        # Habitudes (streaks) + journal chiffré .enc
│   │   ├── memoire.py          # Mémoire long terme (JSON + RAG dédié), injectée via chat --memoire
│   │   ├── sessions.py         # Sessions de conversation persistantes (chat --session)
│   │   ├── veille.py           # Veille : sujets internet, RSS, signets, ingestion KB
│   │   ├── scheduler.py        # Planificateur local (rappels, récurrences, échéances)
│   │   ├── skills.py           # Registre de skills appelables (écriture contrôlée)
│   │   └── dashboard.py        # Métriques d'usage locales + rapport hebdomadaire
│   ├── securite/
│   │   ├── crypto.py           # Chiffrement local (Fernet/AES, clé maître ou mot de passe)
│   │   ├── privacy.py          # Détection PII (masquées) + classification confidentiel
│   │   ├── vault.py            # Coffre-fort de mots de passe (chiffré au repos)
│   │   ├── backup.py           # Sauvegarde chiffrée de ~/.hermes_local + restauration
│   │   └── sandbox.py          # Exécution de code Python en sandbox locale (réseau bloqué)
│   ├── interfaces/
│   │   ├── server.py           # API HTTP loopback sécurisée (127.0.0.1 + token) + mini UI web
│   │   ├── web.py              # Fetch/résumé de pages web (réseau UNIQUEMENT sur appel explicite)
│   │   ├── voix.py             # STT (whisper local) / TTS (espeak-ng, piper) si installés
│   │   └── office_addin.py     # Complément Office (volet Word/Excel/PowerPoint 2019) : manifeste + assist() + /addin/*
│   └── systeme/
│       ├── ressources.py         # Ressources machine (CPU, RAM, disque, GPU/VRAM) : profil
│       │                         #   léger/standard/confort, modèle conseillé, limites OCR —
│       │                         #   `cli.py ressources`, `chat --model auto`, surveillance saturation
│       ├── catalogue_modeles.py  # Catalogue vivant des modèles Ollama : meilleur modèle selon le
│       │                         #   budget RAM — `cli.py ressources catalogue`
│       ├── benchmark.py          # Benchmark réel (tok/s médian) de tous les modèles installés —
│       │                         #   `cli.py ressources bench`
│       └── scores_live.py        # Score live des modèles découverts (validation communautaire HF)
└── tests/                  # Tests unitaires (pytest) + smoke_test.py (CI)
```

## 💡 Utilisation

### 0. CLI unifiée (recommandé)

Toutes les fonctionnalités passent par `cli.py` :

```bash
# État des services
python cli.py status              # état des services + ressources machine (profil, RAM, modèle conseillé)
python cli.py ressources           # détail CPU/RAM/disque + recommandations d'utilisation (`--json` dispo)

# Structure des espaces pro/privé
python cli.py init               # crée l'arborescence sous ~/.hermes_local (idempotent)
python cli.py init --dry-run     # affiche sans rien créer
python cli.py espaces            # affiche l'arborescence (pro/privé + communs)
python cli.py espaces --json

# Chat avec le modèle local
python cli.py chat "Explique la photosynthèse"

# Traduction (100 % local avec --local-only)
python cli.py translate --text "Hello world" --lang en-fr
python cli.py translate --fichier contrat.pdf --lang fr-en --sortie contrat_en.txt --local-only
python cli.py translate --fichier contrat.pdf --lang fr-en --dry-run    # plan JSON, aucun appel backend
python cli.py translate --fichier contrat.pdf --lang fr-en --simulate   # traduction simulée, aucun cache
python cli.py translate --fichier bilan.pdf --lang en-fr --sensible     # local-only + sans cache (rien d'écrit en clair)
# Documents longs : traduits par chunks (~2000 car., Config.TRANSLATION_CHUNK_SIZE) ; le cache flou s'applique par chunk

# Confidentialité : PII détectées (masquées) + verdict sur le nom du fichier
python cli.py privacy --fichier contrat.pdf --json

# Analyse de document professionnel
python cli.py analyse --fichier rapport.pdf --sortie analyse.md

# Base de connaissances (RAG)
python cli.py kb add document.pdf rapport.docx
python cli.py kb search "clause de résiliation"
python cli.py kb ask "Quelles sont les échéances du contrat ?"
python cli.py kb stats

# Tâches (espace privé)
python cli.py taches add "Préparer la réunion" --priorite haute --echeance 2025-01-15 --tag travail
python cli.py taches list --statut a_faire
python cli.py taches done <id>
python cli.py taches extract --fichier compte_rendu.txt
python cli.py taches export --sortie taches.md

# Notes personnelles
python cli.py notes --dossier ~/Notes --recherche "idée de projet"

# Chiffrement local
python cli.py encrypt --fichier secret.txt            # clé maître locale (~/.hermes_local/.master_key)
python cli.py encrypt --fichier secret.txt --password "mon-mot-de-passe"
python cli.py decrypt --fichier secret.txt.enc
python cli.py decrypt --fichier secret.txt.enc --stdout   # clair vers stdout : aucun fichier créé (texte)
python cli.py grep-enc "cholestérol"                       # recherche dans les .enc de l'espace privé
                                                           # (déchiffrement en mémoire, aucun clair écrit)
python cli.py decrypt-dir --dossier ~/.hermes_local/espace_prive/medical   # tout déchiffrer vers un dossier de travail 0700
python cli.py encrypt-dir --dossier /tmp/hermes_session_x --supprimer-clair  # rechiffrer le dossier de travail
# Binaire OK (PDF, images : préfixe HBIN) ; le fichier déchiffré est créé en 600.
# Tes données restent les tiennes : déchiffre à la demande, travaille en local, rechiffre ensuite.
```


### 0 bis. Assistant complet : nouvelles commandes

```bash
# API locale pour Hermes (NOUS) — loopback 127.0.0.1 UNIQUEMENT, token requis
python cli.py serve --port 11435     # UI web sur http://127.0.0.1:11435 (token demandé dans la page)
# Garde-fous : bind 127.0.0.1 strict, token dans ~/.hermes_local/.api_token (chmod 600),
# contrôle Host/Origin, pas de CORS, écriture désactivée (Config.LOCAL_API_ALLOW_WRITE=False)

# Complément Office 2019 (volet « Hermes » dans Word/Excel/PowerPoint, 100 % local — voir docs/07-addin-office.md)
python cli.py addin manifest --app word --sortie hermes-word.xml   # manifeste à sideloader dans Office
python cli.py addin test "résume ce texte" --selection "..."      # test de la consigne sans Office
python cli.py addin office-js                                     # office.js en local (volet hors-ligne)
# Dans Word : sélectionnez du texte > volet Hermes > « Lire la sélection » > consigne > « Envoyer » > « Insérer dans le document »

# Chat avec session persistante + mémoire long terme
python cli.py chat "Bonjour" --session abc12345 --memoire
python cli.py sessions list && python cli.py sessions show abc12345

# Mémoire long terme (injectée dans le contexte avec chat --memoire)
python cli.py memoire add "Je préfère les réponses courtes" --categorie preference --importance 4
python cli.py memoire recall "mes préférences de réponse"

# Recherche globale unifiée (kb + mémoire + tâches + notes + agenda + contacts + projets)
python cli.py search "réunion client" --top-k 10

# Skills appelables (exposés aussi via l'API locale)
python cli.py skills list && python cli.py skills run kb_search --params '{"query": "budget"}'

# Sandbox d'exécution de code local (réseau bloqué par défaut)
python cli.py run-code --code "print(6*7)"

# Web : réseau UNIQUEMENT sur appel explicite (--local-only refuse tout réseau)
python cli.py web search --query "ollama rag local" && python cli.py web resume --url https://exemple.fr

# Espace pro
python cli.py agenda add "Réunion" --debut "2026-03-10 09:00" --lieu "Salle A" --rappel 30
python cli.py agenda next --jours 7 && python cli.py agenda ics-export --sortie agenda.ics
python cli.py projets add "Site web" --budget 5000 && python cli.py projets task <id> "Maquette"
python cli.py contacts add "Dupont" --prenom Jean --societe Acme --email j@acme.fr
python cli.py ner --fichier contrat.pdf --json
python cli.py vision --image capture.png --prompt "Quels chiffres vois-tu ?"
python cli.py diff --fichier-a contrat_v1.pdf --fichier-b contrat_v2.pdf
python cli.py gen template --nom compte_rendu --vars "sujet=Comité,date=2026-03-10,..." --sortie cr.md
python cli.py gen pdf --fichier cr.md --sortie cr.pdf
python cli.py mail lire --fichier mail.eml --actions

# Espace privé
python cli.py vault add "GitHub" --login anthony        # mot de passe généré + chiffré au repos
python cli.py vault get <id> && python cli.py vault list
python cli.py backup run --dest ~/Backups/hermes && python cli.py backup list
python cli.py finances add -42.50 --categorie courses --description "Courses"
python cli.py finances budget 2026-03 800 && python cli.py finances stats
python cli.py habitudes add "Lecture 20 min" && python cli.py habitudes check <id> && python cli.py habitudes stats
python cli.py journal ecrire --texte "Ma journée" && python cli.py journal list
python cli.py veille signet --url https://exemple.fr/article --tag rag && python cli.py veille kb

# Veille internet par sujets (définis à l'utilisation ; réseau sur appel explicite uniquement)
python cli.py veille sujet add "RAG local" --requete "rag local ollama" --type litterature --type actus --type documents --source ia
python cli.py veille sujet list
python cli.py veille run <id_sujet> --telecharger --resumer --kb --espace pro   # ou: veille run all
python cli.py veille chercher "vector store sqlite" --type documents --telecharger --json
# Les documents téléchargés vont dans ~/.hermes_local/espace_prive/veille/telechargements/<sujet>/
# et les résultats sont dédoublonnés par URL dans ~/.hermes_local/espace_prive/veille/sujets.json

# Sources de veille indépendantes des sujets : fichier de données JSON uniquement
# (~/.hermes_local/espace_prive/veille/sources.json, éditable à la main — liste d'URLs
# ou objets {"url", "nom"?, "tags"?} ; aucun exécutable ni script) :
#   ["https://exemple.fr/feed.xml", {"url": "https://autre.fr/atom", "tags": ["tech"]}]
python cli.py veille source add https://exemple.fr/feed.xml --nom "Exemple" --tag ia
python cli.py veille source list && python cli.py veille source run --max 10 --kb
# Les sujets rattachent des sources par id ou tag : veille sujet add ... --source ia

# Fréquence quotidienne : job récurrent du scheduler (jobs.json, exécution in-process
# au `scheduler run` par cron/tâche système — aucun script écrit) :
python cli.py veille planifier all --frequence quotidien --telecharger --kb --espace pro
python cli.py veille planifier sources --frequence quotidien
python cli.py scheduler list && python cli.py scheduler run   # exécute les jobs dus
python cli.py voix transcrire --audio reunion.wav && python cli.py voix dire --texte "Bonjour"

# Divers
python cli.py scheduler add-rappel "2026-03-10 08:30" "Préparer la réunion" && python cli.py scheduler run
python cli.py import todoist --fichier export.json && python cli.py import obsidian --dossier ~/Notes
python cli.py dashboard now && python cli.py dashboard hebdo --sortie rapport.md
python cli.py relecture --fichier brouillon.md --niveau style --sortie propre.md
```


### Inbox unique et tri automatique des documents (`ingest`)

Section **tri** dédiée : un seul dossier d'entrée, `~/.hermes_local/tri/input/` (l'ancienne `~/.hermes_local/inbox/` est migrée automatiquement). Tout fichier déposé là
(y compris un PDF scanné au nom opaque comme `3245824689.pdf`) est **ouvert et
lu** (texte extrait, OCR RapidOCR pack latin — fallback Tesseract — si scanné ; pour un PDF scanné, seules les `Config.OCR_PREVIEW_MAX_PAGES` = 3 premières pages passent l'OCR à cette étape, l'indexation KB relit ensuite le document complet), puis classé **par son contenu** :

> Schéma Mermaid de toute l'arborescence de tri : [docs/tri_documents.md](docs/tri_documents.md)

```bash
python cli.py ingest                # traite tri/input : scanne, classe, déplace, indexe, protège les sensibles
python cli.py ingest --dry-run      # classe et affiche sans rien déplacer
python cli.py ingest --json         # rapport machine
python cli.py ingest --no-ia        # classement par mots-clés uniquement (pas d'appel modèle)
```

Aperçu de classement **sans rien déplacer**, et règles personnalisées :

```bash
python cli.py classer document.pdf            # classe par le contenu (espace/catégorie/sensible)
python cli.py classer --regles --json         # règles actives (défaut + perso)
# Règles perso : ~/.hermes_local/regles_classement.json (jamais committé), ex. :
# [{"espace": "pro", "categorie": "concurrence", "sensible": false, "mots": ["concurrent"]}]
# Prioritaires sur les règles par défaut ; leur dossier est créé par `cli.py init`.
```

Pour chaque fichier : extraction du contenu → règles (mots-clés) + IA locale en
appoint → espace `pro` (`espace_pro/documents/<categorie>/`) ou `prive`
(`espace_prive/<categorie>/`) → indexation dans la KB (`kb search` le retrouve)
→ les fichiers **sensibles** (fiscal, banque, paie, médical) partent dans
`espace_prive/verrouille/<categorie>/` : le **dossier est verrouillé (chmod 700)**
mais les fichiers restent **en clair et accessibles** (indexés dans la KB privée
locale, retrouvables via `kb search --espace prive`). Le verrouillage porte sur le
dossier, pas sur chaque document. Mode historique disponible : `cli.py ingest
--mode-sensible fichier` (ou `HERMES_SENSIBLE_MODE=fichier`) chiffre chaque
fichier en `.enc` (non indexé). En l'absence de correspondance, le fichier part
en `prive/autres` (défaut sûr).

Le scheduler peut traiter l'inbox automatiquement :
`python cli.py scheduler add-recurrent quotidien ingest_dossier` (sans paramètre
= `tri/input` par défaut, tri complet).

L'indexation se fait dans une **collection KB séparée par espace**
(`hermes_kb_pro` / `hermes_kb_prive`) : rechercher côté pro avec
`python cli.py kb search "..." --espace pro` (ou `--collection hermes_kb_pro`).
`python cli.py ingest --collection ma_col` force une collection unique.

### Scan du disque : repérer les fichiers utiles (`hermes_local/knowledge/scan`)

`cli.py scan` parcourt l'ordinateur en **lecture seule** — aucun fichier n'est
déplacé, modifié, supprimé ni ouvert (sauf `--contenu`) — pour trouver tout ce
qui peut alimenter la base de données ou le suivi perso :

- usage **`kb`** : documents indexables (pdf, docx, pptx, txt, md, html, csv,
  eml, ics, json), avec indication des fichiers **déjà indexés** dans la KB ;
- usage **`suivi`** : fichiers de suivi perso repérés par leur nom (todo, notes,
  journal, agenda, budget, courses, idées, habitudes...) ;
- usage **`chiffre`** : fichiers déjà chiffrés (`.enc`), listés sans être lus.

Chaque fichier est classé (espace `pro`/`privé`, catégorie, sensible) par son
nom via les mêmes règles que `classer` ; `--contenu` extrait aussi le texte pour
classer par le contenu. Sont exclus par défaut : dossiers et fichiers cachés,
`.git`, `node_modules`, venvs, `AppData`, `Program Files`, la corbeille, et
`~/.hermes_local` lui-même (déjà organisé).

```bash
python cli.py scan                                # scanne le dossier utilisateur
python cli.py scan --dossier ~/Documents --dossier ~/iCloudDrive --usage kb
python cli.py scan --ext pdf,md --taille-max 100 --profondeur 6
python cli.py scan --contenu --json               # classement aussi par le contenu (plus lent)
python cli.py scan --nouveaux                     # seulement les nouveaux/modifiés depuis le dernier scan
python cli.py scan --copier-inbox                 # COPIE les fichiers trouvés vers tri/input (jamais de déplacement)
python cli.py scan --rapport scan.json --json     # rapport machine aussi écrit dans un fichier
```

Le scan **ne déplace et ne supprime jamais rien** : il se contente de lister, et
la copie éventuelle n'intervient que sur ton choix explicite (`--copier-inbox`,
copie `shutil.copy2` vers `~/.hermes_local/tri/input` — les originaux restent en
place, y compris sur une clé USB ou un disque externe). Pour ingérer ensuite,
lancez `python cli.py ingest` : il ne traitera que la **copie** placée dans
l'entrée du tri (`tri/input`).

Le catalogue du dernier scan est persisté dans `~/.hermes_local/scan/scan.json`
(`--no-sauvegarde` pour ne pas l'écrire), ce qui rend `--nouveaux` incrémental.

### 1. Utilisation basique

```python
from hermes_local.core.ia_local import ia_manager

# Génération de texte
response, source = ia_manager.generate("Explique la photosynthèse")
print(f"Réponse : {response}")
print(f"Source : {source}")  # 'cache', 'ollama', ou 'mistral'

# Traduction
traduction, source = ia_manager.translate("Hello world", "en", "fr")
print(f"Traduction : {traduction}")

# Embeddings
embedding, source = ia_manager.embeddings("Ce texte sera embeddé")
print(f"Embedding : {embedding[:5]}...")  # Premier 5 valeurs
```

### 2. Intégration avec Hermes

```python
from hermes_local.core.hermes_integration import bridge, TaskConfig, TaskType

# Créer une tâche
config = TaskConfig(
    task_type=TaskType.GENERATION,
    name="ma_tache",
    priority=TaskPriority.HIGH,
    model="qwen3.5:2b",
    temperature=0.7
)

result = bridge.execute_task(config, prompt="Écris un poème sur l'automne")
print(result.to_dict())
```

### 3. Utilisation des workflows

```python
from hermes_local.core.hermes_integration import HermesWorkflow, TaskConfig, TaskType

# Créer un workflow
workflow = HermesWorkflow("analyse_document")

# Ajouter des étapes
workflow.add_step(
    TaskConfig(
        task_type=TaskType.GENERATION,
        name="resumer",
        priority=TaskPriority.HIGH
    ),
    prompt="Résumé ce document : {document}"
)

workflow.add_step(
    TaskConfig(
        task_type=TaskType.TRADUCTION,
        name="traduire",
        priority=TaskPriority.NORMAL,
        from_lang="fr",
        to_lang="en"
    ),
    text="{resume}"  # Résultat de l'étape précédente
)

# Exécuter le workflow
results = workflow.execute(document="Contenu du document...")
```

### 4. Exemples concrets

#### Traduction de documents :

```bash
# Traduire un fichier PDF
python examples/professionnel/traduction_document.py \
    --fichier mon_document.pdf \
    --lang fr-en \
    --sortie traduction.txt

# Traduire avec uniquement les méthodes locales (pas d'API)
python examples/professionnel/traduction_document.py \
    --fichier document.txt \
    --lang en-fr \
    --local-only
```

#### Analyse de documents :

```bash
# Analyser un document
python examples/professionnel/analyser_document.py \
    --fichier rapport.pdf \
    --sortie analyse.txt

# Analyser et traduire
python examples/professionnel/analyser_document.py \
    --fichier contrat.docx \
    --lang fr-en \
    --traduire \
    --sortie analyse_et_traduction.txt
```

#### Organisation de notes :

```bash
# Organiser les notes d'un dossier
python examples/prive/organisateur_notes.py \
    --dossier ~/Notes \
    --tout

# Rechercher dans les notes
python examples/prive/organisateur_notes.py \
    --dossier ~/Notes \
    --recherche "réunion importante"

# Générer un rapport journalier
python examples/prive/organisateur_notes.py \
    --dossier ~/Notes \
    --rapport
```

## 📚 Espace Professionnel vs Espace Privé

### Espace Professionnel

L'espace professionnel est conçu pour :
- **Analyse de documents** (contrats, rapports, présentations)
- **Traduction technique**
- **Extraction d'informations** (entités, dates, montants)
- **Génération de rapports**
- **Gestion de projets**

**Exemples de cas d'usage :**
- Traduire un contrat en anglais
- Analyser un rapport financier
- Extraire les actions d'un compte-rendu de réunion
- Classer automatiquement des documents

### Espace Privé

L'espace privé est conçu pour :
- **Organisation de notes** personnelles
- **Gestion de tâches** et rappels
- **Planification**
- **Apprentissage** et résumés
- **Gestion de contacts**

**Exemples de cas d'usage :**
- Organiser ses notes de lecture
- Extraire les tâches d'une liste de courses
- Générer un plan d'action personnel
- Classer ses idées par catégories

## 🔍 Fonctionnalités avancées

## 🧠 Base de connaissances locale (RAG)

`hermes_local/knowledge/knowledge_base.py` ingère vos documents et permet de les interroger en langage naturel, 100 % en local :

```bash
# Ingérer des documents (PDF, DOCX, PPTX, HTML, TXT, MD)
python cli.py kb add contrat.pdf notes_reunion.docx

# Recherche sémantique
python cli.py kb search "clause de résiliation" --top-k 5

# Question-réponse avec contexte (RAG)
python cli.py kb ask "Quelles sont les obligations du prestataire ?"
```

```python
from hermes_local.knowledge.knowledge_base import KnowledgeBase

kb = KnowledgeBase()                      # ChromaDB si installé, sinon SQLite local
kb.add_file("contrat.pdf")
kb.add_text("Note interne : le budget validé est de 50k.", source="notes.txt")

for r in kb.search("budget du projet", top_k=3):
    print(r["score"], r["source"], r["text"][:100])

reponse, source = kb.ask("Quel est le budget validé ?")
print(kb.stats())                          # backend, documents, chunks
kb.deduplicate(threshold=0.95)             # supprime les chunks en double
```

Pipeline : extraction du texte → découpage en chunks (800 caractères avec recouvrement) → embeddings `bge-m3` via Ollama (mis en cache SQLite) → stockage vectoriel → recherche par similarité cosinus. Si ChromaDB n'est pas installé, un vector store SQLite maison prend le relais automatiquement.

## ✅ Gestionnaire de tâches (espace privé)

`hermes_local/espaces/taches.py` stocke les tâches en JSON local (`~/.hermes_local/espace_prive/taches/taches.json`) :

```python
from hermes_local.espaces.taches import TaskManager

tm = TaskManager()
t = tm.add("Envoyer le rapport", priorite="haute", echeance="2025-01-20", tags=["mail"])
tm.list(statut="a_faire")
tm.complete(t.id)
taches = tm.extract_from_text(open("compte_rendu.txt").read())  # extraction IA locale
tm.export_markdown("taches.md")
```

## 🔐 Chiffrement local

`hermes_local/securite/crypto.py` chiffre les fichiers sensibles avec Fernet (AES-128-CBC + HMAC) :

```python
from hermes_local.securite.crypto import LocalCrypto

c = LocalCrypto()                          # clé maître dans ~/.hermes_local/.master_key (chmod 600)
c.encrypt_file("notes_privees.txt")        # -> notes_privees.txt.enc
c.decrypt_file("notes_privees.txt.enc")

# Ou avec un mot de passe (PBKDF2-HMAC-SHA256, 480k itérations)
c2 = LocalCrypto(password="mon-mot-de-passe")
c2.encrypt_file("secret.txt", password="mon-mot-de-passe")
```

La clé maître est résolue dans l'ordre : argument → variable `HERMES_MASTER_KEY` → fichier `~/.hermes_local/.master_key` (créé automatiquement, jamais commité grâce à `.gitignore`).

### 1. Cache intelligent

Le système utilise un cache SQLite pour éviter de refaire les mêmes calculs :

```python
from hermes_local.core.ia_local import IACache

# Créer une instance de cache
cache = IACache()

# Stocker une réponse
cache.set_text("prompt", "réponse", "model", "source")

# Récupérer une réponse
response = cache.get_text("prompt", "model")
```

### 2. Gestion des embeddings

```python
from hermes_local.core.ia_local import ia_manager

# Générer un embedding
embedding, source = ia_manager.embeddings("Mon texte")

# Recherche sémantique
from hermes_local.core.hermes_integration import bridge

# Créer une base de connaissances simple
class SimpleKB:
    def __init__(self):
        self.items = []
    
    def add(self, text, metadata=None):
        embedding, _ = ia_manager.embeddings(text)
        self.items.append({
            'text': text,
            'embedding': embedding,
            'metadata': metadata
        })
    
    def search(self, query, top_k=3):
        query_embedding, _ = ia_manager.embeddings(query)
        # Calculer les similarités et retourner les résultats
        # ...
```

### 3. Personnalisation des modèles

```python
from hermes_local.core.ia_local import IAConfig

# Changer les modèles par défaut
IAConfig.MODELES = {
    "generation": "llama3.2:3b-instruct",
    "embedding": "nomic-embed-text",
    "vision": "llava:13b"
}
```

## 🛠️ Développement

### Lancer les tests

```bash
uv pip install pytest
python -m pytest tests/ -q
```

Les tests couvrent le cache SQLite, le découpage en chunks, le vector store, la base de connaissances, le gestionnaire de tâches, le chiffrement et la CLI. Ils ne nécessitent ni Ollama ni ChromaDB (embeddings simulés, backend SQLite).

### Ajouter un nouveau type de tâche

```python
from hermes_local.core.hermes_integration import TaskType, TaskConfig, bridge

# Définir un nouveau type de tâche
class CustomTaskType(TaskType):
    ANALYSE_SENTIMENT = "analyse_sentiment"

# Créer une configuration pour la nouvelle tâche
config = TaskConfig(
    task_type=CustomTaskType.ANALYSE_SENTIMENT,
    name="analyse_sentiment",
    priority=TaskPriority.NORMAL
)

# Exécuter la tâche
result = bridge.execute_task(config, text="Ce produit est incroyable !")
```

### Étendre le système de fallback

```python
from hermes_local.core.ia_local import IAManager

class CustomIAManager(IAManager):
    def custom_fallback(self, task, **kwargs):
        # Implémenter une logique de fallback personnalisée
        pass

# Utiliser le manager personnalisé
manager = CustomIAManager()
```

## 📊 Monitoring et Debugging

### Vérifier l'état des services

```python
from hermes_local.core.hermes_integration import bridge

status = bridge.get_status()
print(status)
# {
#     'services': {
#         'ollama': {'available': True, 'models': ['qwen3.5:2b', ...]},
#         'argos': {'available': True},
#         'mistral': {'available': False}
#     },
#     'tasks_completed': 10,
#     'tasks_failed': 2,
#     'total_tasks': 12
# }
```

### Logging

```python
import logging
from hermes_local.core.ia_local import ia_manager

# Configurer le logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Les opérations seront loguées automatiquement
response, source = ia_manager.generate("Test")
```

## 🔒 Sécurité et Vie privée

### Avantages de l'approche locale :

- ✅ **Données locales** : Vos documents et requêtes ne quittent pas votre machine
- ✅ **Pas de coût** : Pas de frais d'API pour les tâches locales
- ✅ **Rapidité** : Pas de latence réseau pour les appels locaux
- ✅ **Contrôle** : Vous maîtrisez complètement votre infrastructure

### Mode local-only et sujets sensibles (garde-fou anti-fuite)

Trois niveaux, du plus global au plus ponctuel :

| Niveau | Comment activer | Effet |
|---|---|---|
| **Global** | `export HERMES_LOCAL_ONLY=1` (ou `Config.LOCAL_ONLY = True`) | L'API Mistral est considérée comme indisponible **partout** (même avec une clé valide) et tout appel réseau est refusé (`hermes_local/interfaces/web`, `hermes_local/espaces/veille`) |
| **Par commande** | `--local-only` sur `translate`, `web fetch/search/resume` | Coupe le fallback API / refuse le réseau pour cette commande uniquement |
| **Sujet sensible** | `--sensible` sur `chat` et `kb ask` | Local-only (pas de fallback API) + pas de cache + session **non persistée** sur disque |

```bash
# Recommandé pour fiscal/bancaire/médical : rien ne sort jamais de la machine
export HERMES_LOCAL_ONLY=1
python cli.py chat "Ma déclaration 2042..." --sensible
python cli.py kb ask "Quels montants en case 1AJ ?" --sensible
python cli.py kb add cerfa_2042.pdf avis_imposition.pdf   # indexé 100 % en local
python cli.py encrypt --fichier releve_bancaire.pdf       # chiffré au repos (.enc)
```

De plus, l'**ingestion est forcée 100 % locale** : la classification par IA d'un
document (`hermes_local/knowledge/ingestion.py`) désactive temporairement toute clé API externe pendant
l'appel — le contenu d'un fichier ingéré ne peut donc jamais partir sur un service
externe, même si `MISTRAL_API_KEY` est définie et Ollama est arrêté. Les embeddings
(bge-m3) n'ont d'ailleurs aucun fallback externe (Ollama local uniquement), et
l'OCR (RapidOCR/Tesseract) comme le chiffrement restent locaux.

Vérification : `python cli.py status` affiche `local_only: true` et `mistral.available: false`
quand le garde-fou est actif. Les tests (`tests/test_local_only.py`) prouvent qu'avec
`HERMES_LOCAL_ONLY=1`, aucune fonction ne peut appeler l'API externe ni le réseau.

### API locale (`cli.py serve`) — règles de sécurité

Le serveur n'écoute **que sur `127.0.0.1`** (il refuse de démarrer sur `0.0.0.0` ou toute
adresse non-loopback) : aucune exposition réseau, aucun tunnel. De plus :

- **token obligatoire** sur chaque requête (`Authorization: Bearer <token>`), stocké dans
  `~/.hermes_local/.api_token` (chmod 600, ignoré par git), comparé en temps constant
- **contrôle des headers** `Host` (loopback uniquement) et `Origin` (refus des origines
  étrangères → bloque CSRF et DNS rebinding) ; aucun header CORS renvoyé
- **écriture désactivée par défaut** : `Config.LOCAL_API_ALLOW_WRITE = False` bloque les
  endpoints mutants (`taches done`, skills d'écriture)
- limite de taille de body (1 Mo), rate limiting (120 req/min), logs sans contenu des prompts
- la mini UI web (`GET /`) demande le token dans le navigateur, jamais renvoyé par le serveur

### Bonnes pratiques :

1. **Ne pas commiter les clés API** : Ajoutez `.env` et `config_local.py` à `.gitignore`
2. **Fallback API désactivé par défaut** : aucune donnée n'est envoyée vers `api.mistral.ai` sauf si vous définissez `HERMES_ALLOW_API_FALLBACK=1` (chaque appel API est alors loggé en WARNING)
3. **Cache protégé** : les embeddings sont stockés en JSON (jamais en `pickle`, qui serait une exécution de code arbitraire si le fichier est modifié) ; le répertoire `~/.hermes_cache` et la base sont en `0700`/`0600` (POSIX)
4. **Ne pointez jamais `OLLAMA_HOST` vers un hôte non local** sans le savoir (un avertissement est loggé sinon)
5. **Chiffrer les données sensibles** : Utilisez des outils comme `gpg` pour les données critiques
6. **Chiffrer les fichiers sensibles** : utiliser `hermes_local/securite/crypto.py` / `python cli.py encrypt --fichier ...` pour les notes privées et documents confidentiels ; la clé maêtre reste dans `~/.hermes_local/.master_key` (hors dépôt, chmod 600)
7. **Mettre à jour régulièrement** : Maintenez Ollama et les modèles à jour
8. **Sauvegarder le cache** : Le cache contient des données précieuses

## 📖 Documentation des modules

### `hermes_local/core/ia_local.py`

Module principal pour la gestion des appels IA avec fallback.

**Classes principales :**
- `IAConfig` : Configuration centralisée
- `IACache` : Gestion du cache SQLite
- `OllamaClient` : Client pour Ollama
- `ArgosTranslateClient` : Client pour Argos Translate
- `MistralAPIClient` : Client pour l'API Mistral
- `IAManager` : Gestionnaire principal avec fallback

**Fonctions utilitaires :**
- `chat()` : Génération en mode chat
- `generate()` : Génération simple
- `translate()` : Traduction
- `embeddings()` : Génération d'embeddings
- `get_status()` : État des services

### `hermes_local/core/hermes_integration.py`

Module d'intégration avec Hermes.

**Classes principales :**
- `TaskType` : Types de tâches supportées
- `TaskPriority` : Niveaux de priorité
- `TaskConfig` : Configuration d'une tâche
- `TaskResult` : Résultat d'une tâche
- `HermesLocalBridge` : Pont entre Hermes et le local
- `HermesWorkflow` : Gestion de workflows complexes

**Fonctions utilitaires :**
- `hermes_chat()` : Fonction pour Hermes (chat)
- `hermes_generate()` : Fonction pour Hermes (génération)
- `hermes_translate()` : Fonction pour Hermes (traduction)
- `hermes_embeddings()` : Fonction pour Hermes (embeddings)
- `hermes_custom()` : Fonction pour Hermes (tâche custom)
- `@hermes_task` : Décorateur pour tâches Hermes

### `hermes_local/knowledge/knowledge_base.py`

Base de connaissances RAG locale.

**Classes principales :**
- `KnowledgeBase` : ingestion, recherche sémantique, `ask()` (RAG), déduplication, stats
- `SQLiteVectorStore` : vector store de secours (similarité cosinus en pur Python)

**Fonctions utilitaires :**
- `chunk_text()` : découpage en chunks avec recouvrement
- `extract_text_from_file()` : extraction PDF/DOCX/PPTX/HTML/TXT
- `search()`, `ask()`, `add_file()`, `add_text()`, `get_stats()`

### `hermes_local/espaces/taches.py`

Gestionnaire de tâches de l'espace privé (JSON local).

**Classes principales :**
- `TaskManager` : add/list/update/complete/delete, `extract_from_text()` (IA locale), `export_markdown()`, `stats()`
- `Tache`, `Statut`, `Priorite`

### `hermes_local/securite/crypto.py`

Chiffrement local (Fernet/AES via `cryptography`).

**Classes principales :**
- `LocalCrypto` : `encrypt_text`/`decrypt_text`, `encrypt_file`/`decrypt_file`, `is_encrypted_file`, `generate_key()`
- `CryptoError`

### `cli.py`

CLI unifiée : 46 sous-commandes — `status`, `ressources`, `init`, `espaces`, `classer`, `chat`, `translate`, `analyse`, `kb`, `taches`, `notes`, `encrypt`/`decrypt`/`grep-enc`/`decrypt-dir`/`encrypt-dir`, `serve`, `addin`, `search`, `memoire`, `sessions`, `scheduler`, `skills`, `run-code`, `web`, `agenda`, `projets`, `contacts`, `ner`, `vision`, `diff`, `gen`, `mail`, `vault`, `backup`, `finances`, `habitudes`, `journal`, `veille`, `voix`, `import`, `dashboard`, `relecture`, `ingest`, `privacy`, `scan`.

```bash
python cli.py --help
python cli.py kb --help
```

### Autres modules du package

- `core/config.py` : configuration centralisée (chemins des espaces pro/privé, API locale, profils machine, clé maître)
- `knowledge/ingestion.py` : tri des documents (entrée unique `tri/input/`, règles + IA 100 % locale, verrouillage des sensibles)
- `knowledge/scan.py` : scan du disque en lecture seule (catalogue des fichiers utiles)
- `knowledge/recherche.py` : recherche globale unifiée (kb, mémoire, tâches, notes, agenda, contacts, projets)
- `knowledge/ner.py` : extraction d'entités (regex dates/montants/emails + IA locale)
- `knowledge/vision.py` : vision locale (modèle Ollama, ex. glm-ocr)
- `knowledge/diff_docs.py` : comparaison de deux documents (+ résumé IA des changements)
- `knowledge/relecture.py` : correction/relecture de textes 100 % locale
- `knowledge/generation_docs.py` : templates de documents + export PDF
- `knowledge/mails.py` : lecture/résumé de mails locaux (.eml, mbox)
- `knowledge/imports.py` : import local Obsidian/Notion/Todoist/CSV
- `espaces/espaces.py` : arborescence des espaces pro/privé + collections KB séparées (`cli.py init` / `espaces`)
- `espaces/agenda.py` : agenda JSON + export/import iCalendar (.ics)
- `espaces/projets.py` : projets pro (kanban, jalons, budget)
- `espaces/contacts.py` : contacts (CRM léger, espace pro)
- `espaces/finances.py` : finances personnelles (transactions, budget mensuel, CSV)
- `espaces/habitudes.py` : suivi d'habitudes (streaks) + journal chiffré `.enc`
- `espaces/memoire.py` : mémoire long terme (JSON + RAG dédié), injectée via `chat --memoire`
- `espaces/sessions.py` : sessions de conversation persistantes (`chat --session`)
- `espaces/veille.py` : veille internet par sujets + RSS + signets (réseau sur appel explicite uniquement)
- `espaces/scheduler.py` : planificateur local (rappels, récurrences, échéances)
- `espaces/skills.py` : registre de skills appelables (écriture contrôlée)
- `espaces/dashboard.py` : métriques d'usage locales + rapport hebdomadaire
- `securite/privacy.py` : détection PII (masquage) + classification confidentiel
- `securite/vault.py` : coffre-fort de mots de passe (chiffré au repos)
- `securite/backup.py` : sauvegarde chiffrée de `~/.hermes_local` + restauration
- `securite/sandbox.py` : exécution de code Python en sandbox locale (réseau bloqué)
- `interfaces/server.py` : API HTTP loopback sécurisée (127.0.0.1 + token) + mini UI web
- `interfaces/web.py` : fetch/résumé de pages web (réseau uniquement sur appel explicite)
- `interfaces/voix.py` : STT (whisper) / TTS (espeak-ng, piper) si installés
- `interfaces/office_addin.py` : complément Office (manifeste + assist() + `/addin/*`)
- `systeme/ressources.py` : ressources machine (CPU/RAM/disque/GPU) + profil et modèle conseillé
- `systeme/catalogue_modeles.py` : catalogue vivant des modèles Ollama + choix selon le budget RAM
- `systeme/benchmark.py` : benchmark réel (tok/s) de tous les modèles installés
- `systeme/scores_live.py` : score live des modèles découverts via la communauté Hugging Face

## 🧑‍💻 Contribution

Les contributions sont les bienvenues ! Voici comment contribuer :

1. **Forker** le dépôt
2. **Créer une branche** pour votre fonctionnalité (`git checkout -b feature/ma-fonctionnalité`)
3. **Commiter** vos changements (`git commit -m 'Ajout de ma fonctionnalité'`)
4. **Pousser** vers la branche (`git push origin feature/ma-fonctionnalité`)
5. **Ouvrir une Pull Request**

## 📄 Licence

Ce projet est sous licence **MIT**. Voir le fichier `LICENSE` pour plus de détails.

## 🙏 Remerciements

- **NOUS** pour Hermes
- **Ollama** pour les modèles locaux
- **Mistral AI** pour les modèles et l'API
- **Argos Translate** pour la traduction hors ligne

## 📞 Support

Pour toute question ou problème :
- Ouvrir une **Issue** sur GitHub
- Consulter la documentation
- Vérifier les logs avec `LOG_LEVEL=DEBUG`

---

**Hermes Local** - L'intelligence artificielle locale, intelligente et sécurisée.
