"""
Sessions de conversation persistantes (Hermes Local).

Chaque session est un fichier JSON dans Config.SESSIONS_DIR :
    {"id", "name", "created_at", "messages": [{"role", "content", "ts"}, ...]}

Utilisé par `cli.py chat --session <id>` pour reprendre une conversation,
avec historique rejoué dans le contexte du modèle local.

Compatibilité : Python 3.12+
"""

import json
import logging
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_DIR = Config.SESSIONS_DIR
ROLES_VALIDE = {"system", "user", "assistant"}


class SessionError(Exception):
    """Erreur de session (introuvable, etc.)."""


class SessionManager:
    """Gestionnaire de sessions de chat persistées en local."""

    def __init__(self, sessions_dir: Optional[Path] = None):
        self.dir = Path(sessions_dir or DEFAULT_DIR)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _path(self, session_id: str) -> Path:
        if "/" in session_id or ".." in session_id:
            raise SessionError(f"Identifiant de session invalide : {session_id!r}")
        return self.dir / f"{session_id}.json"

    def create(self, name: str = "") -> Dict[str, Any]:
        """Crée une nouvelle session vide."""
        session = {
            "id": uuid.uuid4().hex[:8],
            "name": name,
            "created_at": datetime.now().isoformat(timespec="seconds"),
            "messages": []
        }
        self._path(session["id"]).write_text(
            json.dumps(session, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return session

    def get(self, session_id: str) -> Dict[str, Any]:
        """Charge une session par id (préfixe accepté)."""
        path = self._resolve(session_id)
        if path is None:
            raise SessionError(f"Session introuvable : {session_id}")
        return json.loads(path.read_text(encoding="utf-8"))

    def _resolve(self, session_id: str) -> Optional[Path]:
        direct = self._path(session_id)
        if direct.exists():
            return direct
        for f in self.dir.glob(f"{session_id}*.json"):
            return f
        return None

    def append(self, session_id: str, role: str, content: str) -> Dict[str, Any]:
        """Ajoute un message à une session (rôle system/user/assistant)."""
        if role not in ROLES_VALIDE:
            raise SessionError(f"Rôle invalide : {role}")
        session = self.get(session_id)
        session["messages"].append({
            "role": role,
            "content": content,
            "ts": datetime.now().isoformat(timespec="seconds")
        })
        self._path(session["id"]).write_text(
            json.dumps(session, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return session

    def messages(self, session_id: str,
                 roles: Optional[List[str]] = None) -> List[Dict[str, str]]:
        """Retourne les messages (role/content) d'une session, filtre de rôles optionnel."""
        session = self.get(session_id)
        msgs = session.get("messages", [])
        if roles:
            msgs = [m for m in msgs if m.get("role") in roles]
        return [{"role": m["role"], "content": m["content"]} for m in msgs]

    def to_markdown(self, session_id: str) -> str:
        """Exporte une session en Markdown (titre + messages horodatés)."""
        s = self.get(session_id)
        lignes = [f"# Session {s.get('id', '?')} — {s.get('name') or '(sans nom)'}", "",
                  f"Créée le {s.get('created_at', '')}", ""]
        for m in s.get("messages", []):
            ts = f" — {m['ts']}" if m.get("ts") else ""
            lignes.append(f"## {m.get('role', '?')}{ts}")
            lignes.append("")
            lignes.append(m.get("content", ""))
            lignes.append("")
        return "\n".join(lignes)

    def list(self) -> List[Dict[str, Any]]:
        """Liste les sessions (id, name, nb messages, création), plus récentes d'abord."""
        out = []
        for f in sorted(self.dir.glob("*.json")):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                out.append({
                    "id": data.get("id", f.stem),
                    "name": data.get("name", ""),
                    "created_at": data.get("created_at", ""),
                    "messages": len(data.get("messages", []))
                })
            except (json.JSONDecodeError, OSError):
                continue
        return sorted(out, key=lambda s: s.get("created_at", ""), reverse=True)

    def rename(self, session_id: str, name: str) -> Dict[str, Any]:
        session = self.get(session_id)
        session["name"] = name
        self._path(session["id"]).write_text(
            json.dumps(session, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return session

    def delete(self, session_id: str) -> bool:
        path = self._resolve(session_id)
        if path is None:
            return False
        path.unlink()
        return True

    def stats(self) -> Dict[str, Any]:
        sessions = self.list()
        total_msgs = sum(s["messages"] for s in sessions)
        return {"sessions": len(sessions), "messages": total_msgs, "dir": str(self.dir)}
