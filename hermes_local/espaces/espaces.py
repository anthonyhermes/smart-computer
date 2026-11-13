"""
Structure des espaces pro et privé (Hermes Local).

`cli.py init` crée l'arborescence sous Config.BASE_DIR (~/.hermes_local) :

- `espace_pro/`   : `documents/<categorie>/` (catégories d'ingestion pro),
  `notes/`, `projets/`, `contacts/`
- `espace_prive/` : `<categorie>/` (catégories d'ingestion privée : fiscal,
  banque, paie, medical, administratif, finances, voyages, notes, autres),
  `notes/`, `taches/`, `idees/`, `vault/`, `finances/`, `habitudes/`,
  `journal/`, `veille/`
- communs         : `cache/`, `kb/vector_db/`, `logs/`, `memoire/`, `sessions/`,
  `scheduler/`, `skills/`, `backups/`, `inbox/`

`cli.py espaces` affiche l'arborescence avec le nombre de fichiers par dossier.

Les collections de la base de connaissances sont séparées par espace :
`hermes_kb_pro` et `hermes_kb_prive` (voir `collection_pour_espace`) ;
`ingestion.ingerer()` y route automatiquement les documents non sensibles.

Compatibilité : Python 3.12+
"""

from pathlib import Path
from typing import Dict, List

from hermes_local.core.config import Config

COLLECTION_PRO = "hermes_kb_pro"
COLLECTION_PRIVE = "hermes_kb_prive"


def collection_pour_espace(espace: str) -> str:
    """Collection KB associée à un espace : 'pro' -> hermes_kb_pro, sinon hermes_kb_prive."""
    return COLLECTION_PRO if espace == "pro" else COLLECTION_PRIVE


def _b(rel: str) -> Path:
    return Path(Config.BASE_DIR) / rel


def dossiers() -> Dict[str, List[Path]]:
    """Dossiers des espaces pro/privé (catégories = celles de l'ingestion) et communs."""
    from hermes_local.knowledge.ingestion import toutes_regles
    regles = toutes_regles()
    cats_pro = sorted({r["categorie"] for r in regles if r["espace"] == "pro"})
    cats_prive = sorted({r["categorie"] for r in regles if r["espace"] == "prive"})
    pro = [_b(f"espace_pro/documents/{c}") for c in cats_pro]
    pro += [_b("espace_pro/notes"), _b("espace_pro/projets"), _b("espace_pro/contacts")]
    prive = [_b(f"espace_prive/{c}") for c in cats_prive]
    prive += [_b(f"espace_prive/{d}") for d in (
        "notes", "taches", "idees", "vault", "finances", "habitudes", "journal", "veille")]
    commun = [_b(d) for d in (
        "cache", "kb/vector_db", "logs", "memoire", "sessions", "scheduler",
        "skills", "backups", "inbox")]
    return {"pro": pro, "prive": prive, "commun": commun}


def creer_structure(dry_run: bool = False) -> List[Path]:
    """
    Crée les dossiers manquants (idempotent).

    Retourne la liste des dossiers créés (ou à créer si dry_run=True).
    """
    crees: List[Path] = []
    for groupe in dossiers().values():
        for d in groupe:
            if not d.exists():
                if not dry_run:
                    d.mkdir(parents=True, exist_ok=True)
                crees.append(d)
    return crees


def arborescence() -> str:
    """Arborescence imprimable, avec le nombre de fichiers par dossier."""
    base = Path(Config.BASE_DIR)
    lignes = [str(base)]
    for groupe in ("pro", "prive", "commun"):
        lignes.append(f"[{groupe}]")
        for d in sorted(dossiers()[groupe], key=str):
            n = sum(1 for f in d.iterdir() if f.is_file()) if d.is_dir() else 0
            lignes.append(f"  {d.relative_to(base)}/  ({n} fichier(s))")
    return "\n".join(lignes)
