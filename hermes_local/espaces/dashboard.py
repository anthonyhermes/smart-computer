"""
Tableau de bord d'usage local (Hermes Local).

Agrège des métriques 100 % locales : cache, sessions, tâches, base de
connaissances, agenda, mémoire, habitudes, finances du mois, état des
services. `rapport_hebdo()` produit un rapport Markdown.

Compatibilité : Python 3.12+
"""

import logging
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)


def _cache_stats() -> Dict[str, Any]:
    db = Config.CACHE_DB
    if not db.exists():
        return {"path": str(db), "existe": False, "textes": 0, "embeddings": 0}
    try:
        conn = sqlite3.connect(str(db))
        cur = conn.cursor()
        textes = cur.execute("SELECT COUNT(*) FROM cache_text").fetchone()[0]
        embeddings = cur.execute("SELECT COUNT(*) FROM cache_embedding").fetchone()[0]
        conn.close()
        return {"path": str(db), "existe": True, "textes": textes, "embeddings": embeddings}
    except sqlite3.Error as e:
        return {"path": str(db), "existe": True, "erreur": str(e)}


def _safe(fn, default):
    try:
        return fn()
    except Exception as e:
        logger.info("Métrique indisponible (%s)", e)
        return default


def metrics() -> Dict[str, Any]:
    """Toutes les métriques locales agrégées."""
    from hermes_local.espaces.taches import TaskManager
    from hermes_local.espaces.memoire import MemoireManager
    from hermes_local.espaces.sessions import SessionManager
    from hermes_local.core.ia_local import ia_manager, api_calls_stats

    mois_courant = date.today().strftime("%Y-%m")
    return {
        "date": datetime.now().isoformat(timespec="seconds"),
        "services": _safe(lambda: ia_manager.get_status(), {}),
        "api_externe_jour": _safe(lambda: api_calls_stats(jours=1), {"total": 0}),
        "cache": _cache_stats(),
        "sessions": _safe(lambda: SessionManager().stats(), {}),
        "taches": _safe(lambda: TaskManager().stats(), {}),
        "kb": _safe(lambda: __import__("hermes_local.knowledge.knowledge_base", fromlist=["*"]).KnowledgeBase().stats(), {}),
        "memoire": _safe(lambda: MemoireManager().stats(), {}),
        "agenda_prochains": _safe(
            lambda: [e.to_dict() for e in __import__("hermes_local.espaces.agenda", fromlist=["*"]).AgendaManager().prochains(jours=7)], []),
        "habitudes": _safe(lambda: __import__("hermes_local.espaces.habitudes", fromlist=["*"]).Habitudes().stats(), {}),
        "finances_mois": _safe(
            lambda: __import__("hermes_local.espaces.finances", fromlist=["*"]).Finances().stats_mois(mois_courant), {}),
    }


def rapport_hebdo(sortie: Optional[Path] = None) -> str:
    """Rapport Markdown des métriques (sauvegardé si `sortie` est donné)."""
    m = metrics()
    lignes = [
        f"# Rapport Hermes Local — {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "## Services",
        f"- Ollama : {'disponible' if m['services'].get('ollama', {}).get('available') else 'indisponible'}",
        f"- Argos Translate : {'disponible' if m['services'].get('argos', {}).get('available') else 'indisponible'}",
        f"- API Mistral : {'disponible' if m['services'].get('mistral', {}).get('available') else 'non configurée'}",
        f"- Appels API externes aujourd'hui : {m.get('api_externe_jour', {}).get('total', 0)}"
        + ("  ⚠ journalisés dans espace_prive/veille/api_calls.jsonl" if m.get('api_externe_jour', {}).get('total', 0) else ""),
        "",
        "## Utilisation",
        f"- Cache : {m['cache'].get('textes', 0)} réponses, {m['cache'].get('embeddings', 0)} embeddings",
        f"- Sessions : {m['sessions'].get('sessions', 0)} ({m['sessions'].get('messages', 0)} messages)",
        f"- Tâches : {m['taches'].get('total', 0)} au total, {m['taches'].get('a_faire', 0)} à faire, "
        f"{m['taches'].get('faites', 0)} faites",
        f"- Base de connaissances : {m['kb'].get('documents', 0)} documents, "
        f"{m['kb'].get('chunks', 0)} chunks (backend {m['kb'].get('backend', '?')})",
        f"- Mémoire : {m['memoire'].get('total', 0)} entrées",
        "",
        "## Espace privé",
        f"- Habitudes : {len(m['habitudes'].get('habitudes', []))} suivies",
        f"- Finances {m['finances_mois'].get('mois', '')} : dépenses "
        f"{m['finances_mois'].get('depenses', 0):.2f} €, recettes "
        f"{m['finances_mois'].get('recettes', 0):.2f} €",
    ]
    if m["finances_mois"].get("budget"):
        lignes.append(f"- Budget du mois : {m['finances_mois']['budget']:.2f} €, "
                      f"reste {m['finances_mois'].get('reste', 0):.2f} €")
    lignes += ["", "## Agenda (7 prochains jours)"]
    for ev in m.get("agenda_prochains", [])[:5]:
        lignes.append(f"- {ev['debut']} — {ev['titre']}")
    if not m.get("agenda_prochains"):
        lignes.append("- Aucun événement à venir.")
    texte = "\n".join(lignes) + "\n"
    if sortie:
        sortie = Path(sortie)
        sortie.parent.mkdir(parents=True, exist_ok=True)
        sortie.write_text(texte, encoding="utf-8")
    return texte
