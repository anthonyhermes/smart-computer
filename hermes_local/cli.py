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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from hermes_local.core.ia_local import ia_manager


def _print_json(data) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def cmd_doctor(args) -> int:
    """C16 : diagnostic de sante complet (texte ou --json)."""
    from hermes_local.systeme.doctor import run_doctor, format_texte
    res = run_doctor()
    if getattr(args, "json", False):
        _print_json(res)
    else:
        print(format_texte(res), end="")
    return 0 if res["ok"] else 1


def cmd_mission(args) -> int:
    """C12 : exécute une mission via l'orchestrateur (dry-run par défaut)."""
    from hermes_local.core.orchestrateur import Orchestrateur, NIVEAU_AUTONOME
    orch = Orchestrateur()
    rapport = orch.executer(args.demande, niveau_max=args.niveau,
                            dry_run=not args.apply, confirmed=args.apply)
    _print_json(rapport.to_dict())
    return 0 if rapport.ok else 1


def cmd_parcours_eaux(args) -> int:
    """C19 : parcours automatisé d'analyse de rejet industriel (dry-run par défaut)."""
    from hermes_local.espaces.eaux_parcours import executer_parcours
    _print_json(executer_parcours(args.fichier, dry_run=not args.apply,
                                  niveau_max=args.niveau))
    return 0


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
        resultats = tri_mod.trier(
            dossier=Path(args.dossier) if args.dossier else None,
            dry_run=args.dry_run, indexer=not args.no_index, use_ia=not args.no_ia)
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
        try:
            res = tri_mod.reclasser(args.fichier, args.dans, categorie=args.regle_categorie,
                                    espace=args.regle_espace, mots=args.mot_cle,
                                    indexer=not args.no_index)
        except (FileNotFoundError, ValueError) as e:
            print(f"✗ reclassement refusé : {e}", file=sys.stderr)
            if args.json:
                _print_json({"erreur": str(e)})
            return 2
        if args.json:
            _print_json(res)
            return 0
        print(f"-> {Path(res['fichier']).name} reclassé"
              f"{'  (règle perso ajoutée)' if res.get('regle_ajoutee') else ''}")
        if res.get("destination"):
            print(f"   {res['destination']}")
        return 0
    if args.tri_cmd == "valider":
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
    if args.memoire:
        ctx = MemoireManager().context_for(args.message)
        if ctx:
            messages.insert(0, {"role": "system", "content": ctx})
    messages.append({"role": "user", "content": args.message})

    if args.model == "auto":
        from hermes_local.systeme.ressources import choisir_modele, saturation_persistante
        args.model = choisir_modele()
        try:
            saturation_persistante()  # mesure réelle historisée (saturation permanente)
        except Exception:
            pass
        print(f"[modèle auto : {args.model}]", file=sys.stderr)

    if getattr(args, "allow_api", False):
        # Double opt-in : ce flag CLI ne suffit pas, HERMES_ALLOW_API_FALLBACK=1 est aussi requis.
        from hermes_local.core.ia_local import IAConfig
        IAConfig.ALLOW_API_FALLBACK = True
    response, source = ia_manager.chat(
        messages,
        model=args.model,
        temperature=args.temperature,
        use_cache=not args.no_cache and not sensible,
        sensitive=sensible
    )
    if response is None:
        print("Échec : aucun service disponible (Ollama arrêté, pas de clé API).", file=sys.stderr)
        return 1
    if session_id and not sensible:
        sm = SessionManager()
        sm.append(session_id, "user", args.message)
        sm.append(session_id, "assistant", response)
    from hermes_local.securite.privacy import redact_sensitive
    print(redact_sensitive(response))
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
        if getattr(args, "allow_api", False):
            from hermes_local.core.ia_local import IAConfig
            IAConfig.ALLOW_API_FALLBACK = True
        traduction, sources = ia_manager.translate_document(
            texte, from_lang, to_lang,
            chunk_size=Config.TRANSLATION_CHUNK_SIZE,
            use_cache=use_cache,
            progress=progress,
            sensitive=sensible or args.local_only,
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
    results = kb.search(args.requete, top_k=args.top_k)
    if args.json:
        _print_json(results)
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
    response, source = kb.ask(args.question, top_k=args.top_k)
    if response is None:
        print("Aucun contexte trouvé dans la base.", file=sys.stderr)
        return 1
    print(response)
    print(f"\n[source: {source}]", file=sys.stderr)
    return 0


def cmd_kb_stats(args) -> int:
    _print_json(_get_kb(args).stats())
    return 0


def cmd_kb_list(args) -> int:
    docs = _get_kb(args).list_documents()
    if args.json:
        _print_json(docs)
        return 0
    for d in docs:
        print(f"{d['doc_id']}  {d['chunks']:>4} chunk(s)  {d['source']}")
    return 0


def cmd_kb_rm(args) -> int:
    kb = _get_kb(args)
    ok = kb.delete_document(args.doc_id)
    print("Document supprimé." if ok else "Document introuvable.")
    return 0 if ok else 1


def cmd_kb_dedup(args) -> int:
    kb = _get_kb(args)
    n = kb.deduplicate(threshold=args.threshold)
    print(f"{n} chunk(s) en double supprimé(s).")
    return 0


def cmd_kb_clear(args) -> int:
    _get_kb(args).clear()
    print("Base vidée.")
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


def cmd_sessions_show(args) -> int:
    msgs = _get_sessions(args).messages(args.id)
    for m in msgs:
        print(f"{m['role']:>9}: {m['content']}")
    return 0


def cmd_sessions_rm(args) -> int:
    ok = _get_sessions(args).delete(args.id)
    print("Session supprimée." if ok else f"Session {args.id} introuvable.")
    return 0 if ok else 1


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


def _sauvegarder_fiche_si_demande(args, res) -> None:
    """--fiche : archive la fiche_calcul en JSON dans le dossier configuré."""
    if not getattr(args, "fiche", False) or not isinstance(res, dict):
        return
    if "id_fiche" not in res:
        return
    from hermes_local.core.config import get_runtime_config
    import json as _json, os as _os
    cfg = get_runtime_config({"sortie_fiche": True})
    dossier = cfg["dossier_fiches"]
    _os.makedirs(dossier, exist_ok=True)
    chemin = _os.path.join(dossier, f"{res['id_fiche']}.json")
    with open(chemin, "w", encoding="utf-8") as f:
        _json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"Fiche archivée : {chemin}")


def _appliquer_strict(args, res) -> int:
    """--strict : échoue si la confiance de la fiche est < --confiance-min."""
    if not getattr(args, "strict", False):
        return 0
    from hermes_local.core.config import get_runtime_config
    seuil = getattr(args, "confiance_min", None) or get_runtime_config()["confiance_min"]
    confiance = res.get("confiance") if isinstance(res, dict) else None
    if confiance is not None and confiance < seuil:
        print(f"--strict : confiance {confiance} < seuil {seuil} — calcul refusé", file=sys.stderr)
        return 2
    return 0


def _chimie_json_ou_texte(args, res, lignes):
    rc = _appliquer_strict(args, res)
    if rc:
        return rc
    _sauvegarder_fiche_si_demande(args, res)
    if getattr(args, "json", False):
        _print_json(res)
        return 0
    print("\n".join(lignes))
    return 0


def cmd_chimie_masse(args) -> int:
    from hermes_local.core.chimie import masse_molaire, ChimieError
    try:
        res = masse_molaire(args.formule)
    except ChimieError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _chimie_json_ou_texte(args, res, [
        f"Formule : {res['formule']} ({res['nom']})",
        f"Masse molaire : {res['masse_molaire_g_mol']} g/mol",
    ])


def cmd_chimie_equilibrer(args) -> int:
    from hermes_local.core.chimie import equilibrer, ChimieError
    try:
        res = equilibrer(args.equation)
    except ChimieError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _chimie_json_ou_texte(args, res, [f"Équilibrée : {res['equilibree']}"])


def cmd_chimie_limitant(args) -> int:
    from hermes_local.core.chimie import reactif_limitant, ChimieError
    q = {}
    for paire in (args.quantites or "").split(","):
        if "=" in paire:
            f, v = paire.split("=", 1)
            q[f.strip()] = float(v.strip())
    try:
        res = reactif_limitant(args.equation, q, unite=args.unite)
    except (ChimieError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Réactif limitant : {res['reactif_limitant']}",
        f"Avancement max : {res['avancement_max_mol']} mol",
    ]
    lignes += [f"Reste {f} : {r} mol" for f, r in res["restes_mol"].items()]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_chimie_smiles(args) -> int:
    from hermes_local.core.chimie import smiles_info, ChimieError
    try:
        res = smiles_info(args.smiles)
    except ChimieError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    return _chimie_json_ou_texte(args, res, [
        f"SMILES canonique : {res['smiles_canonique']}",
        f"Formule : {res['formule']}",
        f"Masse molaire : {res['masse_molaire_g_mol']} g/mol",
        f"Atomes : {res['nb_atomes']}, liaisons : {res['nb_liaisons']}",
    ])


def cmd_eaux_depassement(args) -> int:
    from hermes_local.espaces.eaux import depassement, EauxError
    try:
        res = depassement(args.parametre, args.mesure, args.limite, formule=args.formule or "")
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{res['parametre']} : {res['mesure_mg_l']} mg/L (limite {res['limite_mg_l']} mg/L)",
              f"Ratio x{res['ratio']} — {'DÉPASSEMENT' if res['depasse'] else 'conforme'}"]
    if "ecart_mmol_l" in res:
        lignes.append(f"Écart : {res['ecart_mg_l']} mg/L = {res['ecart_mmol_l']} mmol/L")
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_bilan(args) -> int:
    from hermes_local.espaces.eaux import bilan_charges, EauxError
    c = {}
    for paire in (args.concentrations or "").split(","):
        if "=" in paire:
            p, v = paire.split("=", 1)
            c[p.strip()] = float(v.strip())
    try:
        res = bilan_charges(args.debit, c)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Débit : {res['debit_m3_j']} m3/j"] + [
        f"  {p} : {v} kg/j" for p, v in res["charges_kg_j"].items()
    ] + [f"Total : {res['total_kg_j']} kg/j"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_dose(args) -> int:
    from hermes_local.espaces.eaux import dose_reactif, EauxError
    try:
        res = dose_reactif(args.equation, args.cible, args.reactif,
                           args.mesure, args.limite, args.debit)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Équation : {res.get('equation', '')}",
              f"Dose théorique de {args.reactif} : {res['dose_theorique_kg_j']} kg/j"]
    if res.get("remarque"):
        lignes.append(res["remarque"])
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_comparer(args) -> int:
    from hermes_local.espaces.eaux import comparer_filieres, CRITERES, EauxError
    p = {}
    for paire in (args.poids or "").split(","):
        if "=" in paire:
            c, v = paire.split("=", 1)
            p[c.strip()] = float(v.strip())
    try:
        res = comparer_filieres(p)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Critères : {', '.join(CRITERES)}",
              "Classement (score /5) :"] + [
        f"  {i+1}. {f} : {res['scores'][f]}" for i, f in enumerate(res["classement"])
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_osmose(args) -> int:
    from hermes_local.espaces.eaux_watertap import osmose_inverse
    from hermes_local.espaces.eaux import EauxError
    try:
        res = osmose_inverse(debit_kg_s=args.debit, salinite_g_l=args.salinite,
                             pression_feed_bar=args.pression, aire_m2=args.aire)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Récupération massique : {res['recuperation_massique']*100:.1f} %",
        f"Perméat : {res['permeat_kg_s']} kg/s à {res['permeat_nacl_g_l']} g/L NaCl",
        f"Rétentat : {res['retentat_kg_s']} kg/s à {res['retentat_nacl_g_l']} g/L NaCl",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_nanofiltration(args) -> int:
    from hermes_local.espaces.eaux_watertap import nanofiltration
    from hermes_local.espaces.eaux import EauxError
    try:
        res = nanofiltration(debit_kg_s=args.debit, salinite_g_l=args.salinite,
                             pression_feed_bar=args.pression, recovery=args.recovery,
                             aire_m2=args.aire, rejet_nacl=args.rejet)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Récupération solvant : {res['recovery_solvant']*100:.1f} %, rejet NaCl : {res['rejet_nacl']*100:.0f} %",
        f"Perméat : {res['permeat_kg_s']} kg/s à {res['permeat_nacl_g_l']} g/L NaCl",
        f"Rétentat à {res['retentat_nacl_g_l']} g/L NaCl",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_digestion(args) -> int:
    from hermes_local.espaces.eaux_watertap import digestion_anaerobie
    from hermes_local.espaces.eaux import EauxError
    try:
        res = digestion_anaerobie(debit_m3_j=args.debit, volume_liquide_m3=args.volume_liquide,
                                  volume_gaz_m3=args.volume_gaz, temperature_c=args.temperature)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Biogaz CH4 : {res['biogaz_ch4_kg_s']} kg/s ≈ {res['biogaz_ch4_m3_j']} m3/j",
        f"DCO soluble en sortie : {res['dco_soluble_sortie_kg_m3']} kg/m3",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_aeration(args) -> int:
    from hermes_local.espaces.eaux_watertap import bassin_aeration
    from hermes_local.espaces.eaux import EauxError
    try:
        res = bassin_aeration(debit_m3_j=args.debit, volume_m3=args.volume,
                              o2_injecte_g_m3s=args.o2, temperature_c=args.temperature)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"DCO soluble sortie : {res['dco_soluble_sortie_g_m3']} g/m3",
        f"NH4 sortie : {res['nh4_sortie_g_m3']} g/m3, O2 sortie : {res['o2_sortie_g_m3']} g/m3",
        f"Biomasse X_BH sortie : {res['biomasse_xbh_sortie_g_m3']} g/m3",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_clarification(args) -> int:
    from hermes_local.espaces.eaux_watertap import clarification
    from hermes_local.espaces.eaux import EauxError
    try:
        res = clarification(debit_m3_j=args.debit, fraction_soluble=args.frac_soluble,
                            fraction_particulaire=args.frac_particulaire)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"Effluent : DCO {res['effluent_dco_soluble_g_m3']} g/m3, NH4 {res['effluent_nh4_g_m3']} g/m3, MES {res['effluent_mes_g_m3']} g/m3",
        f"Underflow (boues) : MES {res['underflow_mes_g_m3']} g/m3",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_echange_ions(args) -> int:
    from hermes_local.espaces.eaux_watertap import echange_ions
    from hermes_local.espaces.eaux import EauxError
    try:
        res = echange_ions(debit_m3_s=args.debit, conc_cible_kg_m3=args.conc,
                           nombre_colonnes=args.colonnes)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Modèle : {res['modele']} (solveur : {res['solveur']})",
              f"Capacité résine eq : {res['capacite_resine_eq']}, inutilisée : {res['capacite_resine_inutilisee']}, BV : {res['bv']}"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_boues(args) -> int:
    from hermes_local.espaces.eaux import production_boues, EauxError
    try:
        res = production_boues(args.debit, args.mes_in, args.mes_out, args.dco_in, args.dco_out,
                               rendement_y=args.rendement)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"MES retenues : {res['mes_retenues_kg_j']} kg/j, DCO éliminée : {res['dco_eliminee_kg_j']} kg/j",
              f"Boues produites : {res['boues_ms_kg_j']} kg MS/j"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_coagulation(args) -> int:
    from hermes_local.espaces.eaux import dose_coagulant, EauxError
    try:
        res = dose_coagulant(args.debit, args.dose, reactif=args.reactif)
    except (EauxError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{res['reactif']} (M = {res['masse_molaire_g_mol']} g/mol) à {res['dose_mg_l']} mg/L : {res['conso_kg_j']} kg/j"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_gac(args) -> int:
    from hermes_local.espaces.eaux import gac_freundlich, EauxError
    try:
        res = gac_freundlich(args.debit, args.c0, args.ce, k=args.k, n=args.n)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"qe = {res['qe_g_kg']} g/kg, charge {res['charge_kg_j']} kg/j",
              f"Masse GAC : {res['masse_gac_kg']} kg, lit {res['volume_lit_m3']} m3, durée de vie {res['duree_vie_j']} j"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_tour(args) -> int:
    from hermes_local.espaces.eaux import tour_refroidissement, EauxError
    try:
        res = tour_refroidissement(args.debit, args.delta_t, pertes_evap_pct=args.pertes,
                                   cycles=args.cycles)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"Évaporation : {res['evaporation_m3_h']} m3/h, purge : {res['purge_m3_h']} m3/h, appoint : {res['appoint_m3_h']} m3/h ({res['cycles']} cycles)"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_chaudiere(args) -> int:
    from hermes_local.espaces.eaux import chaudiere, EauxError
    try:
        res = chaudiere(durete_th_mmol=args.durete, salinite_eau_mg_l=args.salinite,
                         purge_pct=args.purge, debit_vapeur_t_h=args.debit)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"TH entrée : {res['dureté_entree_th_mmol']} mmol/L, sels apportés : {res['sels_apportes_kg_j']} kg/j",
              f"Purge : {res['purge_pct']} % = {res['debit_purge_t_h']} t/h — {res['rappel']}"]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_dim(args) -> int:
    import hermes_local.espaces.eaux_dim as dim
    from hermes_local.espaces.eaux import EauxError
    fonc = getattr(dim, args.fonction, None)
    if fonc is None:
        print(f"Erreur : fonction inconnue {args.fonction}", file=sys.stderr)
        return 1
    params = {}
    for paire in (args.params or "").split(","):
        if "=" in paire:
            k, v = paire.split("=", 1)
            try:
                params[k.strip()] = float(v.strip())
            except ValueError:
                params[k.strip()] = v.strip()
    try:
        res = fonc(**params)
    except (EauxError, TypeError, ValueError) as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [f"{args.fonction} :"] + [f"  {k} = {v}" for k, v in res.items()]
    return _chimie_json_ou_texte(args, res, lignes)


def cmd_eaux_aeration_asm2d(args) -> int:
    from hermes_local.espaces.eaux_watertap import bassin_aeration_asm2d
    from hermes_local.espaces.eaux import EauxError
    try:
        res = bassin_aeration_asm2d(debit_m3_j=args.debit, volume_m3=args.volume,
                                     o2_injecte_g_m3s=args.o2, temperature_c=args.temperature)
    except EauxError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    lignes = [
        f"Modèle : {res['modele']} (solveur : {res['solveur']})",
        f"PO4 sortie : {res['po4_sortie_g_m3']} g/m3, NH4 : {res['nh4_sortie_g_m3']} g/m3, NO3 : {res['no3_sortie_g_m3']} g/m3",
        f"O2 : {res['o2_sortie_g_m3']} g/m3, X_PAO : {res['x_pao_sortie_g_m3']} g/m3",
    ]
    return _chimie_json_ou_texte(args, res, lignes)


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


def cmd_key_rotate(args) -> int:
    """C5 : rotation de la clé maître + re-chiffrement du cache enc=1."""
    from hermes_local.securite.crypto import rotate_master_key, check_key_permissions, LocalCrypto
    from hermes_local.core.ia_local import IACache, IAConfig
    old_key = None
    kf = IAConfig.CACHE_DB  # clé lue depuis le fichier avant rotation
    from hermes_local.core.config import Config
    if Config.MASTER_KEY_FILE.exists():
        old_key = Config.MASTER_KEY_FILE.read_text(encoding="ascii").strip()
    res = rotate_master_key()
    new_key = Config.MASTER_KEY_FILE.read_text(encoding="ascii").strip()
    out = {"rotation": res}
    if old_key and not args.no_reencrypt:
        out["cache_reencrypt"] = IACache(db_path=IAConfig.CACHE_DB).reencrypt(old_key, new_key)
    out["alertes_permissions"] = check_key_permissions()
    _print_json(out)
    return 0


def cmd_backup_verify(args) -> int:
    """C5 : vérification d'une sauvegarde par restauration à blanc."""
    from hermes_local.securite.backup import verify_backup
    res = verify_backup(args.dossier)
    _print_json(res)
    return 0 if res["ok"] else 1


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
    resultats = ingerer(
        dossier=Path(args.dossier) if args.dossier else None,
        dry_run=args.dry_run,
        indexer=not args.no_index,
        chiffrer_sensibles=not args.no_chiffrer,
        use_ia=not args.no_ia,
        collection=args.collection,
        mode_sensible=getattr(args, "mode_sensible", None)
    )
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
                  nouveaux=args.nouveaux, verifier_kb=not args.no_kb)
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
        rapport_path = Path(args.rapport)
        rapport_path.parent.mkdir(parents=True, exist_ok=True)  # crée l'arborescence cible
        rapport_path.write_text(json.dumps(d, indent=2, ensure_ascii=False),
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
    if args.rapport:
        print(f"→ rapport JSON : {Path(args.rapport).resolve()}")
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
    sub = parser.add_subparsers(dest="commande", required=True)

    p = sub.add_parser("status", help="État des services (Ollama, Argos, Mistral, cache, machine)")
    p.set_defaults(func=cmd_status)
    p = sub.add_parser("mission", help="C12 : mission complète via l'orchestrateur (dry-run par défaut)")
    p.add_argument("demande")
    p.add_argument("--niveau", type=int, default=1, choices=[1, 2, 3],
                   help="Niveau d'autonomie max (1 autonome, 2 supervisé, 3 validation)")
    p.add_argument("--apply", action="store_true", help="Exécuter (sinon dry-run)")
    p.set_defaults(func=cmd_mission)
    p = sub.add_parser("parcours-eaux", help="C19 : parcours analyse de rejet industriel (dry-run par défaut)")
    p.add_argument("fichier", help="CSV de mesures")
    p.add_argument("--niveau", type=int, default=1, choices=[1, 2, 3])
    p.add_argument("--apply", action="store_true")
    p.set_defaults(func=cmd_parcours_eaux)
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
    pt.add_argument("--json", action="store_true")
    pt.set_defaults(func=cmd_tri)
    pe = t_sub.add_parser("attente", help="Lister les documents à valider (sas tri/attente/validation/) avec le pourquoi du doute (scores) et les alertes TTL")
    pe.add_argument("--ttl-jours", type=int, default=None,
                    help="TTL du sas en jours (défaut: Config.TRI_ATTENTE_TTL_JOURS = 30) pour les alertes")
    pe.add_argument("--json", action="store_true")
    pe.set_defaults(func=cmd_tri)
    pg = t_sub.add_parser("purger", help="Déplacer les documents du sas expirés (TTL) vers prive/autres — jamais de suppression")
    pg.add_argument("--ttl-jours", type=int, default=None)
    pg.add_argument("--dry-run", action="store_true")
    pg.add_argument("--json", action="store_true")
    pg.set_defaults(func=cmd_tri)
    pr = t_sub.add_parser("reclasser", help="Reclasser un document DÉJÀ classé vers un dossier existant (boucle de retour, alimente les règles perso)")
    pr.add_argument("fichier", help="Fichier déjà classé (chemin relatif sous ~/.hermes_local ou absolu)")
    pr.add_argument("--dans", required=True, help="Dossier EXISTANT cible (chemin relatif sous ~/.hermes_local)")
    pr.add_argument("--regle-categorie", help="Avec --regle-espace et --mot-cle : ajoute une règle perso à regles_classement.json")
    pr.add_argument("--regle-espace", choices=["pro", "prive"], default=None)
    pr.add_argument("--mot-cle", action="append", default=None, help="Mot-clé de la règle perso (répétable)")
    pr.add_argument("--no-index", action="store_true", help="Ne pas réindexer dans la KB")
    pr.add_argument("--json", action="store_true")
    pr.set_defaults(func=cmd_tri)
    pv = t_sub.add_parser("valider", help="Valider un document du sas (seul point d'entrée pour déplacer/indexer)")
    pv.add_argument("fichier", help="Fichier du sas (nom dans tri/attente/validation/)")
    g = pv.add_mutually_exclusive_group(required=True)
    g.add_argument("--dans", help="Classer dans le dossier EXISTANT X (chemin relatif sous ~/.hermes_local)")
    g.add_argument("--categorie", help="Créer la catégorie Y (validation explicite)")
    g.add_argument("--attente", action="store_true", help="Laisser en attente dans le sas")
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

    p = sub.add_parser("chat", help="Discuter avec le modèle local")
    p.add_argument("message")
    p.add_argument("--system", help="Prompt système")
    p.add_argument("--model", help="Modèle Ollama (ou 'auto' : choisi selon les ressources machine, voir `ressources`)")
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--verbose", "-v", action="store_true")
    p.add_argument("--session", help="ID de session existante à reprendre")
    p.add_argument("--new-session", action="store_true", help="Crée une session neuve (par défaut)")
    p.add_argument("--memoire", action="store_true", help="Injecte les mémoires pertinentes dans le contexte")
    p.add_argument("--sensible", action="store_true",
                   help="Sujet sensible (fiscal/bancaire/médical) : local-only, sans cache, session non persistée")
    p.add_argument("--allow-api", action="store_true",
                   help="Autorise le fallback API Mistral pour CETTE commande (double opt-in : HERMES_ALLOW_API_FALLBACK=1 requis aussi ; jamais en mode --sensible)")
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
    p.add_argument("--allow-api", action="store_true",
                   help="Autorise le fallback API Mistral pour CETTE commande (double opt-in : HERMES_ALLOW_API_FALLBACK=1 requis aussi ; jamais en mode --sensible/--local-only)")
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
    kb_search = kb_sub.add_parser("search", help="Recherche sémantique")
    kb_search.add_argument("requete")
    kb_search.add_argument("--top-k", type=int, default=5)
    kb_search.add_argument("--collection", default="hermes_kb")
    kb_search.add_argument("--json", action="store_true")
    kb_search.set_defaults(func=cmd_kb_search)
    kb_ask = kb_sub.add_parser("ask", help="Poser une question à la base (RAG)")
    kb_ask.add_argument("question")
    kb_ask.add_argument("--top-k", type=int, default=3)
    kb_ask.add_argument("--collection", default="hermes_kb")
    kb_ask.add_argument("--sensible", action="store_true",
                        help="Sujet sensible : aucun fallback API externe pour cette question")
    kb_ask.set_defaults(func=cmd_kb_ask)
    kb_stats = kb_sub.add_parser("stats", help="Statistiques de la base")
    kb_stats.add_argument("--collection", default="hermes_kb")
    kb_stats.set_defaults(func=cmd_kb_stats)
    kb_list = kb_sub.add_parser("list", help="Lister les documents indexés")
    kb_list.add_argument("--collection", default="hermes_kb")
    kb_list.add_argument("--json", action="store_true")
    kb_list.set_defaults(func=cmd_kb_list)
    kb_rm = kb_sub.add_parser("rm", help="Supprimer un document par doc_id")
    kb_rm.add_argument("doc_id")
    kb_rm.add_argument("--collection", default="hermes_kb")
    kb_rm.set_defaults(func=cmd_kb_rm)
    kb_dedup = kb_sub.add_parser("dedup", help="Supprimer les chunks en double")
    kb_dedup.add_argument("--threshold", type=float, default=0.95)
    kb_dedup.add_argument("--collection", default="hermes_kb")
    kb_dedup.set_defaults(func=cmd_kb_dedup)
    kb_clear = kb_sub.add_parser("clear", help="Vider la base")
    kb_clear.add_argument("--collection", default="hermes_kb")
    kb_clear.set_defaults(func=cmd_kb_clear)
    for _sp in (kb_add, kb_search, kb_ask, kb_stats, kb_list, kb_rm, kb_dedup, kb_clear):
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
    b_verify = b_sub.add_parser("verify", help="C5 : vérifier une sauvegarde par restauration à blanc")
    b_verify.add_argument("dossier")
    b_verify.set_defaults(func=cmd_backup_verify)

    p = sub.add_parser("key", help="Gestion de la clé maître (C5)")
    k_sub = p.add_subparsers(dest="key_cmd", required=True)
    k_rot = k_sub.add_parser("rotate", help="Pivoter la clé maître + re-chiffrer le cache")
    k_rot.add_argument("--no-reencrypt", action="store_true", help="Ne pas re-chiffrer le cache enc=1")
    k_rot.set_defaults(func=cmd_key_rotate)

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

    p = sub.add_parser("chimie", help="Vérifications chimiques déterministes (ChemPy/RDKit, 100 % local)")
    ch_sub = p.add_subparsers(dest="chimie_cmd", required=True)
    ch_m = ch_sub.add_parser("masse", help="Masse molaire (g/mol) d'une formule chimique")
    ch_m.add_argument("--formule", required=True, help="ex: H2SO4, FeCl3")
    ch_m.add_argument("--json", action="store_true")
    ch_m.set_defaults(func=cmd_chimie_masse)
    ch_e = ch_sub.add_parser("equilibrer", help="Équilibrer une équation 'A + B -> C'")
    ch_e.add_argument("equation")
    ch_e.add_argument("--json", action="store_true")
    ch_e.set_defaults(func=cmd_chimie_equilibrer)
    ch_l = ch_sub.add_parser("limitant", help="Réactif limitant et avancement max")
    ch_l.add_argument("--equation", required=True, help="ex: 'Fe + Cl2 -> FeCl3'")
    ch_l.add_argument("--quantites", required=True, help="formule=valeur,... ex: 'Fe=5,Cl2=2'")
    ch_l.add_argument("--unite", choices=["mol", "g"], default="mol")
    ch_l.add_argument("--json", action="store_true")
    ch_l.set_defaults(func=cmd_chimie_limitant)
    ch_s = ch_sub.add_parser("smiles", help="Valider un SMILES (formule, masse, structure)")
    ch_s.add_argument("--smiles", required=True)
    ch_s.add_argument("--json", action="store_true")
    ch_s.set_defaults(func=cmd_chimie_smiles)

    p = sub.add_parser("eaux", help="Traitement des eaux : bilans, dépassements, doses, filières (100 % local)")
    ea_sub = p.add_subparsers(dest="eaux_cmd", required=True)
    ea_d = ea_sub.add_parser("depassement", help="Comparer une mesure à une limite de rejet")
    ea_d.add_argument("--parametre", required=True)
    ea_d.add_argument("--mesure", type=float, required=True, help="mg/L")
    ea_d.add_argument("--limite", type=float, required=True, help="mg/L")
    ea_d.add_argument("--formule", help="formule chimique pour l'écart en mmol/L (ex: S, Cu)")
    ea_d.add_argument("--json", action="store_true")
    ea_d.set_defaults(func=cmd_eaux_depassement)
    ea_b = ea_sub.add_parser("bilan", help="Charges polluantes journalières (kg/j)")
    ea_b.add_argument("--debit", type=float, required=True, help="m3/j")
    ea_b.add_argument("--concentrations", required=True, help="param=valeur,... en mg/L (ex: 'DCO=450,S=2.3')")
    ea_b.add_argument("--json", action="store_true")
    ea_b.set_defaults(func=cmd_eaux_bilan)
    ea_dose = ea_sub.add_parser("dose", help="Dose théorique de réactif (kg/j) via stœchiométrie vérifiée")
    ea_dose.add_argument("--equation", required=True, help="ex: 'Fe + S -> FeS'")
    ea_dose.add_argument("--cible", required=True, help="polluant à abattre (formule)")
    ea_dose.add_argument("--reactif", required=True, help="formule du réactif dosé")
    ea_dose.add_argument("--mesure", type=float, required=True, help="mg/L")
    ea_dose.add_argument("--limite", type=float, required=True, help="mg/L")
    ea_dose.add_argument("--debit", type=float, required=True, help="m3/j")
    ea_dose.add_argument("--json", action="store_true")
    ea_dose.set_defaults(func=cmd_eaux_dose)
    ea_c = ea_sub.add_parser("comparer", help="Comparer les filières biologiques (poids des critères)")
    ea_c.add_argument("--poids", required=True, help="critere=poids,... (ex: 'cout_exploitation=3,qualite_rejet=5')")
    ea_c.add_argument("--json", action="store_true")
    ea_c.set_defaults(func=cmd_eaux_comparer)
    ea_o = ea_sub.add_parser("osmose", help="Modèle d'osmose inverse 0D (WaterTAP, solveur IPOPT requis)")
    ea_o.add_argument("--debit", type=float, default=1.0, help="débit d'alimentation (kg/s)")
    ea_o.add_argument("--salinite", type=float, default=35.0, help="TDS alimentation (g/L)")
    ea_o.add_argument("--pression", type=float, default=50.0, help="pression d'alimentation (bar)")
    ea_o.add_argument("--aire", type=float, default=50.0, help="aire membranaire (m2)")
    ea_o.add_argument("--json", action="store_true")
    ea_o.set_defaults(func=cmd_eaux_osmose)
    ea_n = ea_sub.add_parser("nanofiltration", help="Modèle de nanofiltration 0D (WaterTAP, IPOPT requis)")
    ea_n.add_argument("--debit", type=float, default=1.0, help="débit d'alimentation (kg/s)")
    ea_n.add_argument("--salinite", type=float, default=10.0, help="TDS alimentation (g/L)")
    ea_n.add_argument("--pression", type=float, default=10.0, help="pression d'alimentation (bar)")
    ea_n.add_argument("--recovery", type=float, default=0.5, help="taux de récupération solvent (0-1)")
    ea_n.add_argument("--aire", type=float, default=500.0, help="aire membranaire (m2)")
    ea_n.add_argument("--rejet", type=float, default=0.5, help="rejet NaCl [0-1[")
    ea_n.add_argument("--json", action="store_true")
    ea_n.set_defaults(func=cmd_eaux_nanofiltration)
    ea_ad = ea_sub.add_parser("digestion", help="Digesteur anaérobie ADM1 (WaterTAP, IPOPT requis) : biogaz CH4, DCO sortie")
    ea_ad.add_argument("--debit", type=float, default=170.0, help="débit alimentation (m3/j)")
    ea_ad.add_argument("--volume-liquide", type=float, default=3400.0, help="volume liquide (m3)")
    ea_ad.add_argument("--volume-gaz", type=float, default=300.0, help="volume gaz (m3)")
    ea_ad.add_argument("--temperature", type=float, default=35.0, help="température (°C)")
    ea_ad.add_argument("--json", action="store_true")
    ea_ad.set_defaults(func=cmd_eaux_digestion)
    ea_ae = ea_sub.add_parser("aeration", help="Bassin d'aération ASM1 (WaterTAP, IPOPT requis)")
    ea_ae.add_argument("--debit", type=float, default=20648.0, help="débit (m3/j)")
    ea_ae.add_argument("--volume", type=float, default=500.0, help="volume du bassin (m3)")
    ea_ae.add_argument("--o2", type=float, default=2e-3, help="O2 injecté (g/m3/s)")
    ea_ae.add_argument("--temperature", type=float, default=35.0, help="température (°C)")
    ea_ae.add_argument("--json", action="store_true")
    ea_ae.set_defaults(func=cmd_eaux_aeration)
    ea_cl = ea_sub.add_parser("clarification", help="Clarificateur ASM1 (WaterTAP, IPOPT requis)")
    ea_cl.add_argument("--debit", type=float, default=18446.0, help="débit (m3/j)")
    ea_cl.add_argument("--frac-soluble", type=float, default=0.993)
    ea_cl.add_argument("--frac-particulaire", type=float, default=0.5192)
    ea_cl.add_argument("--json", action="store_true")
    ea_cl.set_defaults(func=cmd_eaux_clarification)
    ea_a2 = ea_sub.add_parser("aeration-asm2d", help="Bassin d'aération ASM2d Bio-P (WaterTAP, IPOPT requis)")
    ea_a2.add_argument("--debit", type=float, default=20648.0, help="m3/j")
    ea_a2.add_argument("--volume", type=float, default=1000.0, help="m3")
    ea_a2.add_argument("--o2", type=float, default=2e-3, help="g/m3/s")
    ea_a2.add_argument("--temperature", type=float, default=20.0, help="°C")
    ea_a2.add_argument("--json", action="store_true")
    ea_a2.set_defaults(func=cmd_eaux_aeration_asm2d)
    ea_ix = ea_sub.add_parser("echange-ions", help="Résine échangeuse d'ions 0D Freundlich (WaterTAP, IPOPT requis)")
    ea_ix.add_argument("--debit", type=float, default=0.5, help="débit (m3/s)")
    ea_ix.add_argument("--conc", type=float, default=1e-6, help="concentration ion cible (kg/m3)")
    ea_ix.add_argument("--colonnes", type=int, default=16)
    ea_ix.add_argument("--json", action="store_true")
    ea_ix.set_defaults(func=cmd_eaux_echange_ions)
    ea_bo = ea_sub.add_parser("boues", help="Production de boues (kg MS/j)")
    ea_bo.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    ea_bo.add_argument("--mes-in", type=float, default=300.0, help="g/m3")
    ea_bo.add_argument("--mes-out", type=float, default=20.0, help="g/m3")
    ea_bo.add_argument("--dco-in", type=float, default=450.0, help="g/m3")
    ea_bo.add_argument("--dco-out", type=float, default=50.0, help="g/m3")
    ea_bo.add_argument("--rendement", type=float, default=0.45, help="kg MS/kg DCO")
    ea_bo.add_argument("--json", action="store_true")
    ea_bo.set_defaults(func=cmd_eaux_boues)
    ea_cg = ea_sub.add_parser("coagulation", help="Consommation de coagulant (kg/j)")
    ea_cg.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    ea_cg.add_argument("--dose", type=float, default=30.0, help="mg/L")
    ea_cg.add_argument("--reactif", default="FeCl3")
    ea_cg.add_argument("--json", action="store_true")
    ea_cg.set_defaults(func=cmd_eaux_coagulation)
    ea_g = ea_sub.add_parser("gac", help="Dimensionnement charbon actif (Freundlich)")
    ea_g.add_argument("--debit", type=float, default=1000.0, help="m3/j")
    ea_g.add_argument("--c0", type=float, default=10.0, help="g/m3 en entrée")
    ea_g.add_argument("--ce", type=float, default=1.0, help="g/m3 visée en sortie")
    ea_g.add_argument("--k", type=float, default=5.0)
    ea_g.add_argument("--n", type=float, default=2.5)
    ea_g.add_argument("--json", action="store_true")
    ea_g.set_defaults(func=cmd_eaux_gac)
    ea_t = ea_sub.add_parser("tour", help="Tour de refroidissement : évaporation, purge, appoint")
    ea_t.add_argument("--debit", type=float, default=500.0, help="m3/h circulation")
    ea_t.add_argument("--delta-t", type=float, default=10.0, help="°C")
    ea_t.add_argument("--pertes", type=float, default=1.0, help="% évaporation")
    ea_t.add_argument("--cycles", type=float, default=5.0)
    ea_t.add_argument("--json", action="store_true")
    ea_t.set_defaults(func=cmd_eaux_tour)
    ea_ch = ea_sub.add_parser("chaudiere", help="Eau de chaudière : sels, purge")
    ea_ch.add_argument("--durete", type=float, default=0.0, help="TH entrée (mmol/L)")
    ea_ch.add_argument("--salinite", type=float, default=100.0, help="mg/L")
    ea_ch.add_argument("--purge", type=float, default=5.0, help="% purge")
    ea_ch.add_argument("--debit", type=float, default=1.0, help="vapeur t/h")
    ea_ch.add_argument("--json", action="store_true")
    ea_ch.set_defaults(func=cmd_eaux_chaudiere)
    ea_dim = ea_sub.add_parser("dim",
        help="Namespace « couche physique » (niveau 3-4) : eaux dim <fonction> --params k=v,... "
             "(Hazen, DAF, G.t, LSI, UF, UV, SOR, ZLD, MBBR, DTG, PHREEQC, filiere...)")
    ea_dim.add_argument("fonction", choices=[
        "decanteur_hazen", "daf", "floculation", "pertes_charge", "pompage", "npsh",
        "lsi_rsi", "solubilite_metal", "ratio_fe_p", "membrane_uf", "permeabilite",
        "ct_desinfection", "breakpoint_chlore", "dose_uv", "sor_depuis_aor", "opex_m3",
        "bpe_elevation", "bilan_evaporation", "mbbr", "filtres_plantes", "sbr",
        "bassin_tampon", "stress_dtg", "equilibre_phreeqc", "fractionnement_dco", "filiere"])
    ea_dim.add_argument("--params", default="", help="k=v,k2=v2 (valeurs numériques)")
    ea_dim.add_argument("--json", action="store_true")
    ea_dim.set_defaults(func=cmd_eaux_dim)

    # Flags transverses Phase 4 sur toutes les sous-commandes chimie/eaux
    for _sub in (ch_sub, ea_sub):
        for _nom, _sp in _sub.choices.items():
            if "--strict" not in _sp._option_string_actions:
                _sp.add_argument("--strict", action="store_true",
                                 help="échoue si la confiance du résultat < --confiance-min")
                _sp.add_argument("--confiance-min", type=int, default=None,
                                 help="seuil de confiance pour --strict (défaut: config)")
                _sp.add_argument("--fiche", action="store_true",
                                 help="archive la fiche_calcul en JSON (dossier config)")

    return parser


def main() -> int:
    # Console Windows en cp1252 : forcer UTF-8 avec repli pour éviter les
    # UnicodeEncodeError sur les caractères non-ASCII (✓, é, …) dans les prints.
    for _flux in (sys.stdout, sys.stderr):
        if hasattr(_flux, "reconfigure"):
            try:
                _flux.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
