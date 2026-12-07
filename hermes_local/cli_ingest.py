"""Commandes d'ingestion (ingest, scan, relecture) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys
from pathlib import Path

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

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


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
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
