"""Cache SQLite IA (extrait de ia_local.py, chantier C8)."""
import difflib, hashlib, json, os, sqlite3, time
from contextlib import closing
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
import logging

from hermes_local.core.ia_config import IAConfig

logger = logging.getLogger(__name__)


class PurgeFuzzyResult(int):
    """Lot 8d (C6 finition) : resultat de purge_fuzzy.

    Se comporte exactement comme l'ancien retour (un int = nombre d'entrees
    supprimees : ``purge_fuzzy(...) == 3`` et la serialisation JSON restent
    inchanges) et expose en plus le detail des entrees supprimees :
    - `.entrees`  : liste de {"lang_pair", "source_hash", "timestamp", "supprime"}
    - `.to_dict()`: {"supprimes": n, "entrees": [...]}
    """

    def __new__(cls, n: int, entrees: list):
        obj = super().__new__(cls, n)
        obj.entrees = entrees
        return obj

    def to_dict(self) -> dict:
        return {"supprimes": int(self), "entrees": list(self.entrees)}

    def __repr__(self) -> str:
        return f"PurgeFuzzyResult({int(self)}, entrees={len(self.entrees)})"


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

    def purge_fuzzy(self, age_jours: int = 14) -> "PurgeFuzzyResult":
        """C6 + lot 8d : supprime les entrées du cache flou de plus de `age_jours` jours.

        Retourne le nombre supprimé (int, rétrocompatible) sous forme de
        PurgeFuzzyResult : le détail des entrées supprimées est dans `.entrees`
        (vérification d'absence réelle après DELETE), exploitable pour la
        preuve de suppression (systeme/suppression.py).
        """
        seuil = time.time() - max(0, age_jours) * 86400
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT lang_pair, source_hash, timestamp FROM fuzzy_cache WHERE timestamp < ?",
                (seuil,),
            ).fetchall()
            cur = conn.execute("DELETE FROM fuzzy_cache WHERE timestamp < ?", (seuil,))
            n = cur.rowcount
            entrees = []
            for lang_pair, source_hash, ts in rows:
                reste = conn.execute(
                    "SELECT COUNT(*) FROM fuzzy_cache WHERE lang_pair = ? AND source_hash = ?",
                    (lang_pair, source_hash),
                ).fetchone()[0]
                entrees.append({"lang_pair": lang_pair, "source_hash": source_hash,
                                "timestamp": ts, "supprime": reste == 0})
            return PurgeFuzzyResult(n, entrees)

    def purge_translations(self) -> Dict[str, Any]:
        """C6 + lot 8d : supprime l'historique de traduction (texte + flou) SANS toucher
        aux embeddings bge-m3.

        Retourne {"text_responses": n, "fuzzy_cache": n, "entrees": [...]} : les clés
        historiques restent des int (rétrocompatible) et "entrees" détaille chaque
        entrée supprimée (table + hash + vérification d'absence réelle, jamais de
        contenu) pour la preuve de suppression.
        """
        with sqlite3.connect(self.db_path) as conn:
            rows_t = conn.execute(
                "SELECT hash, model, timestamp FROM text_responses WHERE model = 'translation'"
            ).fetchall()
            c1 = conn.execute("DELETE FROM text_responses WHERE model = 'translation'").rowcount
            rows_f = conn.execute(
                "SELECT lang_pair, source_hash, timestamp FROM fuzzy_cache"
            ).fetchall()
            c2 = conn.execute("DELETE FROM fuzzy_cache").rowcount
            entrees: List[Dict[str, Any]] = []
            for h, model, ts in rows_t:
                reste = conn.execute(
                    "SELECT COUNT(*) FROM text_responses WHERE hash = ?", (h,)
                ).fetchone()[0]
                entrees.append({"table": "text_responses", "hash": h, "model": model,
                                "timestamp": ts, "supprime": reste == 0})
            for lang_pair, source_hash, ts in rows_f:
                reste = conn.execute(
                    "SELECT COUNT(*) FROM fuzzy_cache WHERE lang_pair = ? AND source_hash = ?",
                    (lang_pair, source_hash),
                ).fetchone()[0]
                entrees.append({"table": "fuzzy_cache", "lang_pair": lang_pair,
                                "source_hash": source_hash, "timestamp": ts,
                                "supprime": reste == 0})
            return {"text_responses": c1, "fuzzy_cache": c2, "entrees": entrees}

    def purge_embeddings_textes(self, textes: List[str],
                                model: str = "bge-m3") -> Dict[str, Any]:
        """Lot 8d : supprime du cache les embeddings des textes donnés (ex. chunks
        d'un document supprimé de la KB). SANS toucher aux autres entrées.

        Retourne {"supprimes": n, "entrees": [{"hash", "supprime"}]} avec
        vérification d'absence réelle après suppression.
        """
        entrees: List[Dict[str, Any]] = []
        n = 0
        if self.policy == "ephemeral" or not textes:
            return {"supprimes": 0, "entrees": entrees}
        with sqlite3.connect(self.db_path) as conn:
            for texte in textes:
                if not texte:
                    continue
                h = self._hash_text(texte + model)
                cur = conn.execute("DELETE FROM embeddings WHERE hash = ?", (h,))
                n += cur.rowcount
                reste = conn.execute(
                    "SELECT COUNT(*) FROM embeddings WHERE hash = ?", (h,)
                ).fetchone()[0]
                entrees.append({"hash": h, "supprime": reste == 0})
        return {"supprimes": n, "entrees": entrees}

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


