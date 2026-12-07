"""Cache SQLite IA (extrait de ia_local.py, chantier C8)."""
import difflib, hashlib, json, os, sqlite3, time
from contextlib import closing
from pathlib import Path
from typing import Optional, Dict, Any, List, Tuple
import logging

from hermes_local.core.ia_config import IAConfig

logger = logging.getLogger(__name__)

class IACache:
    """Gestion du cache SQLite pour éviter les appels répétitifs"""
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or IAConfig.CACHE_DB)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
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

        with closing(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT response FROM text_responses WHERE hash = ?",
                (prompt_hash,)
            )
            result = cursor.fetchone()
            with conn:
                self._record_stat(cursor, "text", result is not None)
            return result[0] if result else None
    
    def set_text(self, prompt: str, response: str, model: str, 
                 source: str, metadata: Dict = None):
        """Stocke une réponse textuelle dans le cache"""
        prompt_hash = self._hash_text(prompt + model)
        
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO text_responses 
                    (hash, prompt, response, model, source, timestamp, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    prompt_hash,
                    prompt,
                    response,
                    model,
                    source,
                    time.time(),
                    json.dumps(metadata) if metadata else None
                ))
    
    def get_embedding(self, text: str, model: str = "bge-m3") -> Optional[List[float]]:
        """Récupère un embedding depuis le cache (stocké en JSON, jamais en pickle)"""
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
    
    def set_embedding(self, text: str, embedding: List[float], model: str = "bge-m3"):
        """Stocke un embedding dans le cache (JSON, pas de pickle)"""
        text_hash = self._hash_text(text + model)
        
        with closing(sqlite3.connect(self.db_path)) as conn:
            with conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO embeddings 
                    (hash, text, embedding, model, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    text_hash,
                    text,
                    json.dumps(embedding).encode("utf-8"),
                    model,
                    time.time()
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
        threshold = IAConfig.FUZZY_THRESHOLD if threshold is None else threshold
        limit = max(1, IAConfig.FUZZY_SCAN_LIMIT)
        n = len(source_text)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT source_text, target_text FROM fuzzy_cache "
                "WHERE lang_pair = ? ORDER BY rowid DESC LIMIT ?",
                (lang_pair, limit)
            )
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
        """Stocke une paire source -> traduction dans le cache flou.

        Écrit un timestamp et évince les entrées les plus anciennes
        au-delà de FUZZY_MAX_ENTRIES par paire de langues (LRU).
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO fuzzy_cache
                (lang_pair, source_hash, source_text, target_text, similarity, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                lang_pair,
                self._hash_text(source_text),
                source_text,
                target_text,
                similarity,
                time.time()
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

    @staticmethod
    def _hash_text(text: str) -> str:
        """Génère un hash SHA-256 pour du texte"""
        return hashlib.sha256(text.encode('utf-8')).hexdigest()


