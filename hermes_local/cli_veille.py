"""Commande veille (flux, signets, sujets, sources, run, planifier, chercher) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _get_veille(args):
    from hermes_local.espaces.veille import Veille
    return Veille(db_path=getattr(args, "db", None), sujets_path=getattr(args, "sujets", None),
                  sources_path=getattr(args, "sources", None))


def cmd_veille_flux(args) -> int:
    from hermes_local.espaces.veille import fetch_flux
    for item in fetch_flux(args.url, max_items=args.max):
        print(f"- {item['titre']}\n  {item['lien']} ({item['date']})\n  {item['resume'][:200]}")
    return 0


def cmd_veille_signet(args) -> int:
    s = _get_veille(args).ajouter_signet(args.url, titre=args.titre,
                                         tags=args.tag or [], resumer=not args.no_resume)
    print(f"✓ Signet [{s['id']}] {s['titre']} — {s['url']}")
    if s.get("resume"):
        print(f"  Résumé : {s['resume'][:300]}")
    return 0


def cmd_veille_list(args) -> int:
    for s in _get_veille(args).list(tag=args.tag):
        print(f"[{s['id']}] {s['titre']} — {s['url']} ({s['date'][:10]})")
    return 0


def cmd_veille_rm(args) -> int:
    ok = _get_veille(args).supprimer(args.id)
    print("Signet supprimé." if ok else f"Signet {args.id} introuvable.")
    return 0 if ok else 1


def cmd_veille_kb(args) -> int:
    n = _get_veille(args).ingest_kb(collection=args.collection)
    print(f"{n} signet(s) ingéré(s) dans la base '{args.collection}'.")
    return 0


def cmd_veille_sujet_add(args) -> int:
    try:
        s = _get_veille(args).ajouter_sujet(args.nom, requetes=args.requete,
                                            types=args.type, flux=args.flux,
                                            sources=args.source, tags=args.tag)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"✓ Sujet [{s['id']}] {s['nom']} — requêtes : {', '.join(s['requetes'])}"
          f" — types : {', '.join(s['types'])}")
    return 0


def cmd_veille_sujet_list(args) -> int:
    sujets = _get_veille(args).list_sujets()
    if args.json:
        _print_json(sujets)
        return 0
    if not sujets:
        print("Aucun sujet de veille défini (voir `veille sujet add`).")
        return 0
    for s in sujets:
        print(f"[{s['id']}] {s['nom']} — types : {', '.join(s['types'])} — "
              f"{len(s.get('resultats', []))} résultat(s), dernier run : {s.get('dernier_run') or 'jamais'}")
        for r in s["requetes"]:
            print(f"    requête : {r}")
        for f in s.get("flux", []):
            print(f"    flux : {f}")
    return 0


def cmd_veille_sujet_rm(args) -> int:
    ok = _get_veille(args).supprimer_sujet(args.id)
    print("Sujet supprimé." if ok else f"Sujet {args.id} introuvable.")
    return 0 if ok else 1


def _veille_collection(args) -> str:
    espace = getattr(args, "espace", None)
    if espace:
        from hermes_local.espaces.espaces import collection_pour_espace
        return collection_pour_espace(espace)
    return args.collection


def cmd_veille_run(args) -> int:
    v = _get_veille(args)
    ids = [s["id"] for s in v.list_sujets()] if args.sujet == "all" else [args.sujet]
    if not ids:
        print("Aucun sujet de veille défini (voir `veille sujet add`).", file=sys.stderr)
        return 1
    collection = _veille_collection(args) if args.kb else None
    code = 0
    for sid in ids:
        try:
            recap = v.executer_sujet(sid, types=args.type, max_par_type=args.max,
                                     telecharger=args.telecharger, resumer=args.resumer,
                                     kb_collection=collection)
        except ValueError as e:
            print(f"Erreur : {e}", file=sys.stderr)
            code = 1
            continue
        if args.json:
            _print_json(recap)
        else:
            print(f"[{recap['id']}] {recap['sujet']} : {recap['nouveaux']} nouveau(x) / "
                  f"{recap['total']} résultat(s), {len(recap['telecharges'])} téléchargement(s), "
                  f"{recap['kb_ingeres']} ingéré(s) KB")
            for r in recap["resultats"]:
                print(f"  - [{r['type']}/{r['source']}] {r['titre'][:90]} — {r['url']}")
                if r.get("fichier"):
                    print(f"    fichier : {r['fichier']}")
    return code


def cmd_veille_chercher(args) -> int:
    try:
        resultats = _get_veille(args).chercher(args.requete, types=args.type,
                                              max_par_type=args.max,
                                              telecharger=args.telecharger, resumer=args.resumer,
                                              dossier=args.dossier)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    if args.json:
        _print_json(resultats)
        return 0
    if not resultats:
        print("Aucun résultat.")
        return 0
    for r in resultats:
        print(f"- [{r['type']}/{r['source']}] {r['titre'][:90]}\n  {r['url']}")
        if r.get("fichier"):
            print(f"  fichier : {r['fichier']}")
        if r.get("resume"):
            print(f"  résumé : {r['resume'][:200]}")
    return 0


def cmd_veille_source_add(args) -> int:
    try:
        s = _get_veille(args).ajouter_source(args.url, nom=args.nom, tags=args.tag)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"✓ Source [{s['id']}] {s['nom']} — {s['url']}")
    return 0


def cmd_veille_source_list(args) -> int:
    sources = _get_veille(args).list_sources(tag=args.tag)
    if args.json:
        _print_json(sources)
        return 0
    if not sources:
        print("Aucune source définie (fichier sources.json éditable à la main, ou `veille source add`).")
        return 0
    for s in sources:
        print(f"[{s['id']}] {s['nom']} — {s['url']} — {len(s.get('resultats', []))} item(s), "
              f"dernier run : {s.get('dernier_run') or 'jamais'}"
              + (f" — tags : {', '.join(s['tags'])}" if s.get("tags") else ""))
    return 0


def cmd_veille_source_rm(args) -> int:
    ok = _get_veille(args).supprimer_source(args.id)
    print("Source supprimée." if ok else f"Source {args.id} introuvable.")
    return 0 if ok else 1


def cmd_veille_source_run(args) -> int:
    v = _get_veille(args)
    ids = None if args.source == "all" else [args.source]
    try:
        recaps = v.executer_sources(source_ids=ids, max_items=args.max,
                                    resumer=args.resumer,
                                    kb_collection=_veille_collection(args) if args.kb else None)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    if args.json:
        _print_json(recaps)
        return 0
    for r in recaps:
        print(f"[{r['id']}] {r['nom']} : {r['nouveaux']} nouveau(x) / {r['total']} item(s) — {r['url']}")
    if not recaps:
        print("Aucune source à exécuter.")
    return 0


def cmd_veille_planifier(args) -> int:
    """Planifie une veille récurrente (quotidienne) dans le scheduler (jobs JSON,
    exécution in-process au `scheduler run` — aucun script écrit)."""
    from hermes_local.espaces.scheduler import Scheduler
    params = {
        "cible": args.cible,
        "max": args.max,
        "telecharger": bool(args.telecharger),
        "resumer": bool(args.resumer),
    }
    if args.type:
        params["types"] = args.type
    if args.kb:
        params["kb_collection"] = _veille_collection(args)
    try:
        job = Scheduler(jobs_file=getattr(args, "db", None)).add_recurrent(args.frequence, "veille", params)
    except Exception as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"✓ Job récurrent [{job['id']}] {job['frequence']} → veille (cible : {args.cible}) {params}")
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("veille", help="Veille internet par sujets + flux RSS + signets (réseau sur appel explicite)")
    ve_sub = p.add_subparsers(dest="veille_cmd", required=True)
    ve_flux = ve_sub.add_parser("flux", help="Lire un flux RSS/Atom")
    ve_flux.add_argument("--url", required=True)
    ve_flux.add_argument("--max", type=int, default=10)
    ve_flux.add_argument("--db")
    ve_flux.set_defaults(func=cmd_veille_flux)
    ve_signet = ve_sub.add_parser("signet", help="Ajouter un signet résolu+résumé")
    ve_signet.add_argument("--url", required=True)
    ve_signet.add_argument("--titre")
    ve_signet.add_argument("--tag", action="append")
    ve_signet.add_argument("--no-resume", action="store_true")
    ve_signet.add_argument("--db")
    ve_signet.set_defaults(func=cmd_veille_signet)
    ve_list = ve_sub.add_parser("list", help="Lister les signets")
    ve_list.add_argument("--tag")
    ve_list.add_argument("--db")
    ve_list.set_defaults(func=cmd_veille_list)
    ve_rm = ve_sub.add_parser("rm", help="Supprimer un signet")
    ve_rm.add_argument("id")
    ve_rm.add_argument("--db")
    ve_rm.set_defaults(func=cmd_veille_rm)
    ve_kb = ve_sub.add_parser("kb", help="Ingérer les signets dans la base de connaissances")
    ve_kb.add_argument("--collection", default="hermes_veille")
    ve_kb.add_argument("--db")
    ve_kb.set_defaults(func=cmd_veille_kb)
    ve_sujet = ve_sub.add_parser("sujet", help="Sujets de veille internet (définis à l'utilisation)")
    ve_sujet_sub = ve_sujet.add_subparsers(dest="sujet_cmd", required=True)
    ve_s_add = ve_sujet_sub.add_parser("add", help="Définir un sujet de veille")
    ve_s_add.add_argument("nom")
    ve_s_add.add_argument("--requete", action="append", required=True,
                          help="Requête de recherche (répétable)")
    ve_s_add.add_argument("--type", dest="type", action="append",
                          choices=["litterature", "actus", "documents"],
                          help="Type de veille (répétable ; défaut : les trois)")
    ve_s_add.add_argument("--flux", action="append",
                          help="Flux RSS/Atom pour les actualités (répétable)")
    ve_s_add.add_argument("--source", action="append",
                          help="Source rattachée par id ou tag (répétable ; voir `veille source list`)")
    ve_s_add.add_argument("--tag", action="append")
    ve_s_add.add_argument("--db")
    ve_s_add.add_argument("--sujets", help="Chemin du fichier des sujets (défaut: config)")
    ve_s_add.add_argument("--sources", help="Chemin du fichier des sources (défaut: config)")
    ve_s_add.set_defaults(func=cmd_veille_sujet_add)
    ve_s_list = ve_sujet_sub.add_parser("list", help="Lister les sujets de veille")
    ve_s_list.add_argument("--json", action="store_true")
    ve_s_list.add_argument("--db")
    ve_s_list.add_argument("--sujets")
    ve_s_list.add_argument("--sources")
    ve_s_list.set_defaults(func=cmd_veille_sujet_list)
    ve_s_rm = ve_sujet_sub.add_parser("rm", help="Supprimer un sujet de veille")
    ve_s_rm.add_argument("id")
    ve_s_rm.add_argument("--db")
    ve_s_rm.add_argument("--sujets")
    ve_s_rm.add_argument("--sources")
    ve_s_rm.set_defaults(func=cmd_veille_sujet_rm)
    ve_src = ve_sub.add_parser("source", help="Sources de veille (flux), fichier JSON de données sources.json")
    ve_src_sub = ve_src.add_subparsers(dest="source_cmd", required=True)
    ve_src_add = ve_src_sub.add_parser("add", help="Ajouter une source (flux RSS/Atom)")
    ve_src_add.add_argument("url")
    ve_src_add.add_argument("--nom")
    ve_src_add.add_argument("--tag", action="append")
    ve_src_add.add_argument("--db")
    ve_src_add.add_argument("--sujets")
    ve_src_add.add_argument("--sources", help="Chemin du fichier des sources (défaut: config, éditable à la main)")
    ve_src_add.set_defaults(func=cmd_veille_source_add)
    ve_src_list = ve_src_sub.add_parser("list", help="Lister les sources")
    ve_src_list.add_argument("--tag")
    ve_src_list.add_argument("--json", action="store_true")
    ve_src_list.add_argument("--db")
    ve_src_list.add_argument("--sujets")
    ve_src_list.add_argument("--sources")
    ve_src_list.set_defaults(func=cmd_veille_source_list)
    ve_src_rm = ve_src_sub.add_parser("rm", help="Supprimer une source (id ou tag)")
    ve_src_rm.add_argument("id")
    ve_src_rm.add_argument("--db")
    ve_src_rm.add_argument("--sujets")
    ve_src_rm.add_argument("--sources")
    ve_src_rm.set_defaults(func=cmd_veille_source_rm)
    ve_src_run = ve_src_sub.add_parser("run", help="Lire les sources seules (réseau sur appel explicite)")
    ve_src_run.add_argument("--source", default="all", help="ID/tag d'une source, ou 'all' (défaut)")
    ve_src_run.add_argument("--max", type=int, default=10, help="Items max par flux (défaut: 10)")
    ve_src_run.add_argument("--resumer", action="store_true", help="Résumer avec l'IA locale")
    ve_src_run.add_argument("--kb", action="store_true", help="Ingérer les items dans la KB")
    ve_src_run.add_argument("--collection", default="hermes_veille")
    ve_src_run.add_argument("--espace", choices=["pro", "prive"])
    ve_src_run.add_argument("--json", action="store_true")
    ve_src_run.add_argument("--db")
    ve_src_run.add_argument("--sujets")
    ve_src_run.add_argument("--sources")
    ve_src_run.set_defaults(func=cmd_veille_source_run)
    ve_run = ve_sub.add_parser("run", help="Exécuter la veille d'un sujet (réseau sur appel explicite)")
    ve_run.add_argument("sujet", help="ID du sujet ou 'all'")
    ve_run.add_argument("--type", action="append", choices=["litterature", "actus", "documents"],
                        help="Limiter à certains types (répétable)")
    ve_run.add_argument("--max", type=int, default=5,
                        help="Résultats max par requête et par type (défaut: 5)")
    ve_run.add_argument("--telecharger", action="store_true",
                        help="Télécharger les documents trouvés en local")
    ve_run.add_argument("--resumer", action="store_true",
                        help="Résumer les pages avec l'IA locale")
    ve_run.add_argument("--kb", action="store_true",
                        help="Ingérer les résultats dans la base de connaissances")
    ve_run.add_argument("--collection", default="hermes_veille")
    ve_run.add_argument("--espace", choices=["pro", "prive"],
                        help="Raccourci collection KB : pro=hermes_kb_pro, prive=hermes_kb_prive")
    ve_run.add_argument("--json", action="store_true")
    ve_run.add_argument("--db")
    ve_run.add_argument("--sujets")
    ve_run.add_argument("--sources")
    ve_run.set_defaults(func=cmd_veille_run)
    ve_plan = ve_sub.add_parser("planifier", help="Planifier une veille récurrente (jobs JSON du scheduler, aucun script)")
    ve_plan.add_argument("cible", help="'all', 'sources' ou id d'un sujet")
    ve_plan.add_argument("--frequence", choices=["quotidien", "hebdomadaire"], default="quotidien")
    ve_plan.add_argument("--type", action="append", choices=["litterature", "actus", "documents"])
    ve_plan.add_argument("--max", type=int, default=5)
    ve_plan.add_argument("--telecharger", action="store_true")
    ve_plan.add_argument("--resumer", action="store_true")
    ve_plan.add_argument("--kb", action="store_true")
    ve_plan.add_argument("--collection", default="hermes_veille")
    ve_plan.add_argument("--espace", choices=["pro", "prive"])
    ve_plan.add_argument("--db", help="Fichier des jobs du scheduler (défaut: config)")
    ve_plan.set_defaults(func=cmd_veille_planifier)
    ve_ch = ve_sub.add_parser("chercher", help="Recherche ponctuelle littérature/actus/documents")
    ve_ch.add_argument("requete")
    ve_ch.add_argument("--type", action="append", choices=["litterature", "actus", "documents"],
                       help="Limiter à certains types (répétable ; défaut : les trois)")
    ve_ch.add_argument("--max", type=int, default=5)
    ve_ch.add_argument("--telecharger", action="store_true")
    ve_ch.add_argument("--resumer", action="store_true")
    ve_ch.add_argument("--dossier", help="Dossier de téléchargement (défaut: veille/telechargements/<requête>)")
    ve_ch.add_argument("--json", action="store_true")
    ve_ch.add_argument("--db")
    ve_ch.add_argument("--sujets")
    ve_ch.add_argument("--sources")
    ve_ch.set_defaults(func=cmd_veille_chercher)
