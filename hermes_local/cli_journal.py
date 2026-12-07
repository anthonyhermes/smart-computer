"""Commande journal (ecrire/lire/list) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import sys
from pathlib import Path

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


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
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
