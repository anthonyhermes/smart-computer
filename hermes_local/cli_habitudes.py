"""Commande habitudes (add/list/check/streak/stats) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _get_habitudes(args):
    from hermes_local.espaces.habitudes import Habitudes
    return Habitudes(db_path=getattr(args, "db", None))


def cmd_habitudes_add(args) -> int:
    h = _get_habitudes(args).add(args.nom, frequence=args.frequence, objectif=args.objectif or "")
    print(f"✓ Habitude [{h.id}] {h.nom} ({h.frequence})")
    return 0


def cmd_habitudes_list(args) -> int:
    for h in _get_habitudes(args).list():
        print(f"[{h.id}] {h.nom} ({h.frequence})" + (f" — objectif: {h.objectif}" if h.objectif else ""))
    return 0


def cmd_habitudes_check(args) -> int:
    h = _get_habitudes(args).check(args.id, date_str=args.date, ok=not args.ko)
    if not h:
        print(f"Habitude {args.id} introuvable.", file=sys.stderr)
        return 1
    quand = args.date or "aujourd'hui"
    print(f"✓ [{h.id}] {h.nom} cochée pour {quand}")
    return 0


def cmd_habitudes_streak(args) -> int:
    print(f"Streak : {_get_habitudes(args).streak(args.id)} jour(s) consécutifs")
    return 0


def cmd_habitudes_stats(args) -> int:
    _print_json(_get_habitudes(args).stats())
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("habitudes", help="Suivi d'habitudes (espace privé)")
    h_sub = p.add_subparsers(dest="habitudes_cmd", required=True)
    h_add = h_sub.add_parser("add", help="Ajouter une habitude")
    h_add.add_argument("nom")
    h_add.add_argument("--frequence", default="quotidien", choices=["quotidien", "hebdomadaire"])
    h_add.add_argument("--objectif", default="")
    h_add.add_argument("--db")
    h_add.set_defaults(func=cmd_habitudes_add)
    h_list = h_sub.add_parser("list", help="Lister")
    h_list.add_argument("--db")
    h_list.set_defaults(func=cmd_habitudes_list)
    h_check = h_sub.add_parser("check", help="Cocher une habitude")
    h_check.add_argument("id")
    h_check.add_argument("--date", help="AAAA-MM-JJ (défaut: aujourd'hui)")
    h_check.add_argument("--ko", action="store_true", help="Marquer comme non fait")
    h_check.add_argument("--db")
    h_check.set_defaults(func=cmd_habitudes_check)
    h_streak = h_sub.add_parser("streak", help="Streak actuel")
    h_streak.add_argument("id")
    h_streak.add_argument("--db")
    h_streak.set_defaults(func=cmd_habitudes_streak)
    h_stats = h_sub.add_parser("stats", help="Statistiques")
    h_stats.add_argument("--db")
    h_stats.set_defaults(func=cmd_habitudes_stats)
