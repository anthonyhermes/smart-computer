"""Commandes système (status, doctor, ressources, serve, addin Office, cache purge, purge) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys
from pathlib import Path

from hermes_local.core.ia_local import ia_manager

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def cmd_doctor(args) -> int:
    """C16 : diagnostic de sante complet (texte ou --json)."""
    from hermes_local.systeme.doctor import run_doctor, format_texte
    res = run_doctor()
    if getattr(args, "json", False):
        _print_json(res)
    else:
        print(format_texte(res), end="")
    return 0 if res["ok"] else 1


def cmd_status(args) -> int:
    from hermes_local.systeme.ressources import recommandations
    statut = ia_manager.get_status()
    statut["machine"] = recommandations()
    _print_json(statut)
    return 0


def cmd_ressources(args) -> int:
    from hermes_local.systeme.ressources import recommandations
    rec = recommandations()
    if args.json:
        _print_json(rec)
        return 0
    cpu = rec["cpu"] or {}
    print(f"Profil machine : {rec['profil']}")
    print(f"  CPU   : {cpu.get('coeurs')} coeur(s)"
          + (f", charge {cpu.get('charge')}" if cpu.get("charge") else "")
          + (f", {cpu.get('pourcent')} %" if cpu.get("pourcent") is not None else ""))
    if rec["ram_totale_go"] is not None:
        print(f"  RAM   : {rec['ram_libre_go']} Go libres / {rec['ram_totale_go']} Go")
    else:
        print("  RAM   : indéterminable sans psutil (/proc/meminfo ou Windows requis)")
    if rec["disque_libre_go"] is not None:
        print(f"  Disque: {rec['disque_libre_go']} Go libres")
    gpu = rec.get("gpu") or {}
    if gpu.get("type") not in (None, "cpu"):
        vram = f", {gpu.get('vram_go')} Go" if gpu.get("vram_go") else ""
        print(f"  GPU   : {gpu.get('detail')}{vram}")
    else:
        print("  GPU   : non détecté (CPU seul)")
    print(f"  Modèle de génération conseillé : {rec['modele_generation']}")
    print(f"  Aperçu OCR max : {rec['ocr_apercu_max_pages']} page(s), workers max : {rec['workers_max']}")
    bench = rec.get("bench") or {}
    if bench.get("date"):
        perime = " — PÉRIMÉ, relancer `cli.py ressources bench`" if bench.get("perime") else ""
        print(f"  Bench : cache du {bench['date']} ({bench['age_jours']} j){perime}")
    else:
        print("  Bench : aucun cache (lancer `cli.py ressources bench` pour affiner la sélection)")
    for c in rec["conseils"]:
        print(f"  - {c}")
    return 0


def cmd_ressources_modele(args) -> int:
    """Modèle de génération conseillé pour CETTE machine (profil mesuré + Ollama)."""
    from hermes_local.core.ia_local import OllamaClient
    from hermes_local.systeme.ressources import modele_conseille, modele_pour_tache
    if getattr(args, "tache", None):
        res = modele_pour_tache(args.tache)
        if args.json:
            _print_json(res)
            return 0
        print(f"Tâche '{res['tache']}' -> modèle : {res['modele']}")
        print(f"  ({res['raison']})")
        print(f"  Installation : ollama pull {res['modele']}")
        return 0
    mc = modele_conseille()
    if getattr(args, "draft", False):
        from hermes_local.systeme.catalogue_modeles import draft_pour
        mc["draft"] = draft_pour(mc["modele"])
    if args.json:
        mc["installe"] = None
        client = OllamaClient()
        if client.is_available():
            mc["installe"] = mc["modele"] in client.list_models()
        _print_json(mc)
        return 0
    print(f"Profil machine : {mc['profil']} ({mc['ram_totale_go']} Go de RAM, {mc['coeurs']} coeur(s))")
    gpu = mc.get("gpu") or {}
    if gpu.get("type") not in (None, "cpu"):
        vram = f", {gpu.get('vram_go')} Go" if gpu.get("vram_go") else ""
        print(f"GPU : {gpu.get('detail')}{vram} — budget VRAM pris en compte")
    print(f"Modèle de génération conseillé : {mc['modele']} (source : {mc['source']})")
    if mc.get("catalogue"):
        print(f"  Catalogue    : {mc['catalogue']['raison']}")
    print(f"  Installation : {mc['commande']}")
    print(f"  Surcharge    : export {mc['cle_env']}=<modele>")
    d = mc.get("draft")
    if getattr(args, "draft", False):
        if d:
            print(f"  Draft (décodage spéculatif) : {d['draft']}")
            print(f"  Modelfile :\n{d['modelfile']}")
            print(f"  Commande  : {d['commande']}  (puis utiliser le modèle '{d['nom']}')")
        else:
            print("  Draft : aucun modèle draft connu pour ce modèle (voir Config.DRAFT_MODELS)")
    client = OllamaClient()
    if not client.is_available():
        print("  Ollama injoignable : statut d'installation inconnu (démarrer Ollama puis revoir).")
    elif mc["modele"] in client.list_models():
        print("  \u2713 Déjà installé localement")
    else:
        print("  \u2717 Pas encore installé localement")
    return 0


def cmd_ressources_bench(args) -> int:
    """Benchmark local réel des modèles installés (tok/s médian, chargement, RAM)."""
    from hermes_local.core.config import Config
    from hermes_local.systeme.benchmark import bench_catalogue, infos_bench
    if getattr(args, "si_perime", False):
        infos = infos_bench()
        if not infos["perime"]:
            if args.json:
                _print_json(infos)
            else:
                print(f"Cache de benchmark frais ({infos['date']}, {infos['age_jours']} j) — rien à faire.")
            return 0
    res = bench_catalogue(runs=getattr(args, "runs", None))
    if res.get("erreur"):
        print(f"Erreur : {res['erreur']}", file=sys.stderr)
        return 1
    if args.json:
        _print_json(res)
        return 0
    if not res["resultats"]:
        print("Aucun modèle de génération installé à benchmarker "
              "(installer d'abord : voir `cli.py ressources modele`).")
        return 0
    print(f"Benchmark local ({res['date']}) — prompt de référence, température 0, "
          f"médiane de {Config.BENCH_RUNS} runs :")
    for nom, r in sorted(res["resultats"].items(), key=lambda x: -x[1]["tok_s"]):
        ram = f", {r['ram_go']} Go en RAM" if r.get("ram_go") else ""
        runs = f", {r['runs']} runs" if r.get("runs") else ""
        print(f"  {nom:<36} {r['tok_s']:>6} tok/s  (chargement {r['chargement_s']} s{runs}{ram})")
    if res["ignores"]:
        print(f"  Ignorés (pas installés/échec) : {', '.join(res['ignores'])}")
    print("\nLes résultats alimentent la sélection (`cli.py ressources modele`) : "
          "à qualité égale, le plus rapide MESURÉ gagne.")
    return 0


def cmd_ressources_catalogue(args) -> int:
    """Catalogue vivant des modèles ; --actualiser/--renouveler = réseau explicite."""
    from hermes_local.systeme.catalogue_modeles import charger_catalogue, renouveler_catalogue
    if args.renouveler:
        print("Renouvellement selon l'offre Ollama (registre + bibliothèque, réseau)...")
        res = renouveler_catalogue()
        print(f"\u2713 {res['familles']} famille(s) parcourue(s), {res['verifies']} modèle(s) vérifié(s), cache : {res['fichier']}")
        if res["ajoutes"]:
            print(f"  Ajoutés (score live HF ou heuristique, à curer) : {', '.join(res['ajoutes'])}")
        if res["desactives"]:
            print(f"  Introuvables au registre (désactivés) : {', '.join(res['desactives'])}")
    elif args.actualiser:
        print("Vérification des modèles du catalogue contre le registre Ollama (réseau)...")
        from hermes_local.systeme.catalogue_modeles import actualiser_catalogue
        res = actualiser_catalogue()
        print(f"\u2713 {res['verifies']} modèle(s) vérifié(s), cache : {res['fichier']}")
        if res["absents"]:
            print(f"  Introuvables au registre (désactivés) : {', '.join(res['absents'])}")
    modeles = charger_catalogue()
    if args.json:
        _print_json({"modeles": modeles})
        return 0
    for m in modeles:
        etat = "" if m.get("actif", True) else " [introuvable au registre]"
        src = f" ({m['source_score']})" if m.get("source_score") else ""
        print(f"  {m['nom']:<36} {m['role']:<11} ~{m.get('taille_go', '?')} Go  qualité {m.get('qualite', '?')}/5{src}{etat}")
    print("\nActualiser (réseau explicite) : cli.py ressources catalogue --actualiser")
    return 0


def cmd_ressources_surveiller(args) -> int:
    """Planifie la surveillance horaire des ressources dans le scheduler (jobs
    JSON, exécution in-process au `scheduler run` — aucun script écrit)."""
    from hermes_local.espaces.scheduler import Scheduler
    try:
        job = Scheduler(jobs_file=getattr(args, "db", None)).add_recurrent(
            args.frequence, "surveillance_ressources", {})
    except Exception as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"\u2713 Job récurrent [{job['id']}] {job['frequence']} \u2192 surveillance_ressources")
    print("  Exécuté à chaque `cli.py scheduler run` (cron/tâche planifiée) ;")
    print("  notifie une fois par épisode de saturation permanente (voir `scheduler notifs`).")
    return 0


def cmd_serve(args) -> int:
    from hermes_local.interfaces.server import run_server
    run_server(port=args.port)
    return 0


def cmd_addin_manifest(args) -> int:
    from hermes_local.core.config import Config
    from hermes_local.interfaces.office_addin import HOSTS, build_manifest
    port = args.port or Config.LOCAL_API_PORT
    sortie = args.sortie or f"hermes-{args.app}.xml"
    xml = build_manifest(app=args.app, port=port)
    Path(sortie).write_text(xml, encoding="utf-8")
    app_office = HOSTS[args.app][1]
    print(f"Manifeste écrit : {sortie} (app={args.app}, volet servi sur http://127.0.0.1:{port}/addin/hermes.html)")
    print(f"Sideload Office 2019 ({app_office}) : Fichier > Options > Centre de gestion de la confidentialité > "
          f"Paramètres du Centre > Catalogues de compléments approuvés, ou registre "
          f"HKCU\\Software\\Microsoft\\Office\\16.0\\{app_office}\\TrustedCatalogs — voir docs/07-addin-office.md")
    return 0


def cmd_addin_test(args) -> int:
    from hermes_local.interfaces.office_addin import assist
    selection = args.selection
    if args.fichier:
        selection = Path(args.fichier).read_text(encoding="utf-8")
    try:
        reponse, source = assist(args.consigne, selection=selection)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    if reponse is None:
        print("Aucun service IA disponible (Ollama arrêté ? lancez `ollama serve`).", file=sys.stderr)
        return 1
    if args.json:
        _print_json({"reponse": reponse, "source": source})
    else:
        print(reponse)
        print(f"\n— source : {source}", file=sys.stderr)
    return 0


def cmd_addin_office_js(args) -> int:
    from hermes_local.interfaces.office_addin import fetch_office_js
    try:
        dest = fetch_office_js()
    except Exception as e:
        print(f"Échec du téléchargement (réseau requis, appel explicite) : {e}", file=sys.stderr)
        return 1
    print(f"office.js téléchargé : {dest} ({dest.stat().st_size} octets) — le volet chargera cette copie locale avant le CDN.")
    return 0


def cmd_cache_purge(args) -> int:
    """C6 : purge du cache (flou par TTL, ou historique de traduction)."""
    from hermes_local.core.ia_local import IACache, IAConfig
    cache = IACache(db_path=IAConfig.CACHE_DB)
    if args.fuzzy:
        n = cache.purge_fuzzy(age_jours=args.age)
        _print_json({"action": "purge_fuzzy", "age_jours": args.age, "supprimes": n})
    else:
        _print_json({"action": "purge_translations", **cache.purge_translations()})
    return 0


def cmd_purge(args) -> int:
    """C6 : purge par âge avec dry-run par défaut et preuve de suppression."""
    import time as _time
    from hermes_local.core.config import Config
    espace = Path(args.espace)
    seuil = _time.time() - args.age * 86400
    candidats = [f for f in espace.rglob("*") if f.is_file() and f.stat().st_mtime < seuil]
    rapport = {
        "date": _time.time(), "espace": str(espace), "age_jours": args.age,
        "dry_run": not args.apply, "fichiers": [str(f) for f in candidats],
        "cache": None,
    }
    if args.apply:
        for f in candidats:
            f.unlink()
        from hermes_local.core.ia_local import IACache, IAConfig
        rapport["cache"] = IACache(db_path=IAConfig.CACHE_DB).purge_translations()
        preuve = Config.LOGS_DIR / f"purge_{int(_time.time())}.json"
        preuve.parent.mkdir(parents=True, exist_ok=True)
        preuve.write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
        rapport["preuve"] = str(preuve)
    _print_json(rapport)
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    from hermes_local.core.config import Config
    p = sub.add_parser("status", help="État des services (Ollama, Argos, Mistral, cache, machine)")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("doctor", help="C16 : diagnostic de sante complet (Ollama, clés, backup, disque, cache, API externe)")
    p.add_argument("--json", action="store_true", help="Sortie JSON structuree")
    p.set_defaults(func=cmd_doctor)

    p = sub.add_parser("ressources", help="Ressources machine (CPU, RAM, disque) et recommandations d'utilisation")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_ressources)
    r_sub = p.add_subparsers(title="surveillance")
    p_mod = r_sub.add_parser("modele", help="Modèle de génération conseillé pour cette machine (profil, commande, statut Ollama)")
    p_mod.add_argument("--json", action="store_true")
    p_mod.add_argument("--tache", help="Routage par tâche (ex. resume, ner, classification) : modèle léger si machine modeste")
    p_mod.add_argument("--draft", action="store_true",
                       help="Affiche aussi le modèle draft (décodage spéculatif, Modelfile DRAFT) pour le modèle conseillé")
    p_mod.set_defaults(func=cmd_ressources_modele)
    p_bench = r_sub.add_parser("bench", help="Benchmark local réel de TOUS les modèles de génération installés (tok/s médian, chargement, RAM) — alimente la sélection")
    p_bench.add_argument("--json", action="store_true")
    p_bench.add_argument("--runs", type=int, help=f"Nombre de runs par modèle (défaut : {Config.BENCH_RUNS})")
    p_bench.add_argument("--si-perime", action="store_true",
                         help=f"N'exécute que si le cache a plus de {Config.BENCH_MAX_AGE_JOURS} j (défaut) ou est absent")
    p_bench.set_defaults(func=cmd_ressources_bench)
    p_cat = r_sub.add_parser("catalogue", help="Catalogue vivant des modèles ; --actualiser vérifie le registre, --renouveler découvre aussi les nouveautés (réseau explicite)")
    p_cat.add_argument("--actualiser", action="store_true")
    p_cat.add_argument("--renouveler", action="store_true")
    p_cat.add_argument("--json", action="store_true")
    p_cat.set_defaults(func=cmd_ressources_catalogue)
    p_surv = r_sub.add_parser("surveiller", help="Planifier la surveillance récurrente des ressources (saturation permanente -> notification modèle léger)")
    p_surv.add_argument("--frequence", choices=["horaire", "quotidien", "hebdomadaire"], default="horaire")
    p_surv.add_argument("--db")
    p_surv.set_defaults(func=cmd_ressources_surveiller)

    p = sub.add_parser("serve", help="Serveur API local (loopback 127.0.0.1 + token, écriture désactivée par défaut)")
    p.add_argument("--port", type=int, default=None, help="Port (défaut: config, 11435)")
    p.set_defaults(func=cmd_serve)

    p = sub.add_parser("addin", help="Complément Office (volet Word/Excel/PowerPoint 2019) servi en loopback par `serve`")
    ad_sub = p.add_subparsers(dest="addin_cmd", required=True)
    ad_man = ad_sub.add_parser("manifest", help="Générer le manifeste Office XML (sideload, Office 2019)")
    ad_man.add_argument("--app", choices=["word", "excel", "powerpoint"], default="word")
    ad_man.add_argument("--sortie", default=None, help="Fichier de sortie (défaut: hermes-<app>.xml)")
    ad_man.add_argument("--port", type=int, default=None, help="Port du serveur local (défaut: config, 11435)")
    ad_man.set_defaults(func=cmd_addin_manifest)
    ad_test = ad_sub.add_parser("test", help="Tester l'assistance document sans Office (consigne + sélection)")
    ad_test.add_argument("consigne")
    ad_test.add_argument("--selection", default="", help="Texte sélectionné (ou --fichier)")
    ad_test.add_argument("--fichier", default=None, help="Lire la sélection depuis un fichier texte")
    ad_test.add_argument("--json", action="store_true")
    ad_test.set_defaults(func=cmd_addin_test)
    ad_js = ad_sub.add_parser("office-js", help="Télécharger office.js en local (addins/office.js, volet entièrement hors-ligne)")
    ad_js.set_defaults(func=cmd_addin_office_js)

    p = sub.add_parser("cache", help="Gestion du cache IA (C6)")
    c_sub = p.add_subparsers(dest="cache_cmd", required=True)
    c_purge = c_sub.add_parser("purge", help="Purger le cache (flou par TTL ou traductions)")
    c_purge.add_argument("--fuzzy", action="store_true", help="Purger le cache flou par âge")
    c_purge.add_argument("--age", type=int, default=14, help="Âge en jours (défaut 14)")
    c_purge.set_defaults(func=cmd_cache_purge)

    p = sub.add_parser("purge", help="C6 : purger les fichiers d'un espace par âge (dry-run par défaut)")
    p.add_argument("--age", type=int, required=True, help="Âge en jours")
    p.add_argument("--espace", required=True, help="Chemin de l'espace (ex. espace_prive)")
    p.add_argument("--apply", action="store_true", help="Appliquer (sinon dry-run)")
    p.set_defaults(func=cmd_purge)
