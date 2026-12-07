"""Commande dashboard (now, hebdo) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
from pathlib import Path

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def cmd_dashboard(args) -> int:
    from hermes_local.espaces.dashboard import metrics
    _print_json(metrics())
    return 0


def cmd_dashboard_hebdo(args) -> int:
    from hermes_local.espaces.dashboard import rapport_hebdo
    texte = rapport_hebdo(sortie=Path(args.sortie) if args.sortie else None)
    print(texte)
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("dashboard", help="Métriques d'usage locales")
    d_sub = p.add_subparsers(dest="dashboard_cmd", required=True)
    d_now = d_sub.add_parser("now", help="Métriques instantanées (JSON)")
    d_now.set_defaults(func=cmd_dashboard)
    d_hebdo = d_sub.add_parser("hebdo", help="Rapport Markdown")
    d_hebdo.add_argument("--sortie")
    d_hebdo.set_defaults(func=cmd_dashboard_hebdo)
