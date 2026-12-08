"""
Gestion du contexte conversationnel de travail (Hermes Local).

Inspiré de Letta (réimplémentation MIT-safe) : séparation entre
- **mémoire de travail** : les messages récents de la conversation, soumis à un
  budget de caractères (Config.CONTEXTE_BUDGET_CAR, env HERMES_CONTEXTE_BUDGET) ;
- **mémoire archivée** : les messages sortis du budget, JAMAIS supprimés sans
  trace — écrits dans un journal JSONL et indexés dans la KB (collection
  dédiée) quand les embeddings locaux sont disponibles.

Quand le budget est dépassé, `compacter()` archive les messages les plus
anciens (fenêtre glissante depuis la fin) et met à jour un résumé local
(généré par le modèle local si disponible, sinon simple marqueur). Le bloc
`prompt_context()` produit le texte à injecter dans le prompt système :
résumé des échanges archivés + messages actifs.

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

DEFAULT_FILE = Config.CONTEXTE_FILE
DEFAULT_ARCHIVE = Config.CONTEXTE_ARCHIVE_FILE
CONTEXTE_COLLECTION = "hermes_contexte"
ROLES_VALIDE = ("system", "user", "assistant")


@dataclass
class MessageContexte:
    """Un message du contexte de travail."""
    role: str
    contenu: str
    ts: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])

    def to_dict(self) -> Dict[str, Any]:
        return {"id": self.id, "role": self.role, "contenu": self.contenu, "ts": self.ts}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageContexte":
        return cls(
            id=data.get("id", uuid.uuid4().hex[:8]),
            role=data.get("role", "user"),
            contenu=data.get("contenu", ""),
            ts=data.get("ts", datetime.now().isoformat(timespec="seconds")),
        )


class GestionnaireContexte:
    """Contexte conversationnel local : budget, compaction, archivage tracé."""

    def __init__(self, db_path: Optional[Path] = None, archive_path: Optional[Path] = None,
                 budget: Optional[int] = None, kb=None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.archive_path = Path(archive_path or DEFAULT_ARCHIVE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.budget = int(budget or Config.CONTEXTE_BUDGET_CAR)
        self._kb = kb
        self.messages: List[MessageContexte] = []
        self.resume: str = ""
        self.archives_total: int = 0
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                data = json.loads(self.db_path.read_text(encoding="utf-8"))
                self.messages = [MessageContexte.from_dict(m) for m in data.get("messages", [])]
                self.resume = data.get("resume", "")
                self.archives_total = int(data.get("archives_total", 0))
            except (json.JSONDecodeError, KeyError) as e:
                logger.error("Contexte illisible (%s), démarrage à vide", e)
                self.messages, self.resume, self.archives_total = [], "", 0
        if self.archive_path.exists():
            try:
                self.archives_total = max(
                    self.archives_total,
                    sum(1 for _ in self.archive_path.open(encoding="utf-8"))
                )
            except OSError:
                pass

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({
                "resume": self.resume,
                "archives_total": self.archives_total,
                "budget": self.budget,
                "messages": [m.to_dict() for m in self.messages],
            }, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    @property
    def kb(self):
        """KnowledgeBase d'archivage du contexte (créée à la demande)."""
        if self._kb is None:
            from hermes_local.knowledge.knowledge_base import KnowledgeBase
            self._kb = KnowledgeBase(collection=CONTEXTE_COLLECTION)
        return self._kb

    def taille_actuelle(self) -> int:
        return sum(len(m.contenu) for m in self.messages)

    def ajouter(self, role: str, contenu: str, compacter: bool = True) -> MessageContexte:
        """Ajoute un message au contexte de travail, puis compacte si le budget est dépassé."""
        role = role if role in ROLES_VALIDE else "user"
        msg = MessageContexte(role=role, contenu=contenu.strip())
        self.messages.append(msg)
        self._save()
        if compacter:
            self.compacter()
        return msg

    def _archiver(self, msg: MessageContexte) -> None:
        """Archive un message : journal JSONL toujours, KB si embeddings locaux dispo."""
        ligne = json.dumps({"archive": True, **msg.to_dict()}, ensure_ascii=False)
        try:
            with self.archive_path.open("a", encoding="utf-8") as f:
                f.write(ligne + "\n")
        except OSError as e:
            logger.warning("Journal d'archives illisible (%s)", e)
        try:
            self.kb.add_text(
                f"[{msg.role}] {msg.contenu}",
                source=f"contexte-archive:{msg.id}",
                metadata={"role": msg.role, "ts": msg.ts}
            )
        except RuntimeError:
            pass
        self.archives_total += 1

    def _resumer(self, archives: List[MessageContexte]) -> str:
        """Résumé local des messages archivés (modèle local) ; repli = marqueur déterministe."""
        texte = "\n".join(f"{m.role}: {m.contenu[:500]}" for m in archives)
        try:
            from hermes_local.core.ia_local import ia_manager
            resume, _source = ia_manager.generate(
                "Résume en 3 phrases maximum les échanges suivants (conversation archivée) :\n" + texte,
                system="Tu es un moteur de résumé de conversation. Réponds uniquement par le résumé.",
                temperature=0.2, max_tokens=200, use_cache=True,
            )
            if resume:
                return resume.strip()
        except Exception as e:
            logger.info("Résumé local indisponible (%s), marqueur déterministe", e)
        return f"[{len(archives)} message(s) archivé(s) — voir {self.archive_path.name}]"

    def compacter(self, avec_resume: bool = True) -> Dict[str, Any]:
        """Archive les messages les plus anciens tant que le budget est dépassé.

        Fenêtre glissante depuis la fin : les messages récents restent actifs.
        Aucun message n'est perdu sans trace (JSONL + RAG si dispo). Met à jour
        le résumé quand avec_resume=True et que des messages ont été archivés."""
        archives: List[MessageContexte] = []
        while self.taille_actuelle() > self.budget and len(self.messages) > 1:
            msg = self.messages.pop(0)
            self._archiver(msg)
            archives.append(msg)
        if archives:
            if avec_resume:
                precedent = self.resume
                nouveau = self._resumer(archives)
                self.resume = (precedent + "\n" + nouveau).strip() if precedent else nouveau
            self._save()
        return {
            "archives_cette_compaction": len(archives),
            "archives_total": self.archives_total,
            "messages_actifs": len(self.messages),
            "taille_actuelle": self.taille_actuelle(),
            "budget": self.budget,
            "resume": bool(self.resume),
        }

    def fenetre(self) -> List[MessageContexte]:
        """Messages actifs tels quels (déjà sous budget après compaction)."""
        return list(self.messages)

    def prompt_context(self) -> str:
        """Bloc à injecter dans le prompt système : résumé archivé + messages actifs."""
        parties = []
        if self.resume:
            parties.append(f"[Résumé des échanges archivés]\n{self.resume}")
        for m in self.messages:
            parties.append(f"[{m.role}] {m.contenu}")
        return "\n".join(parties)

    def vider(self) -> int:
        """Vide le contexte de travail (les archives JSONL/RAG sont conservées)."""
        n = len(self.messages)
        self.messages = []
        self.resume = ""
        self._save()
        return n

    def stats(self) -> Dict[str, Any]:
        return {
            "messages_actifs": len(self.messages),
            "taille_actuelle": self.taille_actuelle(),
            "budget": self.budget,
            "archives_total": self.archives_total,
            "resume_present": bool(self.resume),
            "db_path": str(self.db_path),
            "archive_path": str(self.archive_path),
        }
