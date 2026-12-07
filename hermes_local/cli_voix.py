"""Commande voix (transcrire/dire/dispo) extraite de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def cmd_voix_transcrire(args) -> int:
    from hermes_local.interfaces.voix import transcrire
    texte = transcrire(args.audio, modele=args.modele)
    if texte is None:
        print("STT indisponible (installer whisper localement).", file=sys.stderr)
        return 1
    print(texte)
    return 0


def cmd_voix_dire(args) -> int:
    from hermes_local.interfaces.voix import synthetiser
    path = synthetiser(args.texte, sortie=args.sortie)
    if path is None:
        print("TTS indisponible (installer espeak-ng ou piper localement).", file=sys.stderr)
        return 1
    print(f"Audio généré : {path}" if args.sortie else "Lecture lancée.")
    return 0


def cmd_voix_dispo(args) -> int:
    from hermes_local.interfaces.voix import disponibilite
    _print_json(disponibilite())
    return 0


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("voix", help="Dictée (STT) et synthèse vocale (TTS) locales")
    vo_sub = p.add_subparsers(dest="voix_cmd", required=True)
    vo_stt = vo_sub.add_parser("transcrire", help="Transcrire un fichier audio (whisper local)")
    vo_stt.add_argument("--audio", required=True)
    vo_stt.add_argument("--modele", default="base")
    vo_stt.set_defaults(func=cmd_voix_transcrire)
    vo_tts = vo_sub.add_parser("dire", help="Synthétiser un texte (espeak-ng/piper local)")
    vo_tts.add_argument("--texte", required=True)
    vo_tts.add_argument("--sortie", help="Fichier WAV de sortie")
    vo_tts.set_defaults(func=cmd_voix_dire)
    vo_dispo = vo_sub.add_parser("dispo", help="Moteurs vocaux disponibles")
    vo_dispo.set_defaults(func=cmd_voix_dispo)
