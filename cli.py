#!/usr/bin/env python3
"""
CLI unifiée de Hermes Local.

Point d'entrée unique pour toutes les fonctionnalités :
    python cli.py status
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

Compatibilité : Python 3.12+
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ia_local import ia_manager


def _print_json(data) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def cmd_status(args) -> int:
    _print_json(ia_manager.get_status())
    return 0


def cmd_chat(args) -> int:
    messages = [{"role": "user", "content": args.message}]
    if args.system:
        messages.insert(0, {"role": "system", "content": args.system})
    response, source = ia_manager.chat(
        messages,
        model=args.model,
        temperature=args.temperature,
        use_cache=not args.no_cache
    )
    if response is None:
        print("Échec : aucun service disponible (Ollama arrêté, pas de clé API).", file=sys.stderr)
        return 1
    print(response)
    if args.verbose:
        print(f"\n[source: {source}]", file=sys.stderr)
    return 0


def cmd_translate(args) -> int:
    if args.local_only:
        ia_manager.mistral.api_key = None
    if args.text:
        texte = args.text
    elif args.fichier:
        texte = Path(args.fichier).read_text(encoding="utf-8")
    else:
        print("Précisez --text ou --fichier", file=sys.stderr)
        return 2
    from_lang, to_lang = args.lang.split("-")
    if args.dry_run:
        from config import Config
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
        traduction, source = ia_manager.translate(texte, from_lang, to_lang, use_cache=not args.no_cache)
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
    from knowledge_base import KnowledgeBase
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
    from taches import TaskManager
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
    from crypto import LocalCrypto
    c = LocalCrypto(password=args.password)
    dst = c.encrypt_file(args.fichier, dst=args.sortie, password=args.password)
    print(f"Fichier chiffré : {dst}")
    return 0


def cmd_privacy(args) -> int:
    from privacy import detect_pii, redact_pii, is_confidential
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
    from crypto import LocalCrypto, CryptoError
    c = LocalCrypto(password=args.password)
    try:
        dst = c.decrypt_file(args.fichier, dst=args.sortie, password=args.password)
    except CryptoError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"Fichier déchiffré : {dst}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hermes",
        description="Hermes Local - CLI unifiée (IA locale, connaissance, tâches, chiffrement)"
    )
    sub = parser.add_subparsers(dest="commande", required=True)

    p = sub.add_parser("status", help="État des services (Ollama, Argos, Mistral, cache)")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("chat", help="Discuter avec le modèle local")
    p.add_argument("message")
    p.add_argument("--system", help="Prompt système")
    p.add_argument("--model", help="Modèle Ollama")
    p.add_argument("--temperature", type=float, default=0.7)
    p.add_argument("--no-cache", action="store_true")
    p.add_argument("--verbose", "-v", action="store_true")
    p.set_defaults(func=cmd_chat)

    p = sub.add_parser("translate", help="Traduire un texte")
    p.add_argument("--text", help="Texte à traduire")
    p.add_argument("--fichier", help="Fichier à traduire")
    p.add_argument("--lang", default="en-fr", help="Paire de langues (ex: en-fr)")
    p.add_argument("--sortie", help="Fichier de sortie")
    p.add_argument("--local-only", action="store_true", help="Jamais d'appel API externe")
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
    p.add_argument("--password")
    p.set_defaults(func=cmd_decrypt)

    p = sub.add_parser("privacy", help="Détecter les PII et classer un fichier comme confidentiel")
    p.add_argument("--fichier", help="Fichier à analyser")
    p.add_argument("--text", help="Texte à analyser")
    p.add_argument("--redact", action="store_true", help="Afficher aussi le texte redacté")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_privacy)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
