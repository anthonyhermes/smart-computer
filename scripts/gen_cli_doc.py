#!/usr/bin/env python3
"""Génère docs/CLI.md depuis le parser argparse de cli.py (build_parser).

Usage : .venv/Scripts/python.exe scripts/gen_cli_doc.py
Sortie : docs/CLI.md (liste des commandes + options de chacune).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from hermes_local.cli import build_parser  # noqa: E402


def walk(parser, prefix=""):
    """Retourne [(nom_complet, help, options)] pour le parser et ses sous-commandes."""
    out = []
    help_txt = (parser.description or parser.prog or "").strip()
    opts = []
    for action in parser._actions:
        if action.dest in ("help",):
            continue
        if action.__class__.__name__ == "_SubParsersAction":
            continue
        flags = ", ".join(action.option_strings) or action.dest
        opts.append(f"- `{flags}` : {action.help or ''}".rstrip())
    out.append((prefix or "(racine)", help_txt, opts))
    for action in parser._actions:
        if action.__class__.__name__ == "_SubParsersAction":
            for name, sub in action.choices.items():
                out.extend(walk(sub, f"{prefix} {name}".strip()))
    return out


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="Ne rien écrire : exit 1 si docs/CLI.md n'est pas à jour")
    args = ap.parse_args()
    parser = build_parser()
    entries = walk(parser)
    lines = [
        "# Référence CLI — générée automatiquement",
        "",
        "> Ne pas éditer à la main : régénérer avec `.venv/Scripts/python.exe scripts/gen_cli_doc.py`",
        "",
    ]
    for name, help_txt, opts in entries:
        lines.append(f"## `hermes {name}`")
        if help_txt:
            lines.append("")
            lines.append(help_txt)
        if opts:
            lines.append("")
            lines.extend(opts)
        lines.append("")
    contenu = "\n".join(lines)
    dest = ROOT / "docs" / "CLI.md"
    if args.check:
        actuel = dest.read_text(encoding="utf-8") if dest.exists() else ""
        if actuel != contenu:
            print(f"ECHEC: {dest} n'est pas à jour (regénérer: scripts/gen_cli_doc.py)")
            return 1
        print(f"OK: {dest} à jour ({len(entries)} commandes)")
        return 0
    dest.write_text(contenu, encoding="utf-8")
    print(f"OK -> {dest} ({len(entries)} commandes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
