"""
Gestion de projets (espace pro) de Hermes Local.

Projets stockés en JSON (Config.PROJETS_FILE) :
    - statut, client (contact), tags
    - kanban léger : colonnes a_faire / en_cours / fait (liste de tâches)
    - jalons (titre, échéance, fait)
    - budget (prévu vs dépensé)

Compatibilité : Python 3.12+
"""

import json
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.PROJETS_FILE
COLONNES = ("a_faire", "en_cours", "fait")


@dataclass
class Projet:
    nom: str
    description: str = ""
    statut: str = "en_cours"  # a_faire | en_cours | en_pause | termine
    client: str = ""           # id de contact
    tags: List[str] = field(default_factory=list)
    colonnes: Dict[str, List[str]] = field(default_factory=lambda: {c: [] for c in COLONNES})
    jalons: List[Dict[str, Any]] = field(default_factory=list)
    budget_prevu: float = 0.0
    depense: float = 0.0
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id, "nom": self.nom, "description": self.description,
            "statut": self.statut, "client": self.client, "tags": self.tags,
            "colonnes": self.colonnes, "jalons": self.jalons,
            "budget_prevu": self.budget_prevu, "depense": self.depense,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Projet":
        colonnes = {c: list(data.get("colonnes", {}).get(c, [])) for c in COLONNES}
        return cls(
            id=data["id"], nom=data["nom"], description=data.get("description", ""),
            statut=data.get("statut", "en_cours"), client=data.get("client", ""),
            tags=list(data.get("tags", [])), colonnes=colonnes,
            jalons=list(data.get("jalons", [])),
            budget_prevu=float(data.get("budget_prevu", 0.0)),
            depense=float(data.get("depense", 0.0)),
            created_at=data.get("created_at", datetime.now().isoformat(timespec="seconds"))
        )


class ProjectManager:
    """Gestionnaire de projets en JSON local."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.projets: List[Projet] = []
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                data = json.loads(self.db_path.read_text(encoding="utf-8"))
                self.projets = [Projet.from_dict(p) for p in data.get("projets", [])]
            except (json.JSONDecodeError, KeyError) as e:
                logger.error("Projets illisibles (%s), démarrage à vide", e)
                self.projets = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"projets": [p.to_dict() for p in self.projets]},
                       indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def add(self, nom: str, description: str = "", client: str = "",
            tags: Optional[List[str]] = None, budget_prevu: float = 0.0) -> Projet:
        p = Projet(nom=nom.strip(), description=description, client=client,
                   tags=tags or [], budget_prevu=float(budget_prevu))
        self.projets.append(p)
        self._save()
        return p

    def get(self, projet_id: str) -> Optional[Projet]:
        for p in self.projets:
            if p.id == projet_id or p.id.startswith(projet_id) or p.nom.lower() == projet_id.lower():
                return p
        return None

    def list(self, statut: Optional[str] = None) -> List[Projet]:
        res = self.projets
        if statut:
            res = [p for p in res if p.statut == statut]
        return sorted(res, key=lambda p: p.created_at, reverse=True)

    def update(self, projet_id: str, **fields) -> Optional[Projet]:
        p = self.get(projet_id)
        if not p:
            return None
        for cle in ("nom", "description", "statut", "client"):
            if cle in fields:
                setattr(p, cle, fields[cle])
        if "tags" in fields:
            p.tags = list(fields["tags"])
        if "budget_prevu" in fields:
            p.budget_prevu = float(fields["budget_prevu"])
        if "depense" in fields:
            p.depense = float(fields["depense"])
        self._save()
        return p

    def delete(self, projet_id: str) -> bool:
        p = self.get(projet_id)
        if not p:
            return False
        self.projets.remove(p)
        self._save()
        return True

    def add_task(self, projet_id: str, titre: str, colonne: str = "a_faire") -> Optional[Projet]:
        """Ajoute une tâche dans une colonne kanban du projet."""
        if colonne not in COLONNES:
            raise ValueError(f"Colonne inconnue : {colonne} (voir {COLONNES})")
        p = self.get(projet_id)
        if not p:
            return None
        p.colonnes[colonne].append(titre.strip())
        self._save()
        return p

    def move_task(self, projet_id: str, titre: str, vers: str) -> Optional[Projet]:
        """Déplace une tâche d'une colonne à une autre."""
        if vers not in COLONNES:
            raise ValueError(f"Colonne inconnue : {vers}")
        p = self.get(projet_id)
        if not p:
            return None
        for colonne in COLONNES:
            if titre in p.colonnes[colonne]:
                p.colonnes[colonne].remove(titre)
                p.colonnes[vers].append(titre)
                self._save()
                return p
        return None

    def add_jalon(self, projet_id: str, titre: str, echeance: str = "") -> Optional[Projet]:
        p = self.get(projet_id)
        if not p:
            return None
        p.jalons.append({"titre": titre.strip(), "echeance": echeance, "fait": False})
        self._save()
        return p

    def jalon_fait(self, projet_id: str, index: int) -> Optional[Projet]:
        p = self.get(projet_id)
        if not p or not (0 <= index < len(p.jalons)):
            return None
        p.jalons[index]["fait"] = True
        self._save()
        return p

    def stats(self, projet_id: Optional[str] = None) -> Dict[str, Any]:
        if projet_id:
            p = self.get(projet_id)
            if not p:
                return {}
            return {
                "id": p.id, "nom": p.nom, "statut": p.statut,
                "taches": {c: len(p.colonnes[c]) for c in COLONNES},
                "jalons_faits": sum(1 for j in p.jalons if j["fait"]),
                "jalons_total": len(p.jalons),
                "budget_prevu": p.budget_prevu, "depense": p.depense,
                "reste": round(p.budget_prevu - p.depense, 2)
            }
        return {
            "total": len(self.projets),
            "par_statut": {s: len([p for p in self.projets if p.statut == s])
                           for s in sorted({p.statut for p in self.projets})},
            "db_path": str(self.db_path)
        }
