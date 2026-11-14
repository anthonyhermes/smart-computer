"""
Gestion de contacts (CRM léger, espace pro) de Hermes Local.

Contacts stockés en JSON (Config.CONTACTS_FILE) :
    - CRUD, recherche par mots-clés (nom, société, email, tags, notes)
    - lien vers des projets (ids)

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
from hermes_local.knowledge.recherche import score_mots_cles

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.CONTACTS_FILE


@dataclass
class Contact:
    nom: str
    prenom: str = ""
    email: str = ""
    telephone: str = ""
    societe: str = ""
    fonction: str = ""
    notes: str = ""
    tags: List[str] = field(default_factory=list)
    projets: List[str] = field(default_factory=list)  # ids de projets
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id, "nom": self.nom, "prenom": self.prenom, "email": self.email,
            "telephone": self.telephone, "societe": self.societe, "fonction": self.fonction,
            "notes": self.notes, "tags": self.tags, "projets": self.projets,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Contact":
        return cls(
            id=data["id"], nom=data["nom"], prenom=data.get("prenom", ""),
            email=data.get("email", ""), telephone=data.get("telephone", ""),
            societe=data.get("societe", ""), fonction=data.get("fonction", ""),
            notes=data.get("notes", ""), tags=list(data.get("tags", [])),
            projets=list(data.get("projets", [])),
            created_at=data.get("created_at", datetime.now().isoformat(timespec="seconds"))
        )


class ContactManager:
    """Gestionnaire de contacts en JSON local."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.contacts: List[Contact] = []
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                data = json.loads(self.db_path.read_text(encoding="utf-8"))
                self.contacts = [Contact.from_dict(c) for c in data.get("contacts", [])]
            except (json.JSONDecodeError, KeyError) as e:
                logger.error("Contacts illisibles (%s), démarrage à vide", e)
                self.contacts = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"contacts": [c.to_dict() for c in self.contacts]},
                       indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def add(self, nom: str, prenom: str = "", email: str = "", telephone: str = "",
            societe: str = "", fonction: str = "", notes: str = "",
            tags: Optional[List[str]] = None, projets: Optional[List[str]] = None) -> Contact:
        c = Contact(nom=nom.strip(), prenom=prenom, email=email, telephone=telephone,
                    societe=societe, fonction=fonction, notes=notes,
                    tags=tags or [], projets=projets or [])
        self.contacts.append(c)
        self._save()
        return c

    def get(self, contact_id: str) -> Optional[Contact]:
        for c in self.contacts:
            if c.id == contact_id or c.id.startswith(contact_id):
                return c
        return None

    def list(self, tag: Optional[str] = None, societe: Optional[str] = None) -> List[Contact]:
        res = self.contacts
        if tag:
            res = [c for c in res if tag in c.tags]
        if societe:
            res = [c for c in res if societe.lower() in c.societe.lower()]
        return sorted(res, key=lambda c: (c.societe, c.nom))

    def update(self, contact_id: str, **fields) -> Optional[Contact]:
        c = self.get(contact_id)
        if not c:
            return None
        for cle in ("nom", "prenom", "email", "telephone", "societe", "fonction", "notes"):
            if cle in fields:
                setattr(c, cle, fields[cle])
        if "tags" in fields:
            c.tags = list(fields["tags"])
        if "projets" in fields:
            c.projets = list(fields["projets"])
        self._save()
        return c

    def delete(self, contact_id: str) -> bool:
        c = self.get(contact_id)
        if not c:
            return False
        self.contacts.remove(c)
        self._save()
        return True

    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Recherche par mots-clés, triée par pertinence."""
        scored = []
        for c in self.contacts:
            texte = " ".join([c.nom, c.prenom, c.email, c.telephone, c.societe,
                              c.fonction, c.notes, " ".join(c.tags)])
            s = score_mots_cles(query, texte)
            if s > 0:
                d = c.to_dict()
                d["_score"] = round(s, 4)
                scored.append(d)
        scored.sort(key=lambda d: -d["_score"])
        return scored[:top_k]

    def stats(self) -> Dict[str, Any]:
        return {
            "total": len(self.contacts),
            "societes": len({c.societe for c in self.contacts if c.societe}),
            "db_path": str(self.db_path)
        }
