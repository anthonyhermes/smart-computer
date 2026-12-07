"""Commande mail (lire, lecture seule) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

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


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("mail", help="Lire/résumer un mail local (.eml)")
    m_sub = p.add_subparsers(dest="mail_cmd", required=True)
    m_lire = m_sub.add_parser("lire", help="Lire + résumer un .eml")
    m_lire.add_argument("--fichier", required=True)
    m_lire.add_argument("--actions", action="store_true", help="Extraire les actions en tâches")
    m_lire.add_argument("--json", action="store_true")
    m_lire.set_defaults(func=cmd_mail_lire)
