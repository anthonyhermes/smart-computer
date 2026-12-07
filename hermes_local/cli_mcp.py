"""Commande `mcp` : façade MCP Patron A (deux méta-outils) + test local hors serveur.

cli.py importe ce module et appelle register(sub).
"""
import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_mcp_servir(args) -> int:
    from hermes_local.interfaces.mcp_server import servir_stdio, MCPFacadeError
    try:
        servir_stdio()  # transport stdio uniquement (100 % local)
    except MCPFacadeError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 0


def cmd_mcp_lister(args) -> int:
    from hermes_local.interfaces.mcp_server import lister_skills_candidats, MCPFacadeError
    try:
        res = lister_skills_candidats(intention=args.intention or "", domaine=args.domaine or "",
                                      cas_usage=args.cas_usage or "",
                                      confiance_max=args.confiance_max)
    except MCPFacadeError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    if args.json:
        _print_json(res)
        return 0
    print(f"mode : {res['mode']} ({res['n_retournes']}/{res['n_total']} skills, confiance <= {res['confiance_max']})")
    for s in res["skills"]:
        params = ", ".join(f"{k}:{v}" for k, v in s["params"].items())
        print(f"- {s['id']} [{s['domaine']}, conf {s['confiance']}] — {s['description']} [{params}]")
    return 0


def cmd_mcp_executer(args) -> int:
    from hermes_local.interfaces.mcp_server import executer_skill_calcul, MCPFacadeError
    from hermes_local.espaces.skills import SkillsError
    try:
        res = executer_skill_calcul(args.nom, parametres_json=args.params or "{}",
                                    archiver=not args.no_archiver)
    except (MCPFacadeError, SkillsError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    if args.json:
        _print_json(res)
    else:
        print(f"skill : {res['skill']} | audit_id : {res['audit_id']} | archivé : {res['archivee_en_base']}")
    return 0


def register(sub) -> None:
    """Enregistre la sous-commande mcp sur le parser principal."""
    p = sub.add_parser("mcp", help="Façade MCP Patron A : lister_skills_candidats + executer_skill_calcul (stdio, 100 %% local)")
    m_sub = p.add_subparsers(dest="mcp_cmd", required=True)
    m_servir = m_sub.add_parser("servir", help="Lancer le serveur MCP en stdio (deux méta-outils)")
    m_servir.set_defaults(func=cmd_mcp_servir)
    m_lister = m_sub.add_parser("lister", help="Tester l'étage 1 (sélection des candidats) sans serveur")
    m_lister.add_argument("--intention", help="Requête métier (mots-clés de routage)")
    m_lister.add_argument("--domaine", help="Filtrer par domaine du registre")
    m_lister.add_argument("--cas-usage", help="Filtrer par cas d'usage (audit/exploitation)")
    m_lister.add_argument("--confiance-max", type=int, default=4)
    m_lister.add_argument("--json", action="store_true")
    m_lister.set_defaults(func=cmd_mcp_lister)
    m_exec = m_sub.add_parser("executer", help="Tester l'étage 2 (exécution + archivage SQLite) sans serveur")
    m_exec.add_argument("nom", help="Nom du skill")
    m_exec.add_argument("--params", help="JSON des paramètres")
    m_exec.add_argument("--no-archiver", action="store_true", help="Ne pas archiver la fiche en base")
    m_exec.add_argument("--json", action="store_true")
    m_exec.set_defaults(func=cmd_mcp_executer)
