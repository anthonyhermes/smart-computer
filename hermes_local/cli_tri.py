"""Commandes de tri strict des documents (classer, tri analyser/traiter/attente/purger/reclasser/valider/categorie) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys
from pathlib import Path

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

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


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    from hermes_local.core.config import Config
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
