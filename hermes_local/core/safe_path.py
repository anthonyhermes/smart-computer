"""Garde-fou anti path-traversal (piste C183).

Toute destination construite à partir d'un nom de fichier / d'une catégorie
provenant d'un document (potentiellement non fiable) doit être vérifiée avec
`assert_within` : le chemin résolu doit rester strictement sous la racine
autorisée (par défaut `Config.BASE_DIR`). Aucune écriture hors de cette
racine n'est possible via les chemins dérivés du tri.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, Union

PathLike = Union[str, Path]


class PathTraversalError(Exception):
    """Levée quand un chemin résolu sort de la racine autorisée."""


def _resolve(p: PathLike) -> Path:
    # strict=False : le chemin peut ne pas encore exister (destination de move)
    return Path(os.path.abspath(os.path.expanduser(str(p))))


def is_within(root: PathLike, path: PathLike) -> bool:
    """True si `path` résolu est `root` lui-même ou strictement dessous."""
    r = _resolve(root)
    p = _resolve(path)
    try:
        p.relative_to(r)
        return True
    except ValueError:
        return False


def assert_within(root: PathLike, path: PathLike, what: str = "chemin") -> Path:
    """Retourne `path` résolu si OK, sinon lève PathTraversalError."""
    p = _resolve(path)
    if not is_within(root, p):
        raise PathTraversalError(
            f"{what} interdit : {p} sort de la racine autorisée {_resolve(root)}"
        )
    return p


def resolve_within(root: PathLike, path: PathLike, what: str = "chemin") -> Path:
    """Alias de assert_within (résout + vérifie + retourne le Path)."""
    return assert_within(root, path, what)


def sanitize_component(name: str, default: str = "sans-nom") -> str:
    """Composant de nom sûr : retire séparateurs, '..', caractères de contrôle
    et Windows interdits. Jamais de sous-dossier implicite."""
    import re
    n = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "", str(name or "")).strip().strip(".")
    return n or default


def safe_join(root: PathLike, *parts: str, what: str = "chemin") -> Path:
    """join + sanitize de chaque part + vérification finale sous `root`."""
    root_r = _resolve(root)
    cleaned = [sanitize_component(p) for p in parts]
    candidate = root_r.joinpath(*cleaned)
    return assert_within(root_r, candidate, what)
