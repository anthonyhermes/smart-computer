"""
Graphe de connaissances local et léger (Hermes Local).

Entités + relations typées stockées en SQLite pur (aucune dépendance externe,
inspiré de l'architecture de Thoth, réimplémenté) :
    - entite  : nom unique + type optionnel + métadonnées JSON
    - relation : sujet --[prédicat]--> objet, datée et tracée

Le graphe complète la KB vectorielle : la KB répond "où est écrit X ?",
le graphe répond "quelles entités sont liées à Y ?".

Compatibilité : Python 3.12+
"""

import json
import logging
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_DB = Config.KB_DIR / "graphe.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS entites (
    id TEXT PRIMARY KEY,
    nom TEXT NOT NULL UNIQUE COLLATE NOCASE,
    type TEXT DEFAULT 'concept',
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS relations (
    id TEXT PRIMARY KEY,
    sujet_id TEXT NOT NULL REFERENCES entites(id),
    predicat TEXT NOT NULL,
    objet_id TEXT NOT NULL REFERENCES entites(id),
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_relations_sujet ON relations(sujet_id);
CREATE INDEX IF NOT EXISTS idx_relations_objet ON relations(objet_id);
"""


class KnowledgeGraph:
    """Graphe entités/relations persistant en SQLite."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_DB)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript(_SCHEMA)

    def add_entite(self, nom: str, type: str = "concept",
                   metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Crée une entité (idempotent : retourne l'existante si le nom existe)."""
        nom = nom.strip()
        if not nom:
            raise ValueError("Nom d'entité vide")
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM entites WHERE nom = ?", (nom,)).fetchone()
            if row:
                return dict(row)
            ent = {
                "id": uuid.uuid4().hex[:12],
                "nom": nom,
                "type": type,
                "metadata": json.dumps(metadata or {}, ensure_ascii=False),
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
            conn.execute(
                "INSERT INTO entites (id, nom, type, metadata, created_at) VALUES (?, ?, ?, ?, ?)",
                (ent["id"], ent["nom"], ent["type"], ent["metadata"], ent["created_at"]),
            )
            return ent

    def add_relation(self, sujet: str, predicat: str, objet: str,
                     metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Crée une relation typée sujet --[prédicat]--> objet (entités auto-créées)."""
        predicat = predicat.strip().lower()
        if not predicat:
            raise ValueError("Prédicat vide")
        s = self.add_entite(sujet)
        o = self.add_entite(objet)
        rel = {
            "id": uuid.uuid4().hex[:12],
            "sujet_id": s["id"],
            "sujet": s["nom"],
            "predicat": predicat,
            "objet_id": o["id"],
            "objet": o["nom"],
            "metadata": json.dumps(metadata or {}, ensure_ascii=False),
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO relations (id, sujet_id, predicat, objet_id, metadata, created_at)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (rel["id"], rel["sujet_id"], rel["predicat"], rel["objet_id"],
                 rel["metadata"], rel["created_at"]),
            )
        return rel

    def get_entite(self, nom: str) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM entites WHERE nom = ?", (nom.strip(),)).fetchone()
            return dict(row) if row else None

    def voisins(self, nom: str, profondeur: int = 1, sens: str = "sortant") -> List[Dict[str, Any]]:
        """Voisins d'une entité jusqu'à `profondeur` sauts.
        sens : 'sortant' (sujet -> objet), 'entrant' (objet -> sujet) ou 'mixte'."""
        nom = nom.strip()
        ent = self.get_entite(nom)
        if not ent:
            return []
        profondeur = max(1, min(int(profondeur), 3))
        vus = {ent["id"]}
        frontier = [ent["id"]]
        out: List[Dict[str, Any]] = []
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            for _ in range(profondeur):
                if not frontier:
                    break
                placeholders = ",".join("?" for _ in frontier)
                nouveau = []
                for direction, colonne, jointure in (
                    ("sortant", "sujet_id", "objet_id"),
                    ("entrant", "objet_id", "sujet_id"),
                ):
                    if sens not in (direction, "mixte"):
                        continue
                    rows = conn.execute(
                        f"SELECT r.predicat, e.nom AS nom, e.type AS type, e.id AS id FROM relations r"
                        f" JOIN entites e ON e.id = r.{jointure}"
                        f" WHERE r.{colonne} IN ({placeholders})", frontier).fetchall()
                    for r in rows:
                        out.append({"predicat": r["predicat"], "nom": r["nom"], "type": r["type"], "sens": direction})
                        if r["id"] not in vus:
                            vus.add(r["id"])
                            nouveau.append(r["id"])
                frontier = nouveau
        return out

    def relations_de(self, nom: str) -> List[Dict[str, Any]]:
        ent = self.get_entite(nom)
        if not ent:
            return []
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT r.predicat, e.nom AS objet FROM relations r"
                " JOIN entites e ON e.id = r.objet_id WHERE r.sujet_id = ?",
                (ent["id"],)).fetchall()
            rows2 = conn.execute(
                "SELECT r.predicat, e.nom AS sujet FROM relations r"
                " JOIN entites e ON e.id = r.sujet_id WHERE r.objet_id = ?",
                (ent["id"],)).fetchall()
        out = [{"predicat": r["predicat"], "cible": r["objet"], "sens": "sortant"} for r in rows]
        out += [{"predicat": r["predicat"], "cible": r["sujet"], "sens": "entrant"} for r in rows2]
        return out

    def stats(self) -> Dict[str, Any]:
        with sqlite3.connect(self.db_path) as conn:
            n_ent = conn.execute("SELECT COUNT(*) FROM entites").fetchone()[0]
            n_rel = conn.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
            top = conn.execute(
                "SELECT predicat, COUNT(*) AS n FROM relations GROUP BY predicat"
                " ORDER BY n DESC LIMIT 10").fetchall()
        return {
            "entites": n_ent,
            "relations": n_rel,
            "predicats_frequents": [{"predicat": p, "n": n} for p, n in top],
            "db_path": str(self.db_path),
        }
