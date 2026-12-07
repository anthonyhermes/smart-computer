"""Commandes d'exécution des skills (skills list/run) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def cmd_skills_list(args) -> int:
    from hermes_local.espaces.skills import list_skills
    skills = list_skills(inclure_write=args.all)
    if args.json:
        _print_json(skills)
        return 0
    for s in skills:
        marque = " (écriture)" if s["write"] else ""
        params = ", ".join(f"{k}:{v}" for k, v in s["params"].items())
        print(f"- {s['nom']}{marque} — {s['description']} [{params}]")
    return 0


def cmd_skills_run(args) -> int:
    import json as _json
    from hermes_local.espaces.skills import run_skill, SkillsError
    params = _json.loads(args.params) if args.params else {}
    try:
        res = run_skill(args.nom, params, allow_write=not args.no_write)
    except SkillsError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    _print_json(res)
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("skills", help="Registre de skills appelables")
    sk_sub = p.add_subparsers(dest="skills_cmd", required=True)
    sk_list = sk_sub.add_parser("list", help="Lister les skills")
    sk_list.add_argument("--all", action="store_true", help="Inclure les skills d'écriture")
    sk_list.add_argument("--json", action="store_true")
    sk_list.set_defaults(func=cmd_skills_list)
    sk_run = sk_sub.add_parser("run", help="Exécuter un skill")
    sk_run.add_argument("nom")
    sk_run.add_argument("--params", help="JSON des paramètres")
    sk_run.add_argument("--no-write", action="store_true", help="Refuser les skills d'écriture")
    sk_run.set_defaults(func=cmd_skills_run)
