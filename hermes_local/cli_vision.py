"""Commandes NER et vision (ner, vision) extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys
from pathlib import Path

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def cmd_ner(args) -> int:
    from hermes_local.knowledge.ner import extract_entities
    if args.fichier:
        from hermes_local.knowledge.knowledge_base import extract_text_from_file
        texte = extract_text_from_file(Path(args.fichier))
    else:
        texte = args.texte or ""
    res = extract_entities(texte, use_ia=not args.no_ia)
    _print_json(res)
    return 0


def cmd_vision(args) -> int:
    from hermes_local.knowledge.vision import describe_image
    texte, source = describe_image(args.image, prompt=args.prompt or "Décris cette image en détail.")
    if texte is None:
        print("Vision locale indisponible (Ollama arrêté ?).", file=sys.stderr)
        return 1
    print(texte)
    print(f"\n[source: {source}]", file=sys.stderr)
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("ner", help="Extraction d'entités (dates, montants, emails, personnes...)")
    p.add_argument("--texte")
    p.add_argument("--fichier")
    p.add_argument("--no-ia", action="store_true", help="Regex uniquement, pas d'appel modèle")
    p.set_defaults(func=cmd_ner)

    p = sub.add_parser("vision", help="Décrire une image avec le modèle de vision local")
    p.add_argument("--image", required=True)
    p.add_argument("--prompt", default="Décris cette image en détail.")
    p.set_defaults(func=cmd_vision)
