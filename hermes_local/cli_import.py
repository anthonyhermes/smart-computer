"""Commandes d'import (obsidian, todoist, csv) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""


def cmd_import_obsidian(args) -> int:
    from hermes_local.knowledge.imports import import_markdown
    n = import_markdown(args.dossier, dest=args.dest)
    print(f"{n} note(s) importée(s) vers {args.dest or 'les notes privées'}.")
    return 0


def cmd_import_todoist(args) -> int:
    from hermes_local.knowledge.imports import import_todoist_json
    creees = import_todoist_json(args.fichier)
    print(f"{len(creees)} tâche(s) importée(s) :")
    for t in creees:
        print(f"  - [{t.id}] {t.titre}")
    return 0


def cmd_import_csv(args) -> int:
    from hermes_local.knowledge.imports import import_csv_taches
    creees = import_csv_taches(args.fichier, sep=args.sep)
    print(f"{len(creees)} tâche(s) importée(s).")
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("import", help="Import local depuis d'autres outils (Obsidian, Todoist, CSV)")
    i_sub = p.add_subparsers(dest="import_cmd", required=True)
    i_obs = i_sub.add_parser("obsidian", help="Importer un dossier de notes Markdown")
    i_obs.add_argument("--dossier", required=True)
    i_obs.add_argument("--dest", help="Destination (défaut: notes privées)")
    i_obs.set_defaults(func=cmd_import_obsidian)
    i_todo = i_sub.add_parser("todoist", help="Importer un export JSON Todoist")
    i_todo.add_argument("--fichier", required=True)
    i_todo.set_defaults(func=cmd_import_todoist)
    i_csv = i_sub.add_parser("csv", help="Importer un CSV de tâches (titre;echeance;priorite;tags)")
    i_csv.add_argument("--fichier", required=True)
    i_csv.add_argument("--sep", default=";")
    i_csv.set_defaults(func=cmd_import_csv)
