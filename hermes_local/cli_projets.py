"""Commande projets (add/list/show/rm/task/move/jalon/budget) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _get_projets(args):
    from hermes_local.espaces.projets import ProjectManager
    return ProjectManager(db_path=getattr(args, "db", None))


def cmd_projets_add(args) -> int:
    p = _get_projets(args).add(args.nom, description=args.description or "",
                               client=args.client or "", tags=args.tag or [],
                               budget_prevu=args.budget or 0.0)
    print(f"✓ Projet [{p.id}] {p.nom}")
    return 0


def cmd_projets_list(args) -> int:
    for p in _get_projets(args).list(statut=args.statut):
        print(f"[{p.id}] {p.nom} ({p.statut})" + (f" — client: {p.client}" if p.client else ""))
    return 0


def cmd_projets_show(args) -> int:
    pm = _get_projets(args)
    s = pm.stats(args.id)
    if not s:
        print(f"Projet {args.id} introuvable.", file=sys.stderr)
        return 1
    _print_json(s)
    p = pm.get(args.id)
    for colonne, taches in p.colonnes.items():
        if taches:
            print(f"\n{colonne}:")
            for t in taches:
                print(f"  - {t}")
    return 0


def cmd_projets_rm(args) -> int:
    ok = _get_projets(args).delete(args.id)
    print("Projet supprimé." if ok else f"Projet {args.id} introuvable.")
    return 0 if ok else 1


def cmd_projets_task(args) -> int:
    p = _get_projets(args).add_task(args.id, args.titre, colonne=args.colonne)
    if not p:
        print(f"Projet {args.id} introuvable.", file=sys.stderr)
        return 1
    print(f"✓ Tâche '{args.titre}' ajoutée dans {args.colonne} [{p.id} {p.nom}]")
    return 0


def cmd_projets_move(args) -> int:
    p = _get_projets(args).move_task(args.id, args.titre, args.vers)
    if not p:
        print("Tâche ou projet introuvable.", file=sys.stderr)
        return 1
    print(f"✓ '{args.titre}' déplacée vers {args.vers}")
    return 0


def cmd_projets_jalon(args) -> int:
    p = _get_projets(args).add_jalon(args.id, args.titre, args.echeance or "")
    if not p:
        print(f"Projet {args.id} introuvable.", file=sys.stderr)
        return 1
    print(f"✓ Jalon '{args.titre}' ajouté [{p.id}]")
    return 0


def cmd_projets_budget(args) -> int:
    p = _get_projets(args).update(args.id, budget_prevu=args.prevu, depense=args.depense)
    if not p:
        print(f"Projet {args.id} introuvable.", file=sys.stderr)
        return 1
    print(f"✓ Budget [{p.id}] prévu={p.budget_prevu:.2f} dépensé={p.depense:.2f} reste={p.budget_prevu - p.depense:.2f}")
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("projets", help="Gestion de projets (espace pro, kanban + jalons + budget)")
    pr_sub = p.add_subparsers(dest="projets_cmd", required=True)
    pr_add = pr_sub.add_parser("add", help="Créer un projet")
    pr_add.add_argument("nom")
    pr_add.add_argument("--description", default="")
    pr_add.add_argument("--client", help="ID de contact client")
    pr_add.add_argument("--tag", action="append")
    pr_add.add_argument("--budget", type=float, default=0.0)
    pr_add.add_argument("--db")
    pr_add.set_defaults(func=cmd_projets_add)
    pr_list = pr_sub.add_parser("list", help="Lister les projets")
    pr_list.add_argument("--statut", choices=["a_faire", "en_cours", "en_pause", "termine"])
    pr_list.add_argument("--db")
    pr_list.set_defaults(func=cmd_projets_list)
    pr_show = pr_sub.add_parser("show", help="Détail d'un projet (stats + kanban)")
    pr_show.add_argument("id")
    pr_show.add_argument("--db")
    pr_show.set_defaults(func=cmd_projets_show)
    pr_rm = pr_sub.add_parser("rm", help="Supprimer un projet")
    pr_rm.add_argument("id")
    pr_rm.add_argument("--db")
    pr_rm.set_defaults(func=cmd_projets_rm)
    pr_task = pr_sub.add_parser("task", help="Ajouter une tâche au kanban")
    pr_task.add_argument("id")
    pr_task.add_argument("titre")
    pr_task.add_argument("--colonne", default="a_faire", choices=["a_faire", "en_cours", "fait"])
    pr_task.add_argument("--db")
    pr_task.set_defaults(func=cmd_projets_task)
    pr_move = pr_sub.add_parser("move", help="Déplacer une tâche entre colonnes")
    pr_move.add_argument("id")
    pr_move.add_argument("titre")
    pr_move.add_argument("--vers", required=True, choices=["a_faire", "en_cours", "fait"])
    pr_move.add_argument("--db")
    pr_move.set_defaults(func=cmd_projets_move)
    pr_jalon = pr_sub.add_parser("jalon", help="Ajouter un jalon")
    pr_jalon.add_argument("id")
    pr_jalon.add_argument("titre")
    pr_jalon.add_argument("--echeance", default="")
    pr_jalon.add_argument("--db")
    pr_jalon.set_defaults(func=cmd_projets_jalon)
    pr_budget = pr_sub.add_parser("budget", help="Mettre à jour le budget")
    pr_budget.add_argument("id")
    pr_budget.add_argument("--prevu", type=float, required=True)
    pr_budget.add_argument("--depense", type=float, default=0.0)
    pr_budget.add_argument("--db")
    pr_budget.set_defaults(func=cmd_projets_budget)
