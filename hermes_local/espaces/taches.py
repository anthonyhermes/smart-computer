"""
Gestionnaire de tâches pour l'espace privé de Hermes Local.

Stockage JSON local (Config.PRIVE_TACHES_DIR/taches.json) :
    - ajout manuel ou extraction automatique depuis un texte (IA locale)
    - statuts, priorités, échéances, tags
    - export Markdown

Compatibilité : Python 3.12+
"""

import json
import logging
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config
from hermes_local.core.ia_local import ia_manager

logger = logging.getLogger(__name__)

DEFAULT_DB = Config.PRIVE_TACHES_DIR / "taches.json"


class Statut(Enum):
    A_FAIRE = "a_faire"
    EN_COURS = "en_cours"
    FAITE = "faite"
    ANNULEE = "annulee"


class Priorite(Enum):
    HAUTE = "haute"
    MOYENNE = "moyenne"
    BASSE = "basse"

    @classmethod
    def parse(cls, valeur: str) -> "Priorite":
        try:
            return cls(valeur.lower())
        except ValueError:
            return cls.MOYENNE


_ORDRE_PRIORITE = {Priorite.HAUTE: 0, Priorite.MOYENNE: 1, Priorite.BASSE: 2}
_ORDRE_STATUT = {Statut.A_FAIRE: 0, Statut.EN_COURS: 1, Statut.FAITE: 2, Statut.ANNULEE: 3}


@dataclass
class Tache:
    """Une tâche de l'espace privé."""
    titre: str
    description: str = ""
    statut: Statut = Statut.A_FAIRE
    priorite: Priorite = Priorite.MOYENNE
    echeance: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    source: str = "manuelle"
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    done_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "titre": self.titre,
            "description": self.description,
            "statut": self.statut.value,
            "priorite": self.priorite.value,
            "echeance": self.echeance,
            "tags": self.tags,
            "source": self.source,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "done_at": self.done_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Tache":
        return cls(
            id=data["id"],
            titre=data["titre"],
            description=data.get("description", ""),
            statut=Statut(data.get("statut", "a_faire")),
            priorite=Priorite.parse(data.get("priorite", "moyenne")),
            echeance=data.get("echeance"),
            tags=list(data.get("tags", [])),
            source=data.get("source", "manuelle"),
            created_at=data.get("created_at", datetime.now().isoformat(timespec="seconds")),
            updated_at=data.get("updated_at", datetime.now().isoformat(timespec="seconds")),
            done_at=data.get("done_at")
        )


class TaskManager:
    """Gestionnaire de tâches persisté en JSON local."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_DB)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.taches: List[Tache] = []
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                data = json.loads(self.db_path.read_text(encoding="utf-8"))
                self.taches = [Tache.from_dict(t) for t in data.get("taches", [])]
            except (json.JSONDecodeError, KeyError) as e:
                logger.error("Base de tâches illisible (%s), démarrage à vide", e)
                self.taches = []
        else:
            self.taches = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"taches": [t.to_dict() for t in self.taches]},
                       indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def add(self, titre: str, description: str = "",
            priorite: str = "moyenne", echeance: Optional[str] = None,
            tags: Optional[List[str]] = None, source: str = "manuelle") -> Tache:
        """Ajoute une tâche."""
        tache = Tache(
            titre=titre.strip(),
            description=description,
            priorite=Priorite.parse(priorite),
            echeance=echeance,
            tags=tags or [],
            source=source
        )
        self.taches.append(tache)
        self._save()
        return tache

    def get(self, task_id: str) -> Optional[Tache]:
        """Retrouve une tâche par id (préfixe accepté)."""
        for t in self.taches:
            if t.id == task_id or t.id.startswith(task_id):
                return t
        return None

    def list(self, statut: Optional[str] = None, priorite: Optional[str] = None,
             tag: Optional[str] = None) -> List[Tache]:
        """Liste les tâches avec filtres optionnels, triées par priorité puis échéance."""
        result = self.taches
        if statut:
            result = [t for t in result if t.statut.value == statut]
        if priorite:
            result = [t for t in result if t.priorite.value == priorite]
        if tag:
            result = [t for t in result if tag in t.tags]
        return sorted(result, key=lambda t: (
            _ORDRE_STATUT.get(t.statut, 9),
            _ORDRE_PRIORITE.get(t.priorite, 9),
            t.echeance or "9999-12-31"
        ))

    def update(self, task_id: str, **fields) -> Optional[Tache]:
        """Met à jour les champs d'une tâche (titre, description, priorite, echeance, tags)."""
        tache = self.get(task_id)
        if not tache:
            return None
        if "titre" in fields:
            tache.titre = fields["titre"]
        if "description" in fields:
            tache.description = fields["description"]
        if "priorite" in fields:
            tache.priorite = Priorite.parse(fields["priorite"])
        if "echeance" in fields:
            tache.echeance = fields["echeance"]
        if "tags" in fields:
            tache.tags = list(fields["tags"])
        tache.updated_at = datetime.now().isoformat(timespec="seconds")
        self._save()
        return tache

    def set_statut(self, task_id: str, statut: str) -> Optional[Tache]:
        """Change le statut d'une tâche."""
        tache = self.get(task_id)
        if not tache:
            return None
        tache.statut = Statut(statut)
        tache.updated_at = datetime.now().isoformat(timespec="seconds")
        if tache.statut == Statut.FAITE:
            tache.done_at = tache.updated_at
        else:
            tache.done_at = None
        self._save()
        return tache

    def complete(self, task_id: str) -> Optional[Tache]:
        """Marque une tâche comme faite."""
        return self.set_statut(task_id, Statut.FAITE.value)

    def delete(self, task_id: str) -> bool:
        """Supprime une tâche."""
        tache = self.get(task_id)
        if not tache:
            return False
        self.taches.remove(tache)
        self._save()
        return True

    def extract_from_text(self, texte: str) -> List[Tache]:
        """
        Extrait les tâches d'un texte brut via l'IA locale.
        Retourne les tâches créées.
        """
        prompt = f"""
        Extrais toutes les tâches ou actions à faire de ce texte.
        Pour chaque tâche, fournis :
        - "titre" : intitulé court de l'action
        - "priorite" : "haute", "moyenne" ou "basse"
        - "echeance" : date au format AAAA-MM-JJ si mentionnée, sinon null
        - "tags" : liste de mots-clés pertinents

        Retourne UNIQUEMENT un tableau JSON d'objets, sans aucun texte autour.

        Texte :
        {texte[:4000]}
        """
        response, source = ia_manager.generate(prompt, temperature=0.2)
        if not response:
            return []

        try:
            match = re.search(r"\[.*\]", response, re.DOTALL)
            items = json.loads(match.group() if match else response)
        except (json.JSONDecodeError, AttributeError):
            logger.warning("Extraction de tâches : JSON illisible (source=%s)", source)
            return []

        creees = []
        for item in items:
            if not isinstance(item, dict) or not item.get("titre"):
                continue
            creees.append(self.add(
                titre=str(item["titre"]),
                priorite=str(item.get("priorite") or "moyenne"),
                echeance=item.get("echeance"),
                tags=[str(t) for t in (item.get("tags") or [])],
                source="extraction"
            ))
        return creees

    def export_markdown(self, path) -> Path:
        """Exporte les tâches en Markdown (cases à cocher)."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        lignes = [
            f"# Tâches - export du {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            ""
        ]
        en_cours = self.list(statut=Statut.A_FAIRE.value) + self.list(statut=Statut.EN_COURS.value)
        for t in en_cours:
            case = "x" if t.statut == Statut.EN_COURS else " "
            ligne = f"- [{case}] **{t.titre}** (priorité: {t.priorite.value}, id: {t.id})"
            if t.echeance:
                ligne += f" — échéance: {t.echeance}"
            if t.tags:
                ligne += f" — tags: {', '.join(t.tags)}"
            lignes.append(ligne)
            if t.description:
                lignes.append(f"  - {t.description}")
        lignes.append("")
        lignes.append("## Terminées")
        lignes.append("")
        for t in self.list(statut=Statut.FAITE.value):
            lignes.append(f"- [x] ~~{t.titre}~~ (id: {t.id})")
        path.write_text("\n".join(lignes) + "\n", encoding="utf-8")
        return path

    def stats(self) -> Dict[str, Any]:
        """Statistiques sur les tâches."""
        return {
            "total": len(self.taches),
            "a_faire": len(self.list(statut=Statut.A_FAIRE.value)),
            "en_cours": len(self.list(statut=Statut.EN_COURS.value)),
            "faites": len(self.list(statut=Statut.FAITE.value)),
            "annulees": len(self.list(statut=Statut.ANNULEE.value)),
            "db_path": str(self.db_path)
        }


task_manager = TaskManager()
