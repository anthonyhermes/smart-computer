"""Commandes photos (tri de photos personnelles : scan, doublons, plan, apply, visages).

cli.py importe ce module et appelle register(sub) :
l'interface CLI reste identique. Aucune suppression jamais ; plan = dry-run.
Géocodage hors-ligne par défaut (lieux.json), Nominatim seulement avec --geo-en-ligne.
"""

import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _cache(args):
    return json.loads(open(args.cache, encoding='utf-8').read())


def cmd_photos_scan(args) -> int:
    from hermes_local.espaces import photos
    try:
        res = photos.scanner(args.src or [], args.cache, workers=args.workers,
                             exclude=args.exclude, sample=args.sample,
                             liste=args.liste, verbose=args.verbose)
    except ImportError as e:
        print(f"Extra 'photos' requis : uv pip install pillow-heif imagehash exifread ({e})",
              file=sys.stderr)
        return 1
    print(f"Scan terminé : {res['total']} en cache ({res['traites']} traités, "
          f"{res['duree_s']}s) -> {res['cache']}")
    return 0


def cmd_photos_stats(args) -> int:
    from hermes_local.espaces import photos
    st = photos.stats_cache(_cache(args))
    if args.json:
        _print_json(st)
    else:
        print(f"{st['fichiers']} fichiers, {st['taille_go']} Go — GPS: {st['avec_gps']}, "
              f"pHash: {st['avec_phash']}")
        print("Par type : " + ", ".join(f"{k}: {v}" for k, v in st['par_type'].items()))
        print("Par année : " + ", ".join(f"{k}: {v}" for k, v in st['par_annee'].items()))
    return 0


def cmd_photos_doublons(args) -> int:
    from hermes_local.espaces import photos
    records = list(_cache(args).values())
    groups, _ = photos.build_groups(records, args.hamming)
    csv_path, json_path = photos.ecrire_doublons(groups, args.out)
    n = sum(len(g) for g in groups)
    print(f"{len(groups)} groupes ({n} fichiers) -> {csv_path} + {json_path}")
    return 0


def cmd_photos_plan(args) -> int:
    from hermes_local.espaces import photos
    records = list(_cache(args).values())
    lieux = {}
    from pathlib import Path
    if args.lieux and Path(args.lieux).exists():
        lieux = json.loads(Path(args.lieux).read_text(encoding='utf-8'))
    if args.geo_en_ligne:
        clusters = {}
        for r in records:
            if r.get('gps'):
                clusters.setdefault(photos.cluster_key(r['gps']), []).append(r['gps'])
        print(f"Géocodage EN LIGNE de {len(clusters)} clusters (Nominatim, ~1 req/s)...",
              file=sys.stderr)
        for ck, pts in sorted(clusters.items()):
            lat = sum(p[0] for p in pts) / len(pts)
            lon = sum(p[1] for p in pts) / len(pts)
            lieux[f"cluster:{ck[0]},{ck[1]}"] = photos.reverse_geocode_en_ligne(lat, lon, lieux)
        if args.lieux:
            Path(args.lieux).write_text(json.dumps(lieux, ensure_ascii=False, indent=2),
                                        encoding='utf-8')
    rows = photos.planifier(records, args.dst, lieux, hamming=args.hamming,
                            dst_par_src=args.dst_par_src, skip_src=args.skip_src)
    plan = photos.ecrire_plan(rows, args.out)
    kept = sum(1 for r in rows if r['action'] == 'CONSERVER')
    print(f"Plan : {len(rows)} fichiers -> {kept} conservés, {len(rows) - kept} doublons "
          f"-> {plan}  >>> DRY-RUN : aucun fichier déplacé")
    return 0


def cmd_photos_apply(args) -> int:
    from hermes_local.espaces import photos
    res = photos.appliquer(args.plan, mode=args.mode, workers=args.workers)
    print(f"Terminé : {res['ok']} fichiers {res['mode']}s, {res['err']} erreur(s) "
          f"(aucune suppression effectuée)")
    return 0 if res['err'] == 0 else 1


def cmd_photos_visages(args) -> int:
    from hermes_local.espaces import visages
    cache = _cache(args)
    paths = [r['path'] for r in cache.values()
             if r.get('type') == 'image' and r.get('phash')]
    if args.src:
        paths = [p for p in paths if any(p.startswith(s) for s in args.src)]
    try:
        res = visages.scanner_visages(paths, args.out, workers=args.workers)
    except ImportError as e:
        print(f"Extra 'visages' requis : uv pip install face-recognition ({e})", file=sys.stderr)
        return 1
    print(f"Visages : {res['total']} fichiers en cache ({res['traites']} traités, "
          f"{res['erreurs']} erreurs) -> {res['out']}")
    return 0


def cmd_photos_visages_cluster(args) -> int:
    from hermes_local.espaces import visages
    cache = json.loads(open(args.visages, encoding='utf-8').read())
    noms = {}
    from pathlib import Path
    if args.noms and Path(args.noms).exists():
        noms = json.loads(Path(args.noms).read_text(encoding='utf-8'))
    clusters, path2cid = visages.cluster_visages(cache, seuil=args.seuil)
    out = visages.ecrire_clusters(clusters, noms, args.out)
    n_visages = sum(len(v.get('embeddings') or []) for v in cache.values())
    print(f"{n_visages} visages -> {len(clusters)} clusters de personnes -> {out}")
    if args.json:
        _print_json({"clusters": [{"id": f'P{i:04d}', "membres": len(c)}
                                  for i, c in enumerate(clusters, 1)]})
    return 0


def cmd_photos_planifier_rescan(args) -> int:
    """Enregistre un job récurrent 'rescan_photos' (exécuté par le daemon local)."""
    from hermes_local.espaces.scheduler import Scheduler
    params = {
        "sources": args.src or [],
        "cache": args.cache,
        "out": args.out,
        "workers": args.workers,
        "hamming": args.hamming,
    }
    if args.dst:
        params["dst"] = args.dst
        params["lieux"] = args.lieux
        if args.dst_par_src:
            params["dst_par_src"] = True
        if args.skip_src:
            params["skip_src"] = args.skip_src
    job = Scheduler().add_recurrent(args.frequence, "rescan_photos", params)
    print(f"✓ Job récurrent [{job['id']}] {job['frequence']} → rescan_photos "
          f"({len(params['sources'])} source(s), cache {args.cache}) — exécuté par le daemon "
          f"(`daemon start`) ; plan dry-run si --dst fourni, jamais d'apply auto")
    return 0


def cmd_photos_verifier(args) -> int:
    """Vérifie la cohérence du rapport de doublons avec les fichiers réels disque."""
    from hermes_local.espaces import photos
    res = photos.verifier_rapport(args.cache, groupes_path=args.groupes,
                                  plan_path=args.plan, hamming=args.hamming)
    if args.json:
        _print_json(res)
    else:
        st = res["stats"]
        print(f"Cache : {st['entrees_cache']} entrées ({st['fichiers_absents']} absentes du disque) | "
              f"{st['groupes']} groupes ({st['membres_groupes']} membres) | "
              f"{st['lignes_plan']} lignes de plan | {st['hash_md5_verifies']} MD5 revérifiés")
        if res["ok"]:
            print("✓ Rapport cohérent avec les fichiers réels — aucune anomalie.")
        else:
            print(f"✗ {len(res['anomalies'])} anomalie(s) :")
            for a in res["anomalies"][:30]:
                print(f"  - {a}")
    return 0 if res["ok"] else 1


def register(sub) -> None:
    """Enregistre les sous-commandes photos sur le parser principal."""
    p = sub.add_parser("photos", help="Tri de photos local (scan, doublons, plan année/lieu, apply, visages)")
    ph_sub = p.add_subparsers(dest="photos_cmd", required=True)

    p_scan = ph_sub.add_parser("scan", help="Scanner les sources (EXIF + MD5 + pHash, cache incrémental)")
    p_scan.add_argument("--src", action="append", default=[], help="dossier source (répétable)")
    p_scan.add_argument("--liste", help="fichier texte avec un chemin par ligne")
    p_scan.add_argument("--cache", default="photos_cache.json")
    p_scan.add_argument("--sample", type=int, default=0)
    p_scan.add_argument("--workers", type=int, default=8)
    p_scan.add_argument("--exclude", action="append", default=[])
    p_scan.add_argument("--verbose", action="store_true")
    p_scan.set_defaults(func=cmd_photos_scan)

    p_stats = ph_sub.add_parser("stats", help="Résumé du cache")
    p_stats.add_argument("--cache", default="photos_cache.json")
    p_stats.add_argument("--json", action="store_true")
    p_stats.set_defaults(func=cmd_photos_stats)

    p_dbl = ph_sub.add_parser("doublons", help="Détecter les groupes de doublons (MD5 + pHash)")
    p_dbl.add_argument("--cache", default="photos_cache.json")
    p_dbl.add_argument("--out", default="rapports_photos")
    p_dbl.add_argument("--hamming", type=int, default=10)
    p_dbl.set_defaults(func=cmd_photos_doublons)

    p_plan = ph_sub.add_parser("plan", help="Générer le plan de classement <dst>/<ANNEE>/<Lieu>/ (DRY-RUN)")
    p_plan.add_argument("--cache", default="photos_cache.json")
    p_plan.add_argument("--dst", required=True)
    p_plan.add_argument("--out", default="rapports_photos")
    p_plan.add_argument("--lieux", default="lieux.json", help="cache géocodage (hors-ligne)")
    p_plan.add_argument("--geo-en-ligne", action="store_true",
                        help="Géocodage inverse Nominatim EN LIGNE (réseau explicite, ~1 req/s)")
    p_plan.add_argument("--hamming", type=int, default=10)
    p_plan.add_argument("--dst-par-src", action="store_true",
                        help="tri en place : <disque source>:/Photos_triees")
    p_plan.add_argument("--skip-src", help="pattern de chemins source à ignorer")
    p_plan.set_defaults(func=cmd_photos_plan)

    p_apply = ph_sub.add_parser("apply", help="Appliquer un plan.csv (copier par défaut ; aucune suppression)")
    p_apply.add_argument("--plan", required=True)
    p_apply.add_argument("--mode", choices=["copier", "deplacer"], default="copier")
    p_apply.add_argument("--workers", type=int, default=8)
    p_apply.set_defaults(func=cmd_photos_apply)

    p_vis = ph_sub.add_parser("visages", help="Calculer les embeddings de visages (extra 'visages', 100 %% local)")
    p_vis.add_argument("--cache", default="photos_cache.json")
    p_vis.add_argument("--out", default="visages.json")
    p_vis.add_argument("--src", action="append", default=[], help="filtrer par racine source")
    p_vis.add_argument("--workers", type=int, default=4)
    p_vis.set_defaults(func=cmd_photos_visages)

    p_clu = ph_sub.add_parser("visages-cluster", help="Regrouper les visages en personnes (cosinus + union-find)")
    p_clu.add_argument("--visages", default="visages.json")
    p_clu.add_argument("--seuil", type=float, default=0.6)
    p_clu.add_argument("--noms", help="JSON {\"P0001\": \"Alice\"} pour nommer les clusters")
    p_clu.add_argument("--out", default="clusters_visages.json")
    p_clu.add_argument("--json", action="store_true")
    p_clu.set_defaults(func=cmd_photos_visages_cluster)

    p_rescan = ph_sub.add_parser("planifier-rescan",
                                 help="Job récurrent rescan incrémental (daemon) : scan + doublons (+ plan dry-run)")
    p_rescan.add_argument("--frequence", choices=["horaire", "quotidien", "hebdomadaire"], default="quotidien")
    p_rescan.add_argument("--src", action="append", default=[], help="dossier source (répétable)")
    p_rescan.add_argument("--cache", default="photos_cache.json")
    p_rescan.add_argument("--out", default="rapports_photos")
    p_rescan.add_argument("--dst", help="générer aussi le plan (dry-run) vers ce dossier")
    p_rescan.add_argument("--lieux", default="lieux.json")
    p_rescan.add_argument("--dst-par-src", action="store_true")
    p_rescan.add_argument("--skip-src")
    p_rescan.add_argument("--hamming", type=int, default=10)
    p_rescan.add_argument("--workers", type=int, default=8)
    p_rescan.set_defaults(func=cmd_photos_planifier_rescan)

    p_ver = ph_sub.add_parser("verifier", help="Vérifier le rapport de doublons/plan contre les fichiers réels du disque")
    p_ver.add_argument("--cache", default="photos_cache.json")
    p_ver.add_argument("--groupes", help="groupes.json du rapport doublons")
    p_ver.add_argument("--plan", help="plan.csv à contrôler")
    p_ver.add_argument("--hamming", type=int, default=10)
    p_ver.add_argument("--json", action="store_true")
    p_ver.set_defaults(func=cmd_photos_verifier)
