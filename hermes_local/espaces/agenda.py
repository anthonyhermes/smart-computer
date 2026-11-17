"""
Agenda local (Hermes Local) — pro et perso.

Événements stockés en JSON (Config.AGENDA_FILE) :
    - CRUD, filtres par période, prochains événements
    - export / import iCalendar (.ics, stdlib uniquement)

Compatibilité : Python 3.12+
"""

import json
import logging
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config
from hermes_local.espaces.scheduler import parse_datetime, SchedulerError

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.AGENDA_FILE


def _fmt_ics(dt: datetime) -> str:
    return dt.strftime("%Y%m%dT%H%M%S")


def _parse_ics_date(valeur: str) -> datetime:
    valeur = valeur.strip().rstrip("Z")
    for fmt in ("%Y%m%dT%H%M%S", "%Y%m%dT%H%M", "%Y%m%d"):
        try:
            return datetime.strptime(valeur, fmt)
        except ValueError:
            continue
    raise SchedulerError(f"Date ICS invalide : {valeur!r}")


def _ics_escape(texte: str) -> str:
    return texte.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


@dataclass
class Evenement:
    titre: str
    debut: str
    fin: Optional[str] = None
    description: str = ""
    lieu: str = ""
    tags: List[str] = field(default_factory=list)
    rappel_minutes: Optional[int] = None
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id, "titre": self.titre, "debut": self.debut, "fin": self.fin,
            "description": self.description, "lieu": self.lieu, "tags": self.tags,
            "rappel_minutes": self.rappel_minutes, "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Evenement":
        return cls(
            id=data["id"], titre=data["titre"], debut=data["debut"], fin=data.get("fin"),
            description=data.get("description", ""), lieu=data.get("lieu", ""),
            tags=list(data.get("tags", [])), rappel_minutes=data.get("rappel_minutes"),
            created_at=data.get("created_at", datetime.now().isoformat(timespec="seconds"))
        )


class AgendaManager:
    """Gestionnaire d'agenda en JSON local."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.evenements: List[Evenement] = []
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                data = json.loads(self.db_path.read_text(encoding="utf-8"))
                self.evenements = [Evenement.from_dict(e) for e in data.get("evenements", [])]
            except (json.JSONDecodeError, KeyError) as e:
                logger.error("Agenda illisible (%s), démarrage à vide", e)
                self.evenements = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"evenements": [e.to_dict() for e in self.evenements]},
                       indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def add(self, titre: str, debut: str, fin: Optional[str] = None,
            description: str = "", lieu: str = "", tags: Optional[List[str]] = None,
            rappel_minutes: Optional[int] = None) -> Evenement:
        parse_datetime(debut)  # validation
        if fin:
            parse_datetime(fin)
        ev = Evenement(titre=titre.strip(), debut=debut.strip(), fin=fin.strip() if fin else None,
                       description=description, lieu=lieu, tags=tags or [],
                       rappel_minutes=rappel_minutes)
        self.evenements.append(ev)
        self._save()
        return ev

    def get(self, ev_id: str) -> Optional[Evenement]:
        for e in self.evenements:
            if e.id == ev_id or e.id.startswith(ev_id):
                return e
        return None

    def update(self, ev_id: str, **fields) -> Optional[Evenement]:
        ev = self.get(ev_id)
        if not ev:
            return None
        for cle in ("titre", "debut", "fin", "description", "lieu", "rappel_minutes"):
            if cle in fields and fields[cle] is not None:
                setattr(ev, cle, fields[cle])
        if "tags" in fields:
            ev.tags = list(fields["tags"])
        if ev.debut:
            parse_datetime(ev.debut)
        if ev.fin:
            parse_datetime(ev.fin)
        self._save()
        return ev

    def delete(self, ev_id: str) -> bool:
        ev = self.get(ev_id)
        if not ev:
            return False
        self.evenements.remove(ev)
        self._save()
        return True

    def list(self, debut: Optional[str] = None, fin: Optional[str] = None,
             inclure_passes: bool = False) -> List[Evenement]:
        """Liste les événements, triés par date de début."""
        res = self.evenements
        if not inclure_passes:
            maintenant = datetime.now()
            res = [e for e in res if _safe_dt(e.debut) >= maintenant - timedelta(days=1)]
        if debut:
            d = parse_datetime(debut)
            res = [e for e in res if _safe_dt(e.debut) >= d]
        if fin:
            f = parse_datetime(fin)
            res = [e for e in res if _safe_dt(e.debut) <= f]
        return sorted(res, key=lambda e: e.debut)

    def prochains(self, jours: int = 7) -> List[Evenement]:
        """Événements dans les `jours` prochains jours."""
        maintenant = datetime.now()
        limite = maintenant + timedelta(days=jours)
        return [e for e in self.list(inclure_passes=True)
                if maintenant <= _safe_dt(e.debut) <= limite]

    def export_ics(self, path) -> Path:
        """Exporte l'agenda au format iCalendar (.ics)."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        lignes = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Hermes Local//FR", "CALSCALE:GREGORIAN"]
        for e in sorted(self.evenements, key=lambda x: x.debut):
            d = parse_datetime(e.debut)
            lignes += [
                "BEGIN:VEVENT",
                f"UID:{e.id}@hermes-local",
                f"DTSTAMP:{_fmt_ics(datetime.now())}",
                f"DTSTART:{_fmt_ics(d)}",
            ]
            if e.fin:
                lignes.append(f"DTEND:{_fmt_ics(parse_datetime(e.fin))}")
            lignes.append(f"SUMMARY:{_ics_escape(e.titre)}")
            if e.description:
                lignes.append(f"DESCRIPTION:{_ics_escape(e.description)}")
            if e.lieu:
                lignes.append(f"LOCATION:{_ics_escape(e.lieu)}")
            lignes.append("END:VEVENT")
        lignes.append("END:VCALENDAR")
        path.write_text("\r\n".join(lignes) + "\r\n", encoding="utf-8")
        return path

    def import_ics(self, path) -> int:
        """Importe un fichier .ics (événements VEVENT simples). Retourne le nb ajoutés."""
        path = Path(path)
        brut = path.read_text(encoding="utf-8")
        lignes = re.sub(r"\r\n[ \t]", "", brut).splitlines()
        events, courant = [], None
        for ligne in lignes:
            if ligne == "BEGIN:VEVENT":
                courant = {}
            elif ligne == "END:VEVENT" and courant is not None:
                events.append(courant)
                courant = None
            elif courant is not None and ":" in ligne:
                cle, valeur = ligne.split(":", 1)
                cle = cle.split(";")[0].upper()
                courant[cle] = valeur
        ajoutes = 0
        for ev in events:
            if "DTSTART" not in ev or "SUMMARY" not in ev:
                continue
            debut = _parse_ics_date(ev["DTSTART"]).strftime("%Y-%m-%d %H:%M")
            fin = _parse_ics_date(ev["DTEND"]).strftime("%Y-%m-%d %H:%M") if ev.get("DTEND") else None
            self.add(titre=ev["SUMMARY"].replace("\\,", ",").replace("\\;", ";").replace("\\n", "\n"),
                     debut=debut, fin=fin,
                     description=ev.get("DESCRIPTION", ""), lieu=ev.get("LOCATION", ""))
            ajoutes += 1
        return ajoutes

    def stats(self) -> Dict[str, Any]:
        return {
            "total": len(self.evenements),
            "a_venir": len(self.prochains(jours=365)),
            "db_path": str(self.db_path)
        }


def _safe_dt(valeur: str) -> datetime:
    try:
        return parse_datetime(valeur)
    except SchedulerError:
        return datetime.max
