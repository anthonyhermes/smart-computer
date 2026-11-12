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
from pathlib import Path
from typing import Dict, Any


class Config:
    """Configuration centralisée"""
    
    # ========================================================================
    # CHEMINS
    # ========================================================================
    
    # Dossier de base pour les données
    BASE_DIR = Path.home() / ".hermes_local"
    
    # Cache
    CACHE_DIR = BASE_DIR / "cache"
    CACHE_DB = CACHE_DIR / "ia_cache.db"
    
    # Modèles locaux
    MODELS_DIR = BASE_DIR / "models"
    
    # Base de connaissances
    KB_DIR = BASE_DIR / "kb"
    VECTOR_DB_DIR = KB_DIR / "vector_db"
    
    # Chiffrement local (clé maître Fernet, jamais commitée)
    MASTER_KEY_FILE = BASE_DIR / ".master_key"
    
    # Logs
    LOGS_DIR = BASE_DIR / "logs"
    LOG_FILE = LOGS_DIR / "hermes_local.log"
    
    # ========================================================================
    # OLLAMA
    # ========================================================================
    
    OLLAMA_HOST = "http://127.0.0.1:11434"
    OLLAMA_TIMEOUT = 120  # secondes
    
    # Modèles par défaut
    DEFAULT_MODELS = {
        "generation": "qwen2.5:3b-instruct-q4_K_M",
        "embedding": "bge-m3",
        "vision": "qwen2.5vl:3b"
    }
    
    # Modèles Ollama requis (install.sh / update.sh / verify.sh s'appuient dessus)
    OLLAMA_MODELS_REQUIRED = [
        "qwen2.5:3b-instruct-q4_K_M",
        "bge-m3",
        "qwen2.5vl:3b"
    ]
    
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
    
    # Escalade automatique vers l'API
    FALLBACK_TO_API = True
    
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
            cls._update_paths()
        if os.environ.get("LOG_LEVEL"):
            cls.LOG_LEVEL = os.environ["LOG_LEVEL"]
    
    @classmethod
    def _update_paths(cls):
        """Met à jour tous les chemins basés sur BASE_DIR"""
        cls.CACHE_DIR = cls.BASE_DIR / "cache"
        cls.CACHE_DB = cls.CACHE_DIR / "ia_cache.db"
        cls.MODELS_DIR = cls.BASE_DIR / "models"
        cls.KB_DIR = cls.BASE_DIR / "kb"
        cls.VECTOR_DB_DIR = cls.KB_DIR / "vector_db"
        cls.MASTER_KEY_FILE = cls.BASE_DIR / ".master_key"
        cls.LOGS_DIR = cls.BASE_DIR / "logs"
        cls.LOG_FILE = cls.LOGS_DIR / "hermes_local.log"
        cls.PRO_DIR = cls.BASE_DIR / "espace_pro"
        cls.PRO_DOCS_DIR = cls.PRO_DIR / "documents"
        cls.PRO_NOTES_DIR = cls.PRO_DIR / "notes"
        cls.PRO_PROJECTS_DIR = cls.PRO_DIR / "projets"
        cls.PRIVE_DIR = cls.BASE_DIR / "espace_prive"
        cls.PRIVE_NOTES_DIR = cls.PRIVE_DIR / "notes"
        cls.PRIVE_TACHES_DIR = cls.PRIVE_DIR / "taches"
        cls.PRIVE_IDEES_DIR = cls.PRIVE_DIR / "idees"
    
    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convertit la configuration en dictionnaire"""
        return {
            "base_dir": str(cls.BASE_DIR),
            "cache_dir": str(cls.CACHE_DIR),
            "models_dir": str(cls.MODELS_DIR),
            "kb_dir": str(cls.KB_DIR),
            "ollama_host": cls.OLLAMA_HOST,
            "default_models": cls.DEFAULT_MODELS,
            "mistral_api_available": cls.MISTRAL_API_KEY is not None,
            "argos_enabled": cls.ARGOS_ENABLED,
            "use_cache": cls.USE_CACHE,
            "fallback_to_api": cls.FALLBACK_TO_API,
            "log_level": cls.LOG_LEVEL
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
