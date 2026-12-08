"""Commandes mémoire persistante et scheduler (memoire, scheduler) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _get_memoire(args):
    from hermes_local.espaces.memoire import MemoireManager
    return MemoireManager(db_path=getattr(args, "db", None))


def cmd_memoire_add(args) -> int:
    m = _get_memoire(args).remember(args.texte, categorie=args.categorie,
                                    importance=args.importance, tags=args.tag or [],
                                    indexer=not args.no_index)
    print(f"✓ Mémorisé [{m.id}] ({m.categorie}, importance {m.importance}) : {m.texte}")
    return 0


def cmd_memoire_recall(args) -> int:
    results = _get_memoire(args).recall(args.requete, top_k=args.top_k)
    if args.json:
        _print_json(results)
        return 0
    if not results:
        print("Aucune mémoire pertinente.")
        return 0
    for m in results:
        print(f"[{m['score']:.3f}] ({m['mode']}) [{m['id']}] [{m['categorie']}] {m['texte']}")
    return 0


def cmd_memoire_list(args) -> int:
    mems = _get_memoire(args).list(categorie=args.categorie)
    for m in mems:
        print(f"[{m.id}] ({m.categorie}, imp. {m.importance}) {m.texte}")
    return 0


def cmd_memoire_forget(args) -> int:
    ok = _get_memoire(args).forget(args.id)
    print("Oublié." if ok else f"Mémoire {args.id} introuvable.", file=sys.stderr if not ok else sys.stdout)
    return 0 if ok else 1


def cmd_memoire_stats(args) -> int:
    _print_json(_get_memoire(args).stats())
    return 0


def cmd_memoire_consolider(args) -> int:
    res = _get_memoire(args).consolider(seuil=args.seuil, budget=args.budget)
    if args.json:
        _print_json(res)
    else:
        print(f"Consolidation : {res['avant']} -> {res['apres']} entrées "
              f"({res['doublons_fusionnes']} doublon(s) fusionné(s), "
              f"{res['archivees']} archivée(s) vers la KB)")
    return 0


def cmd_memoire_sync(args) -> int:
    """Synchronisation mémoire Hermes (NOUS) <-> mémoire locale (export/import JSON)."""
    mm = _get_memoire(args)
    res = {}
    if getattr(args, "import_hermes", None):
        res["import"] = mm.importer_depuis_hermes(args.import_hermes, espace=args.espace,
                                                   indexer=not args.no_index)
    if getattr(args, "export_local", None):
        res["export"] = mm.exporter_pour_hermes(args.export_local)
    if not res:
        print("Préciser --import-hermes FICHIER et/ou --export-local FICHIER", file=sys.stderr)
        return 1
    if args.json:
        _print_json(res)
    else:
        for k, v in res.items():
            print(f"{k} : {v}")
    return 0


def _get_scheduler(args):
    from hermes_local.espaces.scheduler import Scheduler
    return Scheduler(jobs_file=getattr(args, "db", None))


def cmd_scheduler_add_rappel(args) -> int:
    job = _get_scheduler(args).add_rappel(args.quand, args.message)
    print(f"✓ Rappel [{job['id']}] le {job['quand']} : {job['message']}")
    return 0


def cmd_scheduler_add_recurrent(args) -> int:
    import json as _json
    params = _json.loads(args.params) if args.params else {}
    job = _get_scheduler(args).add_recurrent(args.frequence, args.action, params)
    print(f"✓ Job récurrent [{job['id']}] {job['frequence']} → {job['action']}")
    return 0


def cmd_scheduler_add_echeances(args) -> int:
    job = _get_scheduler(args).add_echeances(horizon_heures=args.horizon)
    print(f"✓ Job échéances [{job['id']}] (horizon {job['horizon_heures']}h)")
    return 0


def cmd_scheduler_list(args) -> int:
    for j in _get_scheduler(args).list():
        statut = "actif" if j.get("actif", True) else "inactif"
        if j["type"] == "rappel":
            print(f"[{j['id']}] ({statut}) rappel le {j['quand']} : {j['message']}")
        elif j["type"] == "recurrent":
            print(f"[{j['id']}] ({statut}) {j['frequence']} → {j['action']} {j.get('params', {})}")
        else:
            print(f"[{j['id']}] ({statut}) échéances (horizon {j.get('horizon_heures', 24)}h)")
    return 0


def cmd_scheduler_rm(args) -> int:
    ok = _get_scheduler(args).rm(args.id)
    print("Job supprimé." if ok else f"Job {args.id} introuvable.")
    return 0 if ok else 1


def cmd_scheduler_run(args) -> int:
    notifs = _get_scheduler(args).run_due()
    if not notifs:
        print("Aucun job à exécuter.")
    for n in notifs:
        print(f"🔔 [{n['ts']}] {n['titre']} : {n['message']}")
    return 0


def cmd_scheduler_notifs(args) -> int:
    for n in _get_scheduler(args).notifications(limit=args.limit):
        print(f"[{n['ts']}] {n['titre']} : {n['message']}")
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("memoire", help="Mémoire long terme de l'utilisateur")
    m_sub = p.add_subparsers(dest="memoire_cmd", required=True)
    m_add = m_sub.add_parser("add", help="Mémoriser un fait/préférence")
    m_add.add_argument("texte")
    m_add.add_argument("--categorie", default="fait", choices=["fait", "preference", "decision", "habitude"])
    m_add.add_argument("--importance", type=int, default=3)
    m_add.add_argument("--tag", action="append")
    m_add.add_argument("--no-index", action="store_true", help="Ne pas indexer dans la KB")
    m_add.add_argument("--db")
    m_add.set_defaults(func=cmd_memoire_add)
    m_rec = m_sub.add_parser("recall", help="Retrouver des mémoires par requête")
    m_rec.add_argument("requete")
    m_rec.add_argument("--top-k", type=int, default=5)
    m_rec.add_argument("--json", action="store_true")
    m_rec.add_argument("--db")
    m_rec.set_defaults(func=cmd_memoire_recall)
    m_list = m_sub.add_parser("list", help="Lister les mémoires")
    m_list.add_argument("--categorie")
    m_list.add_argument("--db")
    m_list.set_defaults(func=cmd_memoire_list)
    m_rm = m_sub.add_parser("forget", help="Oublier une mémoire")
    m_rm.add_argument("id")
    m_rm.add_argument("--db")
    m_rm.set_defaults(func=cmd_memoire_forget)
    m_st = m_sub.add_parser("stats", help="Statistiques")
    m_st.add_argument("--db")
    m_st.set_defaults(func=cmd_memoire_stats)
    m_co = m_sub.add_parser("consolider", help="Consolidation planifiée (doublons + archivage RAG + journal)")
    m_co.add_argument("--seuil", type=float, default=0.9)
    m_co.add_argument("--budget", type=int, default=None)
    m_co.add_argument("--json", action="store_true")
    m_co.add_argument("--db")
    m_co.set_defaults(func=cmd_memoire_consolider)
    m_sync = m_sub.add_parser("sync", help="Synchroniser la mémoire avec Hermes (NOUS) : export/import JSON avec anti-doublon")
    m_sync.add_argument("--import-hermes", metavar="FICHIER", help="Importer un export mémoire de Hermes")
    m_sync.add_argument("--export-local", metavar="FICHIER", help="Exporter la mémoire locale pour Hermes")
    m_sync.add_argument("--espace", default="pro", choices=["pro", "prive"])
    m_sync.add_argument("--no-index", action="store_true", help="Ne pas indexer les imports dans la KB")
    m_sync.add_argument("--json", action="store_true")
    m_sync.add_argument("--db")
    m_sync.set_defaults(func=cmd_memoire_sync)

    p = sub.add_parser("scheduler", help="Planificateur local (rappels, récurrences, échéances)")
    sc_sub = p.add_subparsers(dest="scheduler_cmd", required=True)
    sc_rappel = sc_sub.add_parser("add-rappel", help="Rappel à 'AAAA-MM-JJ HH:MM'")
    sc_rappel.add_argument("quand")
    sc_rappel.add_argument("message")
    sc_rappel.add_argument("--db")
    sc_rappel.set_defaults(func=cmd_scheduler_add_rappel)
    sc_rec = sc_sub.add_parser("add-recurrent", help="Job récurrent (horaire/quotidien/hebdomadaire)")
    sc_rec.add_argument("frequence", choices=["horaire", "quotidien", "hebdomadaire"])
    sc_rec.add_argument("action", choices=["rapport_journalier", "ingest_dossier", "backup", "veille", "surveillance_ressources", "consolidation_memoire"])
    sc_rec.add_argument("--params", help="JSON, ex: {\"dossier\": \"~/Documents\"} ; ingest_dossier sans dossier + {\"tri_strict\": true} = tri strict (sas attente/validation/)")
    sc_rec.add_argument("--db")
    sc_rec.set_defaults(func=cmd_scheduler_add_recurrent)
    sc_ech = sc_sub.add_parser("add-echeances", help="Surveille les échéances des tâches")
    sc_ech.add_argument("--horizon", type=int, default=24, help="Horizon en heures")
    sc_ech.add_argument("--db")
    sc_ech.set_defaults(func=cmd_scheduler_add_echeances)
    sc_list = sc_sub.add_parser("list", help="Lister les jobs")
    sc_list.add_argument("--db")
    sc_list.set_defaults(func=cmd_scheduler_list)
    sc_rm = sc_sub.add_parser("rm", help="Supprimer un job")
    sc_rm.add_argument("id")
    sc_rm.add_argument("--db")
    sc_rm.set_defaults(func=cmd_scheduler_rm)
    sc_run = sc_sub.add_parser("run", help="Exécuter les jobs arrivés à échéance")
    sc_run.add_argument("--db")
    sc_run.set_defaults(func=cmd_scheduler_run)
    sc_notifs = sc_sub.add_parser("notifs", help="Voir les dernières notifications")
    sc_notifs.add_argument("--limit", type=int, default=20)
    sc_notifs.add_argument("--db")
    sc_notifs.set_defaults(func=cmd_scheduler_notifs)
