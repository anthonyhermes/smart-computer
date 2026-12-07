#!/usr/bin/env python3
"""Signe le registre de skills (Ed25519) — chantier C10 P3 (lot7c-skills-signes).

Usage :
    python scripts/signer_registre.py
        Signe hermes_local/espaces/skills_registry.json en place.

    python scripts/signer_registre.py --registre mon_registre.json --sortie signe.json
        Signe un autre registre (ex: préparation du dépôt externe hermes-skills).

    HERMES_SKILLS_PRIVATE_KEY=<hex 64 caractères> python scripts/signer_registre.py
        Utilise la clé privée existante (secret CI) au lieu d'en générer une.

Principe : chaque entrée du registre reçoit un champ "signature" (hex) portant
sur le JSON canonique (sort_keys=True) de l'entrée SANS ce champ ; la clé
publique Ed25519 (hex) est écrite dans le champ "cle_publique" du registre.
Vérification : `python cli.py skill verify --strict` (ou hermes_local.espaces.skills.verifier_registre).

Sans HERMES_SKILLS_PRIVATE_KEY, une paire Ed25519 est générée à la volée : la clé
publique est affichée (à publier), la clé privée est affichée UNE SEULE FOIS sur
stderr — à stocker dans le secret CI, JAMAIS dans le dépôt.

⚠️  Signer le registre embarqué (hermes_local/espaces/skills_registry.json) casse
le test anti-dérive tests/test_skills_golden.py::test_registre_json_non_derive
(le fichier doit rester identique à registry.exporter_registre_json()). Réserver
la signature en place aux dépôts externes (hermes-skills) ou aux releases.

Compatibilité : Python 3.12+
"""

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

REGISTRE_DEFAUT = Path(__file__).resolve().parents[1] / "hermes_local" / "espaces" / "skills_registry.json"


def main() -> int:
    # Console Windows en cp1252 : forcer UTF-8 (comme cli.py) pour les caractères non-ASCII (✓, é, …)
    for _flux in (sys.stdout, sys.stderr):
        if hasattr(_flux, "reconfigure"):
            try:
                _flux.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registre", default=str(REGISTRE_DEFAUT),
                    help="registre JSON à signer (défaut : registre embarqué)")
    ap.add_argument("--sortie", default=None,
                    help="fichier de sortie (défaut : réécrit le registre en place)")
    args = ap.parse_args()

    from hermes_local.espaces.skills import generer_paire_cles, signer_registre_data

    chemin = Path(args.registre)
    if not chemin.exists():
        print(f"Registre introuvable : {chemin}", file=sys.stderr)
        return 2
    data = json.loads(chemin.read_text(encoding="utf-8"))

    cle_privee = os.environ.get("HERMES_SKILLS_PRIVATE_KEY", "").strip()
    generee = False
    if not cle_privee:
        paire = generer_paire_cles()
        cle_privee = paire["privee_hex"]
        generee = True

    data = signer_registre_data(data, cle_privee)

    sortie = Path(args.sortie) if args.sortie else chemin
    with open(sortie, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"✓ {len(data.get('skills', []))} entrée(s) signée(s) → {sortie}")
    print(f"Clé publique Ed25519 : {data['cle_publique']}")
    if generee:
        print("Clé privée Ed25519 (à stocker dans le secret CI HERMES_SKILLS_PRIVATE_KEY, "
              f"jamais dans le dépôt) : {cle_privee}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
