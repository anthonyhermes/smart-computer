"""
Import depuis d'autres outils (Hermes Local).

Migrations 100 % locales, sans API :
    - Obsidian / Notion (export Markdown) : copie les .md/.txt vers les notes
    - Todoist (export JSON ou CSV) : tâches -> TaskManager
    - CSV générique de tâches : titre;echeance;priorite;tags

Compatibilité : Python 3.12+
"""

import csv
import json
import logging
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)


def import_markdown(dossier, dest: Optional[Path] = None) -> int:
    """Copie les .md/.txt d'un dossier (export Obsidian/Notion) vers les notes privées."""
    dossier = Path(dossier)
    if not dossier.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {dossier}")
    dest = Path(dest or Config.PRIVE_NOTES_DIR)
    dest.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(dossier.rglob("*")):
        if f.is_file() and f.suffix.lower() in (".md", ".txt"):
            shutil.copy2(f, dest / f.name)
            n += 1
    return n


def import_todoist_json(path, task_manager=None) -> List[Any]:
    """Importe un export JSON Todoist (items: content, due.date, priority, checked)."""
    from hermes_local.espaces.taches import TaskManager
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    tm = task_manager or TaskManager()
    items = data.get("items") if isinstance(data, dict) else data
    if not isinstance(items, list):
        # certains exports imbriquent par projet
        items = [i for p in (data.get("projects", []) if isinstance(data, dict) else [])
                 for i in p.get("items", [])] or items
    creees = []
    for item in items:
        if not isinstance(item, dict):
            continue
        contenu = item.get("content") or item.get("text") or ""
        if not contenu:
            continue
        due = item.get("due") or {}
        echeance = due.get("date") if isinstance(due, dict) else None
        priorite = {1: "basse", 2: "moyenne", 3: "moyenne", 4: "haute"}.get(
            item.get("priority", 1), "moyenne")
        creees.append(tm.add(
            titre=str(contenu), priorite=priorite, echeance=echeance,
            tags=["todoist"], source="import_todoist"
        ))
    return creees


def import_csv_taches(path, sep: str = ";", task_manager=None) -> List[Any]:
    """Importe un CSV de tâches : titre;echeance;priorite;tags."""
    from hermes_local.espaces.taches import TaskManager
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {path}")
    tm = task_manager or TaskManager()
    creees = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f, delimiter=sep):
            if not row or not row[0].strip() or row[0].strip().lower() == "titre":
                continue
            tags = [t.strip() for t in row[3].split(",")] if len(row) > 3 and row[3].strip() else []
            creees.append(tm.add(
                titre=row[0].strip(),
                echeance=row[1].strip() if len(row) > 1 and row[1].strip() else None,
                priorite=row[2].strip() if len(row) > 2 and row[2].strip() else "moyenne",
                tags=tags, source="import_csv"
            ))
    return creees
