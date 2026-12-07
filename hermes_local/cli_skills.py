"""Commandes `skill` (pack/verify) — registre de skills signé Ed25519 (C10 P3, lot7c-skills-signes).

cli.py importe ces handlers : l'interface CLI reste identique.

    python cli.py skill verify [--registre PATH] [--strict] [--json]
    python cli.py skill pack [--registre PATH] [--sortie PATH|-]

La clé privée de signature est lue dans HERMES_SKILLS_PRIVATE_KEY (hex, secret CI) ;
`pack` en génère une à la volée sinon (affichée une seule fois, non stockée).
"""

import json
import os
import sys
from pathlib import Path


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _charger_json_ou_pack(chemin: Path):
    """Charge un registre JSON, ou extrait le registre embarqué d'un pack signé."""
    data = json.loads(chemin.read_text(encoding="utf-8"))
    if isinstance(data, dict) and data.get("format") == "hermes-skills-pack":
        return data, True
    return data, False


def cmd_skill_verify(args) -> int:
    """C10 P3 : vérifie le registre de skills (contrat + signatures Ed25519).

    --strict rejette les entrées non signées ; par défaut (mode legacy) elles
    sont tolérées et signalées (non_signe). Accepte aussi un pack signé
    (format hermes-skills-pack) : la signature globale est vérifiée puis le
    registre embarqué en mode strict.
    """
    from hermes_local.espaces.skills import verifier_pack, verifier_registre
    chemin = getattr(args, "registre", None)
    strict = getattr(args, "strict", False)
    if chemin:
        p = Path(chemin)
        if not p.exists():
            print(f"Registre introuvable : {p}", file=sys.stderr)
            return 2
        data, est_pack = _charger_json_ou_pack(p)
        if est_pack:
            res = verifier_pack(data)
        else:
            res = verifier_registre(p, strict=strict)
    else:
        res = verifier_registre(None, strict=strict)
    if getattr(args, "json", False):
        _print_json(res)
    else:
        if res.get("ok"):
            msg = f"✓ Registre valide : {res.get('skills', 0)} skill(s)"
            if res.get("pack"):
                msg += " (pack signé, signature globale OK)"
            if res.get("strict"):
                msg += " — mode strict : toutes les entrées sont signées"
            else:
                ns = len(res.get("non_signe", []))
                if ns:
                    msg += f" — {ns} entrée(s) non signée(s) tolérée(s) (mode legacy)"
            print(msg)
        else:
            erreurs = res.get("erreurs", {})
            print(f"✗ Registre invalide ({len(erreurs)} erreur(s))", file=sys.stderr)
            for sid, errs in erreurs.items():
                for e in (errs if isinstance(errs, list) else [errs]):
                    print(f"  - {sid}: {e}", file=sys.stderr)
    return 0 if res.get("ok") else 1


def cmd_skill_pack(args) -> int:
    """C10 P3 : empaquette le registre de skills en un pack signé (dépôt externe hermes-skills).

    Le pack (JSON) contient le registre dont chaque entrée est signée, la clé
    publique Ed25519 et une signature globale du pack. `--sortie -` écrit sur
    stdout. Clé privée : HERMES_SKILLS_PRIVATE_KEY, sinon paire générée à la volée.
    """
    from hermes_local.espaces.skills import fabriquer_pack, generer_paire_cles
    chemin = Path(getattr(args, "registre", None)
                  or (Path(__file__).parent / "espaces" / "skills_registry.json"))
    if not chemin.exists():
        print(f"Registre introuvable : {chemin}", file=sys.stderr)
        return 2
    data, est_pack = _charger_json_ou_pack(chemin)
    if est_pack:
        data = data.get("registre", {})  # re-pack d'un pack existant : on repart du registre
    cle_privee = os.environ.get("HERMES_SKILLS_PRIVATE_KEY", "").strip()
    generee = False
    if not cle_privee:
        cle_privee = generer_paire_cles()["privee_hex"]
        generee = True
    pack = fabriquer_pack(data, cle_privee)
    texte = json.dumps(pack, indent=2, ensure_ascii=False) + "\n"
    sortie = getattr(args, "sortie", "-") or "-"
    if sortie == "-":
        print(texte, end="")
    else:
        Path(sortie).write_text(texte, encoding="utf-8", newline="\n")
        print(f"✓ Pack signé écrit : {sortie} ({len(pack.get('registre', {}).get('skills', []))} skills)")
    print(f"Clé publique Ed25519 : {pack['cle_publique']}")
    if generee:
        print("⚠️  Paire générée à la volée : clé privée NON stockée — définissez "
              "HERMES_SKILLS_PRIVATE_KEY (secret CI) pour un pack reproductible.",
              file=sys.stderr)
    return 0
