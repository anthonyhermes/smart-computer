"""Commandes contexte conversationnel (contexte) — budget, compaction, archivage tracé.

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _get_contexte(args):
    from hermes_local.espaces.contexte import GestionnaireContexte
    return GestionnaireContexte(
        db_path=getattr(args, "db", None),
        archive_path=getattr(args, "archive", None),
        budget=getattr(args, "budget", None),
    )


def cmd_contexte_voir(args) -> int:
    gc = _get_contexte(args)
    if args.json:
        _print_json({"resume": gc.resume, "stats": gc.stats(),
                     "messages": [m.to_dict() for m in gc.fenetre()]})
        return 0
    st = gc.stats()
    print(f"Budget {st['taille_actuelle']}/{st['budget']} car. — "
          f"{st['messages_actifs']} message(s) actif(s), {st['archives_total']} archivé(s)")
    if gc.resume:
        print(f"\n[Résumé archivé]\n{gc.resume}\n")
    for m in gc.fenetre():
        print(f"[{m.role}] {m.contenu}")
    return 0


def cmd_contexte_ajouter(args) -> int:
    gc = _get_contexte(args)
    m = gc.ajouter(args.role, args.contenu)
    print(f"✓ Ajouté [{m.id}] ({m.role}) — {gc.taille_actuelle()}/{gc.budget} car.")
    return 0


def cmd_contexte_compacter(args) -> int:
    res = _get_contexte(args).compacter(avec_resume=not args.sans_resume)
    if args.json:
        _print_json(res)
        return 0
    print(f"Compaction : {res['archives_cette_compaction']} archivé(s) cette fois, "
          f"{res['archives_total']} au total — {res['messages_actifs']} actif(s), "
          f"{res['taille_actuelle']}/{res['budget']} car.")
    return 0


def cmd_contexte_prompt(args) -> int:
    print(_get_contexte(args).prompt_context())
    return 0


def cmd_contexte_stats(args) -> int:
    _print_json(_get_contexte(args).stats())
    return 0


def cmd_contexte_vider(args) -> int:
    n = _get_contexte(args).vider()
    print(f"Contexte de travail vidé ({n} message(s)) — archives conservées.")
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("contexte", help="Contexte conversationnel de travail (budget + compaction + archivage)")
    c_sub = p.add_subparsers(dest="contexte_cmd", required=True)
    c_voir = c_sub.add_parser("voir", help="Voir le contexte actif (résumé + messages)")
    c_voir.add_argument("--json", action="store_true")
    c_voir.add_argument("--db")
    c_voir.add_argument("--archive")
    c_voir.add_argument("--budget", type=int, default=None)
    c_voir.set_defaults(func=cmd_contexte_voir)
    c_add = c_sub.add_parser("ajouter", help="Ajouter un message au contexte (compaction auto si budget dépassé)")
    c_add.add_argument("role", choices=["system", "user", "assistant"])
    c_add.add_argument("contenu")
    c_add.add_argument("--db")
    c_add.add_argument("--archive")
    c_add.add_argument("--budget", type=int, default=None)
    c_add.set_defaults(func=cmd_contexte_ajouter)
    c_comp = c_sub.add_parser("compacter", help="Archiver les messages les plus anciens (fenêtre glissante)")
    c_comp.add_argument("--sans-resume", action="store_true",
                        help="Ne pas régénérer le résumé local des messages archivés")
    c_comp.add_argument("--json", action="store_true")
    c_comp.add_argument("--db")
    c_comp.add_argument("--archive")
    c_comp.add_argument("--budget", type=int, default=None)
    c_comp.set_defaults(func=cmd_contexte_compacter)
    c_prompt = c_sub.add_parser("prompt", help="Bloc de contexte à injecter dans le prompt système")
    c_prompt.add_argument("--db")
    c_prompt.add_argument("--archive")
    c_prompt.add_argument("--budget", type=int, default=None)
    c_prompt.set_defaults(func=cmd_contexte_prompt)
    c_st = c_sub.add_parser("stats", help="Statistiques du contexte (budget, archives)")
    c_st.add_argument("--db")
    c_st.add_argument("--archive")
    c_st.add_argument("--budget", type=int, default=None)
    c_st.set_defaults(func=cmd_contexte_stats)
    c_vide = c_sub.add_parser("vider", help="Vider le contexte de travail (archives conservées)")
    c_vide.add_argument("--db")
    c_vide.add_argument("--archive")
    c_vide.add_argument("--budget", type=int, default=None)
    c_vide.set_defaults(func=cmd_contexte_vider)
