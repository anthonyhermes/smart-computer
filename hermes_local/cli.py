#!/usr/bin/env python3
"""
CLI unifiée de Hermes Local.

Point d'entrée unique pour toutes les fonctionnalités :
    python cli.py status
    python cli.py init               # crée l'arborescence des espaces pro/privé
    python cli.py espaces            # affiche l'arborescence (pro/privé + communs)
    python cli.py classer rapport.pdf   # classe par le contenu, sans déplacer
    python cli.py scan                  # scanne le dossier utilisateur (lecture seule) : fichiers utiles KB + suivi perso
    python cli.py scan --dossier ~/Documents --usage kb --nouveaux --json
    python cli.py scan --copier-inbox   # COPIE (jamais de déplacement) les fichiers trouvés vers tri/input
    python cli.py addin manifest --app word --sortie hermes-word.xml   # complément Office (volet Word, loopback)
    python cli.py chat "Bonjour"
    python cli.py translate --text "Hello" --lang en-fr
    python cli.py analyse --fichier rapport.pdf --sortie analyse.md
    python cli.py kb add document.pdf
    python cli.py kb search "clause de résiliation"
    python cli.py kb ask "Quelles sont les échéances du contrat ?"
    python cli.py taches add "Préparer la réunion" --priorite haute --echeance 2025-01-15
    python cli.py taches list --statut a_faire
    python cli.py taches extract --fichier compte_rendu.txt
    python cli.py notes --dossier ~/Notes --recherche "idée projet"
    python cli.py encrypt --fichier secret.txt
    python cli.py decrypt --fichier secret.txt.enc
    python cli.py decrypt --fichier secret.txt.enc --stdout   # clair vers stdout, aucun fichier créé
    python cli.py grep-enc "cholestérol"        # recherche dans les .enc (déchiffrement en mémoire)
    python cli.py decrypt-dir --dossier ~/.hermes_local/espace_prive/medical   # tout déchiffrer vers un dossier de travail 0700
    python cli.py encrypt-dir --dossier /tmp/hermes_session_x --supprimer-clair  # rechiffrer le dossier de travail

Compatibilité : Python 3.12+
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from hermes_local.core.ia_local import ia_manager


def _print_json(data) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def cmd_doctor(args) -> int:
    import subprocess as _sp
    racine = Path(__file__).resolve().parents[1]
    cmd = [sys.executable, str(racine / "scripts" / "doctor.py")]
    if getattr(args, "no_live", False):
        cmd.append("--no-live")
    return _sp.call(cmd)


def cmd_lint_md(args) -> int:
    import subprocess as _sp
    racine = Path(__file__).resolve().parents[1]
    return _sp.call([sys.executable, str(racine / "scripts" / "lint_md.py"),
                     "--fichier", args.fichier])


def cmd_status(args) -> int:
    from hermes_local.systeme.ressources import recommandations
    from hermes_local.core.ia_local import IACache
    statut = ia_manager.get_status()
    statut["machine"] = recommandations()
    try:
        c = IACache()
        db = Path(c.db_path)
        statut["cache"] = {
            **(statut.get("cache") or {}),
            **c.stats(),
            "stats": c.stats(),
            "db": str(db),
            "taille_mo": round(db.stat().st_size / 1e6, 1) if db.exists() else 0,
        }
    except Exception as e:
        statut["cache"] = {"erreur": str(e)}
    # D94 : monitoring unifié — saturation HERMES récente (30 min) + âge du bench
    import json as _json
    import time as _time
    from hermes_local.core.config import Config
    try:
        p_sat = Path(Config.BASE_DIR) / "ressources_saturation.json"
        d = _json.loads(p_sat.read_text(encoding="utf-8"))
        entrees = d.get("entrees", []) if isinstance(d, dict) else d
        limite = _time.time() - 30 * 60
        statut["saturation_recente_30min"] = any(
            x.get("sature") is True and x.get("ts", 0) > limite for x in entrees)
    except Exception:
        statut["saturation_recente_30min"] = None
    statut["bench"] = (statut.get("machine") or {}).get("bench")
    _print_json(statut)
    if getattr(args, "check", False):
        ok = bool((statut.get("ollama") or {}).get("available")) and bool((statut.get("cache") or {}).get("db") and Path(statut["cache"]["db"]).exists())
        if not ok:
            print("[status --check] ÉCHEC : Ollama down ou cache absent", file=sys.stderr)
            return 1
        print("[status --check] OK : Ollama up, cache présent", file=sys.stderr)
    return 0


def cmd_maintenance(args) -> int:
    """Maintenance : stats du cache SQLite, purge TTL, VACUUM, registre de tri."""
    from hermes_local.core.ia_local import IACache
    from hermes_local.core.config import Config

    cache = IACache()
    db = Path(cache.db_path)
    taille_avant = db.stat().st_size if db.exists() else 0
    rapport = {
        "cache_db": str(db),
        "taille_avant_octets": taille_avant,
        "stats": cache.stats(),
    }

    if args.rebuild_registre:
        reg_path = Path(Config.TRI_INDEX_FILE)
        if reg_path.exists():
            try:
                reg = json.loads(reg_path.read_text(encoding="utf-8"))
            except Exception:
                reg = {}
            if isinstance(reg, list):  # ancien format : liste de hashs
                reg = {h: None for h in reg}
                reg_path.write_text(json.dumps(reg, ensure_ascii=False), encoding="utf-8")
            rapport["registre_tri"] = {"fichier": str(reg_path), "entrees": len(reg)}
        else:
            rapport["registre_tri"] = {"fichier": str(reg_path), "entrees": 0, "absent": True}

    if args.purge_cache:
        ttl = args.ttl_jours
        rapport["purge_ttl_jours"] = ttl
        rapport["purge"] = cache.purge_older_than(ttl)

    if args.vacuum:
        cache.vacuum()
        rapport["taille_apres_octets"] = db.stat().st_size if db.exists() else 0
        rapport["espace_recupere_octets"] = taille_avant - rapport["taille_apres_octets"]

    if getattr(args, "json", False):
        _print_json(rapport)
    else:
        print(f"Cache : {rapport['cache_db']} ({taille_avant / 1e6:.1f} Mo)")
        for k, v in rapport.get("stats", {}).items():
            print(f"  stats {k}: {v}")
        if "registre_tri" in rapport:
            print(f"Registre tri : {rapport['registre_tri']}")
        if "purge" in rapport:
            print(f"Purge (>{rapport['purge_ttl_jours']} j) : {rapport['purge']}")
        if "taille_apres_octets" in rapport:
            print(f"Après VACUUM : {rapport['taille_apres_octets'] / 1e6:.1f} Mo "
                  f"(récupéré {rapport['espace_recupere_octets'] / 1e6:.1f} Mo)")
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


def cmd_init(args) -> int:
    from hermes_local.espaces.espaces import arborescence, creer_structure
    crees = creer_structure(dry_run=args.dry_run)
    if args.dry_run:
        print(f"--- SIMULATION : {len(crees)} dossier(s) à créer ---")
    else:
        print(f"✓ {len(crees)} dossier(s) créé(s) (les autres existaient déjà)")
    print(arborescence())
    return 0


def cmd_espaces(args) -> int:
    from hermes_local.espaces.espaces import arborescence, dossiers
    if args.json:
        _print_json({g: [str(p) for p in lst] for g, lst in dossiers().items()})
    else:
        print(arborescence())
    return 0


def cmd_classer(args) -> int:
    from hermes_local.knowledge.ingestion import classer_fichier, toutes_regles
    if args.regles:
        _print_json(toutes_regles())
        return 0
    if not args.fichiers:
        print("Précisez des fichiers à classer, ou --regles pour lister les règles.", file=sys.stderr)
        return 2
    lignes = []
    rc = 0
    for f in args.fichiers:
        try:
            cls = classer_fichier(f, use_ia=not args.no_ia)
        except Exception as e:
            print(f"✗ {f} : {e}", file=sys.stderr)
            rc = 1
            continue
        if args.json:
            lignes.append({"fichier": str(f), **cls})
        else:
            print(f"{Path(f).name}  →  [{cls['espace']}/{cls['categorie']}]"
                  f"{'  SENSIBLE' if cls['sensible'] else ''}  via {cls['methode']}")
    if args.json:
        _print_json(lignes)
    return rc


def cmd_tri(args) -> int:
    """Tri strict (hermes_local/knowledge/tri.py) : aucun dossier créé, aucun
    document indexé sans validation explicite ; le doute part dans le sas
    tri/attente/validation/ (liste "à valider")."""
    from hermes_local.knowledge import tri as tri_mod
    if args.tri_cmd == "stats":
        from hermes_local.knowledge.ingestion import stats_decisions
        st = stats_decisions(depuis=getattr(args, "depuis", None))
        if args.json:
            _print_json(st)
            return 0
        print(f"Journal de tri : {st['fichier']}" + (f" (depuis {st['depuis']})" if st.get("depuis") else ""))
        print(f"  total={st['total']}  sensibles={st['sensibles']}  doublons(hash)={st['doublons_hash']}")
        print(f"  par etat : {st['par_etat']}")
        print(f"  par espace : {st['par_espace']}")
        print(f"  par categorie (top 10) : {st['par_categorie']}")
        print(f"  par methode : {st['par_methode']}")
        print(f"  7 derniers jours : {st['par_jour_7j']}")
        if getattr(args, "par_semaine", False):
            print(f"  par semaine : {st.get('par_semaine', {})}")
        if getattr(args, "export", None):
            import csv as _csv
            with open(args.export, "w", newline="", encoding="utf-8") as f:
                w = _csv.writer(f, delimiter=";")
                w.writerow(["date", "nb"])
                for j, n in sorted(st["par_jour_7j"].items()):
                    w.writerow([j, n])
            print(f"  export CSV -> {args.export}", file=sys.stderr)
        return 0
    if args.tri_cmd == "analyser":
        out = []
        rc = 0
        for f in args.fichiers:
            try:
                res = tri_mod.analyser(f, use_ia=not args.no_ia)
                res.pop("apercu", None)
                out.append(res)
                if not args.json:
                    print(f"{Path(f).name}  ->  etat={res['etat']}"
                          f"{'  SENSIBLE' if res['sensible'] else ''}  via {res['methode']}")
                    if res.get("chemin"):
                        print(f"    chemin proposé : {res['chemin']}")
                    for p in res.get("propositions", []):
                        print(f"    - {p['label']}")
            except Exception as e:
                print(f"✗ {f} : {e}", file=sys.stderr)
                rc = 1
        if args.json:
            _print_json(out)
        return rc
    if args.tri_cmd == "traiter":
        if getattr(args, "ocr_workers", None):
            os.environ["HERMES_OCR_WORKERS"] = str(args.ocr_workers)
        resultats = tri_mod.trier(
            dossier=Path(args.dossier) if args.dossier else None,
            dry_run=args.dry_run, indexer=not args.no_index, use_ia=not args.no_ia,
            delai_stabilite=args.delai_stabilite,
            max_fichiers=getattr(args, "max", None),
            skip_ocr=getattr(args, "skip_ocr", False))
        if args.json:
            for r in resultats:
                r.pop("apercu", None)
            _print_json(resultats)
            return 0
        if not resultats:
            print("Entrée vide, rien à trier.")
            return 0
        print(f"--- {'SIMULATION' if args.dry_run else 'TRI STRICT'} : {len(resultats)} fichier(s) ---")
        for r in resultats:
            if r.get("erreur") and not r.get("destination"):
                print(f"✗ {Path(r['fichier']).name} : erreur ({r['erreur']})")
                continue
            ligne = f"-> {Path(r['fichier']).name}  [{r['etat']}]"
            if r.get("sensible"):
                ligne += "  SENSIBLE (protection dès le sas)"
            if r.get("deja_indexe"):
                ligne += "  (déjà indexé SHA-256 : pas de réindexation)"
            elif r.get("indexe"):
                ligne += "  (indexé KB)"
            if r.get("destination") and not args.dry_run:
                ligne += f"\n    {r['destination']}"
            print(ligne)
        return 0
    if args.tri_cmd == "attente":
        en_attente = tri_mod.lister_attente(ttl_jours=args.ttl_jours)
        # A170 : --expire-dans J -> seulement ceux qui expirent dans moins de J jours
        if getattr(args, "expire_dans", None) is not None:
            en_attente = [r for r in en_attente
                          if r.get("age_jours") is not None
                          and r.get("ttl_jours") is not None
                          and (r["ttl_jours"] - r["age_jours"]) <= args.expire_dans]
        # A169 : --tri score|age|date
        tri = getattr(args, "tri", None)
        if tri == "score":
            en_attente.sort(key=lambda r: -(max([c.get("score") or 0 for c in r.get("candidats", [])] or [0])))
        elif tri == "age":
            en_attente.sort(key=lambda r: -(r.get("age_jours") or 0))
        elif tri == "date":
            en_attente.sort(key=lambda r: r.get("ts") or "")
        if args.json:
            _print_json(en_attente)
            return 0
        if not en_attente:
            print("Aucun document en attente de validation.")
            return 0
        print(f"--- {len(en_attente)} document(s) à valider (sas tri/attente/validation/) ---")
        for r in en_attente:
            ttl = f"  âge {r.get('age_jours')} j / TTL {r.get('ttl_jours')} j" + (
                "  ⚠ EXPIRÉ" if r.get("alerte_ttl") else "")
            print(f"  {Path(r['fichier']).name}  [{r.get('etat')}]  hash={str(r.get('hash', ''))[:12]}{ttl}")
            if r.get("methode"):
                print(f"    pourquoi : {r['methode']}")
            for c in r.get("candidats", [])[:5]:
                print(f"    candidat : {c.get('axe')}:{c.get('cible')}  score={c.get('score')}"
                      f"  [{c.get('espace')}/{c.get('categorie')}] via {c.get('source')}")
            for p in r.get("propositions", []):
                print(f"    - {p['label']}")
        print("Valider : python cli.py tri valider <fichier> --dans <dossier existant> | "
              "--categorie <nom> [--espace pro|prive] [--axe projet|personne|theme] [--nom <Nom>] | --attente")
        return 0
    if args.tri_cmd == "purger":
        purges = tri_mod.purger_attente(ttl_jours=args.ttl_jours, dry_run=args.dry_run)
        if args.json:
            _print_json(purges)
            return 0
        if not purges:
            print("Aucun document expiré (TTL) à purger vers prive/autres.")
            return 0
        print(f"--- {'SIMULATION' if args.dry_run else 'PURGE'} : {len(purges)} document(s) expiré(s) -> prive/autres ---")
        for r in purges:
            print(f"  {Path(r['fichier']).name}  ({r['methode']})")
            if r.get("destination") and not args.dry_run:
                print(f"    {r['destination']}")
        return 0
    if args.tri_cmd == "reclasser":
        resultats = []
        rc = 0
        for fich in args.fichier:  # A173 : --batch (nargs="+")
            try:
                res = tri_mod.reclasser(fich, args.dans, categorie=args.regle_categorie,
                                        espace=args.regle_espace, mots=args.mot_cle,
                                        indexer=not args.no_index)
            except (FileNotFoundError, ValueError) as e:
                print(f"✗ {fich} : reclassement refusé : {e}", file=sys.stderr)
                rc = 2
                continue
            resultats.append(res)
            if not args.json:
                print(f"-> {Path(res['fichier']).name} reclassé"
                      f"{'  (règle perso ajoutée)' if res.get('regle_ajoutee') else ''}")
                if res.get("destination"):
                    print(f"   {res['destination']}")
        if args.json:
            _print_json(resultats)
        return rc
    if args.tri_cmd == "valider" and getattr(args, "auto_safe", False):
        # A172 : valider automatiquement les entrées sûres du sas (score >= --seuil, non sensibles)
        seuil = getattr(args, "seuil", 0.8)
        ok, refuses = 0, []
        for r in tri_mod.lister_attente(ttl_jours=None):
            cands = r.get("candidats", [])
            best = max(cands, key=lambda c: c.get("score") or 0) if cands else None
            if best and (best.get("score") or 0) >= seuil and not r.get("sensible"):
                try:
                    tri_mod.valider(r["fichier"], "categorie",
                                    categorie=best.get("categorie"), espace=best.get("espace"),
                                    axe=best.get("axe"), nom=best.get("cible"),
                                    indexer=not args.no_index)
                    ok += 1
                except (FileNotFoundError, ValueError) as e:
                    refuses.append((r["fichier"], str(e)))
            else:
                refuses.append((r.get("fichier"), "score < seuil ou sensible"))
        if args.json:
            _print_json({"valides": ok, "refuses": refuses})
        else:
            print(f"--auto-safe (seuil {seuil}) : {ok} validé(s), {len(refuses)} ignoré(s)")
            for f, why in refuses[:10]:
                print(f"  - {f} : {why}")
        return 0
    if args.tri_cmd == "valider":
        if not args.fichier:
            print("Indiquez un fichier du sas, ou --auto-safe.", file=sys.stderr)
            return 2
        action = "attente" if args.attente else ("dans" if args.dans else "categorie")
        try:
            res = tri_mod.valider(
                args.fichier, action, dans=args.dans, categorie=args.categorie,
                espace=args.espace, axe=args.axe, nom=args.nom,
                indexer=not args.no_index)
        except (FileNotFoundError, ValueError) as e:
            print(f"✗ validation refusée : {e}", file=sys.stderr)
            if args.json:
                _print_json({"erreur": str(e)})
            return 2
        if args.json:
            _print_json(res)
            return 0
        print(f"-> {Path(res['fichier']).name}  [{res['etat']}]"
              f"{'  indexé KB' if res.get('indexe') else ''}"
              f"{'  (déjà indexé SHA-256)' if res.get('deja_indexe') else ''}")
        if res.get("destination"):
            print(f"   {res['destination']}")
        return 0
    if args.tri_cmd == "categorie" and args.categorie_cmd == "rename":
        try:
            dst = tri_mod.renommer_categorie(args.espace, args.ancien, args.nouveau)
        except (ValueError, OSError) as e:
            print(f"✗ renommage refusé : {e}", file=sys.stderr)
            return 2
        if args.json:
            _print_json({"ancien": args.ancien, "nouveau": args.nouveau, "dossier": str(dst)})
        else:
            print(f"✓ catégorie renommée : {args.ancien} -> {args.nouveau}  ({dst})")
        return 0
    if args.tri_cmd == "regles":
        if args.regles_cmd == "list":
            regles = tri_mod.lister_regles()
            if args.json:
                _print_json(regles)
            else:
                print(f"--- {len(regles)} règle(s) perso ---")
                for r in regles:
                    print(f"  [{r.get('espace')}/{r.get('categorie')}]  mots={r.get('mots')}"
                          + (f"  poids={r['poids']}" if r.get("poids") else ""))
            return 0
        if args.regles_cmd == "export":
            n = tri_mod.exporter_regles(args.out)
            print(f"{n} règle(s) -> {args.out}")
            return 0
        if args.regles_cmd == "import":
            try:
                n = tri_mod.importer_regles(args.fichier)
            except (ValueError, OSError, json.JSONDecodeError) as e:
                print(f"✗ import refusé : {e}", file=sys.stderr)
                return 2
            print(f"{n} règle(s) importée(s) depuis {args.fichier}")
            return 0
        if args.regles_cmd == "suggestion":
            sugg = tri_mod.suggestions_regles(min_score=args.min_score, top=args.top)
            if args.json:
                _print_json(sugg)
            else:
                print(f"--- {len(sugg)} suggestion(s) de règles (depuis le sas) ---")
                for s in sugg:
                    print(f"  [{s['espace']}/{s['categorie']}] cible={s['cible']}  "
                          f"nb={s['nb']} score_moyen={s['score_moyen']}")
            return 0
    if args.tri_cmd == "categorie" and args.categorie_cmd == "add":
        try:
            d = tri_mod.creer_categorie(args.espace, args.nom, axe=args.axe, nom=args.nom)
        except ValueError as e:
            print(f"✗ {e}", file=sys.stderr)
            return 2
        if args.json:
            _print_json({"categorie": args.nom, "espace": args.espace, "axe": args.axe,
                         "dossier": str(d)})
        else:
            print(f"✓ catégorie créée (point d'entrée Hermes) : {d}")
        return 0
    return 2


def _session_last_id(sm) -> Optional[str]:
    """ID de la session la plus récente (pour `chat --session last`)."""
    lst = sm.list()
    return lst[0]["id"] if lst else None


def _memoire_auto_active() -> bool:
    """Mémoire long terme activée par consentement explicite via env
    HERMES_MEMOIRE_AUTO=1 (en plus du flag --memoire par commande)."""
    return os.environ.get("HERMES_MEMOIRE_AUTO", "").strip().lower() in ("1", "true", "oui", "on")


def cmd_chat(args) -> int:
    from hermes_local.espaces.memoire import MemoireManager
    from hermes_local.espaces.sessions import SessionManager, SessionError

    # Garde-fou "sujet sensible" : local-only (pas de fallback API externe),
    # pas de cache, et la session n'est PAS persistée sur disque.
    sensible = getattr(args, "sensible", False)
    if sensible:
        ia_manager.mistral.api_key = None
        print("[mode sensible : local-only, sans cache, session non persistée]", file=sys.stderr)

    messages = []
    if getattr(args, "session", None) == "last" and not sensible:
        last = _session_last_id(SessionManager())
        if last:
            args.session = last
            print(f"[session reprise (last): {last}]", file=sys.stderr)
        else:
            args.session = None
    session_id = None if sensible else args.session
    if not sensible:
        if args.new_session or not session_id:
            session = SessionManager().create(name=args.message[:40])
            session_id = session["id"]
            print(f"[session: {session_id}]", file=sys.stderr)
        else:
            try:
                messages = SessionManager().messages(session_id, roles=["system", "user", "assistant"])
            except SessionError:
                print(f"Session {session_id} introuvable, nouvelle session créée.", file=sys.stderr)
                session_id = SessionManager().create(name=args.message[:40])["id"]
                print(f"[session: {session_id}]", file=sys.stderr)

    if args.system:
        messages.insert(0, {"role": "system", "content": args.system})
    if args.memoire or _memoire_auto_active():
        if not args.memoire:
            print("[mémoire long terme active via HERMES_MEMOIRE_AUTO=1]", file=sys.stderr)
        ctx = MemoireManager().context_for(args.message)
        if ctx:
            messages.insert(0, {"role": "system", "content": ctx})
    messages.append({"role": "user", "content": args.message})

    if args.model == "auto":
        from hermes_local.systeme.ressources import choisir_modele, modele_conseille, saturation_persistante, profil_machine
        mc = modele_conseille()
        args.model = mc.get("modele") or choisir_modele()
        try:
            saturation_persistante()  # mesure réelle historisée (saturation permanente)
        except Exception:
            pass
        raison = f" — {mc.get('source', '')}, profil {profil_machine()}"
        print(f"[modèle auto : {args.model}{raison}]", file=sys.stderr)
        # D106 : le choix auto est journalisé dans la session (traçabilité, exportable via sessions export)
        if session_id:
            try:
                SessionManager(sessions_dir=getattr(args, "dir", None)).append(
                    session_id, "system", f"[modèle auto : {args.model}{raison}]")
            except Exception:
                pass

    response, source = ia_manager.chat(
        messages,
        model=args.model,
        temperature=args.temperature,
        use_cache=not args.no_cache and not sensible
    )
    if response is None:
        print("Échec : aucun service disponible (Ollama arrêté, pas de clé API).", file=sys.stderr)
        return 1
    if session_id and not sensible:
        sm = SessionManager()
        sm.append(session_id, "user", args.message)
        sm.append(session_id, "assistant", response)
    print(response)
    if args.verbose:
        print(f"\n[source: {source}, session: {session_id or 'sensible (non persistée)'}]", file=sys.stderr)
    return 0


def cmd_translate(args) -> int:
    sensible = getattr(args, "sensible", False)
    if args.local_only or sensible:
        ia_manager.mistral.api_key = None
    if sensible:
        print("[mode sensible : local-only, sans cache]", file=sys.stderr)
    if args.text:
        texte = args.text
    elif args.fichier:
        texte = Path(args.fichier).read_text(encoding="utf-8")
    else:
        print("Précisez --text ou --fichier", file=sys.stderr)
        return 2
    from_lang, to_lang = args.lang.split("-")
    if args.dry_run:
        from hermes_local.core.config import Config
        nb_chunks = max(1, -(-len(texte) // Config.TRANSLATION_CHUNK_SIZE))
        _print_json({
            "mode": "dry-run",
            "entree": args.fichier or "--text",
            "lang": args.lang,
            "caracteres": len(texte),
            "chunks_estimes": nb_chunks,
            "effets": "aucun appel backend, aucune écriture, aucun cache modifié",
        })
        return 0
    if args.simulate:
        traduction = f"[SIMULATION {from_lang}->{to_lang}] {texte}"
        source = "simulate"
    else:
        from hermes_local.core.config import Config
        use_cache = not args.no_cache and not sensible
        progress = None
        if args.verbose:
            progress = lambda i, n, _c: print(f"Traduction du chunk {i}/{n}...", file=sys.stderr)
        traduction, sources = ia_manager.translate_document(
            texte, from_lang, to_lang,
            chunk_size=Config.TRANSLATION_CHUNK_SIZE,
            use_cache=use_cache,
            progress=progress,
        )
        source = ",".join(sources) if sources else "unavailable"
        if sources and all(s == "unavailable" for s in sources):
            traduction = None
    if traduction is None:
        print("Échec de la traduction.", file=sys.stderr)
        return 1
    if args.sortie:
        Path(args.sortie).write_text(traduction, encoding="utf-8")
        print(f"Traduction sauvegardée dans {args.sortie} [source: {source}]")
    else:
        print(traduction)
        if args.verbose:
            print(f"\n[source: {source}]", file=sys.stderr)
    return 0


def cmd_analyse(args) -> int:
    from examples.professionnel.analyser_document import DocumentAnalyzer
    analyzer = DocumentAnalyzer()
    resultats = analyzer.analyser_complet(
        args.fichier, lang=args.lang, traduire=args.traduire
    )
    if "erreur" in resultats:
        print(f"Erreur : {resultats['erreur']}", file=sys.stderr)
        return 1
    if args.json:
        _print_json(resultats)
    elif args.sortie:
        analyzer.sauvegarder_rapport(resultats, args.sortie)
    else:
        print(f"Résumé :\n{resultats.get('resume', '')}\n")
        print("Points clés :")
        for i, point in enumerate(resultats.get("points_cles", []), 1):
            print(f"  {i}. {point}")
    return 0


def _get_kb(args):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    espace = getattr(args, "espace", None)
    if espace:
        from hermes_local.espaces.espaces import collection_pour_espace
        return KnowledgeBase(collection=collection_pour_espace(espace))
    return KnowledgeBase(collection=args.collection)


def cmd_kb_add(args) -> int:
    kb = _get_kb(args)
    for fichier in args.fichiers:
        try:
            res = kb.add_file(fichier)
            print(f"✓ {fichier} -> {res['chunks']} chunk(s) [doc_id={res['doc_id']}]")
        except (FileNotFoundError, ValueError, RuntimeError) as e:
            print(f"✗ {fichier} : {e}", file=sys.stderr)
            return 1
    return 0


def cmd_kb_search(args) -> int:
    kb = _get_kb(args)
    top_k = getattr(args, "nb", None) or args.top_k
    results = kb.search(args.requete, top_k=top_k,
                        ext=getattr(args, "ext", None),
                        since=getattr(args, "since", None),
                        until=getattr(args, "until", None),
                        hybride=getattr(args, "hybride", False),
                        alpha=getattr(args, "alpha", 0.3),
                        annee=getattr(args, "annee", None),
                        montant_min=getattr(args, "montant_min", None),
                        seuil=getattr(args, "seuil", None))
    if args.json:
        _print_json(results)
        return 0
    if getattr(args, "out", None):
        import csv as _csv
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            w = _csv.writer(f, delimiter=";")
            w.writerow(["score", "source", "chunk_index", "text"])
            for r in results:
                w.writerow([f"{r['score']:.4f}", r["source"], r["chunk_index"], r["text"]])
        print(f"{len(results)} résultat(s) -> {args.out}")
        return 0
    if not results:
        print("Aucun résultat.")
        return 0
    for r in results:
        print(f"[{r['score']:.3f}] {r['source']} (chunk {r['chunk_index']})")
        print(f"  {r['text'][:300]}{'...' if len(r['text']) > 300 else ''}\n")
    return 0


def cmd_kb_ask(args) -> int:
    kb = _get_kb(args)
    if getattr(args, "sensible", False):
        ia_manager.mistral.api_key = None
        print("[mode sensible : pas de fallback API externe]", file=sys.stderr)
    citations = getattr(args, "citations", False)
    # A136 : historique multi-tours depuis la session demandée
    historique = None
    sm = None
    sid = getattr(args, "session", None)
    if sid:
        sm = _get_sessions(args)
        if sid == "last":
            sid = _session_last_id(sm)
        if sid:
            try:
                historique = sm.get(sid).get("messages", [])
            except Exception:
                historique = None
    kwargs = dict(top_k=args.top_k,
                  hybride=getattr(args, "hybride", False),
                  alpha=getattr(args, "alpha", 0.3),
                  temperature=getattr(args, "temperature", 0.3),
                  ext=getattr(args, "filtre_ext", None),
                  annee=getattr(args, "filtre_annee", None),
                  seuil=getattr(args, "seuil", None),
                  sans_rag=getattr(args, "sans_rag", False),
                  mode=getattr(args, "mode", "complet"),
                  langue=getattr(args, "langue", "fr"),
                  historique=historique)
    response, source, results = kb.ask(args.question, with_results=True, **kwargs)
    if response is None:
        print("Aucun contexte trouvé dans la base.", file=sys.stderr)
        return 1
    print(response)
    print(f"\n[source: {source}]", file=sys.stderr)
    # A70/A137 : export de la Q/R — .json => JSON structuré, sinon Markdown (avec citations si --citations)
    if getattr(args, "out", None):
        if str(args.out).lower().endswith(".json"):
            import json as _json
            payload = {"question": args.question, "reponse": response, "source": source,
                       "mode": getattr(args, "mode", "complet"), "langue": getattr(args, "langue", "fr"),
                       "sans_rag": bool(getattr(args, "sans_rag", False)),
                       "citations": [{"source": r.get("source"), "chunk_index": r.get("chunk_index"),
                                      "score": r.get("score")} for r in results]}
            Path(args.out).write_text(_json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"[export json -> {args.out}]", file=sys.stderr)
        else:
            lignes = [f"# {args.question}", "",
                      f"> source : {source}", "", "## Réponse", "", response, ""]
            if citations and results:
                lignes += ["## Citations", ""]
                for r in results:
                    score = r.get("score")
                    s = f" (score {score:.3f})" if isinstance(score, (int, float)) else ""
                    lignes.append(f"- `{r.get('source')}` — chunk {r.get('chunk_index')}{s}")
                    lignes.append("")
            Path(args.out).write_text("\n".join(lignes), encoding="utf-8")
            print(f"[export md -> {args.out}]", file=sys.stderr)
    if citations and results:
        print("[citations]", file=sys.stderr)
        for r in results:
            score = r.get("score")
            s = f", score={score:.3f}" if isinstance(score, (int, float)) else ""
            print(f"  - {r.get('source')} (chunk {r.get('chunk_index')}{s})", file=sys.stderr)
    # A45 : persistance Q/R dans une session (exportable ensuite via `sessions export`)
    if getattr(args, "session", None):
        sm = _get_sessions(args)
        sid = args.session
        if sid == "last":
            sid = _session_last_id(sm) or sm.create(name="kb ask")["id"]
        else:
            try:
                sm.get(sid)
            except Exception:
                sid = sm.create(name=sid)["id"]
        sm.append(sid, "user", args.question)
        sm.append(sid, "assistant", response)
        print(f"[session: {sid}]", file=sys.stderr)
    return 0


def cmd_kb_stats(args) -> int:
    _print_json(_get_kb(args).stats())
    return 0


def cmd_kb_health(args) -> int:
    h = _get_kb(args).health(jours_fraicheur=getattr(args, "jours", 365))
    if getattr(args, "json", False):
        _print_json(h)
    else:
        print(f"chunks orphelins : {h['chunks_orphelins']}")
        print(f"docs de plus de {h['jours_fraicheur']} j : {h['docs_vieux']} (seuil {h['seuil_iso'][:10]})")
    return 0


def cmd_kb_list(args) -> int:
    # A87/A88 : filtres délégués à list_documents (where côté Chroma si --ext)
    docs = _get_kb(args).list_documents(ext=getattr(args, "ext", None),
                                        annee=getattr(args, "annee", None),
                                        tri=getattr(args, "tri", None),
                                        cherche=getattr(args, "cherche", None),
                                        taille_min=getattr(args, "taille_min", None))
    if args.json:
        _print_json(docs)
        return 0
    for d in docs:
        print(f"{d['doc_id']}  {d['chunks']:>4} chunk(s)  {d['source']}")
    return 0


def _sources_sensibles() -> set:
    """Ensemble des chemins de fichiers marqués sensibles dans le journal de tri
    (~/.hermes_local/tri/decisions.jsonl, champ 'sensible': true)."""
    from hermes_local.core.config import Config
    import json as _json
    p = Path(Config.BASE_DIR) / "tri" / "decisions.jsonl"
    out = set()
    if p.exists():
        for line in p.open(encoding="utf-8", errors="ignore"):
            try:
                d = _json.loads(line)
            except ValueError:
                continue
            if d.get("sensible") and d.get("fichier"):
                out.add(d["fichier"])
    return out


def cmd_kb_rm(args) -> int:
    kb = _get_kb(args)
    only_sources = None
    if getattr(args, "older_than", None) and getattr(args, "sensibles_only", False):
        only_sources = _sources_sensibles()
        print(f"[sensibles-only] {len(only_sources)} source(s) sensible(s) issue(s) du journal de tri",
              file=sys.stderr)
    if getattr(args, "par_ext", None):
        ext = args.par_ext.lower().lstrip(".")
        if getattr(args, "dry_run", False):
            n = kb.rm_by_ext(ext, dry_run=True)
            print(f"[dry-run] {n} document(s) .{ext} seraient supprimés. Relancez avec --confirmer.")
            return 0
        if not getattr(args, "confirmer", False):
            n = kb.rm_by_ext(ext, dry_run=True)
            print(f"REFUSÉ : {n} document(s) .{ext} concernés. --dry-run pour compter, "
                  f"--confirmer pour supprimer définitivement.", file=sys.stderr)
            return 2
        n = kb.rm_by_ext(ext, dry_run=False)
        print(f"{n} document(s) .{ext} supprimé(s).")
        return 0
    if getattr(args, "older_than", None):
        # only_sources uniquement si --sensibles-only (rétrocompatible avec les
        # appels count_older_than(date) à un seul argument)
        count = (lambda: kb.count_older_than(args.older_than, only_sources)) if only_sources is not None \
            else (lambda: kb.count_older_than(args.older_than))
        rm = (lambda: kb.rm_older_than(args.older_than, only_sources)) if only_sources is not None \
            else (lambda: kb.rm_older_than(args.older_than))
        if getattr(args, "dry_run", False):
            n = count()
            print(f"[dry-run] {n} document(s) antérieur(s) à {args.older_than} seraient supprimés. "
                  f"Relancez avec --confirmer pour appliquer.")
            return 0
        if not getattr(args, "confirmer", False):
            n = count()
            print(f"REFUSÉ : {n} document(s) antérieur(s) à {args.older_than} concernés. "
                  f"Ajoutez --dry-run pour compter, --confirmer pour supprimer définitivement "
                  f"(pensez à `kb backup` avant).", file=sys.stderr)
            return 2
        n = rm()
        print(f"{n} document(s) antérieur(s) à {args.older_than} supprimé(s).")
        return 0
    if not args.doc_id:
        print("Indiquez un doc_id ou --older-than DATE.", file=sys.stderr)
        return 2
    ok = kb.delete_document(args.doc_id)
    print("Document supprimé." if ok else "Document introuvable.")
    return 0 if ok else 1


def cmd_kb_dedup(args) -> int:
    kb = _get_kb(args)
    seuil = getattr(args, "seuil", None) or args.threshold
    dry = getattr(args, "dry_run", False)
    apply = getattr(args, "apply", False)
    intra = getattr(args, "intra_doc", False)
    rapport = getattr(args, "rapport", None)
    if not dry and not apply:
        n = kb.deduplicate(threshold=seuil, dry_run=True, intra_doc=intra, rapport=rapport)
        print(f"REFUSÉ par défaut : {n} chunk(s) en double (seuil {seuil}). "
              f"--dry-run pour compter, --apply pour supprimer.", file=sys.stderr)
        return 2
    n = kb.deduplicate(threshold=seuil, dry_run=dry, intra_doc=intra, rapport=rapport)
    if dry:
        print(f"[dry-run] {n} chunk(s) en double seraient supprimé(s) (seuil {seuil}). Relancez avec --apply.")
    else:
        print(f"{n} chunk(s) en double supprimé(s).")
    return 0


def cmd_kb_clear(args) -> int:
    _get_kb(args).clear()
    print("Base vidée.")
    return 0


def cmd_kb_backup(args) -> int:
    """Sauvegarde horodatée de la base vectorielle (vector_db) + manifeste JSON.
    --list : liste les sauvegardes existantes (sans rien créer)."""
    import shutil
    import time as _t
    from hermes_local.core.config import Config
    if getattr(args, "list", False):
        # A110 : lister les backups kb_* avec leur manifeste
        base = Path(Config.BASE_DIR) / "backups"
        if not base.exists():
            print("Aucune sauvegarde.", file=sys.stderr)
            return 0
        import datetime as _dt
        for d in sorted(base.glob("kb_*"), reverse=True):
            date = _dt.datetime.fromtimestamp(d.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
            info = ""
            mf = d / "manifest.json"
            if mf.exists():
                try:
                    import json as _json
                    m = _json.loads(mf.read_text(encoding="utf-8"))
                    info = (f" — {m.get('fichiers', '?')} fichiers, "
                            f"{round(m.get('taille_octets', 0) / 1e6, 1)} Mo, "
                            f"collection {m.get('collection', '?')}")
                except (ValueError, OSError):
                    pass
            print(f"{d.name}  ({date}){info}")
        return 0
    src = Path(getattr(Config, "VECTOR_DB_DIR", Path(Config.BASE_DIR) / "kb" / "vector_db"))
    if not src.exists():
        print(f"Aucune base vectorielle à sauvegarder ({src})", file=sys.stderr)
        return 1
    stamp = _t.strftime("%Y%m%d-%H%M%S")
    dst = Path(Config.BASE_DIR) / "backups" / f"kb_{stamp}"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst)
    fichiers = [f for f in dst.rglob("*") if f.is_file() and f.name != "manifest.json"]
    manifest = {
        "date": stamp,
        "source": str(src),
        "fichiers": len(fichiers),
        "taille_octets": sum(f.stat().st_size for f in fichiers),
        "collection": getattr(args, "collection", "hermes_kb"),
    }
    (dst / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Backup KB -> {dst} ({manifest['fichiers']} fichiers, "
          f"{manifest['taille_octets'] / 1e6:.1f} Mo)")
    return 0


def cmd_kb_export(args) -> int:
    kb = _get_kb(args)
    resume = kb.export_json(args.out, include_chunks=args.chunks,
                            ext=getattr(args, "filtre_ext", None),
                            annee=getattr(args, "filtre_annee", None))
    print(f"Export -> {resume['fichier']} ({resume['documents']} documents"
          + (f", {resume['chunks']} chunks" if resume["chunks"] is not None else "") + ")")
    if getattr(args, "chiffrer", False):
        import shutil as _sh, subprocess as _sp
        gpg = _sh.which("gpg") or _sh.which("gpg.exe")
        if not gpg:
            print("REFUSÉ : gpg introuvable, export non chiffré laissé tel quel.", file=sys.stderr)
            return 2
        dest = args.out + ".gpg"
        r = _sp.run([gpg, "--batch", "--yes", "--symmetric", "--cipher-algo", "AES256",
                     "-o", dest, args.out], capture_output=True, text=True)
        if r.returncode != 0:
            print(f"Échec gpg : {r.stderr.strip()}", file=sys.stderr)
            return 2
        Path(args.out).unlink()
        print(f"Export chiffré -> {dest} (JSON clair supprimé)")
    return 0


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


def cmd_encrypt(args) -> int:
    from hermes_local.securite.crypto import LocalCrypto
    c = LocalCrypto(password=args.password)
    dst = c.encrypt_file(args.fichier, dst=args.sortie, password=args.password)
    print(f"Fichier chiffré : {dst}")
    return 0


def cmd_privacy(args) -> int:
    from hermes_local.securite.privacy import detect_pii, redact_pii, is_confidential
    if args.text:
        texte = args.text
        chemin = None
    elif args.fichier:
        chemin = args.fichier
        texte = Path(args.fichier).read_text(encoding="utf-8", errors="replace")
    else:
        print("Précisez --text ou --fichier", file=sys.stderr)
        return 2
    findings = detect_pii(texte)
    result = {
        "entree": chemin or "--text",
        "confidentiel": is_confidential(chemin) if chemin else False,
        "nb_pii": len(findings),
        "pii": findings,
    }
    if args.json:
        _print_json(result)
    else:
        print(f"Entrée : {result['entree']} — confidentiel : {result['confidentiel']}")
        print(f"PII détectées : {len(findings)} (valeurs masquées)")
        for f in findings:
            print(f"  - {f['type']} @ {f['position']} : {f['valeur_masquee']}")
        if args.redact:
            print("\nTexte redacté :")
            print(redact_pii(texte))
    return 0


def cmd_decrypt(args) -> int:
    from hermes_local.securite.crypto import BINARY_MAGIC, CryptoError, LocalCrypto
    c = LocalCrypto(password=args.password)
    try:
        if args.stdout:
            token = Path(args.fichier).read_text(encoding="ascii").strip()
            if token.startswith(BINARY_MAGIC.decode("ascii")):
                print("Fichier binaire : --stdout impossible, utilisez --sortie.", file=sys.stderr)
                return 2
            print(c.decrypt_text(token, password=args.password))
            return 0
        dst = c.decrypt_file(args.fichier, dst=args.sortie, password=args.password)
    except CryptoError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"Fichier déchiffré : {dst}")
    return 0


def cmd_grep_enc(args) -> int:
    """Recherche dans les fichiers chiffrés .enc : déchiffrement en mémoire, aucun clair n'est écrit."""
    import base64

    from hermes_local.core.config import Config
    from hermes_local.securite.crypto import BINARY_MAGIC, ENC_SUFFIX, CryptoError, LocalCrypto
    from hermes_local.knowledge.recherche import score_mots_cles

    c = LocalCrypto(password=args.password)
    dossier = Path(args.dossier) if args.dossier else Path(Config.PRIVE_DIR)
    if not dossier.is_dir():
        print(f"Dossier introuvable : {dossier}", file=sys.stderr)
        return 2
    trouve = []
    erreurs = 0
    binaires = 0
    for enc in sorted(dossier.rglob(f"*{ENC_SUFFIX}")):
        try:
            token = enc.read_text(encoding="ascii").strip()
            if token.startswith(BINARY_MAGIC.decode("ascii")):
                data = c.decrypt_bytes(base64.urlsafe_b64decode(token[len(BINARY_MAGIC):]),
                                       password=args.password)
                try:
                    texte = data.decode("utf-8")
                except UnicodeDecodeError:
                    binaires += 1
                    continue
            else:
                texte = c.decrypt_text(token, password=args.password)
        except (CryptoError, ValueError, OSError):
            erreurs += 1
            continue
        for i, ligne in enumerate(texte.splitlines(), 1):
            if score_mots_cles(args.requete, ligne) > 0:
                trouve.append({"fichier": str(enc), "ligne": i, "texte": ligne.strip()[:300]})
    if args.json:
        _print_json({"requete": args.requete, "dossier": str(dossier),
                     "resultats": trouve, "erreurs": erreurs, "binaires_ignores": binaires})
    else:
        for r in trouve:
            print(f"{r['fichier']}:{r['ligne']}: {r['texte']}")
        print(f"— {len(trouve)} ligne(s) trouvée(s) dans {dossier} "
              f"({erreurs} illisible(s), {binaires} binaire(s) ignoré(s))", file=sys.stderr)
    return 0


def cmd_decrypt_dir(args) -> int:
    """Déchiffre tous les .enc d'un dossier vers un répertoire de travail (défaut: temporaire 0700)."""
    import tempfile

    from hermes_local.securite.crypto import ENC_SUFFIX, CryptoError, LocalCrypto
    c = LocalCrypto(password=args.password)
    dossier = Path(args.dossier)
    if not dossier.is_dir():
        print(f"Dossier introuvable : {dossier}", file=sys.stderr)
        return 2
    if args.sortie:
        sortie = Path(args.sortie)
        if sortie.exists() and any(sortie.iterdir()) and not args.force:
            print(f"--sortie {sortie} existe et n'est pas vide (utilisez --force).", file=sys.stderr)
            return 2
        sortie.mkdir(parents=True, exist_ok=True)
    else:
        sortie = Path(tempfile.mkdtemp(prefix="hermes_session_"))
    sortie.chmod(0o700)  # le répertoire de travail ne doit jamais être listable par d'autres
    n = 0
    erreurs = 0
    liens = 0
    for enc in sorted(dossier.rglob(f"*{ENC_SUFFIX}")):
        if enc.is_symlink():  # ne jamais suivre un lien hors du dossier
            liens += 1
            continue
        dst = sortie / enc.relative_to(dossier).with_suffix("")
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.parent.chmod(0o700)
        try:
            c.decrypt_file(enc, dst=dst, password=args.password)
            n += 1
        except (CryptoError, OSError) as e:
            erreurs += 1
            print(f"✗ {enc} : {e}", file=sys.stderr)
    print(f"✓ {n} fichier(s) déchiffré(s) dans {sortie} (répertoire 0700, fichiers 0600)"
          + (f" — {erreurs} échec(s), {liens} lien(s) ignoré(s)" if (erreurs or liens) else ""))
    print("⚠️  du clair est présent dans ce répertoire : supprimez-le après usage.", file=sys.stderr)
    return 1 if erreurs else 0


def cmd_encrypt_dir(args) -> int:
    """Rechiffre en .enc tous les fichiers d'un dossier (répertoire de travail), option --supprimer-clair."""
    from hermes_local.securite.crypto import ENC_SUFFIX, CryptoError, LocalCrypto
    c = LocalCrypto(password=args.password)
    dossier = Path(args.dossier)
    if not dossier.is_dir():
        print(f"Dossier introuvable : {dossier}", file=sys.stderr)
        return 2
    n = 0
    erreurs = 0
    liens = 0
    for f in sorted(dossier.rglob("*")):
        if not f.is_file() or f.name.endswith(ENC_SUFFIX) or f.name.startswith("."):
            continue
        if f.is_symlink():  # ne jamais chiffrer/supprimer via un lien hors du dossier
            liens += 1
            continue
        try:
            c.encrypt_file(f, password=args.password)
            n += 1
            if args.supprimer_clair:
                f.unlink()
        except (CryptoError, OSError) as e:
            erreurs += 1
            print(f"✗ {f} : {e}", file=sys.stderr)
    print(f"✓ {n} fichier(s) chiffré(s) dans {dossier}" + (" (clairs supprimés)" if args.supprimer_clair else "")
          + (f" — {erreurs} échec(s), {liens} lien(s) ignoré(s)" if (erreurs or liens) else ""))
    return 1 if erreurs else 0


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


def cmd_search(args) -> int:
    from hermes_local.knowledge.recherche import search_all
    results = search_all(args.requete, top_k=args.top_k)
    if args.json:
        _print_json(results)
        return 0
    if not results:
        print("Aucun résultat.")
        return 0
    for r in results:
        print(f"[{r['score']:.3f}] ({r['source']}) {r['ref']}")
        print(f"  {r['text'][:300]}{'...' if len(r['text']) > 300 else ''}\n")
    return 0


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


def _get_sessions(args):
    from hermes_local.espaces.sessions import SessionManager
    return SessionManager(sessions_dir=getattr(args, "dir", None))


def cmd_sessions_list(args) -> int:
    for s in _get_sessions(args).list():
        print(f"[{s['id']}] {s['name'] or '-'} — {s['messages']} message(s), créé le {s['created_at']}")
    return 0


def cmd_sessions_stats(args) -> int:
    st = _get_sessions(args).stats()
    if getattr(args, "json", False):
        _print_json(st)
    else:
        print(f"Sessions : {st['sessions']} — messages au total : {st['messages']} — dossier : {st['dir']}")
    return 0


def cmd_sessions_show(args) -> int:
    msgs = _get_sessions(args).messages(args.id)
    for m in msgs:
        print(f"{m['role']:>9}: {m['content']}")
    return 0


def cmd_sessions_rm(args) -> int:
    ok = _get_sessions(args).delete(args.id)
    print("Session supprimée." if ok else f"Session {args.id} introuvable.")
    return 0 if ok else 1


def cmd_sessions_export(args) -> int:
    sm = _get_sessions(args)
    fmt = getattr(args, "format", "md")
    if fmt == "md":
        contenu = sm.to_markdown(args.id)
    else:
        contenu = json.dumps(sm.get(args.id), ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(contenu, encoding="utf-8")
        print(f"Session {args.id} exportée ({fmt}) -> {args.out}")
    else:
        print(contenu)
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


def cmd_skills_list(args) -> int:
    from hermes_local.espaces.skills import list_skills
    skills = list_skills(inclure_write=args.all)
    if args.json:
        _print_json(skills)
        return 0
    for s in skills:
        marque = " (écriture)" if s["write"] else ""
        params = ", ".join(f"{k}:{v}" for k, v in s["params"].items())
        print(f"- {s['nom']}{marque} — {s['description']} [{params}]")
    return 0


def cmd_skills_run(args) -> int:
    import json as _json
    from hermes_local.espaces.skills import run_skill, SkillsError
    params = _json.loads(args.params) if args.params else {}
    try:
        res = run_skill(args.nom, params, allow_write=not args.no_write)
    except SkillsError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    _print_json(res)
    return 0


def cmd_run_code(args) -> int:
    from hermes_local.securite.sandbox import run_code, run_file
    if args.fichier:
        res = run_file(args.fichier, timeout=args.timeout, allow_network=args.allow_network)
    else:
        res = run_code(args.code or "", timeout=args.timeout, allow_network=args.allow_network)
    if res.get("stdout"):
        print(res["stdout"], end="")
    if res.get("stderr"):
        print(res["stderr"], file=sys.stderr, end="")
    if args.json:
        _print_json({k: v for k, v in res.items() if k not in ("stdout", "stderr")})
    return 0 if res.get("ok") else 1


def cmd_web_fetch(args) -> int:
    from hermes_local.interfaces.web import fetch_url
    try:
        texte = fetch_url(args.url, local_only=args.local_only)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    if args.sortie:
        Path(args.sortie).write_text(texte, encoding="utf-8")
        print(f"Texte extrait sauvegardé dans {args.sortie} ({len(texte)} caractères)")
    else:
        print(texte[:args.max])
    return 0


def cmd_web_search(args) -> int:
    from hermes_local.interfaces.web import search_web
    try:
        results = search_web(args.query, max_results=args.max, local_only=args.local_only)
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2
    for r in results:
        print(f"- {r['titre']}\n  {r['url']}")
    return 0


def cmd_web_resume(args) -> int:
    from hermes_local.interfaces.web import summarize_url
    resume, source, url = summarize_url(args.url, local_only=args.local_only)
    if resume is None:
        print(f"Résumé indisponible (source: {source}).", file=sys.stderr)
        return 1
    print(resume)
    print(f"\n[source: {source}] {url}", file=sys.stderr)
    return 0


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


def cmd_ner(args) -> int:
    from hermes_local.knowledge.ner import extract_entities
    if args.fichier:
        from hermes_local.knowledge.knowledge_base import extract_text_from_file
        texte = extract_text_from_file(Path(args.fichier))
    else:
        texte = args.texte or ""
    res = extract_entities(texte, use_ia=not args.no_ia)
    _print_json(res)
    return 0


def cmd_vision(args) -> int:
    from hermes_local.knowledge.vision import describe_image
    texte, source = describe_image(args.image, prompt=args.prompt or "Décris cette image en détail.")
    if texte is None:
        print("Vision locale indisponible (Ollama arrêté ?).", file=sys.stderr)
        return 1
    print(texte)
    print(f"\n[source: {source}]", file=sys.stderr)
    return 0


def cmd_diff(args) -> int:
    from hermes_local.knowledge.diff_docs import compare_files, compare_texts
    if args.fichier_a and args.fichier_b:
        res = compare_files(args.fichier_a, args.fichier_b, use_ia=not args.no_ia)
    else:
        res = compare_texts(args.texte_a or "", args.texte_b or "", use_ia=not args.no_ia)
    if args.json:
        _print_json(res)
        return 0
    print(f"Ajouts : {res['nb_ajouts']} ligne(s), suppressions : {res['nb_suppressions']} ligne(s)")
    if res.get("resume_ia"):
        print(f"\nRésumé des changements :\n{res['resume_ia']}")
    if args.diff:
        print(f"\n{res['diff']}")
    return 0


def cmd_gen_list(args) -> int:
    from hermes_local.knowledge.generation_docs import list_templates
    for t in list_templates():
        print(f"- {t}")
    return 0


def cmd_gen_template(args) -> int:
    from hermes_local.knowledge.generation_docs import render_template, generer_document, _vars_from_option
    texte = render_template(args.nom, **_vars_from_option(args.vars or ""))
    if args.sortie:
        path = generer_document(args.nom, args.sortie, **_vars_from_option(args.vars or ""))
        print(f"Document généré : {path}")
    else:
        print(texte)
    return 0


def cmd_gen_pdf(args) -> int:
    from hermes_local.knowledge.generation_docs import markdown_to_pdf
    path = markdown_to_pdf(Path(args.fichier).read_text(encoding="utf-8"), args.sortie)
    print(f"PDF généré : {path}")
    return 0


def cmd_mail_lire(args) -> int:
    from hermes_local.knowledge.mails import resumer_mail
    res = resumer_mail(args.fichier, extraire_actions=args.actions)
    if args.json:
        _print_json(res)
        return 0
    print(f"Sujet : {res['sujet']}\nDe : {res['de']}\nDate : {res['date']}\n")
    print(f"Résumé :\n{res['resume']}\n")
    if res["actions"]:
        print("Actions extraites :")
        for a in res["actions"]:
            print(f"  - [{a['id']}] {a['titre']}")
    return 0


def _get_vault(args):
    from hermes_local.securite.vault import Vault
    return Vault(db_path=getattr(args, "db", None))


def cmd_vault_add(args) -> int:
    from hermes_local.securite.vault import VaultError
    try:
        e = _get_vault(args).add(args.nom, login=args.login or "", mot_de_passe=args.password,
                                 url=args.url or "", notes=args.notes or "", tags=args.tag or [])
    except VaultError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"✓ Entrée [{e['id']}] {e['nom']}" + (" (mot de passe généré)" if e.get("mot_de_passe_genere") else ""))
    return 0


def cmd_vault_get(args) -> int:
    from hermes_local.securite.vault import VaultError
    try:
        e = _get_vault(args).get(args.id)
    except VaultError as ex:
        print(f"Erreur : {ex}", file=sys.stderr)
        return 1
    _print_json(e)
    return 0


def cmd_vault_list(args) -> int:
    for e in _get_vault(args).list():
        print(f"[{e['id']}] {e['nom']} — login: {e['login'] or '-'} url: {e['url'] or '-'}")
    return 0


def cmd_vault_search(args) -> int:
    for e in _get_vault(args).search(args.query):
        print(f"[{e['_score']:.2f}] [{e['id']}] {e['nom']} {e['url']}")
    return 0


def cmd_vault_rm(args) -> int:
    ok = _get_vault(args).delete(args.id)
    print("Entrée supprimée." if ok else f"Entrée {args.id} introuvable.")
    return 0 if ok else 1


def cmd_vault_gen(args) -> int:
    from hermes_local.securite.vault import generer_mot_de_passe
    print(generer_mot_de_passe(args.longueur))
    return 0


def cmd_backup_run(args) -> int:
    from hermes_local.securite.backup import backup
    res = backup(dest=args.dest)
    print(f"✓ Sauvegarde chiffrée : {res['fichiers']} fichier(s), {res['taille_octets']} octets → {res['dossier']}")
    return 0


def cmd_backup_list(args) -> int:
    from hermes_local.securite.backup import list_backups
    for b in list_backups(args.dest):
        print(f"- {b['dossier']} ({b['date']}, {b['fichiers']} fichier(s))")
    return 0


def cmd_backup_restore(args) -> int:
    from hermes_local.securite.backup import restore
    res = restore(args.dossier, target=args.cible)
    print(f"✓ {res['restaures']} fichier(s) restauré(s) vers {res['cible']}")
    for e in res["erreurs"]:
        print(f"  ⚠ {e}", file=sys.stderr)
    return 0 if not res["erreurs"] else 1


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


def _get_habitudes(args):
    from hermes_local.espaces.habitudes import Habitudes
    return Habitudes(db_path=getattr(args, "db", None))


def cmd_habitudes_add(args) -> int:
    h = _get_habitudes(args).add(args.nom, frequence=args.frequence, objectif=args.objectif or "")
    print(f"✓ Habitude [{h.id}] {h.nom} ({h.frequence})")
    return 0


def cmd_habitudes_list(args) -> int:
    for h in _get_habitudes(args).list():
        print(f"[{h.id}] {h.nom} ({h.frequence})" + (f" — objectif: {h.objectif}" if h.objectif else ""))
    return 0


def cmd_habitudes_check(args) -> int:
    h = _get_habitudes(args).check(args.id, date_str=args.date, ok=not args.ko)
    if not h:
        print(f"Habitude {args.id} introuvable.", file=sys.stderr)
        return 1
    quand = args.date or "aujourd'hui"
    print(f"✓ [{h.id}] {h.nom} cochée pour {quand}")
    return 0


def cmd_habitudes_streak(args) -> int:
    print(f"Streak : {_get_habitudes(args).streak(args.id)} jour(s) consécutifs")
    return 0


def cmd_habitudes_stats(args) -> int:
    _print_json(_get_habitudes(args).stats())
    return 0


def cmd_journal_ecrire(args) -> int:
    from hermes_local.espaces.habitudes import journal_ecrire
    texte = args.texte if args.texte else Path(args.fichier).read_text(encoding="utf-8")
    path = journal_ecrire(texte, date_str=args.date, journal_dir=getattr(args, "dir", None))
    print(f"✓ Entrée de journal chiffrée : {path}")
    return 0


def cmd_journal_lire(args) -> int:
    from hermes_local.espaces.habitudes import journal_lire
    try:
        print(journal_lire(args.fichier))
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return 0


def cmd_journal_list(args) -> int:
    from hermes_local.espaces.habitudes import journal_list
    for d in journal_list(getattr(args, "dir", None)):
        print(f"- {d}")
    return 0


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


def cmd_voix_transcrire(args) -> int:
    from hermes_local.interfaces.voix import transcrire
    texte = transcrire(args.audio, modele=args.modele)
    if texte is None:
        print("STT indisponible (installer whisper localement).", file=sys.stderr)
        return 1
    print(texte)
    return 0


def cmd_voix_dire(args) -> int:
    from hermes_local.interfaces.voix import synthetiser
    path = synthetiser(args.texte, sortie=args.sortie)
    if path is None:
        print("TTS indisponible (installer espeak-ng ou piper localement).", file=sys.stderr)
        return 1
    print(f"Audio généré : {path}" if args.sortie else "Lecture lancée.")
    return 0


def cmd_voix_dispo(args) -> int:
    from hermes_local.interfaces.voix import disponibilite
    _print_json(disponibilite())
    return 0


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


def cmd_dashboard(args) -> int:
    from hermes_local.espaces.dashboard import metrics
    _print_json(metrics())
    return 0


def cmd_dashboard_hebdo(args) -> int:
    from hermes_local.espaces.dashboard import rapport_hebdo
    texte = rapport_hebdo(sortie=Path(args.sortie) if args.sortie else None)
    print(texte)
    return 0


def cmd_ingest(args) -> int:
    from hermes_local.knowledge.ingestion import ingerer
    import time as _t
    t0 = _t.time()
    resultats = ingerer(
        dossier=Path(args.dossier) if args.dossier else None,
        dry_run=args.dry_run,
        indexer=not args.no_index,
        chiffrer_sensibles=not args.no_chiffrer,
        use_ia=not args.no_ia,
        collection=args.collection,
        mode_sensible=getattr(args, "mode_sensible", None),
        taille_max_mo=getattr(args, "taille_max", None),
        ext_blacklist=set(getattr(args, "ext_blacklist", "").split(",")) if getattr(args, "ext_blacklist", None) else None,
        depuis=getattr(args, "depuis", None),
    )
    if getattr(args, "rapport", None):
        import collections
        d = [r.to_dict() for r in resultats]
        rapport = {
            "date": _t.strftime("%Y-%m-%dT%H:%M:%S"),
            "dossier": args.dossier or "tri/input",
            "dry_run": args.dry_run,
            "total": len(d),
            "par_espace": dict(collections.Counter(x.get("espace", "?") for x in d)),
            "par_categorie": dict(collections.Counter(x.get("categorie", "?") for x in d)),
            "sensibles": sum(1 for x in d if x.get("sensible")),
            "indexes": sum(1 for x in d if x.get("indexe")),
            "chiffres": sum(1 for x in d if x.get("chiffre")),
            "erreurs": sum(1 for x in d if x.get("erreur")),
            "duree_s": round(_t.time() - t0, 2),
        }
        rp = Path(args.rapport)
        rp.parent.mkdir(parents=True, exist_ok=True)  # fix main 01bfe46 : crée l'arborescence cible
        rp.write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Rapport -> {args.rapport} ({rapport['total']} fichiers, {rapport['duree_s']} s)", file=sys.stderr)
    if args.json:
        _print_json([r.to_dict() for r in resultats])
        return 0
    if not resultats:
        print("Inbox vide, rien à ingérer.")
        return 0
    mode = "SIMULATION (dry-run)" if args.dry_run else "INGESTION"
    print(f"--- {mode} : {len(resultats)} fichier(s) ---")
    for r in resultats:
        if r.erreur and not r.destination:
            print(f"✗ {Path(r.source).name} : erreur ({r.erreur})")
            continue
        ligne = f"→ {Path(r.source).name}  [{r.espace}/{r.categorie}] via {r.methode}"
        if r.erreur:
            ligne += f"  (déplacé, mais {r.erreur})"
        if r.sensible:
            if r.verrouille:
                ligne += "  (SENSIBLE → dossier verrouillé 🔒, fichier en clair"
                ligne += ", indexé KB privée)" if r.indexe else ", non indexé)"
            elif r.chiffre:
                ligne += "  (SENSIBLE chiffré .enc, non indexé)"
            else:
                ligne += "  (SENSIBLE non chiffré"
                ligne += ", indexé KB)" if r.indexe else ")"
        elif r.indexe:
            ligne += "  (indexé KB)"
        if not args.dry_run and r.destination:
            ligne += f"\n    {r.destination}"
        print(ligne)
    return 0


def cmd_scan(args) -> int:
    from hermes_local.knowledge.scan import scanner, sauvegarder_catalog
    racines = [Path(d) for d in args.dossier] if args.dossier else None
    exts = None
    if args.ext:
        exts = set()
        for e in args.ext:
            for x in e.split(","):
                x = x.strip().lower()
                if x:
                    exts.add(x if x.startswith(".") else f".{x}")
    res = scanner(racines=racines, profondeur=args.profondeur,
                  taille_max_mo=args.taille_max, extensions=exts,
                  contenu=args.contenu, usage=args.usage,
                  nouveaux=args.nouveaux, verifier_kb=not args.no_kb,
                  hash_only=getattr(args, "hash_only", False),
                  resume=getattr(args, "resume", False))
    copie = None
    if args.copier_inbox:
        from hermes_local.knowledge.scan import copier_vers_inbox
        copie = copier_vers_inbox(res.fichiers)
    chemin_catalog = None
    if not args.no_sauvegarde:
        chemin_catalog = sauvegarder_catalog(res)
    d = res.to_dict()
    if copie is not None:
        d["copie"] = copie
    if args.rapport:
        rp = Path(args.rapport)
        rp.parent.mkdir(parents=True, exist_ok=True)  # fix main 01bfe46 : crée l'arborescence cible
        rp.write_text(json.dumps(d, indent=2, ensure_ascii=False),
                      encoding="utf-8")
    if args.json:
        _print_json(d)
        return 0
    print(f"--- SCAN {d['date']} : {len(d['racines'])} racine(s), "
          f"{d['nb_parcourus']} fichier(s) parcouru(s), {d['nb_trouves']} trouvé(s) "
          f"(usage={d['usage']}) ---")
    for r in d["racines"]:
        print(f"  racine : {r}")
    for e in d["erreurs"][:10]:
        print(f"  ! {e}", file=sys.stderr)
    par_usage = {}
    par_espace = {}
    for f in d["fichiers"]:
        for u in f["usages"]:
            par_usage[u] = par_usage.get(u, 0) + 1
        par_espace[f["espace"]] = par_espace.get(f["espace"], 0) + 1
    if par_usage:
        print("  usages : " + ", ".join(f"{u}={n}" for u, n in sorted(par_usage.items())))
    if par_espace:
        print("  espaces : " + ", ".join(f"{e}={n}" for e, n in sorted(par_espace.items())))
    for f in d["fichiers"][:args.max]:
        ligne = f"  [{','.join(f['usages'])}] {f['chemin']}  →  [{f['espace']}/{f['categorie']}]"
        if f["sensible"]:
            ligne += "  SENSIBLE"
        ligne += f"  via {f['methode']}"
        if f["deja_indexe"]:
            ligne += "  (déjà indexé KB)"
        print(ligne)
    if len(d["fichiers"]) > args.max:
        print(f"  ... et {len(d['fichiers']) - args.max} autre(s) (--max N ou --json pour tout voir)")
    if copie is not None:
        print(f"  → {len(copie['copies'])} fichier(s) COPIÉ(s) vers {copie['dossier']} "
              f"(copie uniquement : originaux conservés, aucun déplacement ni suppression)")
        for c in copie["copies"][:args.max]:
            print(f"    {c['source']}  →  {c['destination']}")
        for src, why in copie["ignores"][:args.max]:
            print(f"    - {src} : {why}")
        for e in copie["erreurs"][:10]:
            print(f"    ! {e}", file=sys.stderr)
    else:
        print("  scan en lecture seule : aucun fichier copié ni déplacé "
              "(--copier-inbox pour copier vers l'inbox)")
    if chemin_catalog:
        print(f"→ catalogue sauvegardé : {chemin_catalog} (prochain scan : --nouveaux)")
    return 0


def cmd_relecture(args) -> int:
    from hermes_local.knowledge.relecture import relire, liste_changements
    texte = args.texte if args.texte else Path(args.fichier).read_text(encoding="utf-8")
    corrige, source = relire(texte, niveau=args.niveau)
    if args.diff:
        for ligne in liste_changements(texte, corrige):
            print(ligne)
    else:
        print(corrige)
    print(f"\n[source: {source}]", file=sys.stderr)
    if args.sortie:
        Path(args.sortie).write_text(corrige, encoding="utf-8")
    return 0


def build_parser() -> argparse.ArgumentParser:
    from hermes_local.core.config import Config
    parser = argparse.ArgumentParser(
        prog="hermes",
        description="Hermes Local - CLI unifiée (IA locale, connaissance, tâches, chiffrement)"
    )
    # C154/C157 : options globales (NO_COLOR est respecté : aucune sortie ANSI dans la CLI)
    try:
        from importlib.metadata import version as _v
        _ver = _v("hermes-local")
    except Exception:
        _ver = "2.0.0"
    parser.add_argument("--version", action="version", version=f"hermes-local {_ver}")
    parser.add_argument("--quiet", "-q", action="store_true", help="Logs en ERROR uniquement")
    parser.add_argument("--verbose", "-v", action="store_true", help="Logs en DEBUG (global)")
    parser.add_argument("--no-color", action="store_true",
                        help="Désactiver la couleur (équivalent NO_COLOR=1 ; la CLI n'émet de toute façon pas d'ANSI)")
    sub = parser.add_subparsers(dest="commande", required=True)

    p = sub.add_parser("doctor", help="Diagnostic complet unifié (health + KB + tri), via scripts/doctor.py — lecture seule")
    p.add_argument("--no-live", action="store_true", help="Pas d'appels système externes")
    p.set_defaults(func=cmd_doctor)
    p = sub.add_parser("lint-md", help="Lint de optimisations_pc.md (règle HERMES : chiffres vérifiés par outil)")
    p.add_argument("--fichier", default=r"C:/Users/antho/optimisations_pc.md")
    p.set_defaults(func=cmd_lint_md)
    p = sub.add_parser("status", help="État des services (Ollama, Argos, Mistral, cache, machine)")
    p.add_argument("--check", action="store_true",
                   help="Mode monitoring : exit code 1 si Ollama indisponible (ou cache absent), 0 sinon")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("maintenance", help="Maintenance : stats/purge TTL du cache SQLite, VACUUM, registre de tri")
    p.add_argument("--purge-cache", action="store_true",
                   help="Supprimer les entrées de cache plus anciennes que --ttl-jours")
    p.add_argument("--ttl-jours", type=int, default=int(os.environ.get("HERMES_CACHE_TTL_JOURS", "30")),
                   help="TTL de purge du cache en jours (défaut 30, env HERMES_CACHE_TTL_JOURS)")
    p.add_argument("--vacuum", action="store_true", help="VACUUM de la base de cache (après purge)")
    p.add_argument("--rebuild-registre", action="store_true",
                   help="Normaliser le registre de tri (indexes.json, ancien format liste -> dict)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_maintenance)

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

    p = sub.add_parser("init", help="Créer l'arborescence des espaces pro/privé sous ~/.hermes_local")
    p.add_argument("--dry-run", action="store_true", help="Afficher sans rien créer")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("espaces", help="Afficher l'arborescence des espaces pro/privé")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_espaces)

    p = sub.add_parser("classer", help="Classer des fichiers par leur contenu, sans les déplacer")
    p.add_argument("fichiers", nargs="*", help="Fichiers à classer (contenu extrait)")
    p.add_argument("--regles", action="store_true",
                   help="Afficher les règles actives (défaut + ~/.hermes_local/regles_classement.json) et quitter")
    p.add_argument("--no-ia", action="store_true", help="Mots-clés uniquement (pas d'appel au modèle)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_classer)

    p = sub.add_parser("tri", help="Tri strict : sas attente/validation/, seuils de confiance, validation explicite (aucun dossier créé ni document indexé sans validation)")
    t_sub = p.add_subparsers(dest="tri_cmd", required=True)
    t_st = t_sub.add_parser("stats", help="Statistiques du journal de tri (decisions.jsonl)")
    t_st.add_argument("--json", action="store_true")
    t_st.add_argument("--depuis", help="Ne compter que les entrées à partir de AAAA-MM-JJ")
    t_st.add_argument("--par-semaine", action="store_true",
                      help="Ajouter la répartition par semaine ISO à la sortie")
    t_st.add_argument("--export", metavar="CSV",
                      help="Exporter aussi le détail par jour en CSV (date;nb)")
    t_st.set_defaults(func=cmd_tri)
    pa = t_sub.add_parser("analyser", help="Propositions de tri d'un document, sans rien déplacer")
    pa.add_argument("fichiers", nargs="+", help="Fichiers à analyser (contenu extrait)")
    pa.add_argument("--no-ia", action="store_true", help="Mots-clés uniquement (pas d'appel au modèle)")
    pa.add_argument("--json", action="store_true")
    pa.set_defaults(func=cmd_tri)
    pt = t_sub.add_parser("traiter", help="Tri strict de l'entrée (tri/input) : classé, ou sas attente/validation/ si doute")
    pt.add_argument("--dossier", help="Dossier à traiter (défaut: ~/.hermes_local/tri/input)")
    pt.add_argument("--dry-run", action="store_true", help="Analyser et afficher sans rien déplacer")
    pt.add_argument("--no-index", action="store_true", help="Ne pas indexer dans la KB")
    pt.add_argument("--no-ia", action="store_true", help="Mots-clés uniquement")
    pt.add_argument("--delai-stabilite", type=float, default=None,
                    help="Délai de stabilité (s) avant hash d'un fichier — défaut "
                         "HERMES_TRI_FICHIER_STABLE_S=1.0 ; 0 si le dossier est un drop terminé "
                         "(économise 1 s de sommeil par fichier sur les gros lots)")
    pt.add_argument("--ocr-workers", type=int, default=None,
                    help="Workers OCR parallèles pour ce run (défaut: env HERMES_OCR_WORKERS=1)")
    pt.add_argument("--max", type=int, default=None, metavar="N",
                    help="Ne traiter que N fichiers ce run (arrêt propre, reprise au suivant)")
    pt.add_argument("--skip-ocr", action="store_true",
                    help="Classer sur le nom de fichier seul (aucune lecture de contenu/OCR)")
    pt.add_argument("--json", action="store_true")
    pt.set_defaults(func=cmd_tri)
    pe = t_sub.add_parser("attente", help="Lister les documents à valider (sas tri/attente/validation/) avec le pourquoi du doute (scores) et les alertes TTL")
    pe.add_argument("--ttl-jours", type=int, default=None,
                    help="TTL du sas en jours (défaut: Config.TRI_ATTENTE_TTL_JOURS = 30) pour les alertes")
    pe.add_argument("--tri", choices=["score", "age", "date"], default=None,
                    help="Trier la liste (score = meilleur score candidat, age/date = ancienneté)")
    pe.add_argument("--expire-dans", type=int, default=None, metavar="J",
                    help="Ne lister que les documents qui expirent dans moins de J jours")
    pe.add_argument("--json", action="store_true")
    pe.set_defaults(func=cmd_tri)
    pg = t_sub.add_parser("purger", help="Déplacer les documents du sas expirés (TTL) vers prive/autres — jamais de suppression")
    pg.add_argument("--ttl-jours", type=int, default=None)
    pg.add_argument("--dry-run", action="store_true")
    pg.add_argument("--json", action="store_true")
    pg.set_defaults(func=cmd_tri)
    pr = t_sub.add_parser("reclasser", help="Reclasser un ou plusieurs documents DÉJÀ classés vers un dossier existant (boucle de retour, alimente les règles perso)")
    pr.add_argument("fichier", nargs="+", help="Fichier(s) déjà classé(s) (chemin relatif sous ~/.hermes_local ou absolu)")
    pr.add_argument("--dans", required=True, help="Dossier EXISTANT cible (chemin relatif sous ~/.hermes_local)")
    pr.add_argument("--regle-categorie", help="Avec --regle-espace et --mot-cle : ajoute une règle perso à regles_classement.json")
    pr.add_argument("--regle-espace", choices=["pro", "prive"], default=None)
    pr.add_argument("--mot-cle", action="append", default=None, help="Mot-clé de la règle perso (répétable)")
    pr.add_argument("--no-index", action="store_true", help="Ne pas réindexer dans la KB")
    pr.add_argument("--json", action="store_true")
    pr.set_defaults(func=cmd_tri)
    pv = t_sub.add_parser("valider", help="Valider un document du sas (seul point d'entrée pour déplacer/indexer)")
    pv.add_argument("fichier", nargs="?", help="Fichier du sas (nom dans tri/attente/validation/) — omis avec --auto-safe")
    g = pv.add_mutually_exclusive_group(required=False)
    g.add_argument("--dans", help="Classer dans le dossier EXISTANT X (chemin relatif sous ~/.hermes_local)")
    g.add_argument("--categorie", help="Créer la catégorie Y (validation explicite)")
    g.add_argument("--attente", action="store_true", help="Laisser en attente dans le sas")
    pv.add_argument("--auto-safe", action="store_true",
                    help="Valider automatiquement tous les documents du sas dont le meilleur candidat >= --seuil et non sensibles")
    pv.add_argument("--seuil", type=float, default=0.8,
                    help="Seuil de score pour --auto-safe (défaut 0.8)")
    pv.add_argument("--espace", choices=["pro", "prive"], default=None)
    pv.add_argument("--axe", choices=["projet", "personne", "theme"], default=None)
    pv.add_argument("--nom", help="Nom du projet / de la personne pour la nouvelle catégorie")
    pv.add_argument("--no-index", action="store_true", help="Ne pas indexer dans la KB")
    pv.add_argument("--json", action="store_true")
    pv.set_defaults(func=cmd_tri)
    pc = t_sub.add_parser("categorie", help="Créer une catégorie (point d'entrée Hermes, sans document)")
    pc_sub = pc.add_subparsers(dest="categorie_cmd", required=True)
    pca = pc_sub.add_parser("add", help="Créer une catégorie / un dossier nominatif")
    pca.add_argument("nom", help="Nom de la catégorie (ou de la personne, avec --axe personne)")
    pca.add_argument("--espace", choices=["pro", "prive"], default="prive")
    pca.add_argument("--axe", choices=["projet", "personne", "theme"], default="theme")
    pca.add_argument("--json", action="store_true")
    pca.set_defaults(func=cmd_tri)
    pcr = pc_sub.add_parser("rename", help="Renommer une catégorie (dossier déplacé + règles perso mises à jour)")
    pcr.add_argument("ancien")
    pcr.add_argument("nouveau")
    pcr.add_argument("--espace", choices=["pro", "prive"], default="prive")
    pcr.add_argument("--json", action="store_true")
    pcr.set_defaults(func=cmd_tri)

    prg = t_sub.add_parser("regles", help="Règles perso de classement (regles_classement.json) : list/export/import/suggestion")
    prg_sub = prg.add_subparsers(dest="regles_cmd", required=True)
    prg_l = prg_sub.add_parser("list", help="Lister les règles perso")
    prg_l.add_argument("--json", action="store_true")
    prg_l.set_defaults(func=cmd_tri)
    prg_e = prg_sub.add_parser("export", help="Exporter les règles en JSON")
    prg_e.add_argument("--out", required=True)
    prg_e.set_defaults(func=cmd_tri)
    prg_i = prg_sub.add_parser("import", help="Importer des règles depuis un JSON")
    prg_i.add_argument("fichier")
    prg_i.set_defaults(func=cmd_tri)
    prg_s = prg_sub.add_parser("suggestion", help="Suggestions de règles depuis les candidats récurrents du sas")
    prg_s.add_argument("--min-score", type=float, default=0.5)
    prg_s.add_argument("--top", type=int, default=10)
    prg_s.add_argument("--json", action="store_true")
    prg_s.set_defaults(func=cmd_tri)

    p = sub.add_parser("chat", help="Discuter avec le modèle local")
    p.add_argument("message")
    p.add_argument("--system", help="Prompt système")
    p.add_argument("--model", help="Modèle Ollama (ou 'auto' : choisi selon les ressources machine, voir `ressources`)")
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--verbose", "-v", action="store_true")
    p.add_argument("--session", help="ID de session existante à reprendre, ou 'last' pour la plus récente")
    p.add_argument("--new-session", action="store_true", help="Crée une session neuve (par défaut)")
    p.add_argument("--memoire", action="store_true", help="Injecte les mémoires pertinentes dans le contexte")
    p.add_argument("--sensible", action="store_true",
                   help="Sujet sensible (fiscal/bancaire/médical) : local-only, sans cache, session non persistée")
    p.set_defaults(func=cmd_chat)

    p = sub.add_parser("translate", help="Traduire un texte")
    p.add_argument("--text", help="Texte à traduire")
    p.add_argument("--fichier", help="Fichier à traduire")
    p.add_argument("--lang", default="en-fr", help="Paire de langues (ex: en-fr)")
    p.add_argument("--sortie", help="Fichier de sortie")
    p.add_argument("--local-only", action="store_true", help="Jamais d'appel API externe")
    p.add_argument("--sensible", action="store_true",
                   help="Sujet sensible (fiscal/bancaire/médical) : local-only, sans cache (rien d'écrit en clair)")
    p.add_argument("--dry-run", action="store_true", help="Affiche le plan sans aucun appel backend ni écriture")
    p.add_argument("--simulate", action="store_true", help="Traduction simulée : aucun backend, aucune écriture dans le cache")
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--verbose", "-v", action="store_true")
    p.set_defaults(func=cmd_translate)

    p = sub.add_parser("analyse", help="Analyser un document professionnel")
    p.add_argument("--fichier", required=True)
    p.add_argument("--lang", help="Paire de langues pour traduction (ex: fr-en)")
    p.add_argument("--traduire", action="store_true")
    p.add_argument("--sortie", help="Fichier rapport de sortie")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_analyse)

    p = sub.add_parser("kb", help="Base de connaissances locale (RAG)")
    kb_sub = p.add_subparsers(dest="kb_cmd", required=True)
    kb_add = kb_sub.add_parser("add", help="Ingérer un ou plusieurs fichiers")
    kb_add.add_argument("fichiers", nargs="+")
    kb_add.add_argument("--collection", default="hermes_kb")
    kb_add.set_defaults(func=cmd_kb_add)
    kb_search = kb_sub.add_parser("search", help="Recherche sémantique (filtres: --ext, --since, --until)")
    kb_search.add_argument("requete")
    kb_search.add_argument("--top-k", type=int, default=5)
    kb_search.add_argument("--ext", help="Filtrer par extension de fichier (ex: pdf)")
    kb_search.add_argument("--since", help="Date ISO min du fichier (file_mtime, ex: 2026-01-01)")
    kb_search.add_argument("--until", help="Date ISO max du fichier (file_mtime)")
    kb_search.add_argument("--hybride", action="store_true",
                           help="Recherche hybride vectorielle + BM25 (backend SQLite uniquement)")
    kb_search.add_argument("--alpha", type=float, default=0.3,
                           help="Poids du BM25 dans le score hybride (0..1, défaut 0.3)")
    kb_search.add_argument("--annee", type=int, default=None,
                           help="Filtrer par année (19xx/20xx) extraite du texte du document (ex: 2024)")
    kb_search.add_argument("--montant-min", type=float, default=None,
                           help="Montant min en EUR : ne garde que les documents dont le montant max >= cette valeur")
    kb_search.add_argument("--seuil", type=float, default=None,
                           help="Score de similarité min (ex: 0.5) : écarte les résultats trop faibles")
    kb_search.add_argument("--nb", type=int, default=None,
                           help="Nombre max de résultats (alias de --top-k)")
    kb_search.add_argument("--collection", default="hermes_kb")
    kb_search.add_argument("--json", action="store_true")
    kb_search.add_argument("--out", help="Exporter les résultats en CSV (score;source;chunk;texte)")
    kb_search.set_defaults(func=cmd_kb_search)
    kb_ask = kb_sub.add_parser("ask", help="Poser une question à la base (RAG)")
    kb_ask.add_argument("question")
    kb_ask.add_argument("--top-k", type=int, default=3)
    kb_ask.add_argument("--collection", default="hermes_kb")
    kb_ask.add_argument("--sensible", action="store_true",
                        help="Sujet sensible : aucun fallback API externe pour cette question")
    kb_ask.add_argument("--hybride", action="store_true",
                        help="Recherche hybride vectorielle + BM25 pour le contexte (backend SQLite)")
    kb_ask.add_argument("--alpha", type=float, default=0.3,
                        help="Poids du BM25 dans le score hybride (0..1, défaut 0.3)")
    kb_ask.add_argument("--citations", action="store_true",
                        help="Afficher les chunks sources utilisés (document, n° de chunk, score)")
    kb_ask.add_argument("--out", help="Exporter la Q/R (et les citations si --citations) en Markdown")
    kb_ask.add_argument("--session", metavar="ID|last",
                        help="Persister la question et la réponse dans une session (exportable via `sessions export`) ; sert aussi d'historique multi-tours")
    kb_ask.add_argument("--dir", help="Dossier des sessions (défaut: Config.SESSIONS_DIR)")
    kb_ask.add_argument("--temperature", type=float, default=0.3,
                        help="Température du modèle (défaut 0.3)")
    kb_ask.add_argument("--mode", choices=["complet", "resume"], default="complet",
                        help="complet (défaut) ou resume (3 phrases max)")
    kb_ask.add_argument("--langue", default="fr",
                        help="Langue de la réponse (fr, en, es, de, it...)")
    kb_ask.add_argument("--filtre-ext", default=None,
                        help="Ne chercher le contexte que dans les fichiers de cette extension (ex: pdf)")
    kb_ask.add_argument("--filtre-annee", type=int, default=None,
                        help="Ne chercher le contexte que dans les documents contenant cette année")
    kb_ask.add_argument("--seuil", type=float, default=None,
                        help="Score min des chunks de contexte (écarte le contexte peu pertinent)")
    kb_ask.add_argument("--sans-rag", action="store_true",
                        help="Répondre sans interroger la base (pas de contexte KB)")
    kb_ask.set_defaults(func=cmd_kb_ask)
    kb_stats = kb_sub.add_parser("stats", help="Statistiques de la base")
    kb_stats.add_argument("--collection", default="hermes_kb")
    kb_stats.set_defaults(func=cmd_kb_stats)
    kb_health = kb_sub.add_parser("health", help="Diagnostic santé : chunks orphelins + fraîcheur des docs (lecture seule)")
    kb_health.add_argument("--collection", default="hermes_kb")
    kb_health.add_argument("--jours", type=int, default=365,
                           help="Âge max d'un doc avant qu'il soit compté 'vieux' (défaut 365)")
    kb_health.add_argument("--json", action="store_true")
    kb_health.set_defaults(func=cmd_kb_health)
    kb_list = kb_sub.add_parser("list", help="Lister les documents indexés (filtres: --ext, --annee)")
    kb_list.add_argument("--collection", default="hermes_kb")
    kb_list.add_argument("--json", action="store_true")
    kb_list.add_argument("--ext", help="Filtrer par extension (ex: pdf)")
    kb_list.add_argument("--annee", type=int, default=None,
                         help="Filtrer par année extraite du texte (annees_json, ex: 2024)")
    kb_list.add_argument("--tri", choices=["source", "date", "chunks", "taille"], default=None,
                         help="Trier la liste (défaut: source)")
    kb_list.add_argument("--cherche", default=None,
                         help="Ne garder que les sources contenant ce texte (insensible à la casse)")
    kb_list.add_argument("--taille-min", type=int, default=None,
                         help="Taille min du fichier en octets (file_size)")
    kb_list.set_defaults(func=cmd_kb_list)
    kb_rm = kb_sub.add_parser("rm", help="Supprimer un document par doc_id, ou --older-than DATE (file_mtime)")
    kb_rm.add_argument("doc_id", nargs="?")
    kb_rm.add_argument("--older-than", help="Purge par date (file_mtime < DATE ISO). Nécessite --confirmer ; --dry-run pour compter sans toucher")
    kb_rm.add_argument("--dry-run", action="store_true", help="Avec --older-than : compter les documents concernés sans rien supprimer")
    kb_rm.add_argument("--confirmer", action="store_true", help="Confirme la purge --older-than (définitive)")
    kb_rm.add_argument("--sensibles-only", action="store_true",
                       help="Avec --older-than : ne purge que les documents dont la source est marquée "
                            "sensible dans tri/decisions.jsonl (TTL de rétention des sensibles)")
    kb_rm.add_argument("--par-ext", metavar="EXT",
                       help="Purge par extension (file_ext, ex: pdf). Même garde-fou : --dry-run compte, --confirmer supprime")
    kb_rm.add_argument("--collection", default="hermes_kb")
    kb_rm.set_defaults(func=cmd_kb_rm)
    kb_dedup = kb_sub.add_parser("dedup", help="Supprimer les chunks en double (garde-fou : --dry-run compte, --apply supprime)")
    kb_dedup.add_argument("--threshold", type=float, default=0.95)
    kb_dedup.add_argument("--seuil", type=float, default=None, help="Alias de --threshold")
    kb_dedup.add_argument("--dry-run", action="store_true", help="Compter les doublons sans rien supprimer")
    kb_dedup.add_argument("--apply", action="store_true", help="Appliquer la suppression (explicite)")
    kb_dedup.add_argument("--intra-doc", action="store_true",
                          help="Ne dédoublonner que DANS chaque document (pas entre documents)")
    kb_dedup.add_argument("--rapport", metavar="PATH.json", help="Écrire un rapport JSON du run")
    kb_dedup.add_argument("--collection", default="hermes_kb")
    kb_dedup.set_defaults(func=cmd_kb_dedup)
    kb_clear = kb_sub.add_parser("clear", help="Vider la base")
    kb_clear.add_argument("--collection", default="hermes_kb")
    kb_clear.set_defaults(func=cmd_kb_clear)
    kb_backup = kb_sub.add_parser("backup", help="Sauvegarde horodatée de la base vectorielle (+ manifeste) ; --list pour lister")
    kb_backup.add_argument("--collection", default="hermes_kb")
    kb_backup.add_argument("--list", action="store_true", help="Lister les sauvegardes kb_* existantes (avec manifeste)")
    kb_backup.set_defaults(func=cmd_kb_backup)
    kb_export = kb_sub.add_parser("export", help="Exporter la base en JSON (documents + métadonnées)")
    kb_export.add_argument("--out", required=True, help="Fichier JSON de sortie")
    kb_export.add_argument("--chunks", action="store_true", help="Inclure aussi le texte des chunks")
    kb_export.add_argument("--filtre-ext", default=None, help="N'exporter que cette extension (ex: pdf)")
    kb_export.add_argument("--filtre-annee", type=int, default=None, help="N'exporter que les docs contenant cette année")
    kb_export.add_argument("--chiffrer", action="store_true",
                           help="Chiffrer le JSON en AES256 (gpg --symmetric) : produit <out>.gpg et supprime le JSON clair")
    kb_export.add_argument("--collection", default="hermes_kb")
    kb_export.set_defaults(func=cmd_kb_export)
    for _sp in (kb_add, kb_search, kb_ask, kb_stats, kb_health, kb_list, kb_rm, kb_dedup, kb_clear, kb_backup, kb_export):
        _sp.add_argument("--espace", choices=["pro", "prive"],
                         help="Raccourci collection : pro=hermes_kb_pro, prive=hermes_kb_prive")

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

    p = sub.add_parser("encrypt", help="Chiffrer un fichier (clé maître locale ou --password)")
    p.add_argument("--fichier", required=True)
    p.add_argument("--sortie")
    p.add_argument("--password", help="Chiffrer avec un mot de passe (PBKDF2) au lieu de la clé maître")
    p.set_defaults(func=cmd_encrypt)

    p = sub.add_parser("decrypt", help="Déchiffrer un fichier .enc")
    p.add_argument("--fichier", required=True)
    p.add_argument("--sortie")
    p.add_argument("--stdout", action="store_true",
                   help="Écrire le clair sur stdout (aucun fichier créé ; texte uniquement)")
    p.add_argument("--password")
    p.set_defaults(func=cmd_decrypt)

    p = sub.add_parser("grep-enc", help="Rechercher dans les fichiers chiffrés .enc "
                                        "(déchiffrement en mémoire, aucun clair écrit)")
    p.add_argument("requete")
    p.add_argument("--dossier", help="Dossier à scanner (défaut: espace privé ~/.hermes_local/espace_prive)")
    p.add_argument("--password")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_grep_enc)

    p = sub.add_parser("decrypt-dir", help="Déchiffrer tous les .enc d'un dossier vers un répertoire de travail")
    p.add_argument("--dossier", required=True)
    p.add_argument("--sortie", help="Répertoire de sortie (défaut: dossier temporaire 0700)")
    p.add_argument("--force", action="store_true", help="Autoriser une --sortie existante non vide")
    p.add_argument("--password")
    p.set_defaults(func=cmd_decrypt_dir)

    p = sub.add_parser("encrypt-dir", help="Rechiffrer en .enc tous les fichiers d'un dossier (répertoire de travail)")
    p.add_argument("--dossier", required=True)
    p.add_argument("--supprimer-clair", action="store_true",
                   help="Supprimer chaque fichier en clair après chiffrement réussi")
    p.add_argument("--password")
    p.set_defaults(func=cmd_encrypt_dir)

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

    p = sub.add_parser("search", help="Recherche globale unifiée (kb, mémoire, tâches, notes, agenda, contacts, projets)")
    p.add_argument("requete")
    p.add_argument("--top-k", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_search)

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

    p = sub.add_parser("sessions", help="Sessions de conversation persistantes")
    s_sub = p.add_subparsers(dest="sessions_cmd", required=True)
    s_list = s_sub.add_parser("list", help="Lister les sessions")
    s_list.add_argument("--dir")
    s_list.set_defaults(func=cmd_sessions_list)
    s_show = s_sub.add_parser("show", help="Voir les messages d'une session")
    s_show.add_argument("id")
    s_show.add_argument("--dir")
    s_show.set_defaults(func=cmd_sessions_show)
    s_rm = s_sub.add_parser("rm", help="Supprimer une session")
    s_rm.add_argument("id")
    s_rm.add_argument("--dir")
    s_rm.set_defaults(func=cmd_sessions_rm)
    s_stats = s_sub.add_parser("stats", help="Statistiques des sessions (nb, messages)")
    s_stats.add_argument("--dir")
    s_stats.add_argument("--json", action="store_true")
    s_stats.set_defaults(func=cmd_sessions_stats)
    s_export = s_sub.add_parser("export", help="Exporter une session en Markdown ou JSON (traçabilité)")
    s_export.add_argument("id")
    s_export.add_argument("--format", choices=["md", "json"], default="md")
    s_export.add_argument("--out", help="Fichier de sortie (défaut: stdout)")
    s_export.add_argument("--dir")
    s_export.set_defaults(func=cmd_sessions_export)

    p = sub.add_parser("scheduler", help="Planificateur local (rappels, récurrences, échéances)")
    sc_sub = p.add_subparsers(dest="scheduler_cmd", required=True)
    sc_rappel = sc_sub.add_parser("add-rappel", help="Rappel à 'AAAA-MM-JJ HH:MM'")
    sc_rappel.add_argument("quand")
    sc_rappel.add_argument("message")
    sc_rappel.add_argument("--db")
    sc_rappel.set_defaults(func=cmd_scheduler_add_rappel)
    sc_rec = sc_sub.add_parser("add-recurrent", help="Job récurrent (horaire/quotidien/hebdomadaire)")
    sc_rec.add_argument("frequence", choices=["horaire", "quotidien", "hebdomadaire"])
    sc_rec.add_argument("action", choices=["rapport_journalier", "ingest_dossier", "backup", "veille", "surveillance_ressources"])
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

    p = sub.add_parser("skills", help="Registre de skills appelables")
    sk_sub = p.add_subparsers(dest="skills_cmd", required=True)
    sk_list = sk_sub.add_parser("list", help="Lister les skills")
    sk_list.add_argument("--all", action="store_true", help="Inclure les skills d'écriture")
    sk_list.add_argument("--json", action="store_true")
    sk_list.set_defaults(func=cmd_skills_list)
    sk_run = sk_sub.add_parser("run", help="Exécuter un skill")
    sk_run.add_argument("nom")
    sk_run.add_argument("--params", help="JSON des paramètres")
    sk_run.add_argument("--no-write", action="store_true", help="Refuser les skills d'écriture")
    sk_run.set_defaults(func=cmd_skills_run)

    p = sub.add_parser("run-code", help="Exécuter du code Python dans la sandbox locale")
    p.add_argument("--code")
    p.add_argument("--fichier")
    p.add_argument("--timeout", type=int, default=None)
    p.add_argument("--allow-network", action="store_true", help="Autorise le réseau dans la sandbox")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_run_code)

    p = sub.add_parser("web", help="Lecture/résumé de pages web (réseau uniquement sur appel explicite)")
    w_sub = p.add_subparsers(dest="web_cmd", required=True)
    w_fetch = w_sub.add_parser("fetch", help="Extraire le texte d'une URL")
    w_fetch.add_argument("--url", required=True)
    w_fetch.add_argument("--sortie")
    w_fetch.add_argument("--max", type=int, default=4000)
    w_fetch.add_argument("--local-only", action="store_true", help="Refuse tout appel réseau")
    w_fetch.set_defaults(func=cmd_web_fetch)
    w_search = w_sub.add_parser("search", help="Recherche web (résultats DuckDuckGo)")
    w_search.add_argument("--query", required=True)
    w_search.add_argument("--max", type=int, default=5)
    w_search.add_argument("--local-only", action="store_true")
    w_search.set_defaults(func=cmd_web_search)
    w_resume = w_sub.add_parser("resume", help="Résumer une page avec l'IA locale")
    w_resume.add_argument("--url", required=True)
    w_resume.add_argument("--local-only", action="store_true")
    w_resume.set_defaults(func=cmd_web_resume)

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

    p = sub.add_parser("ner", help="Extraction d'entités (dates, montants, emails, personnes...)")
    p.add_argument("--texte")
    p.add_argument("--fichier")
    p.add_argument("--no-ia", action="store_true", help="Regex uniquement, pas d'appel modèle")
    p.set_defaults(func=cmd_ner)

    p = sub.add_parser("vision", help="Décrire une image avec le modèle de vision local")
    p.add_argument("--image", required=True)
    p.add_argument("--prompt", default="Décris cette image en détail.")
    p.set_defaults(func=cmd_vision)

    p = sub.add_parser("diff", help="Comparer deux documents/textes")
    p.add_argument("--fichier-a")
    p.add_argument("--fichier-b")
    p.add_argument("--texte-a")
    p.add_argument("--texte-b")
    p.add_argument("--no-ia", action="store_true")
    p.add_argument("--diff", action="store_true", help="Afficher le diff brut")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_diff)

    p = sub.add_parser("gen", help="Génération de documents (templates, export PDF)")
    g_sub = p.add_subparsers(dest="gen_cmd", required=True)
    g_list = g_sub.add_parser("list", help="Lister les templates")
    g_list.set_defaults(func=cmd_gen_list)
    g_tpl = g_sub.add_parser("template", help="Rendre un template")
    g_tpl.add_argument("--nom", required=True)
    g_tpl.add_argument("--vars", help="k=v,k2=v2")
    g_tpl.add_argument("--sortie")
    g_tpl.set_defaults(func=cmd_gen_template)
    g_pdf = g_sub.add_parser("pdf", help="Convertir un fichier texte/Markdown en PDF")
    g_pdf.add_argument("--fichier", required=True)
    g_pdf.add_argument("--sortie", required=True)
    g_pdf.set_defaults(func=cmd_gen_pdf)

    p = sub.add_parser("mail", help="Lire/résumer un mail local (.eml)")
    m_sub = p.add_subparsers(dest="mail_cmd", required=True)
    m_lire = m_sub.add_parser("lire", help="Lire + résumer un .eml")
    m_lire.add_argument("--fichier", required=True)
    m_lire.add_argument("--actions", action="store_true", help="Extraire les actions en tâches")
    m_lire.add_argument("--json", action="store_true")
    m_lire.set_defaults(func=cmd_mail_lire)

    p = sub.add_parser("vault", help="Coffre-fort de mots de passe local (chiffré au repos)")
    v_sub = p.add_subparsers(dest="vault_cmd", required=True)
    v_add = v_sub.add_parser("add", help="Ajouter une entrée")
    v_add.add_argument("nom")
    v_add.add_argument("--login", default="")
    v_add.add_argument("--password", help="Mot de passe (généré si absent)")
    v_add.add_argument("--url", default="")
    v_add.add_argument("--notes", default="")
    v_add.add_argument("--tag", action="append")
    v_add.add_argument("--db")
    v_add.set_defaults(func=cmd_vault_add)
    v_get = v_sub.add_parser("get", help="Lire une entrée (déchiffre le secret)")
    v_get.add_argument("id")
    v_get.add_argument("--db")
    v_get.set_defaults(func=cmd_vault_get)
    v_list = v_sub.add_parser("list", help="Lister (sans déchiffrer)")
    v_list.add_argument("--db")
    v_list.set_defaults(func=cmd_vault_list)
    v_search = v_sub.add_parser("search", help="Rechercher")
    v_search.add_argument("query")
    v_search.add_argument("--db")
    v_search.set_defaults(func=cmd_vault_search)
    v_rm = v_sub.add_parser("rm", help="Supprimer une entrée")
    v_rm.add_argument("id")
    v_rm.add_argument("--db")
    v_rm.set_defaults(func=cmd_vault_rm)
    v_gen = v_sub.add_parser("gen", help="Générer un mot de passe")
    v_gen.add_argument("--longueur", type=int, default=20)
    v_gen.set_defaults(func=cmd_vault_gen)

    p = sub.add_parser("backup", help="Sauvegarde chiffrée de ~/.hermes_local")
    b_sub = p.add_subparsers(dest="backup_cmd", required=True)
    b_run = b_sub.add_parser("run", help="Créer une sauvegarde chiffrée")
    b_run.add_argument("--dest", help="Dossier de destination (défaut: backups/<timestamp>)")
    b_run.set_defaults(func=cmd_backup_run)
    b_list = b_sub.add_parser("list", help="Lister les sauvegardes")
    b_list.add_argument("--dest")
    b_list.set_defaults(func=cmd_backup_list)
    b_restore = b_sub.add_parser("restore", help="Restaurer une sauvegarde")
    b_restore.add_argument("dossier")
    b_restore.add_argument("--cible", help="Destination (défaut: BASE_DIR)")
    b_restore.set_defaults(func=cmd_backup_restore)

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

    p = sub.add_parser("habitudes", help="Suivi d'habitudes (espace privé)")
    h_sub = p.add_subparsers(dest="habitudes_cmd", required=True)
    h_add = h_sub.add_parser("add", help="Ajouter une habitude")
    h_add.add_argument("nom")
    h_add.add_argument("--frequence", default="quotidien", choices=["quotidien", "hebdomadaire"])
    h_add.add_argument("--objectif", default="")
    h_add.add_argument("--db")
    h_add.set_defaults(func=cmd_habitudes_add)
    h_list = h_sub.add_parser("list", help="Lister")
    h_list.add_argument("--db")
    h_list.set_defaults(func=cmd_habitudes_list)
    h_check = h_sub.add_parser("check", help="Cocher une habitude")
    h_check.add_argument("id")
    h_check.add_argument("--date", help="AAAA-MM-JJ (défaut: aujourd'hui)")
    h_check.add_argument("--ko", action="store_true", help="Marquer comme non fait")
    h_check.add_argument("--db")
    h_check.set_defaults(func=cmd_habitudes_check)
    h_streak = h_sub.add_parser("streak", help="Streak actuel")
    h_streak.add_argument("id")
    h_streak.add_argument("--db")
    h_streak.set_defaults(func=cmd_habitudes_streak)
    h_stats = h_sub.add_parser("stats", help="Statistiques")
    h_stats.add_argument("--db")
    h_stats.set_defaults(func=cmd_habitudes_stats)

    p = sub.add_parser("journal", help="Journal chiffré (.enc, espace privé)")
    j_sub = p.add_subparsers(dest="journal_cmd", required=True)
    j_ecrire = j_sub.add_parser("ecrire", help="Écrire une entrée chiffrée")
    j_ecrire.add_argument("--texte")
    j_ecrire.add_argument("--fichier")
    j_ecrire.add_argument("--date", help="AAAA-MM-JJ (défaut: aujourd'hui)")
    j_ecrire.add_argument("--dir")
    j_ecrire.set_defaults(func=cmd_journal_ecrire)
    j_lire = j_sub.add_parser("lire", help="Lire une entrée .enc")
    j_lire.add_argument("--fichier", required=True)
    j_lire.set_defaults(func=cmd_journal_lire)
    j_list = j_sub.add_parser("list", help="Lister les entrées")
    j_list.add_argument("--dir")
    j_list.set_defaults(func=cmd_journal_list)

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

    p = sub.add_parser("voix", help="Dictée (STT) et synthèse vocale (TTS) locales")
    vo_sub = p.add_subparsers(dest="voix_cmd", required=True)
    vo_stt = vo_sub.add_parser("transcrire", help="Transcrire un fichier audio (whisper local)")
    vo_stt.add_argument("--audio", required=True)
    vo_stt.add_argument("--modele", default="base")
    vo_stt.set_defaults(func=cmd_voix_transcrire)
    vo_tts = vo_sub.add_parser("dire", help="Synthétiser un texte (espeak-ng/piper local)")
    vo_tts.add_argument("--texte", required=True)
    vo_tts.add_argument("--sortie", help="Fichier WAV de sortie")
    vo_tts.set_defaults(func=cmd_voix_dire)
    vo_dispo = vo_sub.add_parser("dispo", help="Moteurs vocaux disponibles")
    vo_dispo.set_defaults(func=cmd_voix_dispo)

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

    p = sub.add_parser("dashboard", help="Métriques d'usage locales")
    d_sub = p.add_subparsers(dest="dashboard_cmd", required=True)
    d_now = d_sub.add_parser("now", help="Métriques instantanées (JSON)")
    d_now.set_defaults(func=cmd_dashboard)
    d_hebdo = d_sub.add_parser("hebdo", help="Rapport Markdown")
    d_hebdo.add_argument("--sortie")
    d_hebdo.set_defaults(func=cmd_dashboard_hebdo)

    p = sub.add_parser("relecture", help="Correction/relecture d'un texte en local")
    p.add_argument("--texte")
    p.add_argument("--fichier")
    p.add_argument("--niveau", default="correct", choices=["orthographe", "correct", "style"])
    p.add_argument("--diff", action="store_true", help="Afficher le diff original/corrigé")
    p.add_argument("--sortie")
    p.set_defaults(func=cmd_relecture)

    p = sub.add_parser("ingest", help="Traiter l'entrée unique du tri (tri/input) : scanner, classer (contenu), déplacer pro/privé, indexer, protéger les sensibles")
    p.add_argument("--dossier", help="Dossier à traiter (défaut: ~/.hermes_local/tri/input)")
    p.add_argument("--dry-run", action="store_true", help="Classer et afficher sans rien déplacer")
    p.add_argument("--no-index", action="store_true", help="Ne pas indexer dans la KB")
    p.add_argument("--no-chiffrer", action="store_true", help="Mode 'fichier' : ne pas chiffrer .enc les sensibles (les déplacer en clair)")
    p.add_argument("--mode-sensible", choices=["dossier", "fichier"], default=None,
                   help="Protection des sensibles : 'dossier' (défaut) = dossier verrouillé 700, fichiers en clair indexés ; 'fichier' = .enc par fichier, non indexé")
    p.add_argument("--no-ia", action="store_true", help="Classement par mots-clés uniquement (pas d'appel modèle)")
    p.add_argument("--collection", default=None,
                   help="Collection KB explicite (défaut: hermes_kb_pro / hermes_kb_prive selon l'espace)")
    p.add_argument("--rapport", help="Écrire un rapport JSON du run (total, par etat, sensibles, durée)")
    p.add_argument("--taille-max", type=float, default=None, metavar="MO",
                   help="Ignorer les fichiers plus gros que MO mégaoctets")
    p.add_argument("--ext-blacklist", default=None,
                   help="Extensions à ignorer, séparées par des virgules (ex: .tmp,.log,.iso)")
    p.add_argument("--depuis", default=None, metavar="AAAA-MM-JJ",
                   help="Ne traiter que les fichiers modifiés depuis cette date (mtime)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_ingest)
    p = sub.add_parser("privacy", help="Détecter les PII et classer un fichier comme confidentiel")
    p.add_argument("--fichier", help="Fichier à analyser")
    p.add_argument("--text", help="Texte à analyser")
    p.add_argument("--redact", action="store_true", help="Afficher aussi le texte redacté")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_privacy)

    p = sub.add_parser("scan", help="Scanner l'ordinateur (lecture seule) : trouver les fichiers utiles pour la KB et le suivi perso")
    p.add_argument("--dossier", action="append",
                   help="Racine à scanner (répétable, ex: --dossier ~/Documents ; défaut: dossier utilisateur)")
    p.add_argument("--profondeur", type=int, default=8,
                   help="Profondeur max depuis chaque racine (défaut: 8)")
    p.add_argument("--taille-max", type=float, default=50.0,
                   help="Taille max par fichier en Mo (défaut: 50)")
    p.add_argument("--ext", action="append",
                   help="Restreindre aux extensions : --ext pdf --ext md, ou --ext pdf,md")
    p.add_argument("--usage", choices=["tous", "kb", "suivi", "chiffre"], default="tous",
                   help="Ne garder que cet usage (défaut: tous)")
    p.add_argument("--contenu", action="store_true",
                   help="Extraire le texte des fichiers pour classer aussi par le contenu (plus lent)")
    p.add_argument("--nouveaux", action="store_true",
                   help="Uniquement les fichiers nouveaux/modifiés depuis le dernier scan catalogué")
    p.add_argument("--hash-only", action="store_true",
                   help="Scan rapide : sha256 seul, sans classement ni extraction de contenu")
    p.add_argument("--resume", action="store_true",
                   help="Reprendre là où le dernier scan --resume s'est arrêté (état persisté)")
    p.add_argument("--no-kb", action="store_true",
                   help="Ne pas vérifier quels fichiers sont déjà indexés dans la KB")
    p.add_argument("--no-sauvegarde", action="store_true",
                   help="Ne pas persister le catalogue du scan (~/.hermes_local/scan/scan.json)")
    p.add_argument("--copier-inbox", action="store_true",
                   help="Copier (shutil.copy2, JAMAIS déplacer/supprimer la source) les fichiers trouvés vers l'entrée du tri (~/.hermes_local/tri/input)")
    p.add_argument("--max", type=int, default=100,
                   help="Nombre max de fichiers affichés en mode texte (défaut: 100)")
    p.add_argument("--json", action="store_true")
    p.add_argument("--rapport", help="Écrire aussi le rapport JSON complet dans ce fichier")
    p.set_defaults(func=cmd_scan)

    return parser


def main() -> int:
    from hermes_local.core.logging_conf import setup_logging
    import logging, os
    setup_logging()
    parser = build_parser()
    args = parser.parse_args()
    # C157 : --quiet/--verbose globaux + NO_COLOR
    if getattr(args, "quiet", False):
        logging.getLogger().setLevel(logging.ERROR)
    if getattr(args, "verbose", False):
        logging.getLogger().setLevel(logging.DEBUG)
    if getattr(args, "no_color", False):
        os.environ["NO_COLOR"] = "1"
    try:
        return args.func(args)
    except Exception as e:
        # C160 : rapport d'erreur automatique (fichier local, jamais de crash nu)
        import traceback, datetime as _dt
        from hermes_local.core.config import Config
        try:
            d = Path(Config.LOGS_DIR) / "erreurs"
            d.mkdir(parents=True, exist_ok=True)
            f = d / f"erreur_{_dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
            f.write_text(traceback.format_exc(), encoding="utf-8")
            print(f"✗ Erreur : {e} — trace complète : {f}", file=sys.stderr)
        except Exception:
            print(f"✗ Erreur : {e}", file=sys.stderr)
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
