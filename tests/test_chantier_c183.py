"""Chantier C183 — anti path-traversal : safe_path + garde-fous dans tri.py."""
import pytest
from pathlib import Path

from hermes_local.core.safe_path import (
    PathTraversalError, assert_within, is_within, safe_join, sanitize_component,
)


def test_is_within_ok(tmp_path):
    root = tmp_path / "base"
    assert is_within(root, root / "a" / "b.txt")
    assert is_within(root, root)  # la racine elle-même


def test_is_within_refuse_echappement(tmp_path):
    root = tmp_path / "base"
    assert not is_within(root, tmp_path / "dehors.txt")
    assert not is_within(root, root / ".." / "dehors.txt")
    assert not is_within(root, tmp_path)  # le parent n'est pas dedans


def test_assert_within_leve_sur_traversal(tmp_path):
    root = tmp_path / "base"
    with pytest.raises(PathTraversalError):
        assert_within(root, root / ".." / ".." / "etc" / "passwd")
    with pytest.raises(PathTraversalError):
        assert_within(root, "C:/Windows/System32" if Path("C:/").anchor else "/etc/passwd")
    # OK : retourne le chemin résolu
    p = assert_within(root, root / "sous" / "f.txt")
    assert p == (root / "sous" / "f.txt").resolve() or str(p).endswith("f.txt")


def test_sanitize_component():
    assert sanitize_component("..") == "sans-nom"
    assert sanitize_component("a/b\\c:d") == "abcd"
    assert sanitize_component("  ..  ") == "sans-nom"
    assert sanitize_component("rapport 2026.pdf") == "rapport 2026.pdf"


def test_safe_join_reste_dedans(tmp_path):
    root = tmp_path / "base"
    p = safe_join(root, "..", "..", "evil.txt")
    assert is_within(root, p)
    assert p.name == "evil.txt"  # '..' nettoyé en composant, pas en traversal


def test_chemin_categorie_ne_sort_pas(tmp_path):
    from hermes_local.knowledge.tri import _chemin_categorie
    base = tmp_path / "prive"
    # catégorie malveillante : doit rester sous base
    p = _chemin_categorie(base, "../../Windows/System32")
    assert is_within(base, p)
    p2 = _chemin_categorie(base, "Anthony/SUEZ/Daikin")
    assert is_within(base, p2)
    assert p2.name == "Daikin"


def test_chemin_cible_ne_sort_pas(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    from hermes_local.knowledge import tri as tri_mod
    monkeypatch.setattr(Config, "PRIVE_DIR", tmp_path / "prive")
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", tmp_path / "pro" / "documents")
    c = tri_mod.Candidat(axe=tri_mod.AXE_THEME, espace="perso", categorie="../../..", cible="x", score=0.9)
    p = tri_mod.chemin_cible(c)
    assert is_within(tmp_path, p)
