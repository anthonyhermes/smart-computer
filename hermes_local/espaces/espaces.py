"""
Structure des espaces pro et priv\u00e9 (Hermes Local).

`cli.py init` cr\u00e9e l'arborescence sous Config.BASE_DIR (~/.hermes_local) :

- section TRI d\u00e9di\u00e9e :
  - `tri/input/`          : entr\u00e9e unique du tri (`cli.py ingest`)
  - destinations          : `espace_pro/documents/<categorie>/`,
    `espace_prive/<categorie>/` et, pour les cat\u00e9gories sensibles (fiscal,
    banque, paie, m\u00e9dical), `espace_prive/verrouille/<categorie>/` \u2014 dossier
    verrouill\u00e9 (chmod 700) mais fichiers EN CLAIR et accessibles (index\u00e9s dans
    la KB priv\u00e9e) : le verrouillage porte sur le dossier, pas sur chaque document
- `espace_pro/`   : `documents/<categorie>/` (cat\u00e9gories d'ingestion pro),
  `notes/`, `projets/`, `contacts/`
- `espace_prive/` : `<categorie>/`, `verrouille/<categorie>/` (sensibles),
  `notes/`, `taches/`, `idees/`, `vault/`, `finances/`, `habitudes/`,
  `journal/`, `veille/`
- communs         : `cache/`, `kb/vector_db/`, `logs/`, `memoire/`, `sessions/`,
  `scheduler/`, `skills/`, `backups/`, `scan/`

`cli.py espaces` affiche l'arborescence avec le nombre de fichiers par dossier ;
les destinations du tri contenant des fichiers triés et ingérés y sont mises en
avant en vert (quand la couleur est active : terminal, sauf NO_COLOR).

Les collections de la base de connaissances sont s\u00e9par\u00e9es par espace :
`hermes_kb_pro` et `hermes_kb_prive` (voir `collection_pour_espace`) ;
`ingestion.ingerer()` y route automatiquement les documents tri\u00e9s.

Compatibilit\u00e9 : Python 3.12+
"""

import logging
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

COLLECTION_PRO = "hermes_kb_pro"
COLLECTION_PRIVE = "hermes_kb_prive"

_VERT = "\033[32m"
_RESET = "\033[0m"


def couleur_active(couleur: Optional[bool] = None) -> bool:
    """Couleur ANSI active : `couleur=True/False` explicite, sinon auto —
    terminal interactif, sauf NO_COLOR ou TERM=dumb."""
    if couleur is not None:
        return bool(couleur)
    if os.environ.get("NO_COLOR") or os.environ.get("TERM") == "dumb":
        return False
    try:
        return sys.stdout.isatty()
    except Exception:
        return False


def collection_pour_espace(espace: str) -> str:
    """Collection KB associ\u00e9e \u00e0 un espace : 'pro' -> hermes_kb_pro, sinon hermes_kb_prive."""
    return COLLECTION_PRO if espace == "pro" else COLLECTION_PRIVE


def _b(rel: str) -> Path:
    return Path(Config.BASE_DIR) / rel


def verrouiller_dossier(dossier: Path) -> None:
    """Verrouille un dossier au propri\u00e9taire : chmod 700 (POSIX) ou icacls
    (Windows 11, o\u00f9 chmod est sans effet r\u00e9el). Best effort. Les fichiers
    \u00e0 l'int\u00e9rieur restent en clair (mode "dossier" historique)."""
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        import subprocess
        try:
            subprocess.run(
                ["icacls", str(dossier), "/inheritance:r", "/grant:r",
                 f"{os.environ.get('USERNAME', 'user')}:(OI)(CI)(R,W)"],
                capture_output=True, check=False)
        except OSError:
            logger.info("icacls indisponible sur %s", dossier)
        return
    try:
        os.chmod(dossier, 0o700)
    except OSError:
        logger.info("chmod 700 impossible sur %s (plateforme limit\u00e9e)", dossier)


def categories_sensibles() -> List[str]:
    """Cat\u00e9gories priv\u00e9es marqu\u00e9es sensibles par les r\u00e8gles actives."""
    from hermes_local.knowledge.ingestion import toutes_regles
    return sorted({r["categorie"] for r in toutes_regles()
                   if r["espace"] == "prive" and r.get("sensible")})


def dossiers() -> Dict[str, List[Path]]:
    """Dossiers de la section tri (input + destinations) et des espaces pro/priv\u00e9 + communs."""
    from hermes_local.knowledge.ingestion import toutes_regles
    regles = toutes_regles()
    cats_pro = sorted({r["categorie"] for r in regles if r["espace"] == "pro"})
    cats_prive = sorted({r["categorie"] for r in regles if r["espace"] == "prive" and not r.get("sensible")})
    cats_sensibles = categories_sensibles()

    tri = [_b("tri/input"), _b("tri/attente/validation")]
    tri += [_b(f"espace_pro/documents/{c}") for c in cats_pro]
    tri += [_b(f"espace_prive/{c}") for c in cats_prive]
    tri += [_b(f"espace_prive/verrouille/{c}") for c in cats_sensibles]

    pro = [_b("espace_pro/notes"), _b("espace_pro/projets"), _b("espace_pro/contacts")]
    prive = [_b(f"espace_prive/{d}") for d in (
        "notes", "taches", "idees", "vault", "finances", "habitudes", "journal", "veille")]
    commun = [_b(d) for d in (
        "cache", "kb/vector_db", "logs", "memoire", "sessions", "scheduler",
        "skills", "backups", "scan")]
    return {"tri": tri, "pro": pro, "prive": prive, "commun": commun}


def migrer_inbox_legacy() -> int:
    """D\u00e9place les fichiers de l'ancienne inbox (~/.hermes_local/inbox) vers
    tri/input/ si elle existe encore. Retourne le nombre de fichiers migr\u00e9s."""
    legacy = Path(getattr(Config, "LEGACY_INGEST_DIR", Config.BASE_DIR / "inbox"))
    cible = Path(Config.INGEST_DIR)
    if not legacy.is_dir() or legacy.resolve() == cible.resolve():
        return 0
    n = 0
    for f in sorted(legacy.iterdir()):
        if f.is_file() and not f.name.startswith("."):
            cible.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), str(cible / f.name))
            n += 1
    if n:
        logger.info("Ancienne inbox migr\u00e9e : %d fichier(s) -> %s", n, cible)
    try:
        legacy.rmdir()  # vide apr\u00e8s migration
    except OSError:
        pass
    return n


def creer_structure(dry_run: bool = False) -> List[Path]:
    """
    Cr\u00e9e les dossiers manquants (idempotent), verrouille les dossiers sensibles
    (espace_prive/verrouille/*) et migre l'ancienne inbox vers tri/input/.

    Retourne la liste des dossiers cr\u00e9s (ou \u00e0 cr\u00e9er si dry_run=True).
    """
    crees: List[Path] = []
    vus = set()
    for groupe in dossiers().values():
        for d in groupe:
            if d in vus:
                continue
            vus.add(d)
            if not d.exists():
                if not dry_run:
                    d.mkdir(parents=True, exist_ok=True)
                crees.append(d)
    if not dry_run:
        verrouiller_dossier(_b("espace_prive/verrouille"))
        for c in categories_sensibles():
            verrouiller_dossier(_b(f"espace_prive/verrouille/{c}"))
        verrouiller_dossier(_b("tri/attente/validation"))
        migrer_inbox_legacy()
    return crees


def arborescence(couleur: Optional[bool] = None) -> str:
    """Arborescence imprimable, avec le nombre de fichiers par dossier.

    Les destinations du tri contenant au moins un fichier (fichiers triés et
    ingérés) sont mises en avant en vert quand la couleur est active
    (terminal interactif par défaut, `couleur=True/False` pour forcer,
    NO_COLOR pour désactiver).
    """
    base = Path(Config.BASE_DIR)
    lignes = [str(base)]
    vert = couleur_active(couleur)

    def _compte(d: Path) -> int:
        return sum(1 for f in d.iterdir() if f.is_file()) if d.is_dir() else 0

    def _en_vert(texte: str) -> str:
        return f"{_VERT}{texte}{_RESET}" if vert else texte

    # Section tri d\u00e9di\u00e9e en t\u00eate : entr\u00e9e unique + destinations
    lignes.append("[tri]  (entr\u00e9e unique -> tri auto : cli.py ingest ; tri strict : cli.py tri)")
    input_dir = _b("tri/input")
    lignes.append(f"  {input_dir.relative_to(base)}/  ({_compte(input_dir)} fichier(s) en attente)")
    attente_dir = _b("tri/attente/validation")
    lignes.append(f"  {attente_dir.relative_to(base)}/  ({_compte(attente_dir)} \u00e0 valider)  \U0001f512")
    from hermes_local.knowledge.ingestion import toutes_regles
    regles = toutes_regles()
    cats_pro = sorted({r["categorie"] for r in regles if r["espace"] == "pro"})
    cats_prive = sorted({r["categorie"] for r in regles if r["espace"] == "prive" and not r.get("sensible")})
    cats_sens = categories_sensibles()
    if cats_pro:
        lignes.append(f"  -> pro   : espace_pro/documents/<{', '.join(cats_pro)}>")
    if cats_prive:
        lignes.append(f"  -> priv\u00e9 : espace_prive/<{', '.join(cats_prive)}>")
    if cats_sens:
        lignes.append(f"  -> verrouill\u00e9 \U0001f512 : espace_prive/verrouille/<{', '.join(cats_sens)}>  (dossier verrouill\u00e9 700, fichiers en clair)")

    for groupe in ("tri", "pro", "prive", "commun"):
        lignes.append(f"[{groupe}]")
        for d in sorted(dossiers()[groupe], key=str):
            if groupe == "tri" and d in (input_dir, attente_dir):
                continue  # d\u00e9j\u00e0 affich\u00e9 en t\u00eate de section
            marque = "  \U0001f512" if ("verrouille" in d.parts or d == _b("tri/attente/validation")) else ""
            n = _compte(d)
            ligne = f"  {d.relative_to(base)}/  ({n} fichier(s)){marque}"
            if groupe == "tri" and n > 0:
                ligne = _en_vert(ligne)
            lignes.append(ligne)
    if vert:
        lignes.append(f"{_VERT}vert{_RESET} = destination du tri avec fichiers triés et ingérés")
    return "\n".join(lignes)
