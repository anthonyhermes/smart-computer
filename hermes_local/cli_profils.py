"""Commandes `profil` extraites de cli.py (C20 P3, ADR-0006 ; chantier C7).

Profils multi-utilisateurs locaux : chaque profil a son propre dossier
(<racine>/profils/<nom>/, 0700) et sa PROPRE clé maître (0600), isolés des
autres profils. Le profil actif est écrit dans <racine>/profils/actif.json
(la variable d'environnement HERMES_PROFIL reste prioritaire).

cli.py importe ces handlers : l'interface CLI reste identique.
"""

import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_profil_add(args) -> int:
    from hermes_local.core.profils import ProfilError, creer_profil
    try:
        res = creer_profil(args.nom)
    except ProfilError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"✓ Profil '{res['nom']}' créé : {res['dossier']} (0700)")
    print(f"  clé maître dédiée : {res['master_key_file']} (0600, isolée des autres profils)")
    print(f"  activez-le avec : python cli.py profil use {res['nom']}")
    return 0


def cmd_profil_list(args) -> int:
    from hermes_local.core.profils import lister_profils, profil_actif
    profils = lister_profils()
    actif = profil_actif()
    if getattr(args, "json", False):
        _print_json({"actif": actif, "profils": profils})
        return 0
    if not profils:
        print("Aucun profil. Créez-en un : python cli.py profil add <nom>")
        return 0
    for p in profils:
        marque = "*" if p["nom"] == actif else " "
        print(f"{marque} {p['nom']:<20} {p['dossier']}")
    print(f"(* = profil actif : {actif or 'aucun'})")
    return 0


def cmd_profil_use(args) -> int:
    from hermes_local.core.profils import ProfilError, utiliser_profil
    try:
        res = utiliser_profil(args.nom)
    except ProfilError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"✓ Profil actif : {res['profil']} ({res['dossier']})")
    print("  Toutes les commandes Hermes utiliseront désormais ce profil")
    print("  (données + clé maître isolées ; HERMES_PROFIL=<nom> reste prioritaire).")
    return 0
