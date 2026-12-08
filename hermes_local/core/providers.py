"""Fournisseurs IA (extrait de ia_local.py, chantier C8)."""
import json, logging, os, time
import requests
from typing import Optional, Dict, Any, List

from hermes_local.core.ia_config import IAConfig
from hermes_local.core.consentement import (
    cout_depuis_usage,
    demander_consentement,
    estimer_cout,
    journaliser_appel_api,
)

logger = logging.getLogger(__name__)

class OllamaClient:
    """Client pour interagir avec Ollama local"""
    
    def __init__(self, host: str = IAConfig.OLLAMA_HOST, timeout: int = IAConfig.OLLAMA_TIMEOUT):
        self.host = host.rstrip('/')
        self.timeout = timeout
    
    def is_available(self) -> bool:
        """Vérifie si Ollama est disponible"""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"Ollama non disponible : {e}")
            return False
    
    def list_models(self) -> List[str]:
        """Liste les modèles disponibles localement"""
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                return [m['name'] for m in data.get('models', [])]
            return []
        except Exception as e:
            logger.error(f"Erreur lors de la liste des modèles : {e}")
            return []
    
    def generate(self, prompt: str, model: str = None, 
                 system: str = None, temperature: float = 0.7,
                 max_tokens: int = 2048) -> Optional[str]:
        """
        Génère du texte avec Ollama
        
        Args:
            prompt: Le prompt utilisateur
            model: Modèle à utiliser (par défaut : MODELES['generation'])
            system: Prompt système optionnel
            temperature: Température de génération
            max_tokens: Nombre maximum de tokens
            
        Returns:
            Texte généré ou None en cas d'erreur
        """
        model = model or IAConfig.MODELES.get("generation")
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        if system:
            payload["system"] = system
        
        try:
            response = requests.post(
                f"{self.host}/api/generate",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('response', '').strip()
            else:
                logger.error(f"Ollama error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Erreur Ollama generate : {e}")
            return None
    
    def chat(self, messages: List[Dict[str, Any]], model: str = None,
             temperature: float = 0.7, max_tokens: int = 2048) -> Optional[str]:
        """
        Génération en mode chat avec Ollama
        
        Args:
            messages: Liste de messages au format {"role": "user"|"assistant", "content": "..."}
            model: Modèle à utiliser
            temperature: Température de génération
            max_tokens: Nombre maximum de tokens
            
        Returns:
            Réponse de l'assistant ou None
        """
        model = model or IAConfig.MODELES.get("generation")
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        try:
            response = requests.post(
                f"{self.host}/api/chat",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('message', {}).get('content', '').strip()
            else:
                logger.error(f"Ollama chat error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Erreur Ollama chat : {e}")
            return None
    
    def embeddings(self, text: str, model: str = None) -> Optional[List[float]]:
        """
        Génère des embeddings avec Ollama
        
        Args:
            text: Texte à embedder
            model: Modèle d'embedding (par défaut : bge-m3)
            
        Returns:
            Liste de floats (embedding) ou None
        """
        model = model or IAConfig.MODELES.get("embedding")
        
        payload = {
            "model": model,
            "prompt": text
        }
        
        try:
            response = requests.post(
                f"{self.host}/api/embeddings",
                json=payload,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('embedding', [])
            else:
                logger.error(f"Ollama embeddings error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Erreur Ollama embeddings : {e}")
            return None

    def rerank(self, query: str, documents: List[str], model: str = None) -> Optional[List[Dict[str, Any]]]:
        """
        Classe des documents par pertinence croisée avec la requête (cross-encoder)
        via l'endpoint /api/rerank d'Ollama.

        Args:
            query: Requête utilisateur
            documents: Liste des textes candidats (dans l'ordre du pool)
            model: Modèle de rerank (par défaut : MODELES['rerank'])

        Returns:
            Liste de {"index": int, "relevance_score": float} (un par document),
            ou None si l'endpoint est indisponible (Ollama arrêté, version sans
            /api/rerank, modèle absent...).
        """
        model = model or IAConfig.MODELES.get("rerank")
        if not documents:
            return []

        payload = {
            "model": model,
            "query": query,
            "documents": documents
        }

        try:
            response = requests.post(
                f"{self.host}/api/rerank",
                json=payload,
                timeout=self.timeout
            )

            if response.status_code == 200:
                data = response.json()
                results = data.get('results', [])
                return [{"index": int(r['index']), "relevance_score": float(r.get('relevance_score', 0.0))}
                        for r in results]
            else:
                logger.error(f"Ollama rerank error {response.status_code}: {response.text}")
                return None

        except Exception as e:
            logger.error(f"Erreur Ollama rerank : {e}")
            return None


class ArgosTranslateClient:
    """Client pour Argos Translate (traduction locale)"""
    
    def __init__(self):
        self.available = IAConfig.ARGOS_AVAILABLE
        self._from_lang = None
        self._to_lang = None
        self._translator = None
    
    def is_available(self) -> bool:
        """Vérifie si Argos Translate est disponible"""
        if not IAConfig.ARGOS_AVAILABLE:
            return False
        
        try:
            import argostranslate.package
            import argostranslate.translate
            return True
        except ImportError:
            return False
    
    def set_languages(self, from_lang: str, to_lang: str):
        """Configure les langues source et cible"""
        self._from_lang = from_lang
        self._to_lang = to_lang
        self._translator = None
    
    def _get_translator(self):
        """Récupère ou crée le traducteur"""
        if self._translator and self._from_lang and self._to_lang:
            return self._translator
        
        if not self.is_available():
            return None
        
        try:
            import argostranslate.package
            import argostranslate.translate
            
            # Charger les packages de langue
            from_lang_code = self._get_lang_code(self._from_lang)
            to_lang_code = self._get_lang_code(self._to_lang)
            
            if not from_lang_code or not to_lang_code:
                return None
            
            # Installer les packages si nécessaire
            installed_languages = argostranslate.translate.get_installed_languages()
            
            from_lang_obj = next((l for l in installed_languages if l.code == from_lang_code), None)
            to_lang_obj = next((l for l in installed_languages if l.code == to_lang_code), None)
            
            if not from_lang_obj or not to_lang_obj:
                # Essayer d'installer
                try:
                    argostranslate.package.update_package_index()
                    available = argostranslate.package.get_packages()
                    
                    from_pkg = next((p for p in available if p.from_code == from_lang_code and p.to_code == to_lang_code), None)
                    to_pkg = next((p for p in available if p.from_code == to_lang_code and p.to_code == from_lang_code), None)
                    
                    if from_pkg:
                        argostranslate.package.install_from_path(from_pkg.download())
                    if to_pkg:
                        argostranslate.package.install_from_path(to_pkg.download())
                        
                    installed_languages = argostranslate.translate.get_installed_languages()
                    from_lang_obj = next((l for l in installed_languages if l.code == from_lang_code), None)
                    to_lang_obj = next((l for l in installed_languages if l.code == to_lang_code), None)
                except Exception as e:
                    logger.error(f"Erreur installation Argos : {e}")
                    return None
            
            if from_lang_obj and to_lang_obj:
                self._translator = from_lang_obj.get_translation(to_lang_obj)
                return self._translator
            
            return None
            
        except Exception as e:
            logger.error(f"Erreur Argos Translate : {e}")
            return None
    
    @staticmethod
    def _get_lang_code(lang: str) -> str:
        """Convertit un code langue en code Argos"""
        lang_map = {
            'fr': 'fr', 'en': 'en', 'es': 'es', 'de': 'de', 'it': 'it',
            'pt': 'pt', 'nl': 'nl', 'ru': 'ru', 'zh': 'zh', 'ja': 'ja',
            'ar': 'ar', 'hi': 'hi', 'ko': 'ko', 'sv': 'sv', 'fi': 'fi',
        }
        return lang_map.get(lang.lower(), lang.lower())
    
    def translate(self, text: str, from_lang: str, to_lang: str) -> Optional[str]:
        """
        Traduit du texte avec Argos Translate
        
        Args:
            text: Texte à traduire
            from_lang: Langue source (code 2 lettres)
            to_lang: Langue cible (code 2 lettres)
            
        Returns:
            Texte traduit ou None
        """
        self.set_languages(from_lang, to_lang)
        translator = self._get_translator()
        
        if not translator:
            logger.error("Argos Translate non disponible ou langues non configurées")
            return None
        
        try:
            result = translator.translate(text)
            return result
        except Exception as e:
            logger.error(f"Erreur de traduction Argos : {e}")
            return None


class MistralAPIClient:
    """Client pour l'API Mistral (dernier recours)"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or IAConfig.API_MISTRAL_KEY
        self.url = IAConfig.API_MISTRAL_URL
    
    def is_available(self) -> bool:
        """Vérifie si l'API est configurable (ne teste pas la connexion).

        Garde-fou : en mode local-only (HERMES_LOCAL_ONLY=1), l'API externe
        est toujours considérée comme indisponible, même avec une clé valide.
        """
        return self.api_key is not None and not IAConfig.LOCAL_ONLY
    
    def chat(self, messages: List[Dict[str, Any]], model: str = "mistral-tiny",
             temperature: float = 0.7, max_tokens: int = 2048) -> Optional[str]:
        """
        Appelle l'API Mistral en mode chat
        
        Args:
            messages: Liste de messages
            model: Modèle Mistral à utiliser
            temperature: Température
            max_tokens: Max tokens
            
        Returns:
            Réponse ou None
        """
        if not self.api_key:
            logger.error("Clé API Mistral non configurée")
            return None

        # Lot 8c (finition C2) : consentement éclairé AVANT tout appel payant.
        # Refus par défaut ; opt-in non interactif via HERMES_API_CONSENTEMENT_DONNE=1.
        # Chaque décision est journalisée (action, cout, autorise, ts, profil).
        estimation = estimer_cout(messages, model, max_tokens)
        if not demander_consentement(
                "chat_api_mistral",
                estimation,
                f"modèle={model}, max_tokens={max_tokens}, "
                f"entrée estimée {estimation['tokens_entree']} tokens"):
            logger.warning("Appel API Mistral REFUSÉ (pas de consentement) : aucune donnée envoyée.")
            return None

        logger.warning(
            "ENVOI DE DONNEES VERS L'API EXTERNE (api.mistral.ai). "
            "Desactivez le fallback avec HERMES_ALLOW_API_FALLBACK=0 (valeur par defaut : desactive)."
        )
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(
                self.url,
                headers=headers,
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                # Lot 8c : journalisation du coût réel (champ `usage` de la réponse
                # s'il est présent, sinon coût estimé) dans Config.API_CALLS_LOG,
                # le fichier du compteur journalier api_externe_jour. Jamais de
                # contenu : hash SHA-256 du prompt + taille uniquement.
                usage = data.get("usage") or {}
                cout = cout_depuis_usage(usage, model)
                if cout is None:
                    cout = estimation["cout_eur"]
                journaliser_appel_api(
                    "chat",
                    model,
                    json.dumps(messages, ensure_ascii=False, sort_keys=True),
                    cout_eur=cout,
                    tokens_entree=usage.get("prompt_tokens"),
                    tokens_sortie=usage.get("completion_tokens"),
                )
                return data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
            else:
                logger.error(f"API Mistral error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Erreur API Mistral : {e}")
            return None


