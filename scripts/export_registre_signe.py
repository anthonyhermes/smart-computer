#!/usr/bin/env python3
"""Exporte le registre de skills signé (Ed25519) vers le dépôt externe hermes-skills (C10 P3, lot8f).

Usage :
    python scripts/export_registre_signe.py [--registre P] [--cible DIR]
        Exporte localement dans DIR (défaut : ./hermes-skills-export) :
          - skills/<id>.json : manifeste de chaque skill + champ "signature" (Ed25519)
          - registre.json    : registre global signé (signature globale + cle_publique)
          - SHA256SUMS       : empreintes SHA-256 de tous les fichiers (sha256sum -c)
          - README.md        : mode d'emploi du dépôt (généré, avec la clé publique)

    HERMES_SKILLS_PRIVATE_KEY=<hex 64 caractères> python scripts/export_registre_signe.py ...
        Signe avec la clé privée du secret CI. Sans cette variable, une paire Ed25519
        est générée à la volée : la clé publique est publiée dans registre.json/README.md,
        la clé privée est affichée UNE SEULE FOIS sur stderr (à stocker dans le secret CI,
        JAMAIS dans le dépôt).

    HERMES_SKILLS_REPO=https://github.com/anthonyhermes/hermes-skills.git \
        python scripts/export_registre_signe.py --cible hermes-skills
        Si HERMES_SKILLS_REPO est renseigné (URL du dépôt hermes-skills), le répertoire
        cible est cloné depuis ce dépôt (s'il ne l'est pas déjà), les fichiers exportés y
        sont commités puis poussés (git push). Sinon, export local seul.

Principe : chaque entrée du registre reçoit un champ "signature" (hex) calculé par
hermes_local.espaces.skills.signer_manifest sur son JSON canonique (sort_keys=True) sans
ce champ ; registre.json reçoit en plus une signature GLOBALE Ed25519 (champ "signature"
du registre, vérifiable avec verifier_signature) et la "cle_publique" (hex, 32 octets).
L'export est déterministe (pas d'horodatage) : mêmes registre + clé => mêmes SHA256SUMS.

Vérification côté client (dépôt cloné) :
    sha256sum -c SHA256SUMS
    python cli.py skill verify --registre registre.json --strict

Compatibilité : Python 3.12+
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

REGISTRE_DEFAUT = Path(__file__).resolve().parents[1] / "hermes_local" / "espaces" / "skills_registry.json"
CIBLE_DEFAUT = "hermes-skills-export"
FORMAT_REGISTRE = "hermes-skills-registre"
# id de skill = nom de fichier : uniquement des caractères sûrs pour un path
_REGEX_ID = re.compile(r"^[A-Za-z0-9_-]+$")

README_MODELE = """# hermes-skills — skills signés Ed25519 pour Hermes Local (C10)

Dépôt **privé** des manifests de skills signés (Ed25519) d'Hermes Local.
Généré par `scripts/export_registre_signe.py` depuis `hermes_local/espaces/skills_registry.json`.

- Clé publique Ed25519 (hex) : `{cle_publique}`
- Skills : {nb_skills} — registre version {version}
- Signature globale du registre : champ `signature` de `registre.json`

## Structure

- `registre.json` : registre complet, chaque entrée signée + signature globale Ed25519 + `cle_publique`.
- `skills/<id>.json` : manifeste d'un skill + son champ `signature` (JSON canonique signé, `sort_keys=True`, hors `signature`).
- `SHA256SUMS` : empreintes SHA-256 de tous les fichiers du dépôt.
- `README.md` : ce fichier.

## Vérification côté client

```sh
sha256sum -c SHA256SUMS                                          # intégrité des fichiers
python cli.py skill verify --registre registre.json --strict     # signatures Ed25519
```

`skill verify --strict` vérifie la signature globale du registre puis chaque entrée
(aucun skill non signé n'est accepté depuis ce dépôt). Voir ADR-0010
(`docs/adr/0010-depot-skills.md` du dépôt smart-computer) pour la gestion des clés
(secret CI `HERMES_SKILLS_PRIVATE_KEY`, rotation).

⚠️ La clé privée ne figure JAMAIS dans ce dépôt. Ne commitez aucun secret ici.
"""


def charger_cle_privee(env: Optional[Dict[str, str]] = None) -> Tuple[str, bool]:
    """Retourne (cle_privee_hex, generee) : lue dans HERMES_SKILLS_PRIVATE_KEY ou générée."""
    from hermes_local.espaces.skills import generer_paire_cles
    env = os.environ if env is None else env
    cle = env.get("HERMES_SKILLS_PRIVATE_KEY", "").strip()
    if cle:
        return cle, False
    return generer_paire_cles()["privee_hex"], True


def construire_registre_signe(data: Dict[str, Any], cle_privee: str) -> Dict[str, Any]:
    """Signe chaque entrée du registre (API publique de espaces.skills) + signature globale.

    Le registre retourné porte "cle_publique" (hex), une "signature" par entrée et une
    "signature" globale couvrant tout le registre (hors champ "signature"), vérifiable
    avec verifier_signature(registre, registre["signature"], registre["cle_publique"]).
    """
    from hermes_local.espaces.skills import cle_publique_hex, signer_manifest, signer_registre_data
    registre = signer_registre_data(data, cle_privee)
    registre["format"] = FORMAT_REGISTRE
    registre["cle_publique"] = cle_publique_hex(cle_privee)
    registre["signature"] = signer_manifest(registre, cle_privee)
    return registre


def _verifier_ids(registre: Dict[str, Any]) -> List[str]:
    """Vérifie que chaque id de skill est un nom de fichier sûr et unique."""
    vus = set()
    incorrects = []
    for e in registre.get("skills", []):
        sid = e.get("id", "")
        if not isinstance(sid, str) or not _REGEX_ID.match(sid):
            incorrects.append(repr(sid))
        elif sid in vus:
            incorrects.append(f"{sid} (doublon)")
        vus.add(sid)
    return incorrects


def _ecrire_json(chemin: Path, data: Any) -> None:
    """Écrit un JSON indenté en UTF-8 avec fins de ligne LF (reproductible)."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def _sha256(chemin: Path) -> str:
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def exporter_registre(data: Dict[str, Any], cle_privee: str, cible: Path) -> Dict[str, Any]:
    """Exporte le registre signé dans `cible` : skills/<id>.json, registre.json, SHA256SUMS, README.md.

    Retourne un résumé {"skills": n, "cle_publique": hex, "cible": str, "fichiers": [...]}.
    """
    registre = construire_registre_signe(data, cle_privee)
    incorrects = _verifier_ids(registre)
    if incorrects:
        raise ValueError(f"id de skill non utilisable comme nom de fichier : {incorrects}")

    cible = Path(cible)
    dossier_skills = cible / "skills"
    dossier_skills.mkdir(parents=True, exist_ok=True)
    # nettoyage des anciens manifests (export reproductible)
    for ancien in dossier_skills.glob("*.json"):
        ancien.unlink()

    fichiers: List[Path] = []
    for e in registre["skills"]:
        p = dossier_skills / f"{e['id']}.json"
        _ecrire_json(p, e)
        fichiers.append(p)

    registre_path = cible / "registre.json"
    _ecrire_json(registre_path, registre)
    fichiers.append(registre_path)

    readme = README_MODELE.format(
        cle_publique=registre["cle_publique"],
        nb_skills=len(registre["skills"]),
        version=registre.get("version", "?"),
    )
    readme_path = cible / "README.md"
    with open(readme_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)
    fichiers.append(readme_path)

    # SHA256SUMS : chemins relatifs au dépôt, triés, séparateur deux espaces (sha256sum -c)
    lignes = [f"{_sha256(p)}  ./{p.relative_to(cible).as_posix()}" for p in sorted(fichiers)]
    sums_path = cible / "SHA256SUMS"
    with open(sums_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lignes) + "\n")

    return {
        "skills": len(registre["skills"]),
        "cle_publique": registre["cle_publique"],
        "cible": str(cible),
        "fichiers": [str(p) for p in fichiers] + [str(sums_path)],
    }


def _git(cible: Path, *args: str) -> subprocess.CompletedProcess:
    """Exécute une commande git dans `cible` et retourne le résultat (check=False)."""
    return subprocess.run(["git", "-C", str(cible), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def preparer_depot(cible: Path, repo_url: str, branche: str = "main") -> bool:
    """Prépare `cible` comme clone à jour du dépôt hermes-skills (AVANT l'export).

    Clone le dépôt si `cible` n'est pas encore un dépôt git, sinon fetch + reset --hard
    sur origin/<branche>. Retourne True si un clone a eu lieu. Lève ValueError si le
    clone est impossible (répertoire non vide non git) ou RuntimeError si git échoue.
    """
    cible = Path(cible)
    if not (cible / ".git").exists():
        if cible.exists() and any(cible.iterdir()):
            raise ValueError(f"{cible} existe et n'est pas vide ni un dépôt git — clone impossible")
        r = subprocess.run(["git", "clone", repo_url, str(cible)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            raise RuntimeError(f"git clone {repo_url} a échoué : {r.stderr.strip()}")
        clone = True
    else:
        clone = False
        r = _git(cible, "remote", "set-url", "origin", repo_url)
        if r.returncode != 0:
            _git(cible, "remote", "add", "origin", repo_url)
        r = _git(cible, "fetch", "origin", branche)
        if r.returncode != 0:
            raise RuntimeError(f"git fetch a échoué : {r.stderr.strip()}")
    # branche locale alignée sur origin/<branche> (clone récent ou dépôt existant)
    r = _git(cible, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{branche}")
    if r.returncode == 0:
        r = _git(cible, "checkout", "-B", branche, f"origin/{branche}")
        if r.returncode != 0:
            raise RuntimeError(f"git checkout -B {branche} origin/{branche} a échoué : {r.stderr.strip()}")
    else:  # dépôt distant encore vide : branche locale orpheline
        _git(cible, "checkout", "-B", branche)
    return clone


def commiter_pousser(cible: Path, branche: str = "main") -> Optional[str]:
    """Commit l'export présent dans `cible` et pousse vers origin (git push).

    Retourne le hash court du commit créé, ou None si aucun changement à commiter
    (le push reste tenté, no-op côté distant). Lève RuntimeError si git échoue.
    """
    cible = Path(cible)
    # identité git locale si absente (CI)
    if not _git(cible, "config", "user.name").stdout.strip():
        _git(cible, "config", "user.name", "hermes-local")
    if not _git(cible, "config", "user.email").stdout.strip():
        _git(cible, "config", "user.email", "hermes-local@localhost")
    r = _git(cible, "add", "-A")
    if r.returncode != 0:
        raise RuntimeError(f"git add a échoué : {r.stderr.strip()}")
    r = _git(cible, "diff", "--cached", "--quiet")
    commit = None
    if r.returncode != 0:  # des changements sont en attente
        msg = "chore(skills): export du registre signé Ed25519 (hermes-skills)"
        r = _git(cible, "commit", "-m", msg)
        if r.returncode != 0:
            raise RuntimeError(f"git commit a échoué : {r.stderr.strip()}")
        commit = _git(cible, "rev-parse", "--short", "HEAD").stdout.strip() or None
    r = _git(cible, "push", "origin", f"HEAD:{branche}")
    if r.returncode != 0:
        raise RuntimeError(f"git push a échoué : {r.stderr.strip()}")
    return commit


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
                    help="registre JSON source (défaut : registre embarqué)")
    ap.add_argument("--cible", default=CIBLE_DEFAUT,
                    help=f"répertoire d'export / clone du dépôt (défaut : ./{CIBLE_DEFAUT})")
    ap.add_argument("--repo", default=None,
                    help="URL du dépôt hermes-skills à pousser (défaut : $HERMES_SKILLS_REPO ; "
                         "si ni l'un ni l'autre n'est renseigné, export local seul)")
    ap.add_argument("--branche", default="main", help="branche distante du dépôt (défaut : main)")
    args = ap.parse_args()

    from hermes_local.espaces.skills import cle_publique_hex

    chemin = Path(args.registre)
    if not chemin.exists():
        print(f"Registre introuvable : {chemin}", file=sys.stderr)
        return 2
    data = json.loads(chemin.read_text(encoding="utf-8"))

    cle_privee, generee = charger_cle_privee()
    cle_publique = cle_publique_hex(cle_privee)

    repo_url = args.repo or os.environ.get("HERMES_SKILLS_REPO", "").strip()
    cible = Path(args.cible)
    clone = False
    if repo_url:
        # clone/mise à jour du dépôt AVANT l'export : on exporte dans le clone, puis on commit
        try:
            clone = preparer_depot(cible, repo_url, branche=args.branche)
        except (RuntimeError, ValueError) as exc:
            print(f"✗ Préparation du dépôt {repo_url} impossible : {exc}", file=sys.stderr)
            return 3

    try:
        resume = exporter_registre(data, cle_privee, cible)
    except ValueError as exc:
        print(f"Export refusé : {exc}", file=sys.stderr)
        return 2

    print(f"✓ {resume['skills']} skill(s) exporté(s) → {cible} "
          f"(skills/<id>.json, registre.json, SHA256SUMS, README.md)")
    print(f"Clé publique Ed25519 : {cle_publique}")
    if generee:
        print("Clé privée Ed25519 (à stocker dans le secret CI HERMES_SKILLS_PRIVATE_KEY, "
              f"jamais dans le dépôt) : {cle_privee}", file=sys.stderr)

    if repo_url:
        try:
            commit = commiter_pousser(cible, branche=args.branche)
        except RuntimeError as exc:
            print(f"✗ Push vers {repo_url} impossible : {exc}", file=sys.stderr)
            return 3
        action = "cloné + exporté + poussé" if clone else "exporté + poussé"
        detail = f", commit {commit}" if commit else ", aucun changement"
        print(f"✓ Dépôt {repo_url} {action} (branche {args.branche}{detail})")
    else:
        print("HERMES_SKILLS_REPO non renseigné : export local seul (pas de push).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
