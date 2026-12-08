"""Façade MCP de smart-computer — Patron A pour les skills + outils de connaissance locale.

Skills : au lieu d'exposer les ~100 skills à plat (tools/list MCP injecte tous les
schémas dans le contexte du LLM et dégrade le tool calling des modèles compacts),
deux méta-outils en routage à deux étages :

- ``lister_skills_candidats`` : étage 1 (0 token LLM côté serveur) → 3 à 5 schémas ;
- ``executer_skill_calcul`` : étage 2, solveur déterministe (jamais de skill
  d'écriture), fiche_calcul persistée en SQLite (rejeu/audit) + audit_id.

Outils de connaissance exposés à Hermes (lecture/écriture locale tracée) :
``kb_recherche``, ``kb_question``, ``memoire_recall``, ``memoire_remember``,
``recherche_globale``, ``contexte_prompt`` — 8 outils au total, comme le prototype.

Transport : stdio uniquement (100 % local, aucun binding réseau).
Le paquet ``mcp`` est un import différé : sans lui, les fonctions cœur
(lister_skills_candidats / executer_skill_calcul) restent utilisables et testables.
"""
import json
from typing import Any, Dict


class MCPFacadeError(Exception):
    pass


TOP_CANDIDATS = 5


def lister_skills_candidats(intention: str = "", domaine: str = "", cas_usage: str = "",
                            confiance_max: int = 4) -> Dict[str, Any]:
    """Étage 1 du routage : pré-sélection déterministe des skills candidats (0 token).

    Si domaine ou cas_usage est fourni : filtrage par domaine/cas d'usage ;
    sinon : routage par mots-clés métier sur l'intention (registry.selectionner_skills).
    Retourne au plus TOP_CANDIDATS schémas (id, domaine, confiance, description, params).
    """
    from hermes_local.espaces.registry import selectionner_skills, domaine_disponible
    if domaine or cas_usage:
        r = domaine_disponible(domaine=domaine, cas_usage=cas_usage, confiance_max=confiance_max)
        mode = f"domaine={domaine or 'tous'} cas_usage={cas_usage or 'tous'}"
    else:
        r = selectionner_skills(intention, confiance_min=confiance_max)
        mode = r.get("mode", "minimal")
    skills = r["skills"][:TOP_CANDIDATS]
    return {"mode": mode, "confiance_max": confiance_max,
            "n_total": r["n"], "n_retournes": len(skills),
            "skills": skills,
            "etape_suivante": "appeler executer_skill_calcul(nom_skill, parametres_json) avec l'un de ces skills"}


def executer_skill_calcul(nom_skill: str, parametres_json: str = "{}",
                          archiver: bool = True) -> Dict[str, Any]:
    """Étage 2 : exécute un skill déterministe, archive la fiche_calcul, retourne l'audit.

    Défense en profondeur : les skills d'écriture ne sont jamais exposés via MCP.
    La fiche est archivée dans la base SQLite locale (.hermes/fiches_calcul.db) :
    audit_id = id_fiche, rejouable via eaux_rejouer / eaux_rejeu_site.
    """
    from hermes_local.espaces.skills import run_skill, get_skill
    try:
        params = json.loads(parametres_json) if (parametres_json or "").strip() else {}
    except json.JSONDecodeError as e:
        raise MCPFacadeError("parametres_json invalide (objet JSON attendu)") from e
    if not isinstance(params, dict):
        raise MCPFacadeError("parametres_json doit être un objet JSON {cle: valeur}")
    if get_skill(nom_skill).write:
        raise MCPFacadeError(f"skill '{nom_skill}' en écriture non exposé via MCP")
    out = run_skill(nom_skill, params, allow_write=False)
    fiche = out["result"]
    archive = None
    if archiver and isinstance(fiche, dict) and fiche.get("id_fiche"):
        from hermes_local.espaces.eaux_phase3 import archiver_fiche
        archive = archiver_fiche(json.dumps(fiche, ensure_ascii=False))
    audit_id = (archive or {}).get("id_fiche") or (fiche.get("id_fiche") if isinstance(fiche, dict) else None)
    return {"skill": nom_skill, "ok": True, "audit_id": audit_id,
            "archivee_en_base": bool(archive), "fiche_calcul": fiche}


def kb_recherche(query: str, top_k: int = 5, collection: str = "hermes_kb") -> Dict[str, Any]:
    """Recherche sémantique dans la KB locale (outil exposé à Hermes)."""
    try:
        from hermes_local.knowledge.knowledge_base import KnowledgeBase
        kb = KnowledgeBase(collection=collection)
        return {"ok": True, "resultats": [
            {"score": round(float(r.get("score", 0.0)), 4), "texte": r.get("text", ""),
             "source": r.get("source", "")} for r in kb.search(query, top_k=top_k)]}
    except Exception as e:
        return {"ok": False, "erreur": str(e)}


def kb_question(question: str, top_k: int = 3, collection: str = "hermes_kb") -> Dict[str, Any]:
    """Question-réponse RAG sur la KB locale (outil exposé à Hermes)."""
    try:
        from hermes_local.knowledge.knowledge_base import KnowledgeBase
        kb = KnowledgeBase(collection=collection)
        reponse, source = kb.ask(question, top_k=top_k)
        if reponse is None:
            return {"ok": False, "erreur": "aucun contexte trouvé dans la base locale"}
        return {"ok": True, "reponse": reponse, "source": source}
    except Exception as e:
        return {"ok": False, "erreur": str(e)}


def memoire_recall(query: str, top_k: int = 5, espace: str = "") -> Dict[str, Any]:
    """Rappel de la mémoire long terme locale (outil exposé à Hermes)."""
    try:
        from hermes_local.espaces.memoire import MemoireManager
        mm = MemoireManager()
        return {"ok": True, "memoires": mm.recall(query, top_k=top_k, espace=espace or None)}
    except Exception as e:
        return {"ok": False, "erreur": str(e)}


def memoire_remember(texte: str, categorie: str = "fait", importance: int = 3,
                     tags: str = "") -> Dict[str, Any]:
    """Mémorise un fait côté local (outil exposé à Hermes ; écriture locale tracée)."""
    try:
        from hermes_local.espaces.memoire import MemoireManager
        mm = MemoireManager()
        mem = mm.remember(texte, categorie=categorie, importance=importance,
                           tags=[t.strip() for t in tags.split(",") if t.strip()])
        return {"ok": True, "id": mem.id, "texte": mem.texte}
    except Exception as e:
        return {"ok": False, "erreur": str(e)}


def recherche_globale(query: str, top_k: int = 10, expand: bool = False) -> Dict[str, Any]:
    """Recherche unifiée sur toutes les sources locales (outil exposé à Hermes)."""
    try:
        from hermes_local.knowledge.recherche import search_all
        return {"ok": True, "resultats": search_all(query, top_k=top_k, expand=expand)}
    except Exception as e:
        return {"ok": False, "erreur": str(e)}


def contexte_prompt() -> Dict[str, Any]:
    """Bloc de contexte conversationnel local (résumé archivé + messages actifs)."""
    try:
        from hermes_local.espaces.contexte import GestionnaireContexte
        return {"ok": True, "contexte": GestionnaireContexte().prompt_context()}
    except Exception as e:
        return {"ok": False, "erreur": str(e)}


def creer_serveur():
    """Construit le serveur FastMCP (import différé du paquet mcp)."""
    try:
        from mcp.server.fastmcp import FastMCP  # mcp 1.x
    except ImportError:
        try:
            from mcp.server.mcpserver import MCPServer as FastMCP  # mcp 2.x
        except ImportError as e:
            raise MCPFacadeError(
                "paquet 'mcp' absent ou API indisponible : uv pip install 'mcp>=1.0' "
                "(transport stdio, 100 % local)") from e
    mcp = FastMCP("smart-computer")

    @mcp.tool()
    def lister_skills_candidats_tool(intention: str = "", domaine: str = "",
                                     cas_usage: str = "", confiance_max: int = 4) -> Dict[str, Any]:
        """Étage 1 du routage à deux étages : retourne les 3 à 5 skills candidats
        (schémas JSON) pour une intention métier, sans injecter tout le catalogue."""
        return lister_skills_candidats(intention=intention, domaine=domaine,
                                       cas_usage=cas_usage, confiance_max=confiance_max)

    @mcp.tool()
    def executer_skill_calcul_tool(nom_skill: str, parametres_json: str = "{}",
                                   archiver: bool = True) -> Dict[str, Any]:
        """Étage 2 : exécute un solveur déterministe smart-computer, archive la
        fiche_calcul dans SQLite et retourne le résultat + audit_id."""
        return executer_skill_calcul(nom_skill=nom_skill, parametres_json=parametres_json,
                                     archiver=archiver)

    @mcp.tool()
    def kb_recherche_tool(query: str, top_k: int = 5, collection: str = "hermes_kb") -> Dict[str, Any]:
        """Recherche sémantique dans la base de connaissances locale."""
        return kb_recherche(query, top_k=top_k, collection=collection)

    @mcp.tool()
    def kb_question_tool(question: str, top_k: int = 3, collection: str = "hermes_kb") -> Dict[str, Any]:
        """Question-réponse RAG sur la base de connaissances locale."""
        return kb_question(question, top_k=top_k, collection=collection)

    @mcp.tool()
    def memoire_recall_tool(query: str, top_k: int = 5, espace: str = "") -> Dict[str, Any]:
        """Retrouve les mémoires long terme locales pertinentes pour une requête."""
        return memoire_recall(query, top_k=top_k, espace=espace)

    @mcp.tool()
    def memoire_remember_tool(texte: str, categorie: str = "fait", importance: int = 3,
                             tags: str = "") -> Dict[str, Any]:
        """Mémorise un fait dans la mémoire long terme locale (écriture locale tracée)."""
        return memoire_remember(texte, categorie=categorie, importance=importance, tags=tags)

    @mcp.tool()
    def recherche_globale_tool(query: str, top_k: int = 10, expand: bool = False) -> Dict[str, Any]:
        """Recherche unifiée sur toutes les sources locales (KB, mémoire, tâches, notes...)."""
        return recherche_globale(query, top_k=top_k, expand=expand)

    @mcp.tool()
    def contexte_prompt_tool() -> Dict[str, Any]:
        """Bloc de contexte conversationnel local (résumé archivé + messages actifs)."""
        return contexte_prompt()

    return mcp


def servir_stdio() -> None:
    """Lance le serveur MCP en transport stdio (local uniquement, aucun port)."""
    creer_serveur().run()


if __name__ == "__main__":
    servir_stdio()
