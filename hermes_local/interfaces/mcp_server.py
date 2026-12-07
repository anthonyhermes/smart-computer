"""Façade MCP de smart-computer — Patron A : deux méta-outils (recommandé modèles locaux).

Au lieu d'exposer les ~100 skills à plat (tools/list MCP injecte tous les schémas
dans le contexte du LLM et dégrade le tool calling des modèles compacts), le serveur
n'expose que :

- ``lister_skills_candidats`` : étage 1 du routage à deux étages (0 token LLM côté
  serveur) → retourne uniquement les 3 à 5 schémas pertinents ;
- ``executer_skill_calcul`` : valide les paramètres, exécute le solveur déterministe
  (jamais de skill d'écriture), persiste la fiche_calcul dans SQLite (rejeu/audit)
  et retourne le résultat + l'ID d'audit.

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


def creer_serveur():
    """Construit le serveur FastMCP à deux méta-outils (import différé du paquet mcp)."""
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

    return mcp


def servir_stdio() -> None:
    """Lance le serveur MCP en transport stdio (local uniquement, aucun port)."""
    creer_serveur().run()


if __name__ == "__main__":
    servir_stdio()
