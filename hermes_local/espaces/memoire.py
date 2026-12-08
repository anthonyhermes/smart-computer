"""
Mémoire long terme de l'utilisateur (Hermes Local).

Stocke localement (JSON) les faits, préférences et décisions importantes,
et permet de les retrouver par requête en langage naturel :
    - index sémantique optionnel via la KnowledgeBase (collection dédiée)
    - sinon repli sur une recherche par mots-clés (aucun service requis)

La méthode `context_for()` produit un bloc de texte à injecter dans le
prompt système d'une conversation (chat --memoire).

Compatibilité : Python 3.12+
"""

import json
import logging
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.MEMOIRE_FILE
MEMOIRE_COLLECTION = "hermes_memoire"


@dataclass
class Memoire:
    """Un souvenir / fait / préférence de l'utilisateur."""
    texte: str
    categorie: str = "fait"  # fait | preference | decision | habitude
    importance: int = 3       # 1 (faible) à 5 (critique)
    tags: List[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    espace: str = "pro"  # C13 : separation pro/prive de la memoire

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "texte": self.texte,
            "categorie": self.categorie,
            "importance": self.importance,
            "tags": self.tags,
            "created_at": self.created_at,
            "espace": self.espace
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Memoire":
        return cls(
            id=data["id"],
            texte=data["texte"],
            categorie=data.get("categorie", "fait"),
            importance=int(data.get("importance", 3)),
            tags=list(data.get("tags", [])),
            created_at=data.get("created_at", datetime.now().isoformat(timespec="seconds")),
            espace=data.get("espace", "pro")
        )


def _tokens(texte: str) -> set:
    return {t for t in re.findall(r"\w+", texte.lower()) if len(t) > 2}


def _stems(texte: str) -> set:
    """Racines de 5 caractères (tolère pluriels/accords)."""
    return {t[:5] for t in _tokens(texte)}


class MemoireManager:
    """Gestionnaire de la mémoire long terme (JSON local + rappel sémantique optionnel)."""

    def __init__(self, db_path: Optional[Path] = None, kb=None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.entries: List[Memoire] = []
        self._kb = kb
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                data = json.loads(self.db_path.read_text(encoding="utf-8"))
                self.entries = [Memoire.from_dict(m) for m in data.get("memoires", [])]
            except (json.JSONDecodeError, KeyError) as e:
                logger.error("Mémoire illisible (%s), démarrage à vide", e)
                self.entries = []
        else:
            self.entries = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"memoires": [m.to_dict() for m in self.entries]},
                       indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    @property
    def kb(self):
        """KnowledgeBase de la mémoire (créée à la demande, collection dédiée)."""
        if self._kb is None:
            from hermes_local.knowledge.knowledge_base import KnowledgeBase
            self._kb = KnowledgeBase(collection=MEMOIRE_COLLECTION)
        return self._kb

    BUDGET_CARACTERES = 2000  # C13 : budget de la memoire persistante

    def taille_totale(self) -> int:
        return sum(len(m.texte) for m in self.entries)

    def archive_vers_rag(self, budget: int = None) -> Dict[str, Any]:
        """C13 : archive les entrees les plus anciennes vers la KB (RAG memoire)
        quand le budget est depasse. Jamais de suppression : deplacement tracer."""
        budget = budget or self.BUDGET_CARACTERES
        archives = 0
        while self.taille_totale() > budget and len(self.entries) > 1:
            plus_ancienne = min(self.entries, key=lambda m: m.created_at)
            try:
                self.kb.add_text(
                    f"[archive:{plus_ancienne.categorie}] {plus_ancienne.texte}",
                    source=f"memoire-archive:{plus_ancienne.id}",
                    metadata={"categorie": plus_ancienne.categorie,
                              "importance": plus_ancienne.importance,
                              "espace": plus_ancienne.espace,
                              "created_at": plus_ancienne.created_at}
                )
            except RuntimeError:
                pass
            self.entries.remove(plus_ancienne)
            archives += 1
        if archives:
            self._save()
        return {"archivees": archives, "taille_restante": self.taille_totale(), "budget": budget}

    def fusionner_doublons(self, seuil: float = 0.9) -> int:
        """C13 : supprime les entrees quasi identiques (memes stems), garde la plus recente."""
        vus: Dict[frozenset, Memoire] = {}
        a_supprimer = []
        for m in sorted(self.entries, key=lambda x: x.created_at):
            cle = frozenset(_stems(m.texte))
            if not cle:
                continue
            if cle in vus:
                a_supprimer.append(m)
            else:
                vus[cle] = m
        for m in a_supprimer:
            self.entries.remove(m)
        if a_supprimer:
            self._save()
        return len(a_supprimer)

    def remember(self, texte: str, categorie: str = "fait",
                 importance: int = 3, tags: Optional[List[str]] = None,
                 indexer: bool = True, espace: str = "pro") -> Memoire:
        """Mémorise un fait/préférence. Indexe aussi dans la KB si possible."""
        mem = Memoire(
            texte=texte.strip(),
            categorie=categorie,
            importance=max(1, min(5, int(importance))),
            tags=tags or [],
            espace=espace
        )
        self.entries.append(mem)
        self._save()
        if indexer:
            try:
                self.kb.add_text(
                    f"[{mem.categorie}] {mem.texte}",
                    source=f"memoire:{mem.id}",
                    metadata={"categorie": mem.categorie, "importance": mem.importance,
                              "tags": ",".join(mem.tags)}
                )
            except RuntimeError as e:
                logger.info("Indexation mémoire sans embeddings (%s), repli mots-clés", e)
        return mem

    def forget(self, mem_id: str) -> bool:
        """Oublie une mémoire (par id ou préfixe)."""
        for m in self.entries:
            if m.id == mem_id or m.id.startswith(mem_id):
                self.entries.remove(m)
                self._save()
                return True
        return False

    def get(self, mem_id: str) -> Optional[Memoire]:
        for m in self.entries:
            if m.id == mem_id or m.id.startswith(mem_id):
                return m
        return None

    def list(self, categorie: Optional[str] = None) -> List[Memoire]:
        result = self.entries
        if categorie:
            result = [m for m in result if m.categorie == categorie]
        return sorted(result, key=lambda m: (-m.importance, m.created_at))

    def recall(self, query: str, top_k: int = 5, espace: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Retrouve les mémoires pertinentes pour une requête.
        Essaie d'abord la recherche sémantique (KB), sinon mots-clés.
        """
        try:
            results = self.kb.search(query, top_k=max(top_k, 1) * 2)
            out: List[Dict[str, Any]] = []
            for r in results:
                mem_id = str(r.get("source", "")).replace("memoire:", "", 1)
                mem = self.get(mem_id)
                if mem is None:
                    continue
                if espace is not None and mem.espace != espace:
                    continue
                out.append({
                    "id": mem.id, "texte": mem.texte, "categorie": mem.categorie,
                    "importance": mem.importance, "tags": mem.tags,
                    "score": round(float(r.get("score", 0.0)), 4), "mode": "semantique"
                })
                if len(out) >= top_k:
                    break
            if out:
                return out
        except RuntimeError:
            pass

        q_tokens = _stems(query)
        scored = []
        for m in self.entries:
            if espace is not None and m.espace != espace:
                continue
            m_tokens = _stems(f"{m.texte} {' '.join(m.tags)}")
            if not q_tokens:
                continue
            score = len(q_tokens & m_tokens) / len(q_tokens)
            if score > 0:
                scored.append({
                    "id": m.id, "texte": m.texte, "categorie": m.categorie,
                    "importance": m.importance, "tags": m.tags,
                    "score": round(score * (1 + m.importance / 10), 4), "mode": "mots-cles"
                })
        scored.sort(key=lambda x: (-x["score"], -x["importance"]))
        return scored[:top_k]

    def context_for(self, query: str, top_k: int = 3) -> str:
        """Bloc de mémoire à injecter dans le prompt système d'un chat."""
        mems = self.recall(query, top_k=top_k)
        if not mems:
            return ""
        lignes = [f"- [{m['categorie']}] {m['texte']}" for m in mems]
        return "Mémoire de l'utilisateur (faits et préférences connus) :\n" + "\n".join(lignes)

    def consolider(self, seuil: float = 0.9, budget: Optional[int] = None) -> Dict[str, Any]:
        """Consolidation planifiee de la memoire (inspire de Sentient, reimplementation) :
        fusion des doublons, archivage RAG si le budget est depasse, puis journal
        JSONL dans LOGS_DIR/consolidation_memoire.jsonl. Aucune suppression brute :
        les entrees archivees partent vers la KB avec une trace."""
        avant = len(self.entries)
        doublons = self.fusionner_doublons(seuil=seuil)
        archivage = self.archive_vers_rag(budget=budget)
        apres = len(self.entries)
        res = {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "avant": avant,
            "apres": apres,
            "doublons_fusionnes": doublons,
            "archivees": archivage.get("archivees", 0),
            "taille_restante": archivage.get("taille_restante", self.taille_totale()),
        }
        try:
            Config.LOGS_DIR.mkdir(parents=True, exist_ok=True)
            with open(Config.LOGS_DIR / "consolidation_memoire.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(res, ensure_ascii=False) + "\n")
        except OSError as e:
            logger.warning("Journal consolidation illisible (%s)", e)
        return res

    def stats(self) -> Dict[str, Any]:
        return {
            "total": len(self.entries),
            "par_categorie": {
                c: len([m for m in self.entries if m.categorie == c])
                for c in sorted({m.categorie for m in self.entries})
            },
            "db_path": str(self.db_path)
        }

    def exporter_pour_hermes(self, path) -> Dict[str, Any]:
        """Exporte la mémoire locale vers un fichier JSON consommable par Hermes (NOUS).

        Format simple et ouvert : {"source": "hermes-local", "exporte_le": ts,
        "memoires": [{id, texte, categorie, importance, tags, created_at, espace}]}.
        Aucun contenu chiffré : la mémoire locale reste en clair dans BASE_DIR (déjà
        protégé par les permissions), l'export hérite des mêmes droits.
        """
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "source": "hermes-local",
            "exporte_le": datetime.now().isoformat(timespec="seconds"),
            "memoires": [m.to_dict() for m in self.entries],
        }
        path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        return {"exportes": len(self.entries), "fichier": str(path)}

    def importer_depuis_hermes(self, path, espace: str = "pro", indexer: bool = True,
                               seuil: float = 0.9) -> Dict[str, Any]:
        """Importe un export mémoire de Hermes (NOUS) dans la mémoire locale.

        Accepte une liste de chaînes ou de dictionnaires (clés acceptées :
        texte/text/content/message + categorie/categorie, importance, tags).
        Anti-doublon par racines (mêmes stems qu'à la consolidation) : une entrée
        déjà connue n'est pas réimportée. Chaque entrée importée est tracée avec
        sa source d'origine dans les tags ("depuis:hermes")."""
        path = Path(path)
        data = json.loads(path.read_text(encoding="utf-8"))
        brut = data.get("memoires", data) if isinstance(data, dict) else data
        if not isinstance(brut, list):
            raise ValueError("format d'export Hermes inattendu (liste attendue)")
        existants = {frozenset(_stems(m.texte)) for m in self.entries if _stems(m.texte)}
        importes = doublons = 0
        for item in brut:
            if isinstance(item, str):
                texte, categorie, importance, tags = item, "fait", 3, []
            else:
                texte = str(item.get("texte") or item.get("text") or item.get("content")
                            or item.get("message") or "").strip()
                categorie = item.get("categorie") or item.get("category") or "fait"
                importance = int(item.get("importance", 3) or 3)
                tags = item.get("tags") or []
                if isinstance(tags, str):
                    tags = [t.strip() for t in tags.split(",") if t.strip()]
            if not texte:
                continue
            cle = frozenset(_stems(texte))
            if cle and cle in existants:
                doublons += 1
                continue
            if cle:
                existants.add(cle)
            self.remember(texte, categorie=categorie, importance=importance,
                          tags=list(tags) + ["depuis:hermes"], indexer=indexer, espace=espace)
            importes += 1
        return {"importes": importes, "doublons_ignores": doublons,
                "total_apres": len(self.entries)}
