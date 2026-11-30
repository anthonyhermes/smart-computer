"""
Base de connaissances locale (RAG) pour Hermes Local.

Pipeline :
    Document (PDF, DOCX, PPTX, HTML, TXT, MD) -> extraction texte -> chunks
    -> embeddings (bge-m3 via Ollama, cache SQLite) -> stockage vectoriel
    -> recherche sémantique -> génération de réponse avec contexte (ask)

Stockage :
    - ChromaDB local (persisté sur disque) si le package est installé
    - Sinon, vector store SQLite maison (fallback, similarité cosinus en Python)

Déduplication : détection des chunks quasi identiques (signature par buckets
de hachage pour le backend SQLite, requête par chunk pour ChromaDB).

Compatibilité : Python 3.12+
"""

import json
import logging
import math
import pickle
import re
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from hermes_local.core.config import Config
from hermes_local.core.ia_local import ia_manager

logger = logging.getLogger(__name__)

DEFAULT_COLLECTION = "hermes_kb"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
SIGNATURE_BUCKETS = 64

_RE_ANNEE = re.compile(r"\b(19\d{2}|20\d{2})\b")
_RE_MONTANT = re.compile(r"(\d[\d\s .,]*)\s*(?:€|EUR|euros?|eur)(?![A-Za-z])", re.IGNORECASE)


def extraire_entites(texte: str) -> Dict[str, Any]:
    """Extraction légère d'entités à l'indexation (sans modèle) :
    années 19xx/20xx présentes et montant max en EUR.
    Stockées dans les métadonnées du document (chaîne JSON pour compatibilité
    ChromaDB, qui n'accepte pas les listes en métadonnée)."""
    annees = sorted({int(m) for m in _RE_ANNEE.findall(texte or "")})
    montants: List[float] = []
    for m in _RE_MONTANT.finditer(texte or ""):
        brut = m.group(1).replace(" ", "").replace(" ", "").replace(",", ".")
        try:
            montants.append(float( brut))
        except ValueError:
            pass
    return {
        "annees_json": json.dumps(annees),
        "montant_max_eur": max(montants) if montants else None,
    }


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE,
               overlap: int = CHUNK_OVERLAP) -> List[str]:
    """Découpe un texte en chunks en respectant les paragraphes."""
    text = (text or "").strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks: List[str] = []
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    current = ""

    def _is_heading(p: str) -> bool:
        """Titre markdown (# ...) ou section numérotée (1. / 1.2) ...) court."""
        return len(p) < 120 and bool(re.match(r"^(#{1,6}\s|\d+(\.\d+)*[\.\)]\s)", p))

    for para in paragraphs:
        # Un titre démarre toujours un nouveau chunk (structure sémantique)
        if current and _is_heading(para):
            chunks.append(current)
            current = para
            continue
        if len(current) + len(para) + 2 <= chunk_size:
            current = f"{current}\n\n{para}" if current else para
            continue
        if current:
            chunks.append(current)
            current = ""
        if len(para) <= chunk_size:
            current = para
        else:
            step = max(1, chunk_size - overlap)
            for i in range(0, len(para), step):
                chunks.append(para[i:i + chunk_size])

    if current:
        chunks.append(current)

    return chunks


IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp")

from importlib.util import find_spec




_rapidocr_engine = None
_rapidocr_backend_used = None
def _backend_available(backend: str) -> bool:
    """Vrai si le backend d'inférence est installé dans l'environnement courant."""
    if backend == "onnxruntime":
        return find_spec("onnxruntime") is not None
    if backend == "openvino":
        return find_spec("openvino") is not None
    # Moteurs inconnus (Paddle, torch, MNN, TensorRT) : plus de contrôle
    return True


def _download_ocr_latin_models() -> Dict[str, str]:
    """Télécharge le pack latin ONNX (det v5 + rec latin) dans Config.OCR_MODELS_DIR.

    Premier usage uniquement : les fichiers sont ensuite réutilisés hors-ligne.
    Retourne {paramètre RapidOCR: chemin local}.

    NOTE : legacy, réservé à rapidocr_onnxruntime 1.x. rapidocr>=3 gère lui-même
    le téléchargement de ses modèles (voir _get_rapidocr_engine).
    """
    import requests

    dest = Path(Config.OCR_MODELS_DIR)
    paths: Dict[str, str] = {}
    for param, rel in Config.OCR_LATIN_FILES.items():
        target = dest / rel
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            url = f"{Config.OCR_MODELS_REPO}/{rel}"
            logger.info("Téléchargement du modèle OCR %s -> %s", url, target)
            r = requests.get(url, timeout=600, stream=True)
            r.raise_for_status()
            tmp = target.with_name(target.name + ".part")
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(chunk_size=1 << 20):
                    f.write(chunk)
            tmp.rename(target)
        paths[param] = str(target)
    return paths


def _build_rapidocr_engine(backend: str):
    """Construit un moteur rapidocr>=3 pour le backend demandé.

    backend : "openvino" ou "onnxruntime".
    Lève ImportError/RuntimeError si le backend n'est pas utilisable.
    """
    from rapidocr import RapidOCR

    lang = getattr(Config, "OCR_LANG", "fr")
    # Cls (orientation 0/180°) n'existe qu'en 'ch'/'multi' : jamais localisé.
    params = {
        "Det.lang_type": lang,
        "Rec.lang_type": lang,
    }
    if backend == "openvino":
        from rapidocr import EngineType

        params.update({
            "Det.engine_type": EngineType.OPENVINO,
            "Cls.engine_type": EngineType.OPENVINO,
            "Rec.engine_type": EngineType.OPENVINO,
        })
    return RapidOCR(params=params)


def _get_rapidocr_engine():
    """Moteur RapidOCR (singleton, import lazy).

    Backend = Config.OCR_BACKEND ("openvino" par défaut). Les backends
    physiquement absents de l'environnement sont ignorés. Si aucun
    backend utile (openvino + onnxruntime) n'est disponible, une
    RuntimeError est levée.
    """
    global _rapidocr_engine, _rapidocr_backend_used
    if _rapidocr_engine is not None:
        return _rapidocr_engine

    wanted = getattr(Config, "OCR_BACKEND", "openvino")
    order = ["openvino", "onnxruntime"] if wanted == "openvino" else ["onnxruntime", "openvino"]
    last_err: Optional[Exception] = None
    for backend in order:
        if not _backend_available(backend):
            logger.warning("Backend OCR %s non installé, on ignore", backend)
            continue
        try:
            _rapidocr_engine = _build_rapidocr_engine(backend)
            _rapidocr_backend_used = backend
            logger.info("OCR RapidOCR : backend %s (langue %s)", backend, Config.OCR_LANG)
            return _rapidocr_engine
        except Exception as e:
            last_err = e
            logger.warning("Backend OCR %s indisponible (%s)", backend, e)
    raise RuntimeError(f"RapidOCR indisponible (openvino + onnxruntime) : {last_err}")


def _ocr_image_bytes_rapidocr(image_bytes: bytes) -> str:
    """OCR d'une image (octets) via RapidOCR (OpenVINO/ONNX, CPU, lazy)."""
    import io

    import numpy as np
    from PIL import Image

    engine = _get_rapidocr_engine()
    img = np.array(Image.open(io.BytesIO(image_bytes)).convert("RGB"))
    result = engine(img)
    # rapidocr>=3 renvoie un RapidOCROutput (.txts) ; 1.x renvoyait (list, elapse)
    txts = getattr(result, "txts", None)
    if txts is not None:
        return "\n".join(t for t in txts if t)
    if isinstance(result, tuple):
        lines = result[0] or []
        return "\n".join(line[1] for line in lines)
    return ""


def _ocr_image_bytes_tesseract(image_bytes: bytes, lang: str = "fra+eng") -> str:
    """OCR d'une image (octets) via pytesseract (binaire tesseract requis, lazy)."""
    try:
        import pytesseract
        from PIL import Image
        import io
    except ImportError as e:
        raise RuntimeError(
            "OCR indisponible : pip install rapidocr openvino "
            "(ou rapidocr onnxruntime) puis pytesseract Pillow (+ binaire tesseract)"
        ) from e
    image = Image.open(io.BytesIO(image_bytes))
    return pytesseract.image_to_string(image, lang=lang)


def _ocr_image_bytes(image_bytes: bytes, lang: str = "fra+eng") -> str:
    """OCR d'une image selon Config.OCR_ENGINE, avec fallback sur l'autre moteur.
    A182 : cache disque par sha256(image)+lang — un même contenu n'est jamais
    ré-OCRisé."""
    import hashlib as _hl
    if not getattr(Config, "OCR_CACHE", True):
        return _ocr_image_bytes_uncached(image_bytes, lang)
    key = _hl.sha256(image_bytes).hexdigest()[:16] + "_" + lang.replace("+", "_")
    cache_dir = Path(Config.CACHE_DIR) / "ocr"
    cache_file = cache_dir / (key + ".txt")
    try:
        if cache_file.exists():
            return cache_file.read_text(encoding="utf-8")
    except OSError:
        pass
    texte = _ocr_image_bytes_uncached(image_bytes, lang)
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(texte, encoding="utf-8")
    except OSError:
        pass
    return texte


def _ocr_image_bytes_uncached(image_bytes: bytes, lang: str = "fra+eng") -> str:
    preferred = getattr(Config, "OCR_ENGINE", "rapidocr")
    order = ["tesseract", "rapidocr"] if preferred == "tesseract" else ["rapidocr", "tesseract"]
    last_err: Optional[Exception] = None
    for name in order:
        try:
            if name == "rapidocr":
                return _ocr_image_bytes_rapidocr(image_bytes)
            return _ocr_image_bytes_tesseract(image_bytes, lang=lang)
        except Exception as e:
            last_err = e
            logger.warning("Moteur OCR %s indisponible (%s)", name, e)
    raise RuntimeError(f"OCR indisponible (rapidocr + tesseract) : {last_err}")


def _ocr_pdf(path: Path, lang: str = "fra+eng", max_pages: Optional[int] = None) -> str:
    """OCR d'un PDF scanné : rendu des pages en image puis OCR (lazy).

    max_pages : limite l'OCR aux N premières pages (aperçu de classement).
    Parallélisme : Config.OCR_WORKERS threads sur l'OCR (le rendu PyMuPDF reste
    séquentiel — Document non thread-safe — et par fenêtres bornées pour ne pas
    charger toutes les pixmaps en RAM). L'OCR OpenVINO/ONNX libère le GIL (C++),
    donc 2 workers donnent ~1,6-1,8x. Défaut 1 (sécurité RAM).
    """
    import pymupdf
    doc = pymupdf.open(str(path))
    n = doc.page_count if max_pages is None else min(max_pages, doc.page_count)
    workers = max(1, int(getattr(Config, "OCR_WORKERS", 1)))
    window = max(workers * 4, 8)  # borne la RAM des pixmaps en mémoire
    textes: List[str] = []
    for start in range(0, n, window):
        fin = min(start + window, n)
        batch = [doc.load_page(i).get_pixmap(dpi=200).tobytes("png")
                 for i in range(start, fin)]
        if workers > 1 and len(batch) > 1:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=workers) as ex:
                textes.extend(ex.map(lambda b: _ocr_image_bytes(b, lang=lang), batch))
        else:
            textes.extend(_ocr_image_bytes(b, lang=lang) for b in batch)
    doc.close()
    return "\n".join(t for t in textes if t)


def extract_text_from_file(path: Path, max_pages: Optional[int] = None,
                           max_chars: Optional[int] = None) -> str:
    """Extrait le texte d'un fichier selon son extension (imports lazy).

    PDF : couche texte d'abord, OCR (Config.OCR_ENGINE) si le PDF est scanné.
    Images (png/jpg/...) : OCR direct.
    max_pages : limite la lecture d'un PDF aux N premières pages (aperçu de
    classement) — s'applique à la couche texte ET à l'OCR ;
    max_chars : tronque le texte extrait (aperçu) sans lire tout le document.
    Sans effet sur les autres formats.
    """
    path = Path(path)
    suffix = path.suffix.lower()

    if suffix == ".pdf":
        import pymupdf
        doc = pymupdf.open(str(path))
        n = doc.page_count if max_pages is None else min(max_pages, doc.page_count)
        textes = []
        total = 0
        for i in range(n):
            t = doc.load_page(i).get_text()
            textes.append(t)
            total += len(t)
            if max_chars is not None and total >= max_chars:
                break  # early-exit : inutile de lire les pages suivantes
        texte = "\n".join(textes)
        if texte.strip():
            return texte[:max_chars] if max_chars is not None else texte
        return _ocr_pdf(path, max_pages=max_pages)
    if suffix in IMAGE_SUFFIXES:
        if not getattr(Config, "OCR_IMAGES", True):
            return ""
        data = path.read_bytes()
        max_px = int(getattr(Config, "OCR_IMAGE_MAX_PX", 1280))
        if max_px > 0:
            try:
                import io
                from PIL import Image
                with Image.open(io.BytesIO(data)) as im:
                    from PIL import ImageOps
                    im = ImageOps.exif_transpose(im)  # A184 : orientation EXIF avant OCR
                    im.thumbnail((max_px, max_px))
                    buf = io.BytesIO()
                    im.convert("RGB").save(buf, format="PNG")
                    data = buf.getvalue()
            except Exception:
                pass  # image illisible/incomplete : OCR sur les bytes d'origine
        return _ocr_image_bytes(data)
    if suffix == ".docx":
        import docx
        doc = docx.Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs)
    if suffix == ".pptx":
        from pptx import Presentation
        prs = Presentation(str(path))
        textes = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    textes.append(shape.text)
        return "\n".join(textes)
    if suffix in (".html", ".htm"):
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
        for element in soup(["script", "style", "nav", "footer"]):
            element.decompose()
        return soup.get_text(separator="\n")

    if max_chars is not None:
        # Lecture bornée : on ne lit que le début du fichier (les gros CSV/TXT/logs
        # de plusieurs dizaines/centaines de Mo ne doivent pas être chargés en
        # entier ni vectorisés en entier — l'indexation KB est plafonnée).
        with path.open("rb") as fh:
            head = fh.read(max_chars * 4 + 4096)  # marge multi-octets UTF-8
        try:
            return head.decode("utf-8")[:max_chars]
        except UnicodeDecodeError:
            return head[:-4].decode("utf-8")[:max_chars]  # relance si coupure UTF-8 en fin
    return path.read_text(encoding="utf-8")


def cosine_similarity(a: List[float], b: List[float]) -> float:
    """Similarité cosinus entre deux vecteurs."""
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def text_signature(text: str, buckets: int = SIGNATURE_BUCKETS) -> List[float]:
    """Signature compacte d'un texte (buckets de hachage des mots)."""
    import hashlib
    sig = [0.0] * buckets
    for word in re.findall(r"\w+", text.lower()):
        h = int(hashlib.sha256(word.encode("utf-8")).hexdigest(), 16)
        sig[h % buckets] += 1.0
    return sig


class SQLiteVectorStore:
    """Vector store maison en SQLite (fallback si ChromaDB absent)."""

    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    doc_id TEXT PRIMARY KEY,
                    source TEXT,
                    metadata TEXT,
                    added_at REAL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    doc_id TEXT,
                    chunk_index INTEGER,
                    text TEXT,
                    embedding BLOB,
                    signature BLOB
                )
            """)
            # Index plein texte FTS5 (contenu externe sur chunks) pour la recherche hybride
            conn.execute(
                "CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5("
                "text, content='chunks', content_rowid='rowid')"
            )
            if conn.execute("SELECT count(*) FROM chunks_fts").fetchone()[0] == 0:
                conn.execute(
                    "INSERT INTO chunks_fts(rowid, text) SELECT rowid, text FROM chunks"
                )
            conn.commit()

    def add_document(self, doc_id: str, source: str, chunks: List[str],
                     embeddings: List[List[float]], metadata: Dict[str, Any]) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO documents (doc_id, source, metadata, added_at) VALUES (?, ?, ?, ?)",
                (doc_id, source, json.dumps(metadata, ensure_ascii=False), time.time())
            )
            old_rowids = [r[0] for r in conn.execute(
                "SELECT rowid FROM chunks WHERE doc_id = ?", (doc_id,)).fetchall()]
            conn.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
            if old_rowids:
                ph = ",".join("?" * len(old_rowids))
                conn.execute(f"DELETE FROM chunks_fts WHERE rowid IN ({ph})", old_rowids)
            for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
                conn.execute(
                    "INSERT INTO chunks (chunk_id, doc_id, chunk_index, text, embedding, signature) VALUES (?, ?, ?, ?, ?, ?)",
                    (f"{doc_id}:{i}", doc_id, i, chunk,
                     pickle.dumps(emb), pickle.dumps(text_signature(chunk)))
                )
            conn.execute(
                "INSERT INTO chunks_fts(rowid, text) SELECT rowid, text FROM chunks WHERE doc_id = ?",
                (doc_id,)
            )
            conn.commit()

    def search(self, query_embedding: List[float], top_k: int) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT c.chunk_id, c.text, c.embedding, c.chunk_index, d.source, d.metadata "
                "FROM chunks c JOIN documents d ON c.doc_id = d.doc_id"
            ).fetchall()
        results = []
        for chunk_id, text, emb_blob, idx, source, metadata in rows:
            emb = pickle.loads(emb_blob)
            results.append({
                "chunk_id": chunk_id,
                "text": text,
                "score": cosine_similarity(query_embedding, emb),
                "chunk_index": idx,
                "source": source,
                "metadata": json.loads(metadata) if metadata else {}
            })
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:top_k]

    def search_hybrid(self, query_embedding: List[float], query_text: str,
                      top_k: int = 10, alpha: float = 0.3,
                      candidats: int = 50) -> List[Dict[str, Any]]:
        """Recherche hybride : score vectoriel (cosine) + BM25 (FTS5).

        alpha = poids du BM25 (0 = purement vectoriel, 1 = purement texte).
        Retourne le même format que search(), trié par score combiné."""
        vec = {r["chunk_id"]: r for r in self.search(query_embedding, candidats)}
        try:
            with sqlite3.connect(self.db_path) as conn:
                fts_rows = conn.execute(
                    "SELECT rowid, bm25(chunks_fts) AS b FROM chunks_fts "
                    "WHERE chunks_fts MATCH ? ORDER BY b LIMIT ?",
                    (query_text, candidats),
                ).fetchall()
                fts = {}
                for rowid, b in fts_rows:
                    cid = conn.execute(
                        "SELECT chunk_id FROM chunks WHERE rowid = ?", (rowid,)
                    ).fetchone()
                    if cid:
                        # bm25() < 0, plus c'est négatif mieux c'est -> score 0..1
                        fts[cid[0]] = 1.0 / (1.0 + max(0.0, -b))
        except sqlite3.OperationalError:
            fts = {}
        ids = set(vec) | set(fts)
        if not ids:
            return []
        # normalisation min-max du cosine sur les candidats
        cos = {cid: vec[cid]["score"] for cid in ids if cid in vec}
        cmin = min(cos.values()) if cos else 0.0
        cmax = max(cos.values()) if cos else 1.0
        out = []
        for cid in ids:
            base = vec.get(cid)
            if base is None:
                # candidat FTS seul : reconstituer l'entrée depuis la base
                with sqlite3.connect(self.db_path) as conn:
                    row = conn.execute(
                        "SELECT c.chunk_id, c.text, c.chunk_index, d.source, d.metadata "
                        "FROM chunks c JOIN documents d ON c.doc_id = c.doc_id "
                        "WHERE c.chunk_id = ?", (cid,)).fetchone()
                if not row:
                    continue
                base = {"chunk_id": row[0], "text": row[1], "chunk_index": row[2],
                        "source": row[3], "metadata": json.loads(row[4]) if row[4] else {}}
            c = cos.get(cid, cmin)
            cn = (c - cmin) / (cmax - cmin) if cmax > cmin else 1.0
            b = fts.get(cid, 0.0)
            base["score"] = round((1 - alpha) * cn + alpha * b, 6)
            base["score_vectoriel"] = round(c, 6)
            base["score_bm25"] = round(b, 6)
            out.append(base)
        out.sort(key=lambda r: r["score"], reverse=True)
        return out[:top_k]

    def list_documents(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                "SELECT d.doc_id, d.source, d.metadata, d.added_at, COUNT(c.chunk_id) "
                "FROM documents d LEFT JOIN chunks c ON c.doc_id = d.doc_id "
                "GROUP BY d.doc_id ORDER BY d.added_at DESC"
            ).fetchall()
        return [{
            "doc_id": r[0], "source": r[1],
            "metadata": json.loads(r[2]) if r[2] else {},
            "added_at": r[3], "chunks": r[4]
        } for r in rows]

    def count_chunks(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            return conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]

    def delete_document(self, doc_id: str) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            rowids = [r[0] for r in conn.execute(
                "SELECT rowid FROM chunks WHERE doc_id = ?", (doc_id,)).fetchall()]
            if rowids:
                ph = ",".join("?" * len(rowids))
                conn.execute(f"DELETE FROM chunks_fts WHERE rowid IN ({ph})", rowids)
            cur = conn.execute("DELETE FROM documents WHERE doc_id = ?", (doc_id,))
            conn.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
            conn.commit()
            return cur.rowcount > 0

    def _docs_older_than(self, iso_date: str, only_sources: Optional[set] = None) -> List[str]:
        """doc_id des documents dont file_mtime < iso_date (fallback: added_at).
        only_sources : si fourni, ne garde que les documents dont la source
        (chemin) est dans cet ensemble (ex: documents sensibles du tri)."""
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("SELECT doc_id, source, metadata, added_at FROM documents").fetchall()
        out = []
        for doc_id, source, metadata, added_at in rows:
            if only_sources is not None and source not in only_sources:
                continue
            mt = ""
            try:
                mt = (json.loads(metadata) or {}).get("file_mtime", "") or ""
            except ValueError:
                pass
            if not mt:
                mt = datetime.fromtimestamp(added_at, tz=timezone.utc).isoformat()
            if mt < iso_date:
                out.append(doc_id)
        return out

    def count_older_than(self, iso_date: str, only_sources: Optional[set] = None) -> int:
        """Nombre de documents que supprimerait delete_older_than (sans rien toucher)."""
        return len(self._docs_older_than(iso_date, only_sources))

    def delete_older_than(self, iso_date: str, only_sources: Optional[set] = None) -> int:
        """Supprime les documents dont file_mtime < iso_date (fallback: added_at).
        Retourne le nombre de documents supprimés. Nettoie aussi l'index FTS."""
        a_supprimer = self._docs_older_than(iso_date, only_sources)
        with sqlite3.connect(self.db_path) as conn:
            for doc_id in a_supprimer:
                rowids = [r[0] for r in conn.execute(
                    "SELECT rowid FROM chunks WHERE doc_id = ?", (doc_id,)).fetchall()]
                if rowids:
                    ph = ",".join("?" * len(rowids))
                    conn.execute(f"DELETE FROM chunks_fts WHERE rowid IN ({ph})", rowids)
                conn.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
                conn.execute("DELETE FROM documents WHERE doc_id = ?", (doc_id,))
            conn.commit()
        return len(a_supprimer)

    def clear(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM chunks")
            conn.execute("DELETE FROM documents")
            conn.commit()

    def find_duplicate_chunk_ids(self, threshold: float = 0.95,
                                 intra_doc: bool = False) -> List[str]:
        """Retourne les chunk_id en double (signature similaire), premier conservé.
        intra_doc=True (A157) : ne compare que les chunks d'un MÊME document."""
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("SELECT chunk_id, doc_id, signature FROM chunks").fetchall()
        sigs = [(cid, did, pickle.loads(sig)) for cid, did, sig in rows]
        duplicates = []
        for i in range(len(sigs)):
            cid_i, did_i, sig_i = sigs[i]
            for j in range(i + 1, len(sigs)):
                cid_j, did_j, sig_j = sigs[j]
                if intra_doc and did_i != did_j:
                    continue
                if not any(a and b for a, b in zip(sig_i, sig_j)):
                    continue
                if cosine_similarity(sig_i, sig_j) >= threshold:
                    duplicates.append(cid_j)
                    break
        return duplicates

    def delete_chunks(self, chunk_ids: List[str]) -> int:
        if not chunk_ids:
            return 0
        with sqlite3.connect(self.db_path) as conn:
            placeholders = ",".join("?" for _ in chunk_ids)
            cur = conn.execute(f"DELETE FROM chunks WHERE chunk_id IN ({placeholders})", chunk_ids)
            conn.commit()
            return cur.rowcount


# Clients ChromaDB partagés par persist_dir : un seul PersistentClient par
# répertoire (créer un client par KnowledgeBase ouvre chroma.sqlite3 à chaque
# fois — plusieurs clients simultanés = locks + RAM en plus, cause de exit 137
# documentés sur les gros lots)
_CHROMA_CLIENTS: Dict[str, Any] = {}


class KnowledgeBase:
    """Base de connaissances vectorielle locale avec fallback ChromaDB -> SQLite."""

    def __init__(self, collection: str = DEFAULT_COLLECTION,
                 persist_dir: Optional[Path] = None,
                 embedding_fn: Optional[Callable[[str], Optional[List[float]]]] = None,
                 backend: str = "auto"):
        self.collection = collection
        self.persist_dir = Path(persist_dir or Config.VECTOR_DB_DIR)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.embedding_fn = embedding_fn or (lambda t: ia_manager.embeddings(t)[0])
        self.backend = "sqlite"
        self._chroma_collection = None
        self._store: Optional[SQLiteVectorStore] = None

        if backend in ("auto", "chromadb"):
            try:
                import chromadb
                key = str(self.persist_dir)
                client = _CHROMA_CLIENTS.get(key)
                if client is None:
                    client = chromadb.PersistentClient(path=key)
                    _CHROMA_CLIENTS[key] = client
                self._chroma_collection = client.get_or_create_collection(
                    name=collection, metadata={"hnsw:space": "cosine"}
                )
                self.backend = "chromadb"
                logger.info("KnowledgeBase : backend ChromaDB (%s)", self.persist_dir)
            except ImportError:
                if backend == "chromadb":
                    raise RuntimeError("ChromaDB demandé mais non installé")
                logger.info("KnowledgeBase : ChromaDB absent, fallback SQLite")

        if self.backend == "sqlite":
            self._store = SQLiteVectorStore(self.persist_dir / f"{collection}.db")

    def _embed(self, text: str) -> List[float]:
        embedding = self.embedding_fn(text)
        if not embedding:
            raise RuntimeError("Embedding indisponible (Ollama arrêté ?)")
        return embedding

    def add_text(self, text: str, source: str = "inline",
                 metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Ajoute un texte brut à la base."""
        doc_id = uuid.uuid4().hex[:12]
        chunks = chunk_text(text)
        if not chunks:
            return {"doc_id": doc_id, "chunks": 0, "source": source}
        # Fix 6 : embedding par sous-lots (un seul HTTP /api/embed par sous-lot)
        # — évite le Batch size > 5461 des gros docs. Le cache SQLite est lu
        # d'abord : les chunks déjà vus ne repartent pas à Ollama.
        embeddings = ia_manager.embeddings_batch(chunks, use_cache=True,
                                                  sub_batch=Config.EMBED_SUB_BATCH)
        if any(e is None for e in embeddings):
            # fallback en douceur : embed les échecs un par un
            for idx, c in enumerate(chunks):
                if embeddings[idx] is None:
                    embeddings[idx] = self._embed(c)
        meta = dict(metadata or {})
        meta["source"] = source
        meta.update(extraire_entites(text))  # A20-lite : années + montant max
        self._store_document(doc_id, source, chunks, embeddings, meta)
        return {"doc_id": doc_id, "chunks": len(chunks), "source": source, "backend": self.backend}

    def add_file(self, path, metadata: Optional[Dict[str, Any]] = None,
                 texte: Optional[str] = None) -> Dict[str, Any]:
        """Ingère un fichier (PDF, DOCX, PPTX, HTML, TXT, MD).

        `texte` pré-extrait (option) : évite une double extraction quand
        l'appelant a déjà lu le contenu (ex. tri après aperçu)."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Fichier introuvable : {path}")
        # C182 : validation des entrées — taille max configurable (évite d'engorger
        # Ollama/Chroma avec un fichier énorme ; défaut 500 Mo)
        taille_max = float(getattr(Config, "KB_FILE_MAX_MO", 500)) * 1e6
        try:
            if taille_max > 0 and path.stat().st_size > taille_max:
                raise ValueError(
                    f"Fichier trop gros ({path.stat().st_size / 1e6:.0f} Mo > "
                    f"{taille_max / 1e6:.0f} Mo max, HERMES_KB_FILE_MAX_MO) : {path}")
        except OSError:
            pass
        if texte is None:
            # Indexation KB plafonnée : au-delà de KB_INDEX_MAX_CHARS caractères,
            # on n'indexe que le début (les très gros fichiers texte sinon
            # engorgent Ollama/Chroma pendant des heures).
            max_chars = int(getattr(Config, "KB_INDEX_MAX_CHARS", 200000))
            texte = extract_text_from_file(path, max_chars=max_chars or None)
        if not texte.strip():
            raise ValueError(f"Aucun texte extrait de {path}")
        meta = dict(metadata or {})
        st = path.stat()
        meta.update({
            "file_name": path.name,
            "file_size": st.st_size,
            "file_ext": path.suffix.lower().lstrip("."),
            "file_mtime": datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat(),
        })
        return self.add_text(texte, source=str(path), metadata=meta)

    def _store_document(self, doc_id: str, source, chunks: List[str],
                        embeddings: List[List[float]], metadata: Dict[str, Any]) -> None:
        """Stocke le document en sous-lots de `BATCH` pour respecter le
        max batch size de ChromaDB (et les autres stores)."""
        batch_size = 32
        n = len(chunks)
        if n == 0:
            return
        if self.backend == "chromadb":
            # ChromaDB refuse les métadonnées None ou les listes VIDES :
            # on les retire (sinon l'indexation du document échoue silencieusement)
            meta_clean = {k: v for k, v in metadata.items()
                          if v is not None and not (isinstance(v, list) and not v)}
            # Sous-lots de `batch_size` (contrainte ChromaDB max_batch_size)
            for start in range(0, n, batch_size):
                end = min(start + batch_size, n)
                self._chroma_collection.add(
                    ids=[f"{doc_id}:{i}" for i in range(start, end)],
                    documents=chunks[start:end],
                    embeddings=embeddings[start:end],
                    metadatas=[{**meta_clean, "doc_id": doc_id,
                                "chunk_index": i} for i in range(start, end)]
                )
        else:
            self._store.add_document(doc_id, source, chunks, embeddings, metadata)

    def search(self, query: str, top_k: int = 5,
               ext: Optional[str] = None,
               since: Optional[str] = None,
               until: Optional[str] = None,
               hybride: bool = False,
               alpha: float = 0.3,
               annee: Optional[int] = None,
               montant_min: Optional[float] = None,
               seuil: Optional[float] = None) -> List[Dict[str, Any]]:
        """Recherche sémantique. Filtres optionnels sur les métadonnées du document :
        `ext` (extension sans point, ex. "pdf"), `since`/`until` (dates ISO 8601,
        comparées à file_mtime), `annee` (année 19xx/20xx extraite du texte),
        `montant_min` (montant max EUR du document), `seuil` (score min de similarité)."""
        def _ok(r: Dict[str, Any]) -> bool:
            md = r.get("metadata") or {}
            if ext and md.get("file_ext") != ext.lower().lstrip("."):
                return False
            mt = md.get("file_mtime")
            if (since or until) and not mt:
                return False
            if since and mt and mt < since:
                return False
            if until and mt and mt > until:
                return False
            if annee is not None:
                try:
                    annees = json.loads(md.get("annees_json") or "[]")
                except (ValueError, TypeError):
                    annees = []
                if annee not in annees:
                    return False
            if montant_min is not None:
                mm = md.get("montant_max_eur")
                try:
                    if mm is None or float(mm) < montant_min:
                        return False
                except (ValueError, TypeError):
                    return False
            return True

        filtres = bool(ext or since or until or annee is not None or montant_min is not None)
        fetch = top_k * 4 if filtres else top_k
        query_embedding = self._embed(query)
        if hybride and self.backend == "sqlite":
            results = self._store.search_hybrid(query_embedding, query, top_k=fetch, alpha=alpha)
        elif self.backend == "chromadb":
            res = self._chroma_collection.query(
                query_embeddings=[query_embedding],
                n_results=fetch,
                include=["documents", "metadatas", "distances"]
            )
            results = []
            for i in range(len(res["ids"][0])):
                results.append({
                    "chunk_id": res["ids"][0][i],
                    "text": res["documents"][0][i],
                    "score": 1.0 - res["distances"][0][i],
                    "chunk_index": res["metadatas"][0][i].get("chunk_index", 0),
                    "source": res["metadatas"][0][i].get("source", ""),
                    "metadata": res["metadatas"][0][i]
                })
        else:
            results = self._store.search(query_embedding, fetch)
        if filtres:
            results = [r for r in results if _ok(r)]
        if seuil is not None:
            results = [r for r in results if r.get("score", 0.0) >= seuil]
        return results[:top_k]

    def ask(self, query: str, top_k: int = 3,
            temperature: float = 0.3,
            hybride: bool = False,
            alpha: float = 0.3,
            with_results: bool = False,
            ext: Optional[str] = None,
            annee: Optional[int] = None,
            seuil: Optional[float] = None,
            sans_rag: bool = False,
            mode: str = "complet",
            langue: str = "fr",
            historique: Optional[List[Dict[str, str]]] = None):
        """Répond à une question en s'appuyant sur la base (RAG).
        hybride=True : recherche hybride vectorielle + BM25 (backend SQLite).
        with_results=True : retourne aussi (response, source, results) pour
        permettre l'affichage des citations (doc + n° de chunk + score).
        sans_rag=True : pas de contexte KB (réponse directe du modèle).
        mode="resume" : réponse courte ; "complet" (défaut) : réponse détaillée.
        langue : code langue de la réponse (system prompt adapté).
        historique : liste {"role": "user"|"assistant", "content": ...} (multi-tours)."""
        if sans_rag:
            results = []
            source = "sans-rag"
        else:
            results = self.search(query, top_k=top_k, hybride=hybride, alpha=alpha,
                                  ext=ext, annee=annee, seuil=seuil)
            source = "rag"
            if not results:
                if with_results:
                    return None, "no_context", []
                return None, "no_context"
        lang_label = {"fr": "français", "en": "anglais", "es": "espagnol",
                      "de": "allemand", "it": "italien"}.get((langue or "fr").lower(), langue)
        if sans_rag:
            system = (f"Tu es un assistant utile. Réponds en {lang_label}.")
        else:
            context = "\n\n".join(
                f"[{r['source']} - chunk {r['chunk_index']}]\n{r['text']}" for r in results
            )
            if mode == "resume":
                system = (
                    f"Tu es un assistant qui répond en {lang_label}, UNIQUEMENT à partir du "
                    "contexte fourni, en 3 phrases maximum. Cite la source entre crochets. "
                    "Si le contexte ne permet pas de répondre, dis-le clairement."
                )
            else:
                system = (
                    f"Tu es un assistant qui répond en {lang_label}, UNIQUEMENT à partir du "
                    "contexte fourni. Cite la source entre crochets quand c'est pertinent. "
                    "Si le contexte ne permet pas de répondre, dis-le clairement."
                )
        if sans_rag:
            prompt = query
        else:
            prompt = f"Contexte :\n{context}\n\nQuestion : {query}"
        if historique:
            bloc_hist = "\n".join(
                f"{'Question' if m.get('role') == 'user' else 'Réponse'} précédente : {m.get('content', '')}"
                for m in historique[-6:]  # 3 derniers échanges max
            )
            if bloc_hist:
                prompt = f"{bloc_hist}\n\n{prompt}"
        response = ia_manager.generate(prompt, system=system, temperature=temperature)
        if with_results:
            return response[0], ("sans-rag" if sans_rag else response[1]), results
        return response

    def stats(self) -> Dict[str, Any]:
        import collections
        docs = self.list_documents()
        taille = 0
        try:
            taille = sum(f.stat().st_size for f in self.persist_dir.rglob("*") if f.is_file())
        except OSError:
            pass
        # A145 : top extensions / années / plus gros documents
        by_ext: Dict[str, int] = collections.Counter()
        by_annee: Dict[int, int] = collections.Counter()
        for d in docs:
            md = d.get("metadata") or {}
            ext = md.get("file_ext") or (Path(d.get("source") or "").suffix.lower().lstrip(".") or "?")
            by_ext[ext] += 1
            try:
                for a in json.loads(md.get("annees_json") or "[]"):
                    by_annee[int(a)] += 1
            except (ValueError, TypeError):
                pass
        gros = sorted(
            ({"source": d.get("source"), "taille_mo": round(((d.get("metadata") or {}).get("file_size") or 0) / 1e6, 2)}
             for d in docs),
            key=lambda x: x["taille_mo"], reverse=True)[:10]
        return {
            "backend": self.backend,
            "collection": self.collection,
            "persist_dir": str(self.persist_dir),
            "documents": len(docs),
            "chunks": sum(d["chunks"] for d in docs),
            "taille_mo": round(taille / 1e6, 1),
            "top_ext": dict(by_ext.most_common(10)),
            "top_annees": {str(k): v for k, v in sorted(by_annee.items(), key=lambda kv: kv[1], reverse=True)[:10]},
            "gros_docs": gros,
        }

    def _chroma_get_metadatas_pagine(self):
        """Toutes les métadonnées Chroma, par pages de 1000 (un get() global sur
        une grosse collection échoue avec 'too many SQL variables')."""
        ids_all, metas_all = [], []
        offset, limit = 0, 1000
        while True:
            r = self._chroma_collection.get(include=["metadatas"], limit=limit, offset=offset)
            if not r["ids"]:
                break
            ids_all.extend(r["ids"])
            metas_all.extend(r["metadatas"])
            if len(r["ids"]) < limit:
                break
            offset += limit
        return ids_all, metas_all

    def reindex_metadonnees(self, dry_run: bool = False, max_docs: int = 0,
                            max_chars: int = 100_000,
                            only_doc_ids: Optional[set] = None) -> Dict[str, Any]:
        """A31 : met à jour file_ext / file_mtime / annees_json / montant_max_eur
        EN PLACE, sans ré-embedding (le texte des chunks existants est relu,
        tronqué à max_chars par document). dry_run=True ne touche rien."""
        rapport = {"backend": self.backend, "dry_run": dry_run, "docs_vus": 0,
                   "docs_modifies": 0, "docs_sans_source": 0}

        def _compute(md: Dict[str, Any], texte: str, source: str) -> Dict[str, Any]:
            nouveau = dict(md)
            ext = (Path(source).suffix.lower().lstrip(".") if source else "")
            if ext and not nouveau.get("file_ext"):
                nouveau["file_ext"] = ext
            try:
                if source and Path(source).exists():
                    st = Path(source).stat()
                    nouveau["file_size"] = st.st_size
                    nouveau["file_mtime"] = datetime.fromtimestamp(
                        st.st_mtime, tz=timezone.utc).isoformat()
            except OSError:
                pass
            ent = extraire_entites(texte[:max_chars])
            if not nouveau.get("annees_json") or nouveau.get("annees_json") == "[]":
                nouveau["annees_json"] = ent["annees_json"]
            if nouveau.get("montant_max_eur") is None and ent["montant_max_eur"] is not None:
                nouveau["montant_max_eur"] = ent["montant_max_eur"]
            return nouveau

        def _a_jour(md: Dict[str, Any]) -> bool:
            return bool(md.get("file_ext")) and bool(md.get("annees_json")) and md.get("annees_json") != "[]"

        if self.backend == "chromadb":
            col = self._chroma_collection
            offset, limit = 0, 1000
            while True:
                r = col.get(include=["metadatas"], limit=limit, offset=offset)
                if not r["ids"]:
                    break
                # regroupe par doc
                par_doc: Dict[str, list] = {}
                for cid, m in zip(r["ids"], r["metadatas"]):
                    par_doc.setdefault((m or {}).get("doc_id", "?"), []).append((cid, m or {}))
                for doc_id, items in par_doc.items():
                    rapport["docs_vus"] += 1
                    if only_doc_ids is not None and doc_id not in only_doc_ids:
                        continue  # A158/A159 : --resume / --only-nouveaux
                    if max_docs and rapport["docs_vus"] > max_docs:
                        return rapport
                    md = items[0][1]
                    if _a_jour(md):
                        continue
                    source = md.get("source", "")
                    texte = ""
                    if doc_id != "?":
                        rr = col.get(where={"doc_id": doc_id}, include=["documents"], limit=20)
                        texte = "\n".join(rr["documents"] or [])
                    nouveau = _compute(md, texte, source)
                    if nouveau == md:
                        continue
                    rapport["docs_modifies"] += 1
                    if not dry_run:
                        col.update(ids=[cid for cid, _ in items],
                                   metadatas=[{**m, **nouveau} for _, m in items])
                if len(r["ids"]) < limit:
                    break
                offset += limit
            return rapport

        # backend sqlite
        with sqlite3.connect(self._store.db_path) as conn:
            rows = conn.execute("SELECT doc_id, source, metadata FROM documents").fetchall()
            for doc_id, source, metadata in rows:
                rapport["docs_vus"] += 1
                if only_doc_ids is not None and doc_id not in only_doc_ids:
                    continue  # A158/A159 : --resume / --only-nouveaux
                if max_docs and rapport["docs_vus"] > max_docs:
                    break
                try:
                    md = json.loads(metadata) if metadata else {}
                except ValueError:
                    md = {}
                if _a_jour(md):
                    continue
                cur = conn.execute(
                    "SELECT text FROM chunks WHERE doc_id = ? ORDER BY chunk_index LIMIT 20",
                    (doc_id,))
                texte = "\n".join(r[0] for r in cur.fetchall())
                nouveau = _compute(md, texte, source or "")
                if nouveau == md:
                    if not source:
                        rapport["docs_sans_source"] += 1
                    continue
                rapport["docs_modifies"] += 1
                if not dry_run:
                    conn.execute("UPDATE documents SET metadata = ? WHERE doc_id = ?",
                                 (json.dumps(nouveau, ensure_ascii=False), doc_id))
            if not dry_run:
                conn.commit()
        return rapport

    def list_documents(self, ext: Optional[str] = None, annee: Optional[int] = None,
                       tri: Optional[str] = None, cherche: Optional[str] = None,
                       taille_min: Optional[int] = None) -> List[Dict[str, Any]]:
        """Liste les documents. A88 : si `ext` est fourni et backend Chroma, le filtre
        est poussé côté serveur (where={"file_ext": ...}) — sinon on paginerait
        234k+ chunks (> 8 min). `annee` reste filtré en Python (annees_json).
        A146-A148 : `tri` in {source, date, chunks, taille}, `cherche` (sous-chaîne
        dans la source, insensible à la casse), `taille_min` (file_size en octets)."""
        if self.backend == "chromadb":
            if ext:
                res = self._chroma_collection.get(
                    where={"file_ext": ext.lower().lstrip(".")}, include=["metadatas"])
                metas = res["metadatas"]
            else:
                _, metas = self._chroma_get_metadatas_pagine()
            docs: Dict[str, Dict[str, Any]] = {}
            for meta in metas:
                meta = meta or {}
                if annee is not None:
                    try:
                        if annee not in json.loads(meta.get("annees_json") or "[]"):
                            continue
                    except (ValueError, TypeError):
                        continue
                doc_id = meta.get("doc_id", "?")
                if doc_id not in docs:
                    docs[doc_id] = {"doc_id": doc_id, "source": meta.get("source", ""),
                                    "metadata": meta, "chunks": 0}
                docs[doc_id]["chunks"] += 1
            docs = sorted(docs.values(), key=lambda d: d["source"])
        else:
            docs = self._store.list_documents()
        if ext or annee is not None:
            ext_n = ext.lower().lstrip(".") if ext else None
            def _ok(d):
                md = d.get("metadata") or {}
                if ext_n and md.get("file_ext") != ext_n:
                    return False
                if annee is not None:
                    try:
                        if annee not in json.loads(md.get("annees_json") or "[]"):
                            return False
                    except (ValueError, TypeError):
                        return False
                return True
            docs = [d for d in docs if _ok(d)]
        # A147/A148 : recherche texte dans la source + taille min
        if cherche:
            docs = [d for d in docs if cherche.lower() in (d.get("source") or "").lower()]
        if taille_min is not None:
            docs = [d for d in docs
                    if ((d.get("metadata") or {}).get("file_size") or 0) >= taille_min]
        # A146 : tri optionnel
        if tri:
            keys = {
                "source": lambda d: (d.get("source") or "").lower(),
                "date": lambda d: d.get("added_at") or (d.get("metadata") or {}).get("file_mtime") or "",
                "chunks": lambda d: d.get("chunks") or 0,
                "taille": lambda d: (d.get("metadata") or {}).get("file_size") or 0,
            }
            key = keys.get(tri)
            if key:
                docs = sorted(docs, key=key, reverse=tri in ("date", "chunks", "taille"))
        return docs

    def delete_document(self, doc_id: str) -> bool:
        if self.backend == "chromadb":
            res = self._chroma_collection.get(where={"doc_id": doc_id}, include=[])
            if not res["ids"]:
                return False
            self._chroma_collection.delete(ids=res["ids"])
            return True
        return self._store.delete_document(doc_id)

    def _chroma_ids_older_than(self, iso_date: str, only_sources: Optional[set] = None):
        """IDs Chroma dont file_mtime < iso_date (filtrage Python : Chroma refuse
        $lt sur les chaînes). Retourne (ids_chunks, nb_documents).
        only_sources : restreint aux documents dont la source est dans l'ensemble.
        Le get() est paginé (limit/offset) : un get() global sur une grosse
        collection échoue avec 'too many SQL variables'."""
        ids_all, metas_all = self._chroma_get_metadatas_pagine()
        ids, doc_ids = [], set()
        for cid, m in zip(ids_all, metas_all):
            m = m or {}
            if only_sources is not None and m.get("source", "") not in only_sources:
                continue
            mt = m.get("file_mtime", "")
            if mt and mt < iso_date:
                ids.append(cid)
                if m.get("doc_id"):
                    doc_ids.add(m["doc_id"])
        return ids, len(doc_ids)

    def rm_older_than(self, iso_date: str, only_sources: Optional[set] = None) -> int:
        """Supprime les documents dont file_mtime < iso_date. Retourne le nb supprimé."""
        if self.backend == "chromadb":
            ids, n = self._chroma_ids_older_than(iso_date, only_sources)
            if ids:
                self._chroma_collection.delete(ids=ids)
            return n
        return self._store.delete_older_than(iso_date, only_sources)

    def count_older_than(self, iso_date: str, only_sources: Optional[set] = None) -> int:
        """Nombre de documents antérieurs à iso_date (dry-run, sans rien supprimer)."""
        if self.backend == "chromadb":
            return self._chroma_ids_older_than(iso_date, only_sources)[1]
        return self._store.count_older_than(iso_date, only_sources)

    def export_json(self, path, include_chunks: bool = False,
                    ext: Optional[str] = None, annee: Optional[int] = None) -> Dict[str, Any]:
        """Exporte la base en JSON portable (documents + métadonnées, et
        optionnellement le texte des chunks). Retourne le résumé écrit.
        A151 : `ext`/`annee` filtrent les documents exportés."""
        import time as _t
        docs = self.list_documents(ext=ext, annee=annee)
        out = {"export_date": _t.strftime("%Y-%m-%dT%H:%M:%S"), "collection": self.collection,
               "backend": self.backend, "documents": docs, "chunks": None}
        if include_chunks:
            if self.backend == "chromadb":
                res = self._chroma_collection.get(include=["documents", "metadatas"])
                chunks = [{"id": i, "text": t, "doc_id": m.get("doc_id")}
                          for i, t, m in zip(res["ids"], res["documents"], res["metadatas"])]
            else:
                with sqlite3.connect(self._store.db_path) as conn:
                    rows = conn.execute("SELECT chunk_id, doc_id, text FROM chunks").fetchall()
                chunks = [{"id": r[0], "doc_id": r[1], "text": r[2]} for r in rows]
            out["chunks"] = chunks
        Path(path).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
        return {"fichier": str(path), "documents": len(docs),
                "chunks": len(out["chunks"]) if out["chunks"] is not None else None}

    def deduplicate(self, threshold: float = 0.95, dry_run: bool = False,
                    intra_doc: bool = False, rapport: Optional[str] = None) -> int:
        """Supprime les chunks quasi identiques. Retourne le nombre supprimé.
        dry_run=True : compte sans rien supprimer (A126).
        intra_doc=True (A157) : doublons intra-document uniquement.
        rapport : chemin JSON où écrire le rapport {threshold, dry_run, intra_doc, supprimes}."""
        if self.backend == "chromadb":
            res = self._chroma_collection.get(include=["embeddings", "metadatas"])
            ids = res["ids"]
            embeddings = res["embeddings"]
            metas = res["metadatas"]
            to_delete = []
            for i, cid in enumerate(ids):
                q = self._chroma_collection.query(
                    query_embeddings=[embeddings[i]], n_results=2, include=["distances", "metadatas"]
                )
                distances = q["distances"][0]
                other_ids = q["ids"][0]
                if intra_doc:
                    other_docs = [m.get("doc_id") for m in q["metadatas"][0]]
                    if len(distances) > 1 and other_ids[1] != cid and other_docs[1] == metas[i].get("doc_id") \
                            and (1.0 - distances[1]) >= threshold:
                        to_delete.append(cid)
                elif len(distances) > 1 and other_ids[1] != cid and (1.0 - distances[1]) >= threshold:
                    to_delete.append(cid)
            if to_delete and not dry_run:
                self._chroma_collection.delete(ids=to_delete)
            n = len(to_delete)
        else:
            duplicates = self._store.find_duplicate_chunk_ids(threshold, intra_doc=intra_doc)
            if dry_run:
                n = len(duplicates)
            else:
                n = self._store.delete_chunks(duplicates)
        if rapport:
            import time as _t
            Path(rapport).write_text(json.dumps({
                "date": _t.strftime("%Y-%m-%dT%H:%M:%S"), "backend": self.backend,
                "threshold": threshold, "dry_run": dry_run, "intra_doc": intra_doc,
                "chunks_supprimes_ou_a_supprimer": n}, ensure_ascii=False, indent=2),
                encoding="utf-8")
        return n

    def clear(self) -> None:
        if self.backend == "chromadb":
            self._chroma_collection.delete(ids=self._chroma_collection.get(include=[])["ids"])
        else:
            self._store.clear()

    def health(self, jours_fraicheur: int = 365) -> Dict[str, Any]:
        """A190/A191 : diagnostic de santé de la base — chunks orphelins
        (sans document parent) et fraîcheur (docs dont file_mtime est vieux
        de plus de `jours_fraicheur` jours). Lecture seule."""
        import time as _t
        limite = (_t.time() - jours_fraicheur * 86400)
        limite_iso = datetime.fromtimestamp(limite, tz=timezone.utc).isoformat()
        if self.backend == "chromadb":
            ids, metas = self._chroma_get_metadatas_pagine()
            docs_ids = {(m or {}).get("doc_id") for m in metas}
            orphelins = sum(1 for m in metas if (m or {}).get("doc_id") not in docs_ids)
            # un chunk orphelin = doc_id inconnu ; counted via set diff is 0 by construction,
            # so count metas whose doc_id is empty/None:
            orphelins = sum(1 for m in metas if not (m or {}).get("doc_id"))
            vieux = sum(1 for m in metas
                        if (m or {}).get("file_mtime") and m["file_mtime"] < limite_iso)
            return {"backend": self.backend, "chunks_orphelins": orphelins,
                    "docs_vieux": vieux, "jours_fraicheur": jours_fraicheur,
                    "seuil_iso": limite_iso}
        with sqlite3.connect(self._store.db_path) as conn:
            orphelins = conn.execute(
                "SELECT COUNT(*) FROM chunks c "
                "WHERE NOT EXISTS (SELECT 1 FROM documents d WHERE d.doc_id = c.doc_id)"
            ).fetchone()[0]
            rows = conn.execute("SELECT metadata FROM documents").fetchall()
        vieux = 0
        for (md_json,) in rows:
            try:
                md = json.loads(md_json) if md_json else {}
            except ValueError:
                continue
            mt = md.get("file_mtime")
            if mt and mt < limite_iso:
                vieux += 1
        return {"backend": self.backend, "chunks_orphelins": orphelins,
                "docs_vieux": vieux, "jours_fraicheur": jours_fraicheur,
                "seuil_iso": limite_iso}

    def rm_by_ext(self, ext: str, dry_run: bool = False) -> int:
        """A149 : supprime (ou compte si dry_run) tous les documents d'une extension."""
        docs = self.list_documents(ext=ext)
        if dry_run:
            return len(docs)
        n = 0
        for d in docs:
            if self.delete_document(d["doc_id"]):
                n += 1
        return n


kb = KnowledgeBase()


def search(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    return kb.search(query, top_k=top_k)


def ask(query: str, top_k: int = 3):
    return kb.ask(query, top_k=top_k)


def add_file(path, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return kb.add_file(path, metadata=metadata)


def add_text(text: str, source: str = "inline", metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return kb.add_text(text, source=source, metadata=metadata)


def get_stats() -> Dict[str, Any]:
    return kb.stats()
