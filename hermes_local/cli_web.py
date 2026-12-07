"""Commandes web et exécution (search, run-code, web fetch/search/resume) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys
from pathlib import Path

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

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


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("search", help="Recherche globale unifiée (kb, mémoire, tâches, notes, agenda, contacts, projets)")
    p.add_argument("requete")
    p.add_argument("--top-k", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_search)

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
