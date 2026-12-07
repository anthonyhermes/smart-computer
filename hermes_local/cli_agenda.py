"""Commande agenda (add/list/next/rm/ics-export/ics-import) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""


def _get_agenda(args):
    from hermes_local.espaces.agenda import AgendaManager
    return AgendaManager(db_path=getattr(args, "db", None))


def cmd_agenda_add(args) -> int:
    ev = _get_agenda(args).add(titre=args.titre, debut=args.debut, fin=args.fin,
                               description=args.description or "", lieu=args.lieu or "",
                               tags=args.tag or [], rappel_minutes=args.rappel)
    print(f"✓ Événement [{ev.id}] {ev.titre} — {ev.debut}")
    return 0


def cmd_agenda_list(args) -> int:
    evs = _get_agenda(args).list(debut=args.depuis, fin=args.jusqua)
    if not evs:
        print("Aucun événement.")
        return 0
    for e in evs:
        ligne = f"[{e.id}] {e.debut} → {e.fin or '-'} : {e.titre}"
        if e.lieu:
            ligne += f" ({e.lieu})"
        print(ligne)
    return 0


def cmd_agenda_next(args) -> int:
    evs = _get_agenda(args).prochains(jours=args.jours)
    if not evs:
        print(f"Aucun événement dans les {args.jours} prochains jours.")
        return 0
    for e in evs:
        print(f"- {e.debut} : {e.titre}" + (f" ({e.lieu})" if e.lieu else ""))
    return 0


def cmd_agenda_rm(args) -> int:
    ok = _get_agenda(args).delete(args.id)
    print("Événement supprimé." if ok else f"Événement {args.id} introuvable.")
    return 0 if ok else 1


def cmd_agenda_ics_export(args) -> int:
    path = _get_agenda(args).export_ics(args.sortie)
    print(f"Export iCalendar : {path}")
    return 0


def cmd_agenda_ics_import(args) -> int:
    n = _get_agenda(args).import_ics(args.fichier)
    print(f"{n} événement(s) importé(s).")
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("agenda", help="Agenda local (export/import iCalendar)")
    a_sub = p.add_subparsers(dest="agenda_cmd", required=True)
    a_add = a_sub.add_parser("add", help="Ajouter un événement")
    a_add.add_argument("titre")
    a_add.add_argument("--debut", required=True, help="AAAA-MM-JJ HH:MM")
    a_add.add_argument("--fin", help="AAAA-MM-JJ HH:MM")
    a_add.add_argument("--description", default="")
    a_add.add_argument("--lieu", default="")
    a_add.add_argument("--tag", action="append")
    a_add.add_argument("--rappel", type=int, help="Rappel en minutes avant")
    a_add.add_argument("--db")
    a_add.set_defaults(func=cmd_agenda_add)
    a_list = a_sub.add_parser("list", help="Lister les événements")
    a_list.add_argument("--depuis")
    a_list.add_argument("--jusqua")
    a_list.add_argument("--db")
    a_list.set_defaults(func=cmd_agenda_list)
    a_next = a_sub.add_parser("next", help="Prochains événements")
    a_next.add_argument("--jours", type=int, default=7)
    a_next.add_argument("--db")
    a_next.set_defaults(func=cmd_agenda_next)
    a_rm = a_sub.add_parser("rm", help="Supprimer un événement")
    a_rm.add_argument("id")
    a_rm.add_argument("--db")
    a_rm.set_defaults(func=cmd_agenda_rm)
    a_exp = a_sub.add_parser("ics-export", help="Exporter en .ics")
    a_exp.add_argument("--sortie", required=True)
    a_exp.add_argument("--db")
    a_exp.set_defaults(func=cmd_agenda_ics_export)
    a_imp = a_sub.add_parser("ics-import", help="Importer un .ics")
    a_imp.add_argument("--fichier", required=True)
    a_imp.add_argument("--db")
    a_imp.set_defaults(func=cmd_agenda_ics_import)
