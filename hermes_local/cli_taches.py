"""Commandes tâches et notes (taches add/list/done/rm/extract/export/stats, notes) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys
from pathlib import Path

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _get_taches(args):
    from hermes_local.espaces.taches import TaskManager
    return TaskManager(db_path=args.db)


def cmd_taches_add(args) -> int:
    tm = _get_taches(args)
    t = tm.add(titre=args.titre, description=args.description or "",
               priorite=args.priorite, echeance=args.echeance,
               tags=args.tag or [])
    print(f"✓ Tâche créée [{t.id}] {t.titre} (priorité: {t.priorite.value})")
    return 0


def cmd_taches_list(args) -> int:
    tm = _get_taches(args)
    taches = tm.list(statut=args.statut, priorite=args.priorite, tag=args.tag)
    if args.json:
        _print_json([t.to_dict() for t in taches])
        return 0
    if not taches:
        print("Aucune tâche.")
        return 0
    for t in taches:
        marqueur = {"a_faire": "○", "en_cours": "◐", "faite": "✓", "annulee": "✗"}[t.statut.value]
        ligne = f"{marqueur} [{t.id}] {t.titre} ({t.priorite.value}"
        if t.echeance:
            ligne += f", échéance {t.echeance}"
        if t.tags:
            ligne += f", tags: {', '.join(t.tags)}"
        ligne += ")"
        print(ligne)
    return 0


def cmd_taches_done(args) -> int:
    tm = _get_taches(args)
    t = tm.complete(args.id)
    if not t:
        print(f"Tâche {args.id} introuvable.", file=sys.stderr)
        return 1
    print(f"✓ [{t.id}] {t.titre} marquée comme faite.")
    return 0


def cmd_taches_rm(args) -> int:
    tm = _get_taches(args)
    ok = tm.delete(args.id)
    print("Tâche supprimée." if ok else f"Tâche {args.id} introuvable.")
    return 0 if ok else 1


def cmd_taches_extract(args) -> int:
    tm = _get_taches(args)
    if args.texte:
        texte = args.texte
    else:
        texte = Path(args.fichier).read_text(encoding="utf-8")
    creees = tm.extract_from_text(texte)
    print(f"{len(creees)} tâche(s) extraite(s) :")
    for t in creees:
        print(f"  - [{t.id}] {t.titre} ({t.priorite.value})")
    return 0


def cmd_taches_export(args) -> int:
    tm = _get_taches(args)
    path = tm.export_markdown(args.sortie)
    print(f"Export Markdown : {path}")
    return 0


def cmd_taches_stats(args) -> int:
    _print_json(_get_taches(args).stats())
    return 0


def cmd_notes(args) -> int:
    from examples.prive.organisateur_notes import NotesOrganizer
    organizer = NotesOrganizer(base_dir=Path(args.dossier) if args.dossier else None)
    if args.fichier:
        organizer.notes = []
        content = Path(args.fichier).read_text(encoding="utf-8")
        from examples.prive.organisateur_notes import Note
        organizer.notes.append(Note(content, Path(args.fichier)))
    else:
        organizer.charger_notes()
    if not organizer.notes:
        print("Aucune note trouvée.")
        return 1
    print(f"Chargé {len(organizer.notes)} note(s)")
    if args.tout or args.classifier:
        for note in organizer.notes:
            organizer.classer_note(note)
            print(f"  {note.path.name if note.path else 'note'} -> {note.categories}")
    if args.recherche:
        for note, sim in organizer.rechercher_notes(args.recherche, top_k=args.top_k):
            print(f"\n[{sim:.3f}] {note.path.name if note.path else 'note'}")
            print(f"  {note.content[:200]}...")
    if args.rapport:
        print(organizer.generer_rapport_journalier())
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("taches", help="Gestionnaire de tâches (espace privé)")
    t_sub = p.add_subparsers(dest="taches_cmd", required=True)
    t_add = t_sub.add_parser("add", help="Ajouter une tâche")
    t_add.add_argument("titre")
    t_add.add_argument("--description", default="")
    t_add.add_argument("--priorite", default="moyenne", choices=["haute", "moyenne", "basse"])
    t_add.add_argument("--echeance", help="AAAA-MM-JJ")
    t_add.add_argument("--tag", action="append")
    t_add.add_argument("--db", help="Chemin du fichier de tâches (défaut: config)")
    t_add.set_defaults(func=cmd_taches_add)
    t_list = t_sub.add_parser("list", help="Lister les tâches")
    t_list.add_argument("--statut", choices=["a_faire", "en_cours", "faite", "annulee"])
    t_list.add_argument("--priorite", choices=["haute", "moyenne", "basse"])
    t_list.add_argument("--tag")
    t_list.add_argument("--db")
    t_list.add_argument("--json", action="store_true")
    t_list.set_defaults(func=cmd_taches_list)
    t_done = t_sub.add_parser("done", help="Marquer une tâche comme faite")
    t_done.add_argument("id")
    t_done.add_argument("--db")
    t_done.set_defaults(func=cmd_taches_done)
    t_rm = t_sub.add_parser("rm", help="Supprimer une tâche")
    t_rm.add_argument("id")
    t_rm.add_argument("--db")
    t_rm.set_defaults(func=cmd_taches_rm)
    t_ext = t_sub.add_parser("extract", help="Extraire les tâches d'un texte (IA locale)")
    t_ext.add_argument("--texte")
    t_ext.add_argument("--fichier")
    t_ext.add_argument("--db")
    t_ext.set_defaults(func=cmd_taches_extract)
    t_exp = t_sub.add_parser("export", help="Exporter en Markdown")
    t_exp.add_argument("--sortie", required=True)
    t_exp.add_argument("--db")
    t_exp.set_defaults(func=cmd_taches_export)
    t_stats = t_sub.add_parser("stats", help="Statistiques des tâches")
    t_stats.add_argument("--db")
    t_stats.set_defaults(func=cmd_taches_stats)

    p = sub.add_parser("notes", help="Organisateur de notes (espace privé)")
    p.add_argument("--dossier")
    p.add_argument("--fichier")
    p.add_argument("--tout", "-a", action="store_true")
    p.add_argument("--classifier", action="store_true")
    p.add_argument("--recherche")
    p.add_argument("--top-k", type=int, default=5)
    p.add_argument("--rapport", action="store_true")
    p.set_defaults(func=cmd_notes)
