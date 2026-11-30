"""
Module de gestion des appels IA avec fallback intelligent : Local -> API
Architecture :
1. Essaye d'abord Ollama local (modèles configurés)
2. Si échec ou indisponible, essaye Argos Translate pour la traduction
3. En dernier recours, appelle l'API externe (Mistral) - mode OPT-IN uniquement
4. Cache les résultats pour éviter les appels répétitifs

Compatibilité : Python 3.12+
Dépendances : requests
"""
import hashlib
import json
import logging
import os
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

import difflib
import requests

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IAConfig:
    """Configuration centralisée pour les appels IA"""
    # Chemins — consolidation : tout sous ~/.hermes_local (jamais de fichier
    # projet à la racine de la home). HERMES_CACHE_DIR pour surcharger.
    CACHE_DIR = Path(os.environ.get(
        "HERMES_CACHE_DIR", str(Path.home() / ".hermes_local" / "cache")))
    CACHE_DB = CACHE_DIR / "ia_cache.db"

    # Ollama
    OLLAMA_HOST = "http://127.0.0.1:11434"
    # Hôte dédié optionnel pour la GÉNÉRATION (évite la contention avec les embeddings)
    OLLAMA_HOST_GENERATION = os.environ.get("OLLAMA_HOST_GENERATION", "") or ""
    OLLAMA_TIMEOUT = 120  # secondes

    # Modèles par défaut
    MODELES = {
        "generation": os.environ.get("HERMES_MODEL_GENERATION", "qwen3.5:2b"),
        "embedding": "nomic-embed-text",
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

    # Argos Translate
    ARGOS_AVAILABLE = True  # Désactiver si argostranslate non installé

    # Cache flou (traduction) : réutilise une traduction si similarité >= seuil
    FUZZY_THRESHOLD = 0.97
    # Bornes du cache flou : scan limité (entrées récentes d'abord) + éviction LRU par paire de langues
    FUZZY_SCAN_LIMIT = 500
    FUZZY_MAX_ENTRIES = 10000
    # Taille des chunks pour la traduction de documents longs
    TRANSLATION_CHUNK_SIZE = 2000

    # Sous-lot d'embeddings envoyé à Ollama /api/embed par appel batch
    # (ajustable selon la RAM : machine légère -> 16, confort -> 32+)
    EMBED_SUB_BATCH = 32

    @classmethod
    def load_from_env(cls):
        """Charge la configuration depuis les variables d'environnement"""
        if os.environ.get("MISTRAL_API_KEY"):
            cls.API_MISTRAL_KEY = os.environ["MISTRAL_API_KEY"]
        if os.environ.get("OLLAMA_HOST"):
            cls.OLLAMA_HOST = os.environ["OLLAMA_HOST"]
        if os.environ.get("OLLAMA_HOST_GENERATION"):
            cls.OLLAMA_HOST_GENERATION = os.environ["OLLAMA_HOST_GENERATION"]
        if os.environ.get("CACHE_DIR"):
            cls.CACHE_DIR = Path(os.environ["CACHE_DIR"])
            cls.CACHE_DB = cls.CACHE_DIR / "ia_cache.db"
        if os.environ.get("HERMES_LOCAL_ONLY", "").lower() in ("1", "true", "yes", "oui"):
            cls.LOCAL_ONLY = True
        if os.environ.get("HERMES_ALLOW_API_FALLBACK"):
            cls.ALLOW_API_FALLBACK = os.environ["HERMES_ALLOW_API_FALLBACK"].lower() in ("1", "true", "yes", "on")
        for _name in ("FUZZY_SCAN_LIMIT", "FUZZY_MAX_ENTRIES", "TRANSLATION_CHUNK_SIZE",
                      "EMBED_SUB_BATCH"):
            if os.environ.get(_name):
                try:
                    setattr(cls, _name, int(os.environ[_name]))
                except ValueError:
                    logger.warning(f"{_name}={os.environ[_name]!r} invalide : valeur par défaut conservée")
        if os.environ.get("HERMES_EMBED_SUB_BATCH"):
            try:
                cls.EMBED_SUB_BATCH = int(os.environ["HERMES_EMBED_SUB_BATCH"])
            except ValueError:
                pass
        cls._warn_if_remote_ollama()

    @classmethod
    def _warn_if_remote_ollama(cls):
        try:
            host = urlparse(cls.OLLAMA_HOST).hostname or ""
        except Exception:
            host = ""
        if host not in ("127.0.0.1", "localhost", "::1"):
            logger.warning(
                f"OLLAMA_HOST={cls.OLLAMA_HOST} ne pointe pas vers la boucle locale : "
                "les prompts seront envoyes vers cet hote. Verifiez qu'il est fiable."
            )


def _default_sub_batch() -> int:
    """Sous-lot d'embeddings par défaut : HERMES_EMBED_SUB_BATCH si défini,
    sinon taille auto selon le profil machine (léger 16 / standard 32 / confort 64)."""
    env = os.environ.get("HERMES_EMBED_SUB_BATCH")
    if env:
        try:
            return int(env)
        except ValueError:
            pass
    try:
        from hermes_local.systeme.ressources import profil_machine
        return {"leger": 16, "standard": 32, "confort": 64}.get(profil_machine(), 32)
    except Exception:
        return getattr(IAConfig, "EMBED_SUB_BATCH", 32)


def _ollama_keep_alive() -> Optional[str]:
    """Valeur du paramètre keep_alive envoyée à chaque requête Ollama.

    Env HERMES_OLLAMA_KEEP_ALIVE (prioritaire) puis OLLAMA_KEEP_ALIVE.
    Défaut '15m' : le modèle reste chargé 15 min (évite les reload 8-15 s
    entre deux appels rapprochés) tout en libérant la RAM ensuite.
    'off' / '0' / 'none' / '' : paramètre non envoyé (défaut Ollama, 5 min).
    -1 = modèle gardé en permanence (déconseillé : fausse la mesure de RAM libre)."""
    val = os.environ.get("HERMES_OLLAMA_KEEP_ALIVE") or os.environ.get("OLLAMA_KEEP_ALIVE") or "15m"
    val = val.strip().lower()
    if val in ("off", "0", "none", ""):
        return None
    return val


class IACache:
    """Gestion du cache SQLite pour éviter les appels répétitifs"""
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or IAConfig.CACHE_DB)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS text_responses (
                    hash TEXT PRIMARY KEY, prompt TEXT, response TEXT,
                    model TEXT, source TEXT, timestamp REAL, metadata TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS embeddings (
                    hash TEXT PRIMARY KEY, text TEXT, embedding BLOB,
                    model TEXT, timestamp REAL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS fuzzy_cache (
                    lang_pair TEXT, source_hash TEXT, source_text TEXT,
                    target_text TEXT, similarity REAL, timestamp REAL,
                    PRIMARY KEY (lang_pair, source_hash)
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_fuzzy_lang ON fuzzy_cache(lang_pair)")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cache_stats (
                    kind TEXT PRIMARY KEY, hits INTEGER NOT NULL DEFAULT 0,
                    misses INTEGER NOT NULL DEFAULT 0
                )
            """)
            cols = {row[1] for row in cursor.execute("PRAGMA table_info(fuzzy_cache)").fetchall()}
            if "timestamp" not in cols:
                cursor.execute("ALTER TABLE fuzzy_cache ADD COLUMN timestamp REAL")
        if os.name == "posix":
            try:
                os.chmod(self.db_path.parent, 0o700)
                os.chmod(self.db_path, 0o600)
            except OSError:
                pass

    def _record_stat(self, cursor, kind: str, hit: bool):
        cursor.execute(
            "INSERT INTO cache_stats (kind, hits, misses) VALUES (?, ?, ?) "
            "ON CONFLICT(kind) DO UPDATE SET hits = hits + excluded.hits, "
            "misses = misses + excluded.misses",
            (kind, 1 if hit else 0, 0 if hit else 1),
        )

    def stats(self) -> Dict[str, Any]:
        with closing(sqlite3.connect(self.db_path)) as conn:
            rows = conn.execute("SELECT kind, hits, misses FROM cache_stats").fetchall()
        out = {k: {"hits": h, "misses": m} for k, h, m in rows}
        th = sum(h for _, h, _ in rows)
        tm = sum(m for _, _, m in rows)
        out["total"] = {"hits": th, "misses": tm,
                        "taux_hit": round(th / (th + tm), 3) if (th + tm) else None}
        return out

    def purge_older_than(self, days: int) -> Dict[str, int]:
        """Supprime les entrées de cache plus vieilles que `days` jours.

        Retourne {table: nb_lignes_supprimées}. Les entrées récentes (et donc
        réutilisables) sont conservées ; appeler ensuite vacuum() pour
        récupérer l'espace disque.
        """
        seuil = time.time() - days * 86400
        out: Dict[str, int] = {}
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cur = conn.cursor()
                for table in ("text_responses", "embeddings", "fuzzy_cache"):
                    cur.execute(f"DELETE FROM {table} WHERE timestamp < ?", (seuil,))
                    out[table] = cur.rowcount
        return out

    def vacuum(self) -> None:
        """VACUUM : réécrit la base pour récupérer l'espace disque après purge."""
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.execute("VACUUM")

    def get_text(self, prompt: str, model: str = "default") -> Optional[str]:
        prompt_hash = self._hash_text(prompt + model)
        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT response FROM text_responses WHERE hash = ?", (prompt_hash,))
            result = cursor.fetchone()
            with conn:
                self._record_stat(cursor, "text", result is not None)
            return result[0] if result else None

    def set_text(self, prompt: str, response: str, model: str, source: str,
                 metadata: Dict = None):
        prompt_hash = self._hash_text(prompt + model)
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR REPLACE INTO text_responses (hash, prompt, response, model, source, timestamp, metadata) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (prompt_hash, prompt, response, model, source, time.time(),
                     json.dumps(metadata) if metadata else None))

    def get_embedding(self, text: str, model: str = "bge-m3") -> Optional[List[float]]:
        """Récupère un embedding depuis le cache (stocké en JSON, jamais en pickle)"""
        text_hash = self._hash_text(text + model)
        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT embedding FROM embeddings WHERE hash = ?", (text_hash,))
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
                    return None
            return None

    def set_embedding(self, text: str, embedding: List[float], model: str = "bge-m3"):
        text_hash = self._hash_text(text + model)
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT OR REPLACE INTO embeddings (hash, text, embedding, model, timestamp) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (text_hash, text, json.dumps(embedding).encode("utf-8"), model, time.time()))

    def get_embeddings_many(self, texts: List[str], model: str = "bge-m3") -> List[Optional[List[float]]]:
        """Lecture batch du cache : UNE connexion SQLite pour tout le lot.
        Retourne une liste alignée sur `texts` (None si absent du cache)."""
        out: List[Optional[List[float]]] = [None] * len(texts)
        if not texts:
            return out
        pos: Dict[str, List[int]] = {}
        for i, t in enumerate(texts):
            pos.setdefault(self._hash_text(t + model), []).append(i)
        hits = 0
        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.cursor()
            hashes = list(pos)
            for start in range(0, len(hashes), 500):  # limite de variables SQLite
                chunk = hashes[start:start + 500]
                ph = ",".join("?" * len(chunk))
                cursor.execute(
                    f"SELECT hash, embedding FROM embeddings WHERE hash IN ({ph})", chunk)
                for h, raw in cursor.fetchall():
                    try:
                        if isinstance(raw, bytes):
                            raw = raw.decode("utf-8")
                        emb = json.loads(raw)
                    except (ValueError, TypeError, UnicodeDecodeError):
                        continue
                    for i in pos.get(h, ()):
                        out[i] = emb
                        hits += 1
            with conn:
                cursor.execute(
                    "INSERT INTO cache_stats (kind, hits, misses) VALUES ('embedding', ?, ?) "
                    "ON CONFLICT(kind) DO UPDATE SET hits = hits + excluded.hits, "
                    "misses = misses + excluded.misses",
                    (hits, len(texts) - hits))
        return out

    def set_embeddings_many(self, pairs: List[Tuple[str, List[float]]], model: str = "bge-m3"):
        """Écriture batch du cache : UNE connexion, UN commit pour tout le lot."""
        if not pairs:
            return
        rows = [(self._hash_text(t + model), t, json.dumps(e).encode("utf-8"), model, time.time())
                for t, e in pairs]
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                conn.executemany(
                    "INSERT OR REPLACE INTO embeddings (hash, text, embedding, model, timestamp) "
                    "VALUES (?, ?, ?, ?, ?)", rows)

    def get_fuzzy(self, lang_pair: str, source_text: str,
                  threshold: float = None) -> Optional[Tuple[str, float]]:
        threshold = IAConfig.FUZZY_THRESHOLD if threshold is None else threshold
        limit = max(1, IAConfig.FUZZY_SCAN_LIMIT)
        n = len(source_text)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT source_text, target_text FROM fuzzy_cache "
                "WHERE lang_pair = ? ORDER BY rowid DESC LIMIT ?",
                (lang_pair, limit))
            best = None
            for src, tgt in cursor.fetchall():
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
                  similarity: float = 1.0):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO fuzzy_cache "
                "(lang_pair, source_hash, source_text, target_text, similarity, timestamp) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (lang_pair, self._hash_text(source_text), source_text, target_text,
                 similarity, time.time()))
            max_entries = max(1, IAConfig.FUZZY_MAX_ENTRIES)
            cursor.execute("SELECT COUNT(*) FROM fuzzy_cache WHERE lang_pair = ?", (lang_pair,))
            excess = cursor.fetchone()[0] - max_entries
            if excess > 0:
                cursor.execute(
                    "DELETE FROM fuzzy_cache WHERE lang_pair = ? AND source_hash IN "
                    "(SELECT source_hash FROM fuzzy_cache WHERE lang_pair = ? "
                    "ORDER BY timestamp ASC, rowid ASC LIMIT ?)",
                    (lang_pair, lang_pair, excess))
            conn.commit()

    @staticmethod
    def _hash_text(text: str) -> str:
        return hashlib.sha256(text.encode('utf-8')).hexdigest()


class ArgosTranslateClient:
    """Client pour Argos Translate (traduction locale, sans API externe)"""
    def __init__(self):
        self.available = IAConfig.ARGOS_AVAILABLE
        self._from_lang = None
        self._to_lang = None
        self._translator = None

    def is_available(self) -> bool:
        if self.available:
            return True
        try:
            import argostranslate.package
            import argostranslate.translate
            self.available = True
            return True
        except ImportError:
            self.available = False
            return False

    def set_languages(self, from_lang: str, to_lang: str):
        self._from_lang = from_lang
        self._to_lang = to_lang
        self._translator = None

    def translate(self, text: str, from_lang: str, to_lang: str) -> Optional[str]:
        if not self.is_available():
            return None
        try:
            import argostranslate.package as argos_pkg
            import argostranslate.translate as argos_tr
            if hasattr(argos_tr, "get_translation_from_codes"):
                # argostranslate >= 1.10 : API par fonctions de module
                translator = argos_tr.get_translation_from_codes(from_lang, to_lang)
                if translator is None and hasattr(argos_pkg, "get_available_packages"):
                    for p in argos_pkg.get_available_packages():
                        if getattr(p, "from_code", None) == from_lang and getattr(p, "to_code", None) == to_lang:
                            argos_pkg.install_from_path(p.path)
                            break
                    translator = argos_tr.get_translation_from_codes(from_lang, to_lang)
                if translator is not None:
                    return translator.translate(text)
                return None
            # argostranslate <= 1.9 : ancienne API PackageManager / TranslationManager
            from argostranslate.package import PackageManager
            from argostranslate.translate import TranslationManager
            pm = PackageManager()
            available = pm.get_available_packages()
            from_package = next(
                (p for p in available if p.from_locale == from_lang and p.to_locale == to_lang),
                None
            )
            if from_package:
                pm.install_from_path(from_package.path)
            tm = TranslationManager()
            translator = tm.get_translator(from_lang, to_lang)
            if translator:
                return translator.translate(text)
            return None
        except Exception as e:
            logger.warning(f"Argos Translate error: {e}")
            return None


class MistralAPIClient:
    """Client pour l'API Mistral (fallback distant, opt-in uniquement)"""
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or IAConfig.API_MISTRAL_KEY

    def is_available(self) -> bool:
        if IAConfig.LOCAL_ONLY:
            return False
        return bool(self.api_key and str(self.api_key).strip())

    def chat(self, messages: List[Dict[str, Any]], temperature: float = 0.7,
             max_tokens: int = 2048) -> Optional[str]:
        if not self.is_available():
            return None
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": IAConfig.MODELES.get("generation", "open-mistral-7b"),
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            response = requests.post(
                IAConfig.API_MISTRAL_URL, json=payload, headers=headers, timeout=IAConfig.OLLAMA_TIMEOUT)
            if response.status_code == 200:
                data = response.json()
                return data.get('choices', [{}])[0].get('message', {}).get('content', '').strip()
            logger.error(f"Mistral error {response.status_code}: {response.text}")
            return None
        except Exception as e:
            logger.error(f"Erreur Mistral : {e}")
            return None


class IaManager:
    """Gestionnaire central des appels IA avec fallback intelligent.
    Fallback : Ollama local -> Argos Translate (local) -> Mistral (API, opt-in).
    Toutes les méthodes retournent (résultat, source).
    """
    def __init__(self):
        self.ollama = OllamaClient(host=IAConfig.OLLAMA_HOST, timeout=IAConfig.OLLAMA_TIMEOUT)
        self.ollama_gen = OllamaClient(host=IAConfig.OLLAMA_HOST_GENERATION or IAConfig.OLLAMA_HOST,
                                       timeout=IAConfig.OLLAMA_TIMEOUT)
        self.argos = ArgosTranslateClient()
        self.mistral = MistralAPIClient()
        self.cache = IACache()

    # -------- embeddings --------
    def embeddings(self, text: str, model: str = None,
                   use_cache: bool = True) -> Tuple[Optional[List[float]], str]:
        model = model or IAConfig.MODELES.get("embedding", "nomic-embed-text")
        if IAConfig.LOCAL_ONLY:
            return None, "unavailable"
        if use_cache:
            cached = self.cache.get_embedding(text, model)
            if cached:
                return cached, "cache"
        if self.ollama.is_available():
            result = self.ollama.embeddings(text, model)
            if result:
                if use_cache:
                    self.cache.set_embedding(text, result, model)
                return result, "ollama"
        return None, "unavailable"

    def embeddings_batch(self, texts: list[str], model: str = None,
                         use_cache: bool = True,
                         sub_batch: int = None) -> list[Optional[list[float]]]:
        """Batch embedding via Ollama /api/embed (sub-lot, cache-aware).
        Order preserved; 768-dim assert per sub-lot; retry x2; LOCAL_ONLY -> [None]*len.

        Cache VRAIMENT utilisé : les textes déjà présents dans le cache SQLite
        ne sont PAS renvoyés à Ollama (lecture batch en une connexion), et les
        embeddings produits sont écrits en cache (écriture batch, un commit).
        Une ré-ingestion de documents déjà vus ne coûte alors plus aucun appel
        réseau à Ollama."""
        model = model or IAConfig.MODELES.get("embedding", "nomic-embed-text")
        if sub_batch is None:
            sub_batch = _default_sub_batch()
        if IAConfig.LOCAL_ONLY:
            return [None] * len(texts)
        results: list[Optional[list[float]]] = [None] * len(texts)
        for start in range(0, len(texts), sub_batch):
            chunk_idx = list(range(start, min(start + sub_batch, len(texts))))
            needed = [texts[i] for i in chunk_idx]
            # 1) lecture cache batch : un seul SELECT pour tout le sous-lot
            if use_cache:
                cached = self.cache.get_embeddings_many(needed, model)
                for offset, i in enumerate(chunk_idx):
                    if cached[offset] is not None:
                        results[i] = cached[offset]
            missing = [(i, t) for i, t in zip(chunk_idx, needed) if results[i] is None]
            if not missing:
                continue  # sous-lot 100 % en cache : aucun appel Ollama
            # 2) seuls les manquants partent à Ollama
            miss_idx = [i for i, _ in missing]
            miss_texts = [t for _, t in missing]
            payload = {"model": model, "input": miss_texts}
            ka = _ollama_keep_alive()
            if ka:
                payload["keep_alive"] = ka
            for attempt in range(2):
                try:
                    response = requests.post(f"{self.ollama.host}/api/embed", json=payload, timeout=self.ollama.timeout)
                    if response.status_code == 200:
                        oembeds = response.json().get("embeddings", [])
                        break
                    logger.error(f"Ollama batch embeddings error {response.status_code}: "
                                 f"{response.text}")
                    oembeds = [None] * len(miss_texts)
                except Exception as e:
                    logger.warning(f"Retry {attempt+1}/2 de batch {start}-"
                                   f"{start+len(chunk_idx)}: {e}")
                    time.sleep(1)
            else:
                oembeds = [None] * len(miss_texts)
            nouveaux: list[tuple[str, list[float]]] = []
            for offset, i in enumerate(miss_idx):
                emb = oembeds[offset] if offset < len(oembeds) else None
                if emb is not None:
                    assert len(emb) == 768, f"dim mismatch {len(emb)} (model={model})"
                    results[i] = emb
                    nouveaux.append((miss_texts[offset], emb))
            # 3) écriture cache batch : un seul commit pour les nouveaux
            if use_cache and nouveaux:
                self.cache.set_embeddings_many(nouveaux, model)
        return results

    # -------- génération / chat --------
    def generate(self, prompt: str, model: str = None,
                 system: str = None, temperature: float = 0.7,
                 max_tokens: int = 2048, use_cache: bool = True) -> Tuple[Optional[str], str]:
        model = model or IAConfig.MODELES.get("generation")
        if use_cache:
            cache_key = f"generate:{model or ''}:{prompt}"
            cached = self.cache.get_text(cache_key, "generate")
            if cached:
                return cached, "cache"
        if self.ollama.is_available():
            result = self.ollama_gen.generate(prompt, model, system, temperature, max_tokens)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, "generate", "ollama")
                return result, "ollama"
        return None, "unavailable"

    def chat(self, messages: List[Dict[str, Any]], model: str = None,
             temperature: float = 0.7, max_tokens: int = 2048,
             use_cache: bool = True) -> Tuple[Optional[str], str]:
        if use_cache:
            cache_key = f"chat:{model or ''}:{messages}"
            cached = self.cache.get_text(cache_key, "chat")
            if cached:
                return cached, "cache"
        # Garde-fou global local-only (HERMES_LOCAL_ONLY=1) : aucun appel IA
        # (ni local Ollama, ni API externe) dans ce mode.
        if IAConfig.LOCAL_ONLY:
            return None, "unavailable"
        if self.ollama.is_available():
            result = self.ollama_gen.chat(messages, model, temperature, max_tokens)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, "chat", "ollama")
                return result, "ollama"
        if IAConfig.ALLOW_API_FALLBACK and self.mistral.is_available():
            result = self.mistral.chat(messages, model, temperature, max_tokens)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, "chat", "mistral")
                return result, "mistral"
        return None, "unavailable"

    # -------- traduction --------
    def translate(self, text: str, from_lang: str, to_lang: str,
                  use_cache: bool = True) -> Tuple[Optional[str], str]:
        cache_key = f"translate:{from_lang}:{to_lang}:{text}"
        if use_cache:
            cached = self.cache.get_text(cache_key, "translation")
            if cached:
                return cached, "cache"
        if use_cache:
            lang_pair = f"{from_lang}-{to_lang}"
            fuzzy = self.cache.get_fuzzy(lang_pair, text)
            if fuzzy:
                result, sim = fuzzy
                if use_cache:
                    self.cache.set_text(cache_key, result, "translation", "cache_fuzzy")
                    self.cache.set_fuzzy(lang_pair, text, result, sim)
                return result, "cache_fuzzy"
        if self.ollama.is_available():
            prompt = f"Traduis ce texte du {from_lang} vers le {to_lang}. " \
                     f"Ne retourne que la traduction, sans explication.\n\n{text}"
            result = self.ollama_gen.generate(prompt, temperature=0.3)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, "translation", "ollama")
                    self.cache.set_fuzzy(f"{from_lang}-{to_lang}", text, result)
                return result, "ollama"
        if self.argos.is_available():
            result = self.argos.translate(text, from_lang, to_lang)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, "translation", "argos")
                    self.cache.set_fuzzy(f"{from_lang}-{to_lang}", text, result)
                return result, "argos"
        if IAConfig.ALLOW_API_FALLBACK and self.mistral.is_available():
            messages = [
                {"role": "system", "content": f"Tu es un traducteur professionnel. Traduis du {from_lang} vers le {to_lang}."},
                {"role": "user", "content": text}
            ]
            result = self.mistral.chat(messages, temperature=0.3)
            if result:
                if use_cache:
                    self.cache.set_text(cache_key, result, "translation", "mistral")
                    self.cache.set_fuzzy(f"{from_lang}-{to_lang}", text, result)
                return result, "mistral"
        return None, "unavailable"

    def translate_document(self, text: str, from_lang: str, to_lang: str,
                           chunk_size: int = None, use_cache: bool = True,
                           progress=None) -> Tuple[str, List[str]]:
        chunks = self.chunk_text(text, chunk_size)
        if not chunks:
            return text, []
        traductions = []
        sources = []
        for i, chunk in enumerate(chunks):
            if progress:
                progress(i + 1, len(chunks), chunk)
            traduction, source = self.translate(chunk, from_lang, to_lang, use_cache=use_cache)
            if traduction is None:
                traduction = f"[TRADUCTION ÉCHOUÉE : {chunk[:100]}...]"
            traductions.append(traduction)
            sources.append(source)
        return "\n\n".join(traductions), sources

    @staticmethod
    def chunk_text(text: str, chunk_size: int = None) -> List[str]:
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

    # -------- status --------
    def get_status(self) -> Dict[str, Any]:
        from hermes_local.systeme.ressources import recommandations
        return {
            "ollama": {"available": self.ollama.is_available(), "models": self.ollama.list_models()},
            "argos": {"available": self.argos.is_available()},
            "mistral": {"available": self.mistral.is_available()},
            "local_only": IAConfig.LOCAL_ONLY,
            "cache": {"path": str(self.cache.db_path), "exists": self.cache.db_path.exists(),
                      "stats": self.cache.stats()},
            "machine": recommandations()
        }


class OllamaClient:
    """Client bas-niveau pour Ollama (HTTP direct)"""
    def __init__(self, host: str = IAConfig.OLLAMA_HOST, timeout: int = IAConfig.OLLAMA_TIMEOUT):
        self.host = host.rstrip('/')
        self.timeout = timeout

    def is_available(self) -> bool:
        try:
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"Ollama non disponible : {e}")
            return False

    def list_models(self) -> List[str]:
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
        model = model or IAConfig.MODELES.get("generation")
        payload = {"model": model, "prompt": prompt, "stream": False,
                   "options": {"temperature": temperature, "num_predict": max_tokens}}
        if system:
            payload["system"] = system
        ka = _ollama_keep_alive()
        if ka:
            payload["keep_alive"] = ka
        try:
            response = requests.post(f"{self.host}/api/generate", json=payload, timeout=self.timeout)
            if response.status_code == 200:
                return response.json().get('response', '').strip()
            logger.error(f"Ollama error {response.status_code}: {response.text}")
            return None
        except Exception as e:
            logger.error(f"Erreur Ollama generate : {e}")
            return None

    def chat(self, messages: List[Dict[str, Any]], model: str = None,
             temperature: float = 0.7, max_tokens: int = 2048) -> Optional[str]:
        model = model or IAConfig.MODELES.get("generation")
        payload = {"model": model, "messages": messages, "stream": False,
                   "options": {"temperature": temperature, "num_predict": max_tokens}}
        ka = _ollama_keep_alive()
        if ka:
            payload["keep_alive"] = ka
        try:
            response = requests.post(f"{self.host}/api/chat", json=payload, timeout=self.timeout)
            if response.status_code == 200:
                return response.json().get('message', {}).get('content', '').strip()
            logger.error(f"Ollama chat error {response.status_code}: {response.text}")
            return None
        except Exception as e:
            logger.error(f"Erreur Ollama chat : {e}")
            return None

    def embeddings(self, text: str, model: str = None) -> Optional[List[float]]:
        model = model or IAConfig.MODELES.get("embedding", "nomic-embed-text")
        payload = {"model": model, "prompt": text}
        ka = _ollama_keep_alive()
        if ka:
            payload["keep_alive"] = ka
        try:
            response = requests.post(f"{self.host}/api/embeddings", json=payload, timeout=self.timeout)
            if response.status_code == 200:
                return response.json().get('embedding', [])
            logger.error(f"Ollama embeddings error {response.status_code}: {response.text}")
            return None
        except Exception as e:
            logger.error(f"Erreur Ollama embeddings : {e}")
            return None

    def embeddings_batch(self, texts: list[str], model: str = None,
                         use_cache: bool = False,
                         sub_batch: int = 32) -> list[Optional[list[float]]]:
        model = model or IAConfig.MODELES.get("embedding", "nomic-embed-text")
        results: list[Optional[list[float]]] = [None] * len(texts)
        for start in range(0, len(texts), sub_batch):
            chunk_idx = list(range(start, min(start + sub_batch, len(texts))))
            needed = [texts[i] for i in chunk_idx]
            payload = {"model": model, "input": needed}
            ka = _ollama_keep_alive()
            if ka:
                payload["keep_alive"] = ka
            for attempt in range(2):
                try:
                    response = requests.post(f"{self.host}/api/embed", json=payload, timeout=self.timeout)
                    if response.status_code == 200:
                        oembeds = response.json().get("embeddings", [])
                        break
                    logger.error(f"Ollama batch embeddings error {response.status_code}: {response.text}")
                    oembeds = [None] * len(needed)
                except Exception as e:
                    logger.warning(f"Retry {attempt+1}/2 de batch {start}-{start+len(chunk_idx)}: {e}")
                    time.sleep(1)
            else:
                oembeds = [None] * len(needed)
            for offset, i in enumerate(chunk_idx):
                emb = oembeds[offset] if offset < len(oembeds) else None
                if emb is not None:
                    assert len(emb) == 768, f"dim mismatch {len(emb)} (model={model})"
                    results[i] = emb
                else:
                    results[i] = None
        return results


# Instance globale pour faciliter l'utilisation
IAConfig.load_from_env()
ia_manager = IaManager()


def chat(messages: List[Dict[str, Any]], **kwargs) -> Tuple[Optional[str], str]:
    """Fonction raccourci pour ia_manager.chat()"""
    return ia_manager.chat(messages, **kwargs)


def generate(prompt: str, **kwargs) -> Tuple[Optional[str], str]:
    """Fonction raccourci pour ia_manager.generate()"""
    return ia_manager.generate(prompt, **kwargs)


def translate(text: str, from_lang: str, to_lang: str, **kwargs) -> Tuple[Optional[str], str]:
    """Fonction raccourci pour ia_manager.translate()"""
    return ia_manager.translate(text, from_lang, to_lang, **kwargs)


def embeddings(text: str, **kwargs) -> Tuple[Optional[List[float]], str]:
    """Fonction raccourci pour ia_manager.embeddings()"""
    return ia_manager.embeddings(text, **kwargs)


def get_status() -> Dict[str, Any]:
    """Fonction raccourci pour ia_manager.get_status()"""
    return ia_manager.get_status()
