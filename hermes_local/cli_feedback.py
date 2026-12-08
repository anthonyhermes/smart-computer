"""Commandes feedback (boucle de qualité : feedback utilisateur + évaluation périodique).

cli.py importe ce module et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _get_feedback(args):
    from hermes_local.espaces.feedback import FeedbackManager
    return FeedbackManager(db_path=getattr(args, "db", None))


def cmd_feedback_noter(args) -> int:
    fm = _get_feedback(args)
    try:
        ligne = fm.enregistrer(args.commande, args.requete, args.reponse or "",
                                args.note, commentaire=args.commentaire or "")
    except ValueError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"✓ Feedback enregistré [{ligne['ts']}] ({args.commande}, note {args.note:+d})")
    return 0


def cmd_feedback_stats(args) -> int:
    st = _get_feedback(args).stats()
    if args.json:
        _print_json(st)
    else:
        print(f"{st['total']} feedback(s) — {st['positifs']} positifs, {st['negatifs']} négatifs "
              f"(taux {st['taux_positif']})")
        for cmd, n in sorted(st["par_commande"].items(), key=lambda kv: -kv[1]):
            print(f"  {cmd}: {n}")
    return 0


def cmd_feedback_list(args) -> int:
    entrees = _get_feedback(args).list(limite=args.limite)
    if args.json:
        _print_json(entrees)
    else:
        for e in entrees:
            print(f"[{e['ts']}] {e['commande']} {e['note']:+d} {e.get('commentaire', '')}")
    return 0


def cmd_feedback_eval(args) -> int:
    fm = _get_feedback(args)
    try:
        res = fm.evaluer_jeu(args.jeu, top_k=args.top_k)
    except Exception as e:
        print(f"Évaluation indisponible ({e}) — KB/Ollama requis", file=sys.stderr)
        return 1
    if args.json:
        _print_json(res)
    else:
        print(f"Évaluation {res['jeu']} (top-{res['top_k']}, {res['questions']} questions) : "
              f"P@{res['top_k']}={res['precision@k']}  R@{res['top_k']}={res['rappel@k']}")
        print(f"Historique : {fm.historique_path}")
    return 0


def cmd_feedback_historique(args) -> int:
    hist = _get_feedback(args).historique_qualite(limite=args.limite)
    if args.json:
        _print_json(hist)
    else:
        for h in hist:
            print(f"[{h['ts']}] P@{h['top_k']}={h['precision@k']} R@{h['top_k']}={h['rappel@k']} "
                  f"({h['questions']} q, {h['jeu']})")
    return 0


def cmd_feedback_planifier_eval(args) -> int:
    from hermes_local.espaces.scheduler import Scheduler
    params = {"jeu": args.jeu, "top_k": args.top_k}
    job = Scheduler().add_recurrent(args.frequence, "evaluation_qualite", params)
    print(f"✓ Job récurrent [{job['id']}] {job['frequence']} → evaluation_qualite "
          f"(jeu {args.jeu}) — exécuté par le daemon, historique dans qualite_history.jsonl")
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes feedback sur le parser principal."""
    p = sub.add_parser("feedback", help="Boucle de qualité : feedback utilisateur (hashé) + évaluation RAG périodique")
    f_sub = p.add_subparsers(dest="feedback_cmd", required=True)
    f_noter = f_sub.add_parser("noter", help="Noter une réponse (+1/-1) — seul le hash est stocké")
    f_noter.add_argument("--commande", required=True, help="commande d'origine (chat, kb ask, ...)")
    f_noter.add_argument("--requete", required=True)
    f_noter.add_argument("--reponse", default="")
    f_noter.add_argument("--note", type=int, required=True, choices=[1, -1])
    f_noter.add_argument("--commentaire", default="")
    f_noter.add_argument("--db")
    f_noter.set_defaults(func=cmd_feedback_noter)
    f_stats = f_sub.add_parser("stats", help="Statistiques de feedback (taux positif, par commande)")
    f_stats.add_argument("--json", action="store_true")
    f_stats.add_argument("--db")
    f_stats.set_defaults(func=cmd_feedback_stats)
    f_list = f_sub.add_parser("list", help="Lister les derniers feedbacks")
    f_list.add_argument("--limite", type=int, default=20)
    f_list.add_argument("--json", action="store_true")
    f_list.add_argument("--db")
    f_list.set_defaults(func=cmd_feedback_list)
    f_eval = f_sub.add_parser("eval", help="Rejouer un jeu de questions fixe contre la KB (P@k/R@k) + historique")
    f_eval.add_argument("--jeu", default="tests/fixtures/eval_rag.json")
    f_eval.add_argument("--top-k", type=int, default=5)
    f_eval.add_argument("--json", action="store_true")
    f_eval.add_argument("--db")
    f_eval.set_defaults(func=cmd_feedback_eval)
    f_hist = f_sub.add_parser("historique", help="Historique des évaluations de qualité (tendance)")
    f_hist.add_argument("--limite", type=int, default=20)
    f_hist.add_argument("--json", action="store_true")
    f_hist.add_argument("--db")
    f_hist.set_defaults(func=cmd_feedback_historique)
    f_plan = f_sub.add_parser("planifier-eval", help="Job récurrent d'évaluation (daemon) : rejoue le jeu et loggue la qualité")
    f_plan.add_argument("--frequence", choices=["horaire", "quotidien", "hebdomadaire"], default="hebdomadaire")
    f_plan.add_argument("--jeu", default="tests/fixtures/eval_rag.json")
    f_plan.add_argument("--top-k", type=int, default=5)
    f_plan.set_defaults(func=cmd_feedback_planifier_eval)
