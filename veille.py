"""
Veille locale : flux RSS + signets résumés (espace privé) de Hermes Local.

    - flux RSS/Atom parsés en stdlib (xml.etree), sans dépendance
    - signets stockés en JSON (Config.VEILLE_FILE) avec résumé IA local
      de la page (via web.fetch_url)
    - ingest_kb() pousse les signets dans la base de connaissances
      (collection 'hermes_veille') pour les retrouver en RAG

Le réseau n'est utilisé que si l'utilisateur appelle explicitement
fetch_flux / ajouter_signet (jamais en arrière-plan).

Compatibilité : Python 3.12+
"""

import json
import logging
import re
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from config import Config
from ia_local import ia_manager

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.VEILLE_FILE
VEILLE_COLLECTION = "hermes_veille"


def _nettoyer_html(html: str) -> str:
    return re.sub(r"<[^>]+>", " ", html or "")


def fetch_flux(url: str, max_items: int = 10) -> List[Dict[str, str]]:
    """Récupère et parse un flux RSS/Atom. Retourne [{titre, lien, date, resume}].

    Garde-fou : en mode local-only (HERMES_LOCAL_ONLY=1), refuse tout appel réseau.
    """
    if Config.LOCAL_ONLY:
        raise ValueError("mode local-only (HERMES_LOCAL_ONLY=1) : aucun appel réseau autorisé")
    import requests
    r = requests.get(url, timeout=20, headers={"User-Agent": "HermesLocal/1.0"})
    r.raise_for_status()
    root = ET.fromstring(r.content)
    items: List[Dict[str, str]] = []
    for item in root.iter("item"):
        items.append({
            "titre": (item.findtext("title") or "").strip(),
            "lien": (item.findtext("link") or "").strip(),
            "date": (item.findtext("pubDate") or item.findtext("published") or "").strip(),
            "resume": _nettoyer_html(item.findtext("description") or "")[:500].strip()
        })
        if len(items) >= max_items:
            break
    if not items:  # Atom
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns):
            lien = ""
            for link in entry.findall("a:link", ns):
                if link.get("href"):
                    lien = link.get("href")
                    break
            items.append({
                "titre": (entry.findtext("a:title", "", ns)).strip(),
                "lien": lien,
                "date": (entry.findtext("a:published", "", ns) or entry.findtext("a:updated", "", ns)).strip(),
                "resume": _nettoyer_html(entry.findtext("a:summary", "", ns))[:500].strip()
            })
            if len(items) >= max_items:
                break
    return items


class Veille:
    """Signets résumés en JSON local."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.signets: List[Dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                self.signets = json.loads(self.db_path.read_text(encoding="utf-8")).get("signets", [])
            except json.JSONDecodeError as e:
                logger.error("Signets illisibles (%s), démarrage à vide", e)
                self.signets = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"signets": self.signets}, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def ajouter_signet(self, url: str, titre: Optional[str] = None,
                       tags: Optional[List[str]] = None, resumer: bool = True) -> Dict[str, Any]:
        """Ajoute un signet ; récupère et résume la page si resumer=True."""
        from web import fetch_url
        texte, source = "", "indisponible"
        resume = ""
        if resumer:
            try:
                texte = fetch_url(url, max_bytes=500_000)
                source = "fetch"
                if texte.strip():
                    resume, _ = ia_manager.generate(
                        "Résume cet article en 3 phrases en français :\n\n" + texte[:4000],
                        temperature=0.2
                    )
            except Exception as e:
                logger.info("Résumé du signet indisponible (%s)", e)
        signet = {
            "id": uuid.uuid4().hex[:8],
            "url": url,
            "titre": titre or url,
            "resume": resume or "",
            "source": source,
            "tags": tags or [],
            "date": datetime.now().isoformat(timespec="seconds")
        }
        self.signets.append(signet)
        self._save()
        if texte.strip():
            self._dernier_texte = texte
        return signet

    def list(self, tag: Optional[str] = None) -> List[Dict[str, Any]]:
        res = self.signets
        if tag:
            res = [s for s in res if tag in s.get("tags", [])]
        return sorted(res, key=lambda s: s.get("date", ""), reverse=True)

    def get(self, signet_id: str) -> Optional[Dict[str, Any]]:
        for s in self.signets:
            if s["id"] == signet_id or s["id"].startswith(signet_id):
                return s
        return None

    def supprimer(self, signet_id: str) -> bool:
        s = self.get(signet_id)
        if not s:
            return False
        self.signets.remove(s)
        self._save()
        return True

    def ingest_kb(self, collection: str = VEILLE_COLLECTION) -> int:
        """Pousse les signets (titre + résumé + url) dans la base de connaissances."""
        from knowledge_base import KnowledgeBase
        kb = KnowledgeBase(collection=collection)
        n = 0
        for s in self.signets:
            texte = f"{s['titre']}\n{s['url']}\n{s.get('resume', '')}"
            if texte.strip():
                kb.add_text(texte, source=f"signet:{s['id']}", metadata={"url": s["url"]})
                n += 1
        return n

    def stats(self) -> Dict[str, Any]:
        return {"total": len(self.signets), "db_path": str(self.db_path)}
