"""Configuration IA (extrait de ia_local.py, chantier C8)."""
import os
from pathlib import Path
from typing import Optional, Dict, Any
from urllib.parse import urlparse
import logging

logger = logging.getLogger(__name__)

class IAConfig:
    """Configuration centralisée pour les appels IA"""
    
    # Chemins
    CACHE_DIR = Path.home() / ".hermes_cache"
    CACHE_DB = CACHE_DIR / "ia_cache.db"
    
    # Ollama
    OLLAMA_HOST = "http://127.0.0.1:11434"
    OLLAMA_TIMEOUT = 120  # secondes
    
    # Modèles par défaut
    MODELES = {
        "generation": "qwen3.5:2b",
        "embedding": "bge-m3",
        "vision": "glm-ocr",
        "rerank": "bge-reranker-v2-m3"
    }
    
    # API externe (Mistral)
    API_MISTRAL_URL = "https://api.mistral.ai/v1/chat/completions"
    API_MISTRAL_KEY = None  # À configurer via environnement

    # Garde-fou global local-only (HERMES_LOCAL_ONLY=1) : l'API externe est
    # considérée comme INDISPONIBLE, même si une clé est définie.
    LOCAL_ONLY = False
    
    # Fallback vers l'API externe : OPT-IN uniquement (jamais par défaut),
    # pour éviter tout envoi silencieux de données vers l'extérieur.
    ALLOW_API_FALLBACK = False

    # Politique du cache pour les données sensibles :
    # "encrypted" (défaut) / "clear" (opt-in) / "ephemeral" (rien d'écrit)
    CACHE_POLICY = "encrypted"
    
    # Argos Translate
    ARGOS_AVAILABLE = True  # Désactiver si argostranslate non installé
    
    # Cache flou (traduction) : réutilise une traduction si similarité >= seuil
    FUZZY_THRESHOLD = 0.97
    # Bornes du cache flou : scan limité (entrées récentes d'abord) + éviction LRU par paire de langues
    FUZZY_SCAN_LIMIT = 500      # nb max de lignes scannées par recherche floue
    FUZZY_MAX_ENTRIES = 10000   # nb max d'entrées conservées par paire de langues
    # Taille des chunks pour la traduction de documents longs
    TRANSLATION_CHUNK_SIZE = 2000
    
    @classmethod
    def load_from_env(cls):
        """Charge la configuration depuis les variables d'environnement"""
        if os.environ.get("MISTRAL_API_KEY"):
            cls.API_MISTRAL_KEY = os.environ["MISTRAL_API_KEY"]
        if os.environ.get("OLLAMA_HOST"):
            cls.OLLAMA_HOST = os.environ["OLLAMA_HOST"]
        if os.environ.get("HERMES_RERANK_MODEL"):
            cls.MODELES["rerank"] = os.environ["HERMES_RERANK_MODEL"]
        if os.environ.get("CACHE_DIR"):
            cls.CACHE_DIR = Path(os.environ["CACHE_DIR"])
            cls.CACHE_DB = cls.CACHE_DIR / "ia_cache.db"
        if os.environ.get("HERMES_LOCAL_ONLY", "").lower() in ("1", "true", "yes", "oui"):
            cls.LOCAL_ONLY = True
        if os.environ.get("HERMES_ALLOW_API_FALLBACK"):
            cls.ALLOW_API_FALLBACK = os.environ["HERMES_ALLOW_API_FALLBACK"].lower() in ("1", "true", "yes", "on")
        _policy = os.environ.get("HERMES_CACHE_POLICY", "").strip().lower()
        if _policy in ("clear", "encrypted", "ephemeral"):
            cls.CACHE_POLICY = _policy
        for _name in ("FUZZY_SCAN_LIMIT", "FUZZY_MAX_ENTRIES", "TRANSLATION_CHUNK_SIZE"):
            if os.environ.get(_name):
                try:
                    setattr(cls, _name, int(os.environ[_name]))
                except ValueError:
                    logger.warning(f"{_name}={os.environ[_name]!r} invalide : valeur par défaut conservée")
        cls._warn_if_remote_ollama()
    
    @classmethod
    def _warn_if_remote_ollama(cls):
        """Avertit si OLLAMA_HOST pointe ailleurs que la boucle locale"""
        try:
            host = urlparse(cls.OLLAMA_HOST).hostname or ""
        except Exception:
            host = ""
        if host not in ("127.0.0.1", "localhost", "::1"):
            logger.warning(
                f"OLLAMA_HOST={cls.OLLAMA_HOST} ne pointe pas vers la boucle locale : "
                "les prompts seront envoyes vers cet hote. Verifiez qu'il est fiable."
            )


