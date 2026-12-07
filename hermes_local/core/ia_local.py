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
        "vision": "glm-ocr"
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


class IACache:
    """Gestion du cache SQLite pour éviter les appels répétitifs.

    Politique de confidentialité (self.policy, HERMES_CACHE_POLICY) :
    - "encrypted" (défaut) : contenu sensible chiffré champ par champ (Fernet,
      préfixe ENC: + colonne enc=1) ; contenu non sensible en clair
    - "clear"     : tout en clair (opt-in explicite)
    - "ephemeral" : aucune écriture persistante (get_* = miss systématique)
    """

    ENC_PREFIX = "ENC:"

    def __init__(self, db_path: Optional[Path] = None, policy: Optional[str] = None):
        self.db_path = Path(db_path or IAConfig.CACHE_DB)
        self.policy = (policy or IAConfig.CACHE_POLICY or "encrypted").strip().lower()
        if self.policy not in ("clear", "encrypted", "ephemeral"):
            self.policy = "encrypted"
        self._crypto = None
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @property
    def crypto(self):
        """LocalCrypto paresseux ; None si `cryptography` est indisponible ou la clé invalide."""
        if self._crypto is None:
            try:
                from hermes_local.securite.crypto import LocalCrypto
                self._crypto = LocalCrypto()
            except Exception as e:
                logger.warning("Chiffrement du cache indisponible (%s) : "
                               "les contenus sensibles ne seront pas mis en cache", e)
                self._crypto = False
        return self._crypto or None

    @staticmethod
    def _is_sensitive(text: str, hint: bool = False) -> bool:
        """Vrai si hint explicite (origine espace privé/verrouillé) ou PII/mot-clé détecté."""
        if hint:
            return True
        from hermes_local.securite.privacy import detect_pii, CONFIDENTIAL_KEYWORDS
        if detect_pii(text):
            return True
        low = text.lower()
        return any(k in low for k in CONFIDENTIAL_KEYWORDS)

    def _seal(self, value: str, sensitive: bool) -> Optional[Tuple[str, int]]:
        """Retourne (valeur stockée, enc) ou None si l'écriture doit être ignorée."""
        if self.policy == "clear" or not sensitive:
            return value, 0
        crypto = self.crypto
        if crypto is None:
            return None
        try:
            return self.ENC_PREFIX + crypto.encrypt_text(value), 1
        except Exception as e:
            logger.warning("Cache : chiffrement impossible (%s), entrée ignorée", e)
            return None

    def _unseal(self, value: str, enc: int) -> str:
        """Déchiffre une valeur lue (rétrocompatible : clair si enc=0 / sans préfixe)."""
        if not enc and not value.startswith(self.ENC_PREFIX):
            return value
        crypto = self.crypto
        if crypto is None or not value.startswith(self.ENC_PREFIX):
            return value
        return crypto.decrypt_text(value[len(self.ENC_PREFIX):])
    
    def _init_db(self):
        """Initialise la base de données SQLite"""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cursor = conn.cursor()
            
            # Table pour les réponses textuelles (génération, traduction)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS text_responses (
                    hash TEXT PRIMARY KEY,
                    prompt TEXT,
                    response TEXT,
                    model TEXT,
                    source TEXT,  -- 'ollama', 'argos', 'mistral'
                    timestamp REAL,
                    metadata TEXT
                )
            """)
            
            # Table pour les embeddings
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS embeddings (
                    hash TEXT PRIMARY KEY,
                    text TEXT,
                    embedding BLOB,
                    model TEXT,
                    timestamp REAL
                )
            """)
            
            # Table pour le cache flou (traduction)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS fuzzy_cache (
                    lang_pair TEXT,
                    source_hash TEXT,
                    source_text TEXT,
                    target_text TEXT,
                    similarity REAL,
                    timestamp REAL,
                    PRIMARY KEY (lang_pair, source_hash)
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_fuzzy_lang ON fuzzy_cache(lang_pair)")

            # Compteurs hits/misses par type de cache (taux de réussite exposé
            # dans `cli.py status` via IACache.stats())
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cache_stats (
                    kind TEXT PRIMARY KEY,
                    hits INTEGER NOT NULL DEFAULT 0,
                    misses INTEGER NOT NULL DEFAULT 0
                )
            """)
            # Migration : anciennes bases sans colonne timestamp
            cols = {row[1] for row in cursor.execute("PRAGMA table_info(fuzzy_cache)").fetchall()}
            if "timestamp" not in cols:
                cursor.execute("ALTER TABLE fuzzy_cache ADD COLUMN timestamp REAL")
            # Migration : colonne enc (1 = valeur chiffrée Fernet, préfixe ENC:)
            for _table in ("text_responses", "fuzzy_cache", "embeddings"):
                _cols = {row[1] for row in cursor.execute(f"PRAGMA table_info({_table})").fetchall()}
                if "enc" not in _cols:
                    cursor.execute(f"ALTER TABLE {_table} ADD COLUMN enc INTEGER NOT NULL DEFAULT 0")
        
        # Restreindre les permissions (POSIX) : le cache contient des prompts potentiellement sensibles
        if os.name == "posix":
            try:
                os.chmod(self.db_path.parent, 0o700)
                os.chmod(self.db_path, 0o600)
            except OSError:
                pass
    
    def _record_stat(self, cursor, kind: str, hit: bool):
        """Incrémente le compteur hits/misses d'un type de cache."""
        cursor.execute(
            "INSERT INTO cache_stats (kind, hits, misses) VALUES (?, ?, ?) "
            "ON CONFLICT(kind) DO UPDATE SET hits = hits + excluded.hits, "
            "misses = misses + excluded.misses",
            (kind, 1 if hit else 0, 0 if hit else 1),
        )

    def stats(self) -> Dict[str, Any]:
        """Hits/misses par type de cache + taux global de réussite."""
        with closing(sqlite3.connect(self.db_path)) as conn:
            rows = conn.execute("SELECT kind, hits, misses FROM cache_stats").fetchall()
        out: Dict[str, Any] = {k: {"hits": h, "misses": m} for k, h, m in rows}
        th = sum(h for _, h, _ in rows)
        tm = sum(m for _, _, m in rows)
        out["total"] = {"hits": th, "misses": tm,
                        "taux_hit": round(th / (th + tm), 3) if (th + tm) else None}
        return out

    def get_text(self, prompt: str, model: str = "default") -> Optional[str]:
        """Récupère une réponse textuelle depuis le cache"""
        prompt_hash = self._hash_text(prompt + model)

        if self.policy == "ephemeral":
            return None
        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT response, enc FROM text_responses WHERE hash = ?",
                (prompt_hash,)
            )
            result = cursor.fetchone()
            with conn:
                self._record_stat(cursor, "text", result is not None)
            if not result:
                return None
            try:
                return self._unseal(result[0], result[1] or 0)
            except Exception:
                # Entrée chiffrée illisible (mauvaise clé) : cache miss, pas de crash
                return None
    
    def set_text(self, prompt: str, response: str, model: str, 
                 source: str, metadata: Dict = None, sensitive: bool = False):
        """Stocke une réponse textuelle dans le cache (chiffrée si sensible)."""
        if self.policy == "ephemeral":
            return
        prompt_hash = self._hash_text(prompt + model)
        sens = self._is_sensitive(prompt, sensitive) or self._is_sensitive(response, sensitive)
        sealed_prompt = self._seal(prompt, sens)
        sealed_response = self._seal(response, sens)
        if sealed_prompt is None or sealed_response is None:
            return
        enc = 1 if (sealed_prompt[1] or sealed_response[1]) else 0
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO text_responses 
                    (hash, prompt, response, model, source, timestamp, metadata, enc)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    prompt_hash,
                    sealed_prompt[0],
                    sealed_response[0],
                    model,
                    source,
                    time.time(),
                    json.dumps(metadata) if metadata else None,
                    enc
                ))
    
    def get_embedding(self, text: str, model: str = "bge-m3") -> Optional[List[float]]:
        """Récupère un embedding depuis le cache (stocké en JSON, jamais en pickle)"""
        if self.policy == "ephemeral":
            return None
        text_hash = self._hash_text(text + model)
        
        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT embedding FROM embeddings WHERE hash = ?",
                (text_hash,)
            )
            result = cursor.fetchone()
            with conn:
                self._record_stat(cursor, "embedding", result is not None)
            if result:
                try:
                    raw = result[0]
                    if isinstance(raw, bytes):
                        raw = raw.decode("utf-8")
                    return json.loads(raw)
                except (ValueError, TypeError, UnicodeDecodeError):
                    # Ancienne entrée pickle ou format inconnu : on ignore (cache miss)
                    return None
            return None
    
    def set_embedding(self, text: str, embedding: List[float], model: str = "bge-m3",
                      sensitive: bool = False):
        """Stocke un embedding dans le cache (JSON, pas de pickle) ; texte chiffré si sensible."""
        if self.policy == "ephemeral":
            return
        text_hash = self._hash_text(text + model)
        sealed = self._seal(text, self._is_sensitive(text, sensitive))
        if sealed is None:
            return
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO embeddings 
                    (hash, text, embedding, model, timestamp, enc)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    text_hash,
                    sealed[0],
                    json.dumps(embedding).encode("utf-8"),
                    model,
                    time.time(),
                    sealed[1]
                ))
    
    def get_fuzzy(self, lang_pair: str, source_text: str,
                  threshold: float = None) -> Optional[Tuple[str, float]]:
        """Recherche floue dans le cache de traduction.

        Retourne (target_text, similarité) du meilleur candidat si >= threshold,
        sinon None. Scan borné (entrées les plus récentes d'abord, LIMIT
        FUZZY_SCAN_LIMIT) avec pré-filtre sur la longueur : on a toujours
        ratio <= 2*min(n,m)/(n+m), donc les entrées dont la longueur rend le
        seuil inatteignable sont sautées sans appel à SequenceMatcher.
        """
        if self.policy == "ephemeral":
            return None
        threshold = IAConfig.FUZZY_THRESHOLD if threshold is None else threshold
        limit = max(1, IAConfig.FUZZY_SCAN_LIMIT)
        n = len(source_text)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT source_text, target_text, enc FROM fuzzy_cache "
                "WHERE lang_pair = ? ORDER BY rowid DESC LIMIT ?",
                (lang_pair, limit)
            )
            best = None
            for src, tgt, enc in cursor.fetchall():
                try:
                    src = self._unseal(src, enc or 0)
                    tgt = self._unseal(tgt, enc or 0)
                except Exception:
                    continue
                m = len(src)
                if n + m == 0 or 2.0 * min(n, m) / (n + m) < threshold:
                    continue
                ratio = difflib.SequenceMatcher(None, source_text, src).ratio()
                if ratio >= threshold and (best is None or ratio > best[1]):
                    best = (tgt, ratio)
            self._record_stat(cursor, "fuzzy", best is not None)
            conn.commit()
            return best

    def set_fuzzy(self, lang_pair: str, source_text: str, target_text: str,
                  similarity: float = 1.0, sensitive: bool = False):
        """Stocke une paire source -> traduction dans le cache flou (chiffrée si sensible).

        Écrit un timestamp et évince les entrées les plus anciennes
        au-delà de FUZZY_MAX_ENTRIES par paire de langues (LRU).
        """
        if self.policy == "ephemeral":
            return
        sens = self._is_sensitive(source_text, sensitive) or self._is_sensitive(target_text, sensitive)
        sealed_src = self._seal(source_text, sens)
        sealed_tgt = self._seal(target_text, sens)
        if sealed_src is None or sealed_tgt is None:
            return
        enc = 1 if (sealed_src[1] or sealed_tgt[1]) else 0
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO fuzzy_cache
                (lang_pair, source_hash, source_text, target_text, similarity, timestamp, enc)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                lang_pair,
                self._hash_text(source_text),
                sealed_src[0],
                sealed_tgt[0],
                similarity,
                time.time(),
                enc
            ))
            max_entries = max(1, IAConfig.FUZZY_MAX_ENTRIES)
            cursor.execute("SELECT COUNT(*) FROM fuzzy_cache WHERE lang_pair = ?", (lang_pair,))
            excess = cursor.fetchone()[0] - max_entries
            if excess > 0:
                cursor.execute("""
                    DELETE FROM fuzzy_cache WHERE lang_pair = ? AND source_hash IN (
                        SELECT source_hash FROM fuzzy_cache WHERE lang_pair = ?
                        ORDER BY timestamp ASC, rowid ASC LIMIT ?
                    )
                """, (lang_pair, lang_pair, excess))
            conn.commit()

    def purge_fuzzy(self, age_jours: int = 14) -> int:
        """C6 : supprime les entrées du cache flou de plus de `age_jours` jours. Retourne le nb supprimé."""
        seuil = time.time() - max(0, age_jours) * 86400
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute("DELETE FROM fuzzy_cache WHERE timestamp < ?", (seuil,))
            return cur.rowcount

    def purge_translations(self) -> Dict[str, int]:
        """C6 : supprime l'historique de traduction (texte + flou) SANS toucher aux embeddings bge-m3."""
        with sqlite3.connect(self.db_path) as conn:
            c1 = conn.execute("DELETE FROM text_responses WHERE model = 'translation'").rowcount
            c2 = conn.execute("DELETE FROM fuzzy_cache").rowcount
            return {"text_responses": c1, "fuzzy_cache": c2}

    def reencrypt(self, old_key: str, new_key: str) -> Dict[str, Any]:
        """C5 : re-chiffre les entrées enc=1 du cache après rotation de la clé maître."""
        from hermes_local.securite.crypto import LocalCrypto
        old_c, new_c = LocalCrypto(key=old_key), LocalCrypto(key=new_key)
        n, erreurs = 0, []
        with sqlite3.connect(self.db_path) as conn:
            for table, cols in (("text_responses", ("prompt", "response")),
                                ("fuzzy_cache", ("source_text", "target_text")),
                                ("embeddings", ("text",))):
                rows = conn.execute(f"SELECT rowid, {', '.join(cols)} FROM {table} WHERE enc = 1").fetchall()
                for row in rows:
                    try:
                        vals = [self.ENC_PREFIX + new_c.encrypt_text(old_c.decrypt_text(v[len(self.ENC_PREFIX):]))
                                if v.startswith(self.ENC_PREFIX) else v
                                for v in row[1:]]
                        sets = ", ".join(f"{c} = ?" for c in cols)
                        conn.execute(f"UPDATE {table} SET {sets} WHERE rowid = ?", (*vals, row[0]))
                        n += 1
                    except Exception as e:
                        erreurs.append(f"{table} rowid={row[0]}: {e}")
        return {"rechiffrees": n, "erreurs": erreurs}

    @staticmethod
    def _hash_text(text: str) -> str:
        """Génère un hash SHA-256 pour du texte"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()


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
                return data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
            else:
                logger.error(f"API Mistral error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            logger.error(f"Erreur API Mistral : {e}")
            return None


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
