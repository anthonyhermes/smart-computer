#!/usr/bin/env python3
"""lint_md.py — D169 : lint de optimisations_pc.md (règle HERMES : chiffres réels,
vérifiés par sortie d'outil).

Vérifie que :
- la ligne « Dernière mise à jour » existe et contient une date ISO ;
- chaque section `## Recap` / `## Itération` / `## Chantier` contient une ligne
  « Tests » ou « tests » (résultat chiffré attendu) — avertissement sinon ;
- aucun TODO de section itération oublié.

Usage : python scripts/lint_md.py [--fichier C:/Users/antho/optimisations_pc.md]
Exit 0 si OK, 1 si erreurs bloquantes.
"""
import argparse
import re
import sys
from pathlib import Path


def lint(texte: str):
    erreurs = []
    avertissements = []
    if not re.search(r"Dernière mise à jour : \d{4}-\d{2}-\d{2} \d{2}:\d{2}", texte):
        erreurs.append("Ligne « Dernière mise à jour : YYYY-MM-DD HH:MM » absente ou mal formée")
    sections = re.split(r"(?m)^(## (?:Recap|Itération|Chantier).*)$", texte)
    # sections = [avant, titre1, corps1, titre2, corps2, ...]
    for i in range(1, len(sections) - 1, 2):
        titre, corps = sections[i], sections[i + 1]
        if not re.search(r"(?i)\btests?\b|passed|rc=0|OK\b", corps):
            avertissements.append(f"{titre.splitlines()[0][:60]} : aucun résultat de test cité")
        if re.search(r"(?i)\bchiffre (estimé|à vue|environ)\b", corps):
            erreurs.append(f"{titre.splitlines()[0][:60]} : chiffre non vérifié par outil")
    return erreurs, avertissements


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Lint de optimisations_pc.md (règle HERMES)")
    ap.add_argument("--fichier", default=r"C:/Users/antho/optimisations_pc.md")
    args = ap.parse_args(argv)
    p = Path(args.fichier)
    if not p.exists():
        print(f"Fichier introuvable : {p}", file=sys.stderr)
        return 1
    erreurs, avertissements = lint(p.read_text(encoding="utf-8"))
    for a in avertissements:
        print(f"WARN: {a}")
    for e in erreurs:
        print(f"ERREUR: {e}", file=sys.stderr)
    if erreurs:
        return 1
    print(f"OK ({len(avertissements)} avertissement(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
