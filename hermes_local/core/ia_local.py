"""
Module de gestion des appels IA avec fallback intelligent : Local -> API

Architecture (chantier C8) : `core/ia_config.py`, `core/cache.py`, `core/providers.py` ;
ce module reassemble et re-exporte tout pour compatibilite.

Compatibilite : Python 3.12+
"""

"""
Module de gestion des appels IA avec fallback intelligent : Local -> API

Architecture :
1. Essaye d'abord Ollama local (modèles configurés)
2. Si échec ou indisponible, essaye Argos Translate pour la traduction
3. En dernier recours, appelle l'API externe (Mistral)
4. Cache les résultats pour éviter les appels répétitifs

Compatibilité : Python 3.12+
Dépendances : requests
"""

import difflib
import json
import hashlib
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
from urllib.parse import urlparse
import requests
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)



from hermes_local.core.ia_config import IAConfig
from hermes_local.core.cache import IACache
from hermes_local.core.providers import OllamaClient, ArgosTranslateClient, MistralAPIClient

__all__ = ["IAConfig", "IACache", "OllamaClient", "ArgosTranslateClient", "MistralAPIClient",
           "log_api_call", "api_calls_stats", "IAManager", "ia_manager",
           "chat", "generate", "translate", "embeddings", "get_status"]

def log_api_call(endpoint: str, model: str, prompt_text: str, commande: str = "") -> None:
    """Journalise un appel API externe dans Config.API_CALLS_LOG (JSONL).

    On ne journalise JAMAIS le contenu : hash SHA-256 du prompt + taille uniquement.
    """
    from hermes_local.core.config import Config
    entry = {
        "ts": time.time(),
        "endpoint": endpoint,
        "model": model,
        "prompt_sha256": hashlib.sha256(prompt_text.encode("utf-8")).hexdigest(),
        "chars": len(prompt_text),
        "commande": commande,
    }
    path = Config.API_CALLS_LOG
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as e:
        logger.warning("Journal api_calls illisible (%s)", e)


def api_calls_stats(jours: int = 1) -> Dict[str, Any]:
    """Compte les appels API externes journalisés sur les `jours` derniers jours."""
    from hermes_local.core.config import Config
    path = Config.API_CALLS_LOG
    if not path.exists():
        return {"total": 0, "fenetre_jours": jours, "par_endpoint": {}}
    seuil = time.time() - jours * 86400
    total = 0
    par_endpoint: Dict[str, int] = {}
    try:
        with open(path, encoding="utf-8") as f:
            for ligne in f:
                ligne = ligne.strip()
                if not ligne:
                    continue
                try:
                    e = json.loads(ligne)
                except ValueError:
                    continue
                if e.get("ts", 0) >= seuil:
                    total += 1
                    par_endpoint[e.get("endpoint", "?")] = par_endpoint.get(e.get("endpoint", "?"), 0) + 1
    except OSError:
        pass
    return {"total": total, "fenetre_jours": jours, "par_endpoint": par_endpoint}



class IAManager:
    """
    Gestionnaire principal avec fallback intelligent
    
    Stratégie :
    1. Vérifier le cache
    2. Essayer Ollama local
    3. Si traduction : essayer Argos Translate
    4. En dernier recours : API externe (Mistral)
    """
    
    def __init__(self):
        IAConfig.load_from_env()
        self.cache = IACache(db_path=IAConfig.CACHE_DB)
        self.ollama = OllamaClient()
        self.argos = ArgosTranslateClient()
        self.mistral = MistralAPIClient()
    
    def chat(self, messages: List[Dict[str, Any]], model: str = None,
             temperature: float = 0.7, max_tokens: int = 2048,
             use_cache: bool = True, sensitive: bool = False) -> Tuple[Optional[str], str]:
        """
        Génération en mode chat avec fallback
        
        Args:
            messages: Liste de messages
            model: Modèle à utiliser
            temperature: Température
            max_tokens: Max tokens
            use_cache: Utiliser le cache
            
        Returns:
            Tuple de (réponse, source) où source est 'cache', 'ollama', ou 'mistral'
        """
        # Créer une clé de cache
        cache_key = json.dumps(messages, ensure_ascii=False, sort_keys=True)
        model_key = model or IAConfig.MODELES.get("generation", "default")
        
        # 1. Vérifier le cache
        if use_cache:
            cached = self.cache.get_text(cache_key, model_key)
            if cached:
                return cached, "cache"
        
        # 2. Essayer Ollama
        if self.ollama.is_available():
            result = self.ollama.chat(messages, model, temperature, max_tokens)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, model_key, "ollama")
                return result, "ollama"
        
        # 3. API Mistral : dernier recours, DOUBLE opt-in (HERMES_ALLOW_API_FALLBACK=1
        #    + --allow-api sur la commande). BAN TECHNIQUE si contexte sensible
        #    (espace prive / document confidentiel), independant de toute config.
        if not sensitive and IAConfig.ALLOW_API_FALLBACK and self.mistral.is_available():
            result = self.mistral.chat(messages, model, temperature, max_tokens)
            if result:
                log_api_call("chat", model or "mistral-tiny", cache_key)
                if use_cache:
                    self.cache.set_text(cache_key, result, model_key, "mistral")
                return result, "mistral"
        
        return None, "unavailable"
    
    def generate(self, prompt: str, system: str = None, model: str = None,
                 temperature: float = 0.7, max_tokens: int = 2048,
                 use_cache: bool = True, sensitive: bool = False) -> Tuple[Optional[str], str]:
        """
        Génération simple avec fallback
        
        Args:
            prompt: Prompt utilisateur
            system: Prompt système
            model: Modèle
            temperature: Température
            max_tokens: Max tokens
            use_cache: Utiliser le cache
            
        Returns:
            Tuple de (réponse, source)
        """
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        return self.chat(messages, model, temperature, max_tokens, use_cache, sensitive=sensitive)
    
    def translate(self, text: str, from_lang: str, to_lang: str,
                  use_cache: bool = True, sensitive: bool = False) -> Tuple[Optional[str], str]:
        """
        Traduction avec fallback intelligent
        
        Stratégie :
        1. Cache exact (SHA-256 du texte)
        2. Cache flou (similarité >= FUZZY_THRESHOLD)
        3. Ollama local
        4. Argos Translate
        5. API Mistral
        
        Args:
            text: Texte à traduire
            from_lang: Langue source
            to_lang: Langue cible
            use_cache: Utiliser le cache
            
        Returns:
            Tuple de (traduction, source)
        """
        cache_key = f"translate:{from_lang}:{to_lang}:{text}"
        
        # 1. Vérifier le cache exact
        if use_cache:
            cached = self.cache.get_text(cache_key, "translation")
            if cached:
                return cached, "cache"
        
        # 2. Cache flou : variante proche d'un segment déjà traduit
        if use_cache:
            lang_pair = f"{from_lang}-{to_lang}"
            fuzzy = self.cache.get_fuzzy(lang_pair, text)
            if fuzzy:
                result, sim = fuzzy
                self.cache.set_text(cache_key, result, "translation", "cache_fuzzy")
                self.cache.set_fuzzy(lang_pair, text, result, sim)
                return result, "cache_fuzzy"
        
        # 3. Essayer Ollama
        if self.ollama.is_available():
            prompt = f"Traduis ce texte du {from_lang} vers le {to_lang}. " \
                     f"Ne retourne que la traduction, sans explication.\n\n{text}"
            result = self.ollama.generate(prompt, temperature=0.3)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, "translation", "ollama")
                    self.cache.set_fuzzy(f"{from_lang}-{to_lang}", text, result)
                return result, "ollama"
        
        # 4. Essayer Argos Translate
        if self.argos.is_available():
            result = self.argos.translate(text, from_lang, to_lang)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, "translation", "argos")
                    self.cache.set_fuzzy(f"{from_lang}-{to_lang}", text, result)
                return result, "argos"
        
        # 5. API Mistral : double opt-in + BAN TECHNIQUE si contexte sensible
        if not sensitive and IAConfig.ALLOW_API_FALLBACK and self.mistral.is_available():
            messages = [
                {
                    "role": "system",
                    "content": f"Tu es un traducteur professionnel. Traduis du {from_lang} vers le {to_lang}."
                },
                {"role": "user", "content": text}
            ]
            result = self.mistral.chat(messages, temperature=0.3)
            if result:
                log_api_call("translate", "mistral-tiny", text)
                if use_cache:
                    self.cache.set_text(cache_key, result, "translation", "mistral")
                    self.cache.set_fuzzy(f"{from_lang}-{to_lang}", text, result)
                return result, "mistral"
        
        return None, "unavailable"

    @staticmethod
    def chunk_text(text: str, chunk_size: int = None) -> List[str]:
        """Découpe un texte en chunks d'environ chunk_size caractères.

        Par paragraphes ('\\n\\n') d'abord, puis par lignes, puis coupure dure
        pour une ligne plus longue que chunk_size.
        """
        chunk_size = max(1, chunk_size or IAConfig.TRANSLATION_CHUNK_SIZE)
        chunks = []
        current = ""

        def flush():
            nonlocal current
            if current.strip():
                chunks.append(current.strip())
            current = ""

        for paragraph in text.split("\n\n"):
            if not paragraph.strip():
                continue
            if len(current) + len(paragraph) + 2 <= chunk_size:
                current = f"{current}\n\n{paragraph}" if current else paragraph
                continue
            flush()
            if len(paragraph) <= chunk_size:
                current = paragraph
                continue
            for line in paragraph.split("\n"):
                if len(current) + len(line) + 1 <= chunk_size:
                    current = f"{current}\n{line}" if current else line
                else:
                    flush()
                    current = line
                while len(current) > chunk_size:
                    chunks.append(current[:chunk_size])
                    current = current[chunk_size:]
        flush()
        return chunks

    def translate_document(self, text: str, from_lang: str, to_lang: str,
                           chunk_size: int = None, use_cache: bool = True,
                           progress=None, sensitive: bool = False) -> Tuple[str, List[str]]:
        """Traduit un texte (long ou non) chunk par chunk.

        Le cache flou s'applique alors par chunk et non par document entier.
        Args:
            progress: callback optionnel progress(i, total, chunk)
        Returns:
            Tuple (texte traduit, liste des sources par chunk)
        """
        chunks = self.chunk_text(text, chunk_size)
        if not chunks:
            return text, []
        traductions = []
        sources = []
        for i, chunk in enumerate(chunks):
            if progress:
                progress(i + 1, len(chunks), chunk)
            traduction, source = self.translate(chunk, from_lang, to_lang, use_cache=use_cache, sensitive=sensitive)
            if traduction is None:
                traduction = f"[TRADUCTION ÉCHOUÉE : {chunk[:100]}...]"
            traductions.append(traduction)
            sources.append(source)
        return "\n\n".join(traductions), sources

    def embeddings(self, text: str, model: str = None,
                   use_cache: bool = True, sensitive: bool = False) -> Tuple[Optional[List[float]], str]:
        """
        Génération d'embeddings avec fallback
        
        Args:
            text: Texte à embedder
            model: Modèle d'embedding
            use_cache: Utiliser le cache
            
        Returns:
            Tuple de (embedding, source)
        """
        model = model or IAConfig.MODELES.get("embedding", "bge-m3")
        
        # 1. Vérifier le cache
        if use_cache:
            cached = self.cache.get_embedding(text, model)
            if cached:
                return cached, "cache"
        
        # 2. Essayer Ollama
        if self.ollama.is_available():
            result = self.ollama.embeddings(text, model)
            if result:
                if use_cache:
                    self.cache.set_embedding(text, result, model, sensitive=sensitive)
                return result, "ollama"
        
        # 3. Pour l'instant, pas d'autres options pour les embeddings
        return None, "unavailable"
    
    def get_status(self) -> Dict[str, Any]:
        """Retourne l'état des différents services (inclut les ressources machine)"""
        from hermes_local.systeme.ressources import recommandations
        return {
            "ollama": {
                "available": self.ollama.is_available(),
                "models": self.ollama.list_models()
            },
            "argos": {
                "available": self.argos.is_available()
            },
            "mistral": {
                "available": self.mistral.is_available()
            },
            "local_only": IAConfig.LOCAL_ONLY,
            "api_externe_jour": api_calls_stats(jours=1),
            "cache": {
                "path": str(self.cache.db_path),
                "exists": self.cache.db_path.exists(),
                "policy": self.cache.policy,
                "stats": self.cache.stats()
            },
            "machine": recommandations()
        }


# Instance globale pour faciliter l'utilisation
ia_manager = IAManager()


def chat(messages, **kwargs):
    """Fonction raccourci pour ia_manager.chat()"""
    return ia_manager.chat(messages, **kwargs)


def generate(prompt, **kwargs):
    """Fonction raccourci pour ia_manager.generate()"""
    return ia_manager.generate(prompt, **kwargs)


def translate(text, from_lang, to_lang, **kwargs):
    """Fonction raccourci pour ia_manager.translate()"""
    return ia_manager.translate(text, from_lang, to_lang, **kwargs)


def embeddings(text, **kwargs):
    """Fonction raccourci pour ia_manager.embeddings()"""
    return ia_manager.embeddings(text, **kwargs)


def get_status():
    """Fonction raccourci pour ia_manager.get_status()"""
    return ia_manager.get_status()
