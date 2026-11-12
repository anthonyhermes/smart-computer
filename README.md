# Hermes Local - Intégration intelligente avec Hermes (NOUS)

**Hermes Local** est un système qui vous permet d'utiliser **Hermes (NOUS)** comme interface principale tout en exécutant le travail récurrent en local, avec une escalade automatique vers une API externe (gérée par Hermes) si nécessaire.

## 🎯 Objectifs

- ✅ **Conserver Hermes comme interface** : Continuer à utiliser l'interface conversationnelle de Hermes
- ✅ **Travail récurrent en local** : Exécuter les tâches courantes sur votre machine (gratuite, sécurisée, rapide)
- ✅ **Escalade automatique** : Si le local échoue, basculer automatiquement vers l'API externe
- ✅ **Cache intelligent** : Éviter de refaire les mêmes calculs
- ✅ **Connaissance locale** : Construire et maintenir une base de connaissances locale

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        HERMES (NOUS)                          │
│                  (Interface Utilisateur)                      │
└─────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────┐
│                    HERMES LOCAL BRIDGE                        │
│  ┌─────────────┐    ┌─────────────┐    ┌───────────────────┐ │
│  │  Gestion    │    │  Exécution  │    │    Fallback       │ │
│  │  des tâches │───▶│   Locale    │───▶│    vers API       │ │
│  └─────────────┘    └─────────────┘    └───────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         ▼                       ▼                       ▼
┌───────────────┐    ┌───────────────┐    ┌─────────────────┐
│   Cache       │    │   Ollama      │    │   API Mistral   │
│   SQLite      │    │   (Local)     │    │   (Externe)     │
└───────────────┘    └───────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    BASE DE CONNAISSANCES                     │
│  ┌─────────────┐    ┌─────────────┐    ┌───────────────────┐ │
│  │  ChromaDB   │    │  Embeddings │    │   Documents       │ │
│  │  (Vecteurs) │    │   (bge-m3)  │    │   indexés        │ │
│  └─────────────┘    └─────────────┘    └───────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 📦 Stratégie de Fallback

Le système utilise une **chaîne de fallback intelligente** :

### Pour la génération de texte :
1. **Cache** → Vérifie si la réponse est déjà en cache (SHA-256 du prompt)
2. **Ollama** → Utilise les modèles locaux (qwen2.5, etc.)
3. **API Mistral** → Dernier recours (si configuré)

### Pour la traduction :
1. **Cache** → Vérifie si la traduction existe déjà
2. **Ollama** → Traduction via modèle local
3. **Argos Translate** → Traduction hors ligne (si installé)
4. **API Mistral** → Traduction via API externe

### Pour les embeddings :
1. **Cache** → Vérifie si l'embedding existe
2. **Ollama** → Génération via bge-m3 local

## 🚀 Installation

### 1. Prérequis

- **Python 3.12+** (recommandé : Python 3.12)
- **Ollama** (pour les modèles locaux) : [https://ollama.com](https://ollama.com)
- **Git**
- **uv** (gestionnaire de paquets Python) : [https://github.com/astral-sh/uv](https://github.com/astral-sh/uv)

### 2. Installation rapide

#### Lanceur tout-en-un (recommandé)

Un seul exécutable télécharge tout ce qui est nécessaire — agent **Hermes** (Nous), **uv**,
**Ollama** + modèles (`qwen2.5:3b-instruct-q4_K_M`, `bge-m3`), venv Python 3.12 + dépendances,
dossiers espace pro/privé — puis vous accompagne **pas à pas** pour renseigner les clés API
dans `~/.hermes/.env` (saisie masquée, fichier en `chmod 600`, valeurs jamais affichées) :

```bash
# Cloner le dépôt
git clone https://github.com/anthonyhermes/smart-computer.git
cd smart-computer

# Lancer l'installation guidée
chmod +x setup_hermes.sh
./setup_hermes.sh

# Voir exactement ce qui sera téléchargé/exécuté, sans rien faire :
./setup_hermes.sh --dry-run

# Toutes les options (--skip-keys, --skip-models, --with-vision, -y, ...) :
./setup_hermes.sh --help
```

#### Sous Windows 11 : lanceur PowerShell ou `.exe`

```powershell
# Sans rien compiler : lanceur natif PowerShell (Git Bash requis)
powershell -ExecutionPolicy Bypass -File .\setup_hermes.ps1

# Pour obtenir un vrai setup_hermes.exe (double-clic possible) :
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1   # installe ps2exe, puis compile
.\setup_hermes.exe --help
```

L'`.exe` généré embarque `setup_hermes.ps1` et délègue à `setup_hermes.sh` via le `sh.exe`
de Git for Windows : **une seule source de vérité** (le script POSIX), et l'exécutable doit
rester dans le dossier du dépôt, à côté de `setup_hermes.sh`.

#### Ce que le lanceur installe réellement (au-delà des téléchargements)

- venv Python 3.12 **isolé** + toutes les dépendances (`requirements.txt` via `uv`)
- **contrôle d'import des pipelines** avec le venv : `config`, puis `ia_local` + `hermes_integration`
- **méthodologie installée dans Hermes** : skill `~/.hermes/skills/hermes-local/SKILL.md`
  (chaîne local-first : cache → Ollama/`bge-m3` → Argos → API Mistral en dernier recours,
  commandes des pipelines, espaces pro/privé)
- arborescence `~/.hermes_local` complète (cache, logs, kb, `espace_pro`, `espace_prive`) + `config_local.py`
- serveur Ollama démarré en arrière-plan si besoin, modèles téléchargés (`bge-m3`, `qwen2.5...`)
- clés API guidées pas à pas dans `~/.hermes/.env` (`chmod 600`, saisie masquée) + `./.env`
- en option : exécution de `./verify.sh` en fin d'installation

`install.sh` reste disponible pour une installation légère (venv + dépendances seules) :

```bash
chmod +x install.sh
./install.sh
```

### 3. Configuration manuelle

#### Installer Ollama et les modèles :

```bash
# Installer Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Démarrer Ollama
ollama serve

# Télécharger les modèles nécessaires
ollama pull qwen2.5:3b-instruct-q4_K_M  # Pour la génération
ollama pull bge-m3                     # Pour les embeddings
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
chmod +x verify.sh
./verify.sh
```

## 🔧 Configuration

### Variables d'environnement

```bash
# Clé API Mistral (optionnelle, dernier recours)
export MISTRAL_API_KEY="votre_clé_api"

# Hôte Ollama (par défaut : http://127.0.0.1:11434)
export OLLAMA_HOST="http://127.0.0.1:11434"

# Dossier de base (par défaut : ~/.hermes_local)
export BASE_DIR="chemin/vers/votre/dossier"

# Niveau de log (DEBUG, INFO, WARNING, ERROR)
export LOG_LEVEL="INFO"
```

> Les clés API de l'agent **Hermes** (Nous) se renseignent dans `~/.hermes/.env`
> (jamais dans `config.yaml`) — `./setup_hermes.sh` vous y guide pas à pas.
> Pour les charger dans votre shell courant : `set -a; . ~/.hermes/.env; set +a`

### Fichier de configuration

Copiez `config.py` en `config_local.py` et modifiez les paramètres :

```python
from config import Config

# Personnaliser les paramètres
Config.OLLAMA_HOST = "http://127.0.0.1:11434"
Config.MISTRAL_API_KEY = "votre_clé_api"
Config.BASE_DIR = "chemin/vers/votre/dossier"
Config.USE_CACHE = True
Config.FALLBACK_TO_API = True
```

## 📂 Structure du projet

```
smart-computer/
├── ia_local.py              # Module principal de gestion IA locale
├── hermes_integration.py   # Intégration avec Hermes
├── config.py               # Configuration par défaut
├── requirements.txt        # Dépendances Python
├── setup_hermes.sh         # Lanceur tout-en-un : téléchargements + méthodologie + guide des clés API
├── setup_hermes.ps1        # Lanceur Windows natif (délègue à setup_hermes.sh via Git Bash)
├── build_exe.ps1           # Compile setup_hermes.ps1 en setup_hermes.exe (ps2exe)
├── install.sh              # Script d'installation léger
├── verify.sh               # Script de vérification
├── examples/
│   ├── professionnel/
│   │   ├── traduction_document.py  # Traduction de documents
│   │   └── analyser_document.py    # Analyse complète de documents
│   └── prive/
│       └── organisateur_notes.py   # Organisation de notes personnelles
└── README.md               # Documentation
```

## 💡 Utilisation

### 1. Utilisation basique

```python
from ia_local import ia_manager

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
from hermes_integration import bridge, TaskConfig, TaskType

# Créer une tâche
config = TaskConfig(
    task_type=TaskType.GENERATION,
    name="ma_tache",
    priority=TaskPriority.HIGH,
    model="qwen2.5:3b-instruct-q4_K_M",
    temperature=0.7
)

result = bridge.execute_task(config, prompt="Écris un poème sur l'automne")
print(result.to_dict())
```

### 3. Utilisation des workflows

```python
from hermes_integration import HermesWorkflow, TaskConfig, TaskType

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

### 1. Cache intelligent

Le système utilise un cache SQLite pour éviter de refaire les mêmes calculs :

```python
from ia_local import IACache

# Créer une instance de cache
cache = IACache()

# Stocker une réponse
cache.set_text("prompt", "réponse", "model", "source")

# Récupérer une réponse
response = cache.get_text("prompt", "model")
```

### 2. Gestion des embeddings

```python
from ia_local import ia_manager

# Générer un embedding
embedding, source = ia_manager.embeddings("Mon texte")

# Recherche sémantique
from hermes_integration import bridge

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
from ia_local import IAConfig

# Changer les modèles par défaut
IAConfig.MODELES = {
    "generation": "llama3.2:3b-instruct",
    "embedding": "nomic-embed-text",
    "vision": "llava:13b"
}
```

## 🛠️ Développement

### Ajouter un nouveau type de tâche

```python
from hermes_integration import TaskType, TaskConfig, bridge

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
from ia_local import IAManager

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
from hermes_integration import bridge

status = bridge.get_status()
print(status)
# {
#     'services': {
#         'ollama': {'available': True, 'models': ['qwen2.5:3b', ...]},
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
from ia_local import ia_manager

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

### Bonnes pratiques :

1. **Ne pas commiter les clés API** : Ajoutez `.env` et `config_local.py` à `.gitignore`
2. **Chiffrer les données sensibles** : Utilisez des outils comme `gpg` pour les données critiques
3. **Mettre à jour régulièrement** : Maintenez Ollama et les modèles à jour
4. **Sauvegarder le cache** : Le cache contient des données précieuses

## 📖 Documentation des modules

### `ia_local.py`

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

### `hermes_integration.py`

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

## 🤝 Contribution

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
