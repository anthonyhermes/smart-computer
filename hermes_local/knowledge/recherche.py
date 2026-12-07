"""
Recherche globale unifiée (Hermes Local).

Une seule requête interroge toutes les sources locales :
    - base de connaissances (RAG, collection hermes_kb)
    - mémoire long terme
    - tâches, notes (pro + privé), agenda, contacts, projets

Retourne une liste triée : {"source", "score", "text", "ref"}.

Compatibilité : Python 3.12+
"""

import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)


def _tokens(texte: str) -> set:
    return {t for t in re.findall(r"\w+", (texte or "").lower()) if len(t) > 2}


def _stems(texte: str) -> set:
    """Racines de 5 caractères pour tolérer pluriels/accords (réponse/réponses)."""
    return {t[:5] for t in _tokens(texte)}


def score_mots_cles(query: str, texte: str) -> float:
    """Score de chevauchement de mots-clés (0..1) sur les racines."""
    q = _stems(query)
    if not q:
        return 0.0
    t = _stems(texte)
    return len(q & t) / len(q)


# Poids par défaut du reranking local (lot8b) :
# score combiné = alpha * score vectoriel normalisé + beta * score lexical.
RERANK_ALPHA = 0.6
RERANK_BETA = 0.4


def rerank_local(query: str, candidats: List[Dict[str, Any]], top_k: int = 5,
                 alpha: float = RERANK_ALPHA, beta: float = RERANK_BETA) -> List[Dict[str, Any]]:
    """Reranking local, déterministe et hors-ligne d'un pool de candidats (lot8b / C14).

    Pour chaque candidat, score combiné :
        score_rerank = alpha * (score / max(scores du pool)) + beta * score_mots_cles(query, texte)

    Le score d'entrée (vectoriel, ou fusion hybride) est normalisé par le maximum
    du pool, les scores négatifs étant ramenés à 0 ; le score lexical
    (score_mots_cles) est déjà borné dans [0, 1]. Si alpha + beta != 1, les poids
    sont renormalisés. Aucune dépendance externe : pas de cross-encoder, pas de
    réseau, pas de modèle.

    Tri stable par score_rerank décroissant (à égalité, l'ordre d'entrée est
    conservé), puis troncature à top_k. Les dictionnaires d'entrée ne sont pas
    modifiés : la fonction retourne des copies enrichies de "score_rerank"
    (combiné) et "score_lexical" ; "score" reste le score brut d'entrée.
    """
    if top_k <= 0 or not candidats:
        return []
    total = float(alpha) + float(beta)
    if total <= 0:
        alpha, beta, total = RERANK_ALPHA, RERANK_BETA, RERANK_ALPHA + RERANK_BETA
    a, b = float(alpha) / total, float(beta) / total
    bruts = [max(0.0, float(c.get("score", 0.0) or 0.0)) for c in candidats]
    vmax = max(bruts) if bruts else 0.0
    classes = []
    for i, c in enumerate(candidats):
        v = bruts[i] / vmax if vmax > 0 else 0.0
        lex = score_mots_cles(query, str(c.get("text", "")))
        combine = a * v + b * lex
        r = dict(c)
        r["score_lexical"] = round(lex, 6)
        r["score_rerank"] = round(combine, 6)
        classes.append((combine, i, r))
    classes.sort(key=lambda t: (-t[0], t[1]))
    return [r for _, _, r in classes[:top_k]]


class RechercheUnifiee:
    """Recherche transversale sur toutes les sources locales."""

    def __init__(self, kb_collection: str = "hermes_kb"):
        self.kb_collection = kb_collection

    def _kb(self, query: str, top_k: int, out: List[Dict[str, Any]]) -> None:
        try:
            from hermes_local.knowledge.knowledge_base import KnowledgeBase
            kb = KnowledgeBase(collection=self.kb_collection)
            for r in kb.search(query, top_k=top_k):
                out.append({
                    "source": "kb",
                    "score": round(float(r.get("score", 0.0)), 4),
                    "text": r.get("text", ""),
                    "ref": r.get("source", "")
                })
        except Exception as e:
            logger.info("Recherche KB indisponible (%s)", e)

    def _memoire(self, query: str, top_k: int, out: List[Dict[str, Any]]) -> None:
        try:
            from hermes_local.espaces.memoire import MemoireManager
            mm = MemoireManager()
            for m in mm.recall(query, top_k=top_k):
                out.append({
                    "source": "memoire",
                    "score": m["score"],
                    "text": f"[{m['categorie']}] {m['texte']}",
                    "ref": m["id"]
                })
        except Exception as e:
            logger.info("Recherche mémoire indisponible (%s)", e)

    def _taches(self, query: str, out: List[Dict[str, Any]]) -> None:
        try:
            from hermes_local.espaces.taches import TaskManager
            tm = TaskManager()
            for t in tm.list():
                s = score_mots_cles(query, f"{t.titre} {t.description} {' '.join(t.tags)}")
                if s > 0:
                    out.append({
                        "source": "taches",
                        "score": round(s, 4),
                        "text": f"{t.titre} ({t.statut.value}, priorité {t.priorite.value})",
                        "ref": t.id
                    })
        except Exception as e:
            logger.info("Recherche tâches indisponible (%s)", e)

    def _notes(self, query: str, out: List[Dict[str, Any]]) -> None:
        for dossier in (Config.PRIVE_NOTES_DIR, Config.PRO_NOTES_DIR):
            if not dossier.exists():
                continue
            for f in dossier.rglob("*"):
                if f.suffix.lower() not in (".md", ".txt"):
                    continue
                try:
                    texte = f.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                s = score_mots_cles(query, texte[:2000])
                if s > 0:
                    out.append({
                        "source": "notes",
                        "score": round(s, 4),
                        "text": texte[:300],
                        "ref": str(f)
                    })

    def _agenda(self, query: str, out: List[Dict[str, Any]]) -> None:
        try:
            from hermes_local.espaces.agenda import AgendaManager
            am = AgendaManager()
            for ev in am.list():
                s = score_mots_cles(query, f"{ev.titre} {ev.description} {ev.lieu}")
                if s > 0:
                    out.append({
                        "source": "agenda",
                        "score": round(s, 4),
                        "text": f"{ev.titre} — {ev.debut}" + (f" ({ev.lieu})" if ev.lieu else ""),
                        "ref": ev.id
                    })
        except Exception as e:
            logger.info("Recherche agenda indisponible (%s)", e)

    def _contacts(self, query: str, out: List[Dict[str, Any]]) -> None:
        try:
            from hermes_local.espaces.contacts import ContactManager
            cm = ContactManager()
            for c in cm.search(query):
                out.append({
                    "source": "contacts",
                    "score": round(c.pop("_score", 1.0), 4),
                    "text": f"{c['prenom']} {c['nom']} — {c.get('societe', '')} {c.get('email', '')}",
                    "ref": c["id"]
                })
        except Exception as e:
            logger.info("Recherche contacts indisponible (%s)", e)

    def _projets(self, query: str, out: List[Dict[str, Any]]) -> None:
        try:
            from hermes_local.espaces.projets import ProjectManager
            pm = ProjectManager()
            for p in pm.list():
                s = score_mots_cles(query, f"{p.nom} {p.description} {' '.join(p.tags)}")
                if s > 0:
                    out.append({
                        "source": "projets",
                        "score": round(s, 4),
                        "text": f"{p.nom} ({p.statut}) — {p.description[:200]}",
                        "ref": p.id
                    })
        except Exception as e:
            logger.info("Recherche projets indisponible (%s)", e)

    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Recherche sur toutes les sources, triée par score décroissant."""
        out: List[Dict[str, Any]] = []
        self._kb(query, top_k, out)
        self._memoire(query, top_k, out)
        self._taches(query, out)
        self._notes(query, out)
        self._agenda(query, out)
        self._contacts(query, out)
        self._projets(query, out)
        out.sort(key=lambda r: -r["score"])
        return out[:top_k]


def search_all(query: str, top_k: int = 10, kb_collection: str = "hermes_kb") -> List[Dict[str, Any]]:
    """Fonction raccourci."""
    return RechercheUnifiee(kb_collection=kb_collection).search(query, top_k=top_k)
