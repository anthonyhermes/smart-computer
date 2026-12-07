"""Commande finances (add/list/import-csv/budget/stats) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _get_finances(args):
    from hermes_local.espaces.finances import Finances
    return Finances(db_path=getattr(args, "db", None))


def cmd_finances_add(args) -> int:
    t = _get_finances(args).add(date_str=args.date, montant=args.montant,
                                categorie=args.categorie or "autre",
                                description=args.description or "",
                                compte=args.compte or "courant", tags=args.tag or [])
    print(f"✓ [{t.id}] {t.date} {t.montant:+.2f} ({t.categorie}) {t.description}")
    return 0


def cmd_finances_list(args) -> int:
    for t in _get_finances(args).list(mois=args.mois, categorie=args.categorie):
        print(f"[{t.id}] {t.date} {t.montant:+.2f} — {t.categorie} : {t.description}")
    return 0


def cmd_finances_import(args) -> int:
    n = _get_finances(args).import_csv(args.fichier, compte=args.compte or "courant")
    print(f"{n} transaction(s) importée(s).")
    return 0


def cmd_finances_budget(args) -> int:
    _get_finances(args).set_budget(args.mois, args.montant)
    print(f"✓ Budget {args.mois} = {args.montant:.2f}")
    return 0


def cmd_finances_stats(args) -> int:
    _print_json(_get_finances(args).stats_mois(args.mois))
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("finances", help="Finances personnelles (espace privé)")
    f_sub = p.add_subparsers(dest="finances_cmd", required=True)
    f_add = f_sub.add_parser("add", help="Ajouter une transaction (montant négatif = dépense)")
    f_add.add_argument("montant", type=float)
    f_add.add_argument("--date", help="AAAA-MM-JJ (défaut: aujourd'hui)")
    f_add.add_argument("--categorie", default="autre")
    f_add.add_argument("--description", default="")
    f_add.add_argument("--compte", default="courant")
    f_add.add_argument("--tag", action="append")
    f_add.add_argument("--db")
    f_add.set_defaults(func=cmd_finances_add)
    f_list = f_sub.add_parser("list", help="Lister les transactions")
    f_list.add_argument("--mois", help="AAAA-MM")
    f_list.add_argument("--categorie")
    f_list.add_argument("--db")
    f_list.set_defaults(func=cmd_finances_list)
    f_imp = f_sub.add_parser("import-csv", help="Importer un CSV (date;montant;categorie;description)")
    f_imp.add_argument("--fichier", required=True)
    f_imp.add_argument("--compte", default="courant")
    f_imp.add_argument("--db")
    f_imp.set_defaults(func=cmd_finances_import)
    f_budget = f_sub.add_parser("budget", help="Définir le budget d'un mois")
    f_budget.add_argument("mois", help="AAAA-MM")
    f_budget.add_argument("montant", type=float)
    f_budget.add_argument("--db")
    f_budget.set_defaults(func=cmd_finances_budget)
    f_stats = f_sub.add_parser("stats", help="Stats du mois")
    f_stats.add_argument("--mois", help="AAAA-MM (défaut: mois courant)")
    f_stats.add_argument("--db")
    f_stats.set_defaults(func=cmd_finances_stats)
