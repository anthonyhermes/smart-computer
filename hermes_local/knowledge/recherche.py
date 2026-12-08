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


def rerank_cross_encoder(query: str, candidats: List[Dict[str, Any]], top_k: int = 5,
                         model: Optional[str] = None) -> List[Dict[str, Any]]:
    """Reranking par cross-encoder local (inspiré de Khoj, réimplémentation MIT-safe).

    Le score de pertinence croisée requête/document est calculé par un modèle de
    rerank servi par Ollama local (endpoint /api/rerank, modèle MODELES['rerank'],
    surchargeable via HERMES_RERANK_MODEL). Toujours local : aucun appel externe.

    Repli déterministe : si Ollama ou le modèle de rerank est indisponible, la
    fonction retombe sur rerank_local (lexical + vectoriel) et marque chaque
    résultat "rerank_mode": "lexical_fallback" ; sinon "rerank_mode":
    "cross-encoder" avec le score brut du modèle dans "score_cross".

    Tri stable par score décroissant (à égalité, ordre d'entrée conservé), puis
    troncature à top_k. Les dictionnaires d'entrée ne sont pas modifiés.
    """
    if top_k <= 0 or not candidats:
        return []
    documents = [str(c.get("text", "")) for c in candidats]
    scores = None
    try:
        from hermes_local.core.ia_local import ia_manager
        scores = ia_manager.ollama.rerank(query, documents, model=model)
    except Exception as e:
        logger.info("Rerank cross-encoder indisponible (%s), repli lexical", e)
        scores = None
    if scores is None:
        out = rerank_local(query, candidats, top_k=top_k)
        for r in out:
            r["rerank_mode"] = "lexical_fallback"
        return out
    par_index = {s["index"]: s["relevance_score"] for s in scores}
    classes = []
    for i, c in enumerate(candidats):
        r = dict(c)
        sc = float(par_index.get(i, 0.0))
        r["score_cross"] = round(sc, 6)
        r["score_rerank"] = round(sc, 6)
        r["rerank_mode"] = "cross-encoder"
        classes.append((sc, i, r))
    classes.sort(key=lambda t: (-t[0], t[1]))
    return [r for _, _, r in classes[:top_k]]


def expansion_requete(query: str, max_sous_requetes: int = 3) -> List[str]:
    """Expansion de requête par le modèle local (inspiré de Khoj, réimplémentation) :
    génère jusqu'à max_sous_requetes reformulations de la requête pour élargir le
    rappel. Hors-ligne par défaut (Ollama local) ; retourne [] si indisponible."""
    try:
        from hermes_local.core.ia_local import ia_manager
        prompt = (
            "Reformule la requête suivante en " + str(max_sous_requetes) +
            " sous-requêtes courtes et complémentaires (une par ligne, sans numérotation).\n"
            f"Requête : {query}"
        )
        texte, _source = ia_manager.generate(
            prompt, system="Tu es un moteur d'expansion de requêtes. Réponds uniquement par les sous-requêtes.",
            temperature=0.3, max_tokens=200, use_cache=True,
        )
        if not texte:
            return []
        sous = []
        for ligne in texte.splitlines():
            l = ligne.strip().lstrip("-•0123456789. ").strip()
            if l and l.lower() != query.lower() and l not in sous:
                sous.append(l)
            if len(sous) >= max_sous_requetes:
                break
        return sous
    except Exception as e:
        logger.info("Expansion de requête indisponible (%s)", e)
        return []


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

    def search(self, query: str, top_k: int = 10, expand: bool = False) -> List[Dict[str, Any]]:
        """Recherche sur toutes les sources, triée par score décroissant.

        expand=True : la requête est d'abord élargie en sous-requêtes (modèle local),
        chaque variante interroge les sources, puis le pool est fusionné et re-classé
        par rerank_local. Aucun impact sur l'index existant."""
        requetes = [query]
        if expand:
            requetes += expansion_requete(query)
        out: List[Dict[str, Any]] = []
        for q in requetes:
            self._kb(q, top_k, out)
            self._memoire(q, top_k, out)
            self._taches(q, out)
            self._notes(q, out)
            self._agenda(q, out)
            self._contacts(q, out)
            self._projets(q, out)
        if expand and len(requetes) > 1:
            out = rerank_local(query, out, top_k=top_k)
        else:
            out.sort(key=lambda r: -r["score"])
            out = out[:top_k]
        return out


def search_all(query: str, top_k: int = 10, kb_collection: str = "hermes_kb",
               expand: bool = False) -> List[Dict[str, Any]]:
    """Fonction raccourci."""
    return RechercheUnifiee(kb_collection=kb_collection).search(query, top_k=top_k, expand=expand)
