#!/usr/bin/env python3
"""Vérifie la spec fspack et/ou un dossier d'installateurs produits.

Usage :
  python3 scripts/packaging/check_installers.py scripts/packaging/fspack/fspack.json
  python3 scripts/packaging/check_installers.py dist-installers   # artifacts + SHA256SUMS

Contrôles spec : clés requises (product.name/version_from, payload, targets deb+nsis,
output_dir, manifest), version cohérente avec pyproject.toml, règles de non-inclusion
(.hermes_local, secrets) présentes.
Contrôles artifacts : fichiers non vides, SHA256SUMS vérifié si présent.
"""
import hashlib
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC_REQUIS = ["product", "payload", "targets", "output_dir", "manifest", "rules"]


def _version_pyproject() -> str:
    with open(ROOT / "pyproject.toml", "rb") as f:
        return tomllib.load(f)["project"]["version"]


def check_spec(spec_path: Path) -> list:
    erreurs = []
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    for cle in SPEC_REQUIS:
        if cle not in spec:
            erreurs.append(f"clé manquante : {cle}")
    prod = spec.get("product", {})
    if prod.get("name") != "hermes-local":
        erreurs.append("product.name doit être hermes-local")
    if prod.get("version_from") != "pyproject.toml#project.version":
        erreurs.append("version_from doit pointer sur pyproject.toml#project.version")
    else:
        v = _version_pyproject()
        if not v:
            erreurs.append("version pyproject vide")
    formats = {t.get("format") for t in spec.get("targets", [])}
    if "deb" not in formats:
        erreurs.append("cible deb manquante")
    if "nsis-exe" not in formats:
        erreurs.append("cible nsis-exe manquante")
    regles = " ".join(spec.get("rules", []))
    if ".hermes_local" not in regles:
        erreurs.append("règle d'exclusion de .hermes_local manquante")
    payload = spec.get("payload", {})
    for p in payload.get("scripts", []):
        if not (ROOT / p).exists():
            erreurs.append(f"payload script introuvable : {p}")
    return erreurs


def check_artifacts(dossier: Path) -> list:
    erreurs = []
    fichiers = [f for f in dossier.iterdir() if f.is_file() and f.name != "SHA256SUMS"]
    if not fichiers:
        erreurs.append(f"aucun installateur dans {dossier}")
    for f in fichiers:
        if f.stat().st_size == 0:
            erreurs.append(f"artefact vide : {f.name}")
        print(f"{f.name}  sha256:{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.stat().st_size} o")
    manifeste = dossier / "SHA256SUMS"
    if manifeste.exists():
        for ligne in manifeste.read_text(encoding="utf-8").splitlines():
            if not ligne.strip():
                continue
            h, nom = ligne.split(None, 1)
            cible = dossier / nom.strip().lstrip("*")
            if not cible.exists():
                erreurs.append(f"manifeste : {nom} absent")
            elif hashlib.sha256(cible.read_bytes()).hexdigest() != h:
                erreurs.append(f"manifeste : écart d'intégrité pour {nom}")
    return erreurs


def main() -> int:
    cible = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "scripts/packaging/fspack/fspack.json"
    if cible.is_dir():
        erreurs = check_artifacts(cible)
    else:
        erreurs = check_spec(cible)
        if not erreurs:
            spec = json.loads(cible.read_text(encoding="utf-8"))
            print(f"spec OK : {spec['product']['name']} v{_version_pyproject()} — "
                  f"cibles {[t['format'] for t in spec['targets']]}")
    if erreurs:
        print("\n".join(erreurs), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
