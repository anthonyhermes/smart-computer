#!/usr/bin/env python3
"""
Configuration du système Hermes Local

Ce fichier permet de configurer les paramètres du système :
- Chemins des modèles
- Clés API
- Options de cache
- Paramètres par défaut

Copier ce fichier en config_local.py et modifier les valeurs selon vos besoins.
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, Optional


# C20 P3 (ADR-0006) : un nom de profil est un UNIQUE composant de chemin sûr
# (jamais de traversée "../" ni de séparateur) : 1-64 caractères, commence par
# une lettre ou un chiffre, puis lettres/chiffres/'.'/'_'/'-'.
_REGEX_NOM_PROFIL = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


def nom_profil_valide(nom) -> bool:
    """Valide un nom de profil (composant de chemin sûr, sans traversée)."""
    return isinstance(nom, str) and bool(_REGEX_NOM_PROFIL.match(nom))


class Config:
    """Configuration centralisée"""
    
    # ========================================================================
    # CHEMINS
    # ========================================================================
    
    # Dossier de base pour les données : par défaut DANS le dossier local
    # smart-computer (rien n'est créé hors du dépôt) ; surchargeable via
    # HERMES_BASE_DIR.
    BASE_DIR = Path(os.environ.get("HERMES_BASE_DIR") or (Path(__file__).resolve().parents[2] / ".hermes_local"))
    
    # C20 P3 (ADR-0006) : profils multi-utilisateurs. BASE_DIR_RACINE est la
    # racine "hors profil" (elle ne change JAMAIS) ; quand un profil est actif,
    # BASE_DIR pointe vers PROFILS_DIR/<nom> et tous les chemins dérivés sont
    # recalculés (voir load_from_env). Le registre des profils (PROFILS_DIR,
    # actif.json, profils.jsonl) vit TOUJOURS à la racine, jamais dans un profil.
    BASE_DIR_RACINE = BASE_DIR
    PROFILS_DIR = BASE_DIR_RACINE / "profils"
    PROFIL_ACTIF_FILE = PROFILS_DIR / "actif.json"
    
    # Cache
    CACHE_DIR = BASE_DIR / "cache"
    CACHE_DB = CACHE_DIR / "ia_cache.db"
    
    # Modèles locaux
    MODELS_DIR = BASE_DIR / "models"
    
    # Base de connaissances
    KB_DIR = BASE_DIR / "kb"
    VECTOR_DB_DIR = KB_DIR / "vector_db"
    
    # Chiffrement local (clé maître Fernet, jamais commitée)
    # Surchargeable via HERMES_MASTER_KEY_FILE (keyring OS : HERMES_KEYRING=1,
    # voir securite/crypto.py) pour ne pas garder la clé dans le dossier de données
    MASTER_KEY_FILE = Path(os.environ.get(
        "HERMES_MASTER_KEY_FILE", str(BASE_DIR / ".master_key")))
    
    # Logs
    LOGS_DIR = BASE_DIR / "logs"
    LOG_FILE = LOGS_DIR / "hermes_local.log"

    # ========================================================================
    # API LOCALE (serveur loopback, ex: pour Hermes/NOUS)
    # SÉCURITÉ : bind 127.0.0.1 UNIQUEMENT (jamais 0.0.0.0), token obligatoire
    # sur CHAQUE requête, contrôle du header Host, pas de CORS.
    # ========================================================================

    LOCAL_API_ENABLED = True
    LOCAL_API_HOST = "127.0.0.1"   # ne jamais changer pour 0.0.0.0
    LOCAL_API_PORT = 11435
    LOCAL_API_TOKEN_FILE = BASE_DIR / ".api_token"  # chmod 600, jamais commitée
    LOCAL_API_ALLOW_WRITE = False  # endpoints d'écriture désactivés par défaut
    LOCAL_API_MAX_BODY = 1_048_576  # 1 Mo
    LOCAL_API_RATE_LIMIT = 120     # requêtes par minute
    LOCAL_API_TIMEOUT = 30

    # ========================================================================
    # SANDBOX D'EXÉCUTION DE CODE LOCAL
    # ========================================================================

    SANDBOX_ENABLED = True
    SANDBOX_TIMEOUT = 10  # secondes
    SANDBOX_ALLOW_NETWORK = False
    # C4 (niveau P0) : limites de ressources du sous-processus sandbox
    SANDBOX_MAX_RAM_MO = int(os.environ.get("HERMES_SANDBOX_MAX_RAM_MO", "512"))
    SANDBOX_MAX_CPU_S = int(os.environ.get("HERMES_SANDBOX_MAX_CPU_S", "5"))
    # "basic" (P0 : rlimits + filtre AST) / "strict" (P2 : confinement OS en plus)
    SANDBOX_LEVEL = os.environ.get("HERMES_SANDBOX_LEVEL", "basic")

    # ========================================================================
    # NOUVEAUX STOCKAGES LOCAUX
    # ========================================================================

    # Mémoire long terme + sessions de conversation
    MEMOIRE_DIR = BASE_DIR / "memoire"
    MEMOIRE_FILE = MEMOIRE_DIR / "memoire.json"
    SESSIONS_DIR = BASE_DIR / "sessions"

    # Contexte conversationnel de travail (budget + compaction, inspiré de Letta) :
    # messages actifs (travail) en JSON, archives tracées en JSONL, optionnel RAG.
    CONTEXTE_DIR = BASE_DIR / "contexte"
    CONTEXTE_FILE = CONTEXTE_DIR / "travail.json"
    CONTEXTE_ARCHIVE_FILE = CONTEXTE_DIR / "archives.jsonl"
    CONTEXTE_BUDGET_CAR = int(os.environ.get("HERMES_CONTEXTE_BUDGET", "8000"))

    # Planificateur local (rappels, tâches récurrentes)
    SCHEDULER_DIR = BASE_DIR / "scheduler"
    SCHEDULER_FILE = SCHEDULER_DIR / "jobs.json"
    NOTIFICATIONS_FILE = SCHEDULER_DIR / "notifications.jsonl"

    # Registre de skills
    SKILLS_DIR = BASE_DIR / "skills"

    # Domaine photos (tri local : scan/doublons/plan + visages)
    PHOTOS_DIR = BASE_DIR / "photos"
    PHOTOS_CACHE_FILE = PHOTOS_DIR / "cache.json"
    PHOTOS_RAPPORTS_DIR = PHOTOS_DIR / "rapports"
    PHOTOS_LIEUX_FILE = PHOTOS_DIR / "lieux.json"
    PHOTOS_VISAGES_FILE = PHOTOS_DIR / "visages.json"

    # Agenda, projets, contacts (pro) — chemins exprimés via BASE_DIR car
    # PRO_DIR / PRIVE_DIR sont définis plus bas dans cette classe
    AGENDA_DIR = BASE_DIR / "agenda"
    AGENDA_FILE = AGENDA_DIR / "agenda.json"
    PROJETS_FILE = BASE_DIR / "espace_pro" / "projets" / "projets.json"
    CONTACTS_DIR = BASE_DIR / "espace_pro" / "contacts"
    CONTACTS_FILE = CONTACTS_DIR / "contacts.json"

    # Espace privé : vault, finances, habitudes, journal, veille
    VAULT_DIR = BASE_DIR / "espace_prive" / "vault"
    VAULT_FILE = VAULT_DIR / "vault.json"
    FINANCES_DIR = BASE_DIR / "espace_prive" / "finances"
    FINANCES_FILE = FINANCES_DIR / "transactions.json"
    HABITUDES_DIR = BASE_DIR / "espace_prive" / "habitudes"
    HABITUDES_FILE = HABITUDES_DIR / "habitudes.json"
    JOURNAL_DIR = BASE_DIR / "espace_prive" / "journal"
    VEILLE_DIR = BASE_DIR / "espace_prive" / "veille"
    VEILLE_FILE = VEILLE_DIR / "signets.json"
    VEILLE_SUJJETS_FILE = VEILLE_DIR / "sujets.json"
    VEILLE_SOURCES_FILE = VEILLE_DIR / "sources.json"
    VEILLE_DOWNLOADS_DIR = VEILLE_DIR / "telechargements"
    # Journal des appels API externes (hash du prompt, jamais le contenu)
    API_CALLS_LOG = VEILLE_DIR / "api_calls.jsonl"

    # Sauvegardes chiffrées
    BACKUP_DIR = BASE_DIR / "backups"

    # ========================================================================
    # TRI DES DOCUMENTS (section dédiée, voir espaces.py / ingestion.py)
    # ========================================================================
    
    # Entrée unique du tri : tout document déposé dans tri/input/ est scanné
    # (contenu, OCR si scanné) puis trié automatiquement par `cli.py ingest`
    TRI_DIR = BASE_DIR / "tri"
    INGEST_DIR = TRI_DIR / "input"
    # Sas du tri strict (hermes_local/knowledge/tri.py, `cli.py tri`) : les
    # documents en doute (états "a_valider" / "nouvelle_categorie" / "attente")
    # y séjournent, NON indexés, jusqu'à validation explicite. Dossier
    # verrouillé (chmod 700) comme verrouille/ : l'analyse du sas reste
    # 100 % locale (pas d'API externe, pas de contenu en clair dans les logs).
    TRI_ATTENTE_DIR = TRI_DIR / "attente" / "validation"
    # Registre SHA-256 des documents déjà indexés (dédup : un document déplacé
    # depuis le sas est indexé exactement une seule fois, sans réveiller le
    # détecteur de nouveaux fichiers)
    TRI_INDEX_FILE = TRI_DIR / "indexes.json"
    # Seuils de confiance du tri strict : en dessous de MIN_CONFIDENCE, ou si
    # l'écart entre les deux meilleurs scores < MIN_SCORE_GAP, le document
    # passe obligatoirement en état "a_valider" (sas attente/validation/).
    # Le premier niveau de décision est l'ESPACE (pro vs prive) : les MÊMES
    # seuils s'y appliquent (deux espaces avec des scores proches -> doute).
    TRI_MIN_CONFIDENCE = float(os.environ.get("HERMES_TRI_MIN_CONFIDENCE", "0.75"))
    TRI_MIN_SCORE_GAP = float(os.environ.get("HERMES_TRI_MIN_SCORE_GAP", "0.15"))
    # Seuils PAR AXE (un match exact sur un contact/projet connu est plus fiable
    # qu'un match flou sur un thème) : HERMES_TRI_MIN_CONFIDENCE_AXE='{"projet":0.6,...}'
    # Valeurs à calibrer sur un échantillon annoté de vrais documents ; la
    # distribution des scores est journalisée dans TRI_SCORES_FILE pour retuner.
    TRI_MIN_CONFIDENCE_AXE = {
        "projet": 0.60, "personne": 0.60, "theme": float(os.environ.get("HERMES_TRI_MIN_CONFIDENCE", "0.75")),
    }
    if os.environ.get("HERMES_TRI_MIN_CONFIDENCE_AXE"):
        import json as _json
        try:
            _axe = _json.loads(os.environ["HERMES_TRI_MIN_CONFIDENCE_AXE"])
            if isinstance(_axe, dict):
                TRI_MIN_CONFIDENCE_AXE.update({str(k): float(v) for k, v in _axe.items()})
        except (ValueError, TypeError):
            pass
    # Détection des catégories SENSIBLES découplée du seuil de confiance :
    # haute sensibilité (rappel) — un score de 0.34 (1 mot-clé sur 3) suffit
    # à protéger (verrouille/), indépendamment de MIN_CONFIDENCE.
    TRI_SENSIBLE_MIN_SCORE = float(os.environ.get("HERMES_TRI_SENSIBLE_MIN_SCORE", "0.3"))
    # Cycle de vie du sas : TTL (jours) au-delà duquel un document non validé
    # déclenche une alerte (jamais de suppression automatique)
    TRI_ATTENTE_TTL_JOURS = int(os.environ.get("HERMES_TRI_ATTENTE_TTL_JOURS", "30"))
    # Stabilité du fichier avant hash (anti "hash prématuré" : fichier encore en
    # cours d'écriture via drop/synchro cloud) — délai en secondes
    TRI_FICHIER_STABLE_S = float(os.environ.get("HERMES_TRI_FICHIER_STABLE_S", "1.0"))
    # Journal d'audit des décisions (règle, scores, seuils, version) + distribution
    # des scores (calibration des seuils) — JSONL persistants sous tri/
    TRI_DECISIONS_FILE = TRI_DIR / "decisions.jsonl"
    TRI_SCORES_FILE = TRI_DIR / "scores.jsonl"
    # Ancienne inbox (avant la section tri/) : migrée automatiquement vers tri/input
    LEGACY_INGEST_DIR = BASE_DIR / "inbox"
    # Mode de protection des documents sensibles triés :
    #   "fichier" (défaut) : chaque fichier sensible est chiffré .enc
    #     verrouillé (chmod 700), les fichiers restent EN CLAIR et accessibles
    #     (indexés dans la KB privée locale) ;
    #   "dossier" : verrouille/ en chmod 700 / ACL, fichiers EN CLAIR indexés KB
    # Défaut "fichier" : les documents sensibles sont chiffrés au repos (.enc),
    # jamais en clair. "dossier" (historique, déconseillé) ne verrouille que le
    # dossier verrouille/ (chmod 700 / ACL) et laisse les fichiers en clair.
    SENSIBLE_MODE = os.environ.get("HERMES_SENSIBLE_MODE", "fichier")

    # Catalogue du scan disque (découverte des fichiers utiles, lecture seule) :
    # `cli.py scan` y persiste le dernier résultat (voir scan.py)
    SCAN_DIR = BASE_DIR / "scan"
    SCAN_FILE = SCAN_DIR / "scan.json"

    # ========================================================================
    # OLLAMA
    # ========================================================================
    
    OLLAMA_HOST = "http://127.0.0.1:11434"
    OLLAMA_TIMEOUT = 120  # secondes
    
    # Modèles par défaut
    DEFAULT_MODELS = {
        "generation": "qwen3.5:2b",
        "embedding": "bge-m3",
        "vision": "glm-ocr"
    }
    
    # Modèles Ollama requis (install.sh / update.sh / verify.sh s'appuient dessus)
    OLLAMA_MODELS_REQUIRED = [
        "qwen3.5:2b",
        "bge-m3",
        "glm-ocr",
        "bge-reranker-v2-m3"
    ]
    
    # ========================================================================
    # RESSOURCES MACHINE (hermes_local/systeme/ressources.py, `cli.py ressources`)
    # Seuils de profil : "confort" / "standard" / "léger"
    # ========================================================================
    
    PROFIL_CONFORT_RAM_GO = float(os.environ.get("HERMES_PROFIL_CONFORT_RAM_GO", "32"))
    PROFIL_CONFORT_CPU = int(os.environ.get("HERMES_PROFIL_CONFORT_CPU", "8"))
    PROFIL_STANDARD_RAM_GO = float(os.environ.get("HERMES_PROFIL_STANDARD_RAM_GO", "16"))
    PROFIL_STANDARD_CPU = int(os.environ.get("HERMES_PROFIL_STANDARD_CPU", "4"))
    # Modèle de génération suggéré sur machine légère (à installer si besoin :
    # ollama pull <modele>) quand le profil est "léger" ou la RAM libre faible
    MODELE_GENERATION_LEGER = os.environ.get("HERMES_MODELE_GENERATION_LEGER", "qwen2.5:1.5b-instruct-q4_K_M")
    # Modèle de génération conseillé sur machine "confort" (32 Go+ / 8 coeurs+)
    MODELE_GENERATION_CONFORT = os.environ.get("HERMES_MODELE_GENERATION_CONFORT", "qwen3.5:9b")
    # Sous ce seuil de RAM libre (Go), on bascule sur le modèle léger et on
    # réduit la prévisualisation OCR
    RAM_LIBRE_MIN_GO = float(os.environ.get("HERMES_RAM_LIBRE_MIN_GO", "4"))
    # Marge RAM (Go) réservée à l'OS et aux applications, déduite du budget
    # alloué à un modèle dans `catalogue_modeles.meilleur_modele()`
    RAM_HEADROOM_GO = float(os.environ.get("HERMES_RAM_HEADROOM_GO", "1"))
    # Facteur appliqué à la taille disque d'un modèle pour estimer sa RAM
    # réelle en cours d'exécution (poids + cache KV + overhead Ollama)
    RAM_RUNTIME_FACTOR = float(os.environ.get("HERMES_RAM_RUNTIME_FACTOR", "1.3"))
    # Surveillance de la saturation : historique des contrôles (json) et
    # nombre de contrôles consécutifs saturés au-delà duquel la saturation
    # est considérée comme permanente (proposition de modèle plus léger)
    SATURATION_HISTOIRE_FICHIER = Path(os.environ.get(
        "HERMES_SATURATION_HISTOIRE",
        str(BASE_DIR / "ressources_saturation.json"),
    ))
    SATURATION_HISTOIRE_MAX = int(os.environ.get("HERMES_SATURATION_HISTOIRE_MAX", "20"))
    SATURATION_CONSECUTIFS_MIN = int(os.environ.get("HERMES_SATURATION_CONSECUTIFS_MIN", "5"))
    
    # Catalogue vivant des modèles Ollama (catalogue_modeles.py) : cache local
    # actualisé via `cli.py ressources catalogue --actualiser` (registre Ollama)
    CATALOGUE_MODELES_FICHIER = Path(os.environ.get(
        "HERMES_CATALOGUE_MODELES",
        str(BASE_DIR / "catalogue_modeles.json"),
    ))
    # Familles dont les nouvelles versions sont découvertes automatiquement
    # au renouvellement du catalogue (préfixes : 'qwen' couvre qwen3, qwen3.5,
    # qwen10... ; liste CSV surchargeable via HERMES_CATALOGUE_FAMILLES)
    CATALOGUE_FAMILLES_SUIVIES = [
        f.strip() for f in os.environ.get(
            "HERMES_CATALOGUE_FAMILLES",
            "qwen, mistral, llama, gemma, phi, deepseek, gpt-oss, glm",
        ).split(",") if f.strip()
    ]
    # Taille maximale (Go) des modèles ajoutés par la découverte automatique :
    # au-delà, inutile pour une machine personnelle (671b, 480b... exclus)
    CATALOGUE_TAILLE_MAX_GO = float(os.environ.get("HERMES_CATALOGUE_TAILLE_MAX", "20"))
    
    # Benchmark local réel des modèles installés (benchmark.py) : cache horodaté
    BENCH_MODELES_FICHIER = Path(os.environ.get(
        "HERMES_BENCH_MODELES",
        str(BASE_DIR / "bench_modeles.json"),
    ))
    BENCH_TIMEOUT = int(os.environ.get("HERMES_BENCH_TIMEOUT", "120"))
    # Nombre de runs par modèle lors du benchmark (médiane retenue)
    BENCH_RUNS = int(os.environ.get("HERMES_BENCH_RUNS", "3"))
    # Âge maximal (jours) du cache de benchmark avant qu'il soit périmé
    BENCH_MAX_AGE_JOURS = float(os.environ.get("HERMES_BENCH_MAX_AGE_JOURS", "7"))
    
    # Auto-pilote (opt-in explicite) : sur saturation PERMANENTE confirmée
    # (surveillance_ressources), télécharge le modèle léger conseillé s'il est
    # absent (ollama pull) pour que la bascule automatique (chat --model auto)
    # soit immédiatement effective. Ne supprime jamais rien.
    AUTO_PILOTE = os.environ.get("HERMES_AUTO_PILOTE", "0") == "1"
    # Auto-pilote, second niveau (opt-in) : écrit aussi la recommandation de
    # modèle léger dans ~/.hermes_local/config_local.py (ligne
    # Config.MODELE_GENERATION_LEGER = "...") quand la bascule est effective
    AUTO_PILOTE_CONFIG = os.environ.get("HERMES_AUTO_PILOTE_CONFIG", "0") == "1"
    # Modèle "draft" (décodage spéculatif, directive DRAFT du Modelfile Ollama)
    # par modèle cible : le draft doit être beaucoup plus petit que la cible.
    # Utilisé par `cli.py ressources modele --draft` (génère le Modelfile +
    # la commande `ollama create ... -f ...`).
    DRAFT_MODELS = {
        "qwen3.5:9b": "qwen3.5:0.8b",
        "qwen3.5:4b": "qwen3.5:0.8b",
        "qwen3:14b": "qwen3:1.7b",
        "qwen3:8b": "qwen3:1.7b",
        "mistral-small3.2:24b": "mistral:7b",
        "gpt-oss:20b": "qwen3.5:0.8b",
        "gemma3:12b": "gemma3:1b",
        "phi4:14b": "phi4-mini:3.8b",
    }
    
    # ========================================================================
    # OCR (PDF scannés / images -> texte, 100 % local)
    # ========================================================================
    
    # Moteur OCR : "rapidocr" (défaut, ONNX embarqué, pack latin) ou "tesseract"
    # (binaire système requis) ; si le moteur choisi est indisponible, l'autre
    # est essayé en fallback (voir knowledge_base._ocr_image_bytes)
    OCR_ENGINE = os.environ.get("HERMES_OCR_ENGINE", "rapidocr")
    
    # Modèles OCR téléchargés au premier usage puis réutilisés hors-ligne
    OCR_MODELS_DIR = MODELS_DIR / "ocr"
    
    # Pack latin (PaddleOCR -> ONNX) : couvre le français et les accents
    OCR_MODELS_REPO = "https://huggingface.co/monkt/paddleocr-onnx/resolve/main"
    OCR_LATIN_FILES = {
        "det_model_path": "detection/v5/det.onnx",
        "rec_model_path": "languages/latin/rec.onnx",
        "rec_keys_path": "languages/latin/dict.txt",
    }
    
    # Aperçu de classement (ingest) : seules les N premières pages d'un PDF
    # scanné subissent l'OCR à cette étape (suffisant pour classer) ;
    # l'indexation KB relit ensuite le document complet
    OCR_PREVIEW_MAX_PAGES = int(os.environ.get("HERMES_OCR_PREVIEW_MAX_PAGES", "3"))
    
    # ========================================================================
    # API EXTERNES
    # ========================================================================
    
    # Mistral API (optionnel, dernier recours)
    MISTRAL_API_KEY = os.environ.get("MISTRAL_API_KEY") or None
    MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"
    
    # ========================================================================
    # ARGOS TRANSLATE
    # ========================================================================
    
    ARGOS_ENABLED = True
    ARGOS_LANGUAGES = ["fr", "en", "es", "de", "it"]
    
    # ========================================================================
    # COMPORTEMENT
    # ========================================================================
    
    # Utiliser le cache par défaut
    USE_CACHE = True

    # Escalade automatique vers l'API : OPT-IN uniquement (désactivé par défaut
    # pour éviter tout envoi silencieux de données vers l'extérieur)
    FALLBACK_TO_API = False

    # GARDE-FOU GLOBAL local-only : HERMES_LOCAL_ONLY=1 désactive TOUT appel
    # externe (API Mistral) et refuse tout appel réseau (web, veille).
    # Recommandé pour les données sensibles (fiscal, bancaire, médical...).
    LOCAL_ONLY = os.environ.get("HERMES_LOCAL_ONLY", "").lower() in ("1", "true", "yes", "oui")

    # Politique du cache IA pour les données sensibles (ia_cache.db) :
    #   "encrypted" (défaut) : contenu sensible chiffré champ par champ (Fernet)
    #   "clear"     : tout en clair (opt-in explicite, exception documentée)
    #   "ephemeral" : aucune écriture persistante dans le cache
    CACHE_POLICY = os.environ.get("HERMES_CACHE_POLICY", "encrypted").strip().lower()
    if CACHE_POLICY not in ("clear", "encrypted", "ephemeral"):
        CACHE_POLICY = "encrypted"

    # Taille maximale des chunks pour la traduction
    TRANSLATION_CHUNK_SIZE = 2000
    
    # Nombre maximal de retries
    MAX_RETRIES = 3
    
    # Timeout par défaut
    DEFAULT_TIMEOUT = 300  # 5 minutes
    
    # ========================================================================
    # ESPACE PROFESSIONNEL
    # ========================================================================
    
    PRO_DIR = BASE_DIR / "espace_pro"
    PRO_DOCS_DIR = PRO_DIR / "documents"
    PRO_NOTES_DIR = PRO_DIR / "notes"
    PRO_PROJECTS_DIR = PRO_DIR / "projets"
    
    # Catégories par défaut pour l'espace pro
    PRO_CATEGORIES = [
        "Contrats", "Rapports", "Présentations", "Réunions",
        "Factures", "Propositions", "Clients", "Projets"
    ]
    
    # ========================================================================
    # ESPACE PRIVÉ
    # ========================================================================
    
    PRIVE_DIR = BASE_DIR / "espace_prive"
    # Dossier verrouillé (chmod 700) pour les catégories sensibles triées
    # (fiscal, banque, paie, médical) en mode SENSIBLE_MODE="dossier"
    PRIVE_VERROUILLE_DIR = PRIVE_DIR / "verrouille"
    PRIVE_NOTES_DIR = PRIVE_DIR / "notes"
    PRIVE_TACHES_DIR = PRIVE_DIR / "taches"
    PRIVE_IDEES_DIR = PRIVE_DIR / "idees"
    
    # Catégories par défaut pour l'espace privé
    PRIVE_CATEGORIES = [
        "Travail", "Projets", "Idées", "À faire", "Rappels",
        "Réunions", "Courses", "Santé", "Finances", "Voyages",
        "Lecture", "Apprentissage", "Contacts", "Recettes"
    ]
    
    # ========================================================================
    # LOGGING
    # ========================================================================
    
    LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # ========================================================================
    # MÉTHODES UTILITAIRES
    # ========================================================================
    
    @classmethod
    def load_from_env(cls):
        """Charge la configuration depuis les variables d'environnement"""
        if os.environ.get("OLLAMA_HOST"):
            cls.OLLAMA_HOST = os.environ["OLLAMA_HOST"]
        if os.environ.get("MISTRAL_API_KEY"):
            cls.MISTRAL_API_KEY = os.environ["MISTRAL_API_KEY"]
        if os.environ.get("BASE_DIR"):
            cls.BASE_DIR = Path(os.environ["BASE_DIR"])
            cls.BASE_DIR_RACINE = cls.BASE_DIR
            cls.PROFILS_DIR = cls.BASE_DIR_RACINE / "profils"
            cls.PROFIL_ACTIF_FILE = cls.PROFILS_DIR / "actif.json"
            cls._update_paths()
        if os.environ.get("LOG_LEVEL"):
            cls.LOG_LEVEL = os.environ["LOG_LEVEL"]
        if os.environ.get("HERMES_LOCAL_ONLY", "").lower() in ("1", "true", "yes", "oui"):
            cls.LOCAL_ONLY = True
        if os.environ.get("HERMES_FALLBACK_TO_API"):
            cls.FALLBACK_TO_API = os.environ["HERMES_FALLBACK_TO_API"].lower() in ("1", "true", "yes", "on")
        # C20 P3 (ADR-0006) : profil actif -> le dossier du profil devient le
        # BASE_DIR effectif (tous les chemins dérivés sont recalculés ci-dessous
        # via _update_paths). HERMES_PROFIL est prioritaire sur actif.json.
        profil = cls.profil_actif()
        if profil:
            if not nom_profil_valide(profil):
                raise ValueError(f"Nom de profil actif invalide : {profil!r}")
            dir_profil = cls.PROFILS_DIR / profil
            if dir_profil.is_dir():
                cls.BASE_DIR = dir_profil
                cls._update_paths()
            elif os.environ.get("HERMES_PROFIL"):
                # Profil explicitement demandé (HERMES_PROFIL) mais absent :
                # échec explicite, JAMAIS de repli silencieux vers la racine
                # (qui contiendrait les données d'un autre profil).
                raise FileNotFoundError(
                    f"Profil '{profil}' introuvable ({dir_profil}) : "
                    f"créez-le avec `python cli.py profil add {profil}`"
                )
            # sinon : actif.json périmé (profil supprimé à la main) -> on reste à la racine.
    
    @classmethod
    def profil_actif(cls) -> Optional[str]:
        """C20 P3 : nom du profil actif (HERMES_PROFIL > profils/actif.json), ou None.

        Lu à chaque appel (l'environnement peut changer entre deux appels, ex. tests).
        """
        env = os.environ.get("HERMES_PROFIL", "").strip()
        if env:
            return env
        try:
            import json as _json
            data = _json.loads(cls.PROFIL_ACTIF_FILE.read_text(encoding="utf-8"))
            nom = data.get("profil")
        except (OSError, ValueError):
            return None
        return nom if nom_profil_valide(nom) else None
    
    @classmethod
    def _update_paths(cls):
        """Met à jour tous les chemins basés sur BASE_DIR"""
        cls.CACHE_DIR = cls.BASE_DIR / "cache"
        cls.CACHE_DB = cls.CACHE_DIR / "ia_cache.db"
        cls.MODELS_DIR = cls.BASE_DIR / "models"
        cls.KB_DIR = cls.BASE_DIR / "kb"
        cls.VECTOR_DB_DIR = cls.KB_DIR / "vector_db"
        cls.MASTER_KEY_FILE = Path(os.environ.get(
            "HERMES_MASTER_KEY_FILE", str(cls.BASE_DIR / ".master_key")))
        cls.LOGS_DIR = cls.BASE_DIR / "logs"
        cls.LOG_FILE = cls.LOGS_DIR / "hermes_local.log"
        cls.LOCAL_API_TOKEN_FILE = cls.BASE_DIR / ".api_token"
        cls.MEMOIRE_DIR = cls.BASE_DIR / "memoire"
        cls.MEMOIRE_FILE = cls.MEMOIRE_DIR / "memoire.json"
        cls.SESSIONS_DIR = cls.BASE_DIR / "sessions"
        cls.SCHEDULER_DIR = cls.BASE_DIR / "scheduler"
        cls.SCHEDULER_FILE = cls.SCHEDULER_DIR / "jobs.json"
        cls.NOTIFICATIONS_FILE = cls.SCHEDULER_DIR / "notifications.jsonl"
        cls.SKILLS_DIR = cls.BASE_DIR / "skills"
        cls.AGENDA_DIR = cls.BASE_DIR / "agenda"
        cls.AGENDA_FILE = cls.AGENDA_DIR / "agenda.json"
        cls.BACKUP_DIR = cls.BASE_DIR / "backups"
        cls.TRI_DIR = cls.BASE_DIR / "tri"
        cls.INGEST_DIR = cls.TRI_DIR / "input"
        cls.TRI_ATTENTE_DIR = cls.TRI_DIR / "attente" / "validation"
        cls.TRI_INDEX_FILE = cls.TRI_DIR / "indexes.json"
        cls.TRI_DECISIONS_FILE = cls.TRI_DIR / "decisions.jsonl"
        cls.TRI_SCORES_FILE = cls.TRI_DIR / "scores.jsonl"
        cls.LEGACY_INGEST_DIR = cls.BASE_DIR / "inbox"
        cls.SCAN_DIR = cls.BASE_DIR / "scan"
        cls.SCAN_FILE = cls.SCAN_DIR / "scan.json"
        cls.PRO_DIR = cls.BASE_DIR / "espace_pro"
        cls.PRO_DOCS_DIR = cls.PRO_DIR / "documents"
        cls.PRO_NOTES_DIR = cls.PRO_DIR / "notes"
        cls.PRO_PROJECTS_DIR = cls.PRO_DIR / "projets"
        cls.PROJETS_FILE = cls.PRO_PROJECTS_DIR / "projets.json"
        cls.CONTACTS_DIR = cls.PRO_DIR / "contacts"
        cls.CONTACTS_FILE = cls.CONTACTS_DIR / "contacts.json"
        cls.PRIVE_DIR = cls.BASE_DIR / "espace_prive"
        cls.PRIVE_VERROUILLE_DIR = cls.PRIVE_DIR / "verrouille"
        cls.PRIVE_NOTES_DIR = cls.PRIVE_DIR / "notes"
        cls.PRIVE_TACHES_DIR = cls.PRIVE_DIR / "taches"
        cls.PRIVE_IDEES_DIR = cls.PRIVE_DIR / "idees"
        cls.VAULT_DIR = cls.PRIVE_DIR / "vault"
        cls.VAULT_FILE = cls.VAULT_DIR / "vault.json"
        cls.FINANCES_DIR = cls.PRIVE_DIR / "finances"
        cls.FINANCES_FILE = cls.FINANCES_DIR / "transactions.json"
        cls.HABITUDES_DIR = cls.PRIVE_DIR / "habitudes"
        cls.HABITUDES_FILE = cls.HABITUDES_DIR / "habitudes.json"
        cls.JOURNAL_DIR = cls.PRIVE_DIR / "journal"
        cls.VEILLE_DIR = cls.PRIVE_DIR / "veille"
        cls.VEILLE_FILE = cls.VEILLE_DIR / "signets.json"
        cls.VEILLE_SUJJETS_FILE = cls.VEILLE_DIR / "sujets.json"
        cls.VEILLE_SOURCES_FILE = cls.VEILLE_DIR / "sources.json"
        cls.VEILLE_DOWNLOADS_DIR = cls.VEILLE_DIR / "telechargements"
        cls.API_CALLS_LOG = cls.VEILLE_DIR / "api_calls.jsonl"
    
    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convertit la configuration en dictionnaire"""
        return {
            "base_dir": str(cls.BASE_DIR),
            "base_dir_racine": str(cls.BASE_DIR_RACINE),
            "profil_actif": cls.profil_actif(),
            "cache_dir": str(cls.CACHE_DIR),
            "models_dir": str(cls.MODELS_DIR),
            "kb_dir": str(cls.KB_DIR),
            "ollama_host": cls.OLLAMA_HOST,
            "default_models": cls.DEFAULT_MODELS,
            "mistral_api_available": cls.MISTRAL_API_KEY is not None,
            "argos_enabled": cls.ARGOS_ENABLED,
            "use_cache": cls.USE_CACHE,
            "fallback_to_api": cls.FALLBACK_TO_API,
            "local_only": cls.LOCAL_ONLY,
            "log_level": cls.LOG_LEVEL,
            "local_api": {
                "enabled": cls.LOCAL_API_ENABLED,
                "host": cls.LOCAL_API_HOST,
                "port": cls.LOCAL_API_PORT,
                "allow_write": cls.LOCAL_API_ALLOW_WRITE
            }
        }


# Charger la configuration depuis l'environnement
Config.load_from_env()


def get_config():
    """Retourne la configuration actuelle"""
    return Config


def print_config():
    """Affiche la configuration actuelle"""
    import json
    print(json.dumps(Config.to_dict(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    print("Configuration actuelle :")
    print_config()


# ----------------------------------------------------------------
# Config runtime des skills (précédence : CLI > env > fichier > défauts)
# ----------------------------------------------------------------
import tomllib

_RUNTIME_DEFAUTS: Dict[str, Any] = {
    "strict": False,          # --strict : échouer si confiance < confiance_min
    "confiance_min": 1,
    "sortie_fiche": False,    # sauvegarder chaque fiche_calcul en JSON
    "dossier_fiches": ".hermes/fiches",
}


def get_runtime_config(cli_overrides: Dict[str, Any] = None) -> Dict[str, Any]:
    """Config runtime fusionnée : défauts < config.toml > HERMES_* > CLI."""
    cfg = dict(_RUNTIME_DEFAUTS)
    chemin = os.environ.get("HERMES_CONFIG", "config.toml")
    if os.path.exists(chemin):
        try:
            with open(chemin, "rb") as f:
                cfg.update(tomllib.load(f))
        except Exception:
            pass
    for cle in _RUNTIME_DEFAUTS:
        env = os.environ.get(f"HERMES_{cle.upper()}")
        if env is not None:
            if cle == "confiance_min":
                try:
                    cfg[cle] = int(env)
                except ValueError:
                    pass
            else:
                cfg[cle] = env.strip().lower() in ("1", "true", "oui", "yes")
    for cle, val in (cli_overrides or {}).items():
        if val is not None:
            cfg[cle] = val
    return cfg
