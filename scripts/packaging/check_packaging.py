#!/usr/bin/env python3
"""Vérification hors ligne du packaging (domaine futur `distribution`).

Usage : python3 scripts/packaging/check_packaging.py [dossier_dist]

Sans argument : construit un wheel temporaire (uv build) puis vérifie.
Avec un dossier : vérifie chaque *.whl qu'il contient.

Contrôles : métadonnées pyproject (name/version/licence), présence dans le
wheel de skills_registry.json et du schéma fiche_calcul (package-data), et
manifest SHA-256 imprimé (base du manifeste signé des releases, C17).
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

REQUIS_DANS_WHEEL = [
    "hermes_local/espaces/skills_registry.json",
    "hermes_local/core/fiche_calcul.schema.json",
]


def _lire_pyproject() -> dict:
    import tomllib
    with open(ROOT / "pyproject.toml", "rb") as f:
        return tomllib.load(f)


def _verifier_wheel(whl: Path) -> list:
    erreurs = []
    with zipfile.ZipFile(whl) as z:
        noms = z.namelist()
        for requis in REQUIS_DANS_WHEEL:
            if not any(n.endswith(requis) for n in noms):
                erreurs.append(f"{whl.name}: {requis} absent du wheel")
        with z.open(next(n for n in noms if n.endswith("skills_registry.json"))) as f:
            reg = json.load(f)
        if not reg.get("skills"):
            erreurs.append(f"{whl.name}: registre vide")
    return erreurs


def main() -> int:
    meta = _lire_pyproject()
    proj = meta["project"]
    assert proj["name"] == "hermes-local", proj["name"]
    assert proj["version"], "version manquante"
    assert proj.get("license"), "licence manquante"
    assert "hermes_local*" in meta["tool"]["setuptools"]["packages"]["find"]["include"]
    print(f"pyproject OK : {proj['name']} {proj['version']} (licence {proj['license']['text']})")

    dossier = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if dossier is None:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["uv", "build", "--wheel", "--out-dir", tmp], cwd=ROOT, check=True)
            dossier = Path(tmp)
            wheels = sorted(dossier.glob("*.whl"))
            erreurs = []
            for w in wheels:
                erreurs += _verifier_wheel(w)
                h = hashlib.sha256(w.read_bytes()).hexdigest()
                print(f"{w.name}  sha256:{h}")
            if erreurs:
                print("\n".join(erreurs), file=sys.stderr)
                return 1
            print(f"OK : {len(wheels)} wheel(s) valide(s) (registre + schéma présents)")
            return 0
    wheels = sorted(dossier.glob("*.whl"))
    if not wheels:
        print(f"aucun wheel dans {dossier}", file=sys.stderr)
        return 1
    erreurs = []
    for w in wheels:
        erreurs += _verifier_wheel(w)
        h = hashlib.sha256(w.read_bytes()).hexdigest()
        print(f"{w.name}  sha256:{h}")
    if erreurs:
        print("\n".join(erreurs), file=sys.stderr)
        return 1
    print(f"OK : {len(wheels)} wheel(s) valide(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
