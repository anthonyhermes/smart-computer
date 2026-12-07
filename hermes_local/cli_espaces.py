"""Commandes d'espaces pro/privé (init, espaces) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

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


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("init", help="Créer l'arborescence des espaces pro/privé sous ~/.hermes_local")
    p.add_argument("--dry-run", action="store_true", help="Afficher sans rien créer")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("espaces", help="Afficher l'arborescence des espaces pro/privé")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_espaces)
