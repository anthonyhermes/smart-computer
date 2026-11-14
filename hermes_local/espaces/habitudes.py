"""
Habitudes (habit tracker) + journal chiffré (espace privé) de Hermes Local.

Habitudes en JSON (Config.HABITUDES_FILE) : check-ins par date, streaks.
Journal : entrées quotidiennes chiffrées (.enc) dans Config.JOURNAL_DIR
via LocalCrypto — le texte clair ne touche jamais le disque en clair.

Compatibilité : Python 3.12+
"""

import json
import logging
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config
from hermes_local.securite.crypto import LocalCrypto

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.HABITUDES_FILE
DEFAULT_JOURNAL_DIR = Config.JOURNAL_DIR


@dataclass
class Habitude:
    nom: str
    frequence: str = "quotidien"  # quotidien | hebdomadaire
    objectif: str = ""             # ex: "20 min de lecture"
    checks: Dict[str, bool] = field(default_factory=dict)  # "AAAA-MM-JJ" -> ok
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id, "nom": self.nom, "frequence": self.frequence,
            "objectif": self.objectif, "checks": self.checks, "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Habitude":
        return cls(
            id=data["id"], nom=data["nom"], frequence=data.get("frequence", "quotidien"),
            objectif=data.get("objectif", ""), checks=dict(data.get("checks", {})),
            created_at=data.get("created_at", datetime.now().isoformat(timespec="seconds"))
        )


class Habitudes:
    """Suivi d'habitudes en JSON local."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.habitudes: List[Habitude] = []
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                data = json.loads(self.db_path.read_text(encoding="utf-8"))
                self.habitudes = [Habitude.from_dict(h) for h in data.get("habitudes", [])]
            except (json.JSONDecodeError, KeyError) as e:
                logger.error("Habitudes illisibles (%s), démarrage à vide", e)
                self.habitudes = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"habitudes": [h.to_dict() for h in self.habitudes]},
                       indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def add(self, nom: str, frequence: str = "quotidien", objectif: str = "") -> Habitude:
        if frequence not in ("quotidien", "hebdomadaire"):
            raise ValueError("fréquence : 'quotidien' ou 'hebdomadaire'")
        h = Habitude(nom=nom.strip(), frequence=frequence, objectif=objectif)
        self.habitudes.append(h)
        self._save()
        return h

    def get(self, hab_id: str) -> Optional[Habitude]:
        for h in self.habitudes:
            if h.id == hab_id or h.id.startswith(hab_id):
                return h
        return None

    def list(self) -> List[Habitude]:
        return sorted(self.habitudes, key=lambda h: h.created_at)

    def delete(self, hab_id: str) -> bool:
        h = self.get(hab_id)
        if not h:
            return False
        self.habitudes.remove(h)
        self._save()
        return True

    def check(self, hab_id: str, date_str: Optional[str] = None, ok: bool = True) -> Optional[Habitude]:
        """Coche une habitude pour une date (aujourd'hui par défaut)."""
        h = self.get(hab_id)
        if not h:
            return None
        h.checks[date_str or date.today().isoformat()] = bool(ok)
        self._save()
        return h

    def streak(self, hab_id: str) -> int:
        """Nombre de jours consécutifs (rétroactif depuis aujourd'hui) cochés."""
        h = self.get(hab_id)
        if not h:
            return 0
        n = 0
        jour = date.today()
        while h.checks.get(jour.isoformat()):
            n += 1
            jour -= timedelta(days=1)
        return n

    def stats(self) -> Dict[str, Any]:
        out = {"habitudes": [], "db_path": str(self.db_path)}
        for h in self.list():
            total = len(h.checks)
            ok = sum(1 for v in h.checks.values() if v)
            out["habitudes"].append({
                "id": h.id, "nom": h.nom, "frequence": h.frequence,
                "checks": total, "ok": ok,
                "taux": round(ok / total, 3) if total else 0.0,
                "streak": self.streak(h.id)
            })
        out["total"] = len(self.habitudes)
        return out


def journal_ecrire(texte: str, date_str: Optional[str] = None,
                   journal_dir: Optional[Path] = None,
                   crypto: Optional[LocalCrypto] = None) -> Path:
    """Écrit une entrée de journal chiffrée : <date>.enc dans le dossier journal."""
    date_str = date_str or date.today().isoformat()
    journal_dir = Path(journal_dir or DEFAULT_JOURNAL_DIR)
    journal_dir.mkdir(parents=True, exist_ok=True)
    clair = journal_dir / f"{date_str}.txt"
    clair.write_text(texte, encoding="utf-8")
    crypto = crypto or LocalCrypto()
    enc = crypto.encrypt_file(clair)
    clair.unlink()  # le clair est supprimé, seul le .enc reste
    return enc


def journal_lire(path, crypto: Optional[LocalCrypto] = None) -> str:
    """Déchiffre et retourne le texte d'une entrée de journal .enc."""
    from hermes_local.securite.crypto import CryptoError
    crypto = crypto or LocalCrypto()
    try:
        return crypto.decrypt_text(Path(path).read_text(encoding="ascii").strip())
    except CryptoError as e:
        raise ValueError(f"Lecture journal impossible : {e}") from e


def journal_list(journal_dir: Optional[Path] = None) -> List[str]:
    """Liste les dates des entrées de journal chiffrées disponibles."""
    journal_dir = Path(journal_dir or DEFAULT_JOURNAL_DIR)
    if not journal_dir.exists():
        return []
    return sorted(p.stem for p in journal_dir.glob("*.enc"))
