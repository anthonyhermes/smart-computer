"""Commande contacts (add/list/search/rm) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _get_contacts(args):
    from hermes_local.espaces.contacts import ContactManager
    return ContactManager(db_path=getattr(args, "db", None))


def cmd_contacts_add(args) -> int:
    c = _get_contacts(args).add(nom=args.nom, prenom=args.prenom or "", email=args.email or "",
                                telephone=args.tel or "", societe=args.societe or "",
                                fonction=args.fonction or "", notes=args.notes or "",
                                tags=args.tag or [])
    print(f"✓ Contact [{c.id}] {c.prenom} {c.nom}")
    return 0


def cmd_contacts_list(args) -> int:
    for c in _get_contacts(args).list(tag=args.tag, societe=args.societe):
        print(f"[{c.id}] {c.prenom} {c.nom} — {c.societe} {c.email} {c.telephone}")
    return 0


def cmd_contacts_search(args) -> int:
    results = _get_contacts(args).search(args.query)
    if args.json:
        _print_json(results)
        return 0
    for c in results:
        print(f"[{c['_score']:.2f}] [{c['id']}] {c['prenom']} {c['nom']} — {c['societe']} {c['email']}")
    return 0


def cmd_contacts_rm(args) -> int:
    ok = _get_contacts(args).delete(args.id)
    print("Contact supprimé." if ok else f"Contact {args.id} introuvable.")
    return 0 if ok else 1


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("contacts", help="Contacts (CRM léger, espace pro)")
    c_sub = p.add_subparsers(dest="contacts_cmd", required=True)
    c_add = c_sub.add_parser("add", help="Ajouter un contact")
    c_add.add_argument("nom")
    c_add.add_argument("--prenom", default="")
    c_add.add_argument("--email", default="")
    c_add.add_argument("--tel", default="")
    c_add.add_argument("--societe", default="")
    c_add.add_argument("--fonction", default="")
    c_add.add_argument("--notes", default="")
    c_add.add_argument("--tag", action="append")
    c_add.add_argument("--db")
    c_add.set_defaults(func=cmd_contacts_add)
    c_list = c_sub.add_parser("list", help="Lister les contacts")
    c_list.add_argument("--tag")
    c_list.add_argument("--societe")
    c_list.add_argument("--db")
    c_list.set_defaults(func=cmd_contacts_list)
    c_search = c_sub.add_parser("search", help="Rechercher")
    c_search.add_argument("query")
    c_search.add_argument("--json", action="store_true")
    c_search.add_argument("--db")
    c_search.set_defaults(func=cmd_contacts_search)
    c_rm = c_sub.add_parser("rm", help="Supprimer un contact")
    c_rm.add_argument("id")
    c_rm.add_argument("--db")
    c_rm.set_defaults(func=cmd_contacts_rm)
