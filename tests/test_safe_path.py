"""Tests C183 — anti path-traversal : core/safe_path + garde-fous dans tri.py."""

import pytest

from hermes_local.core.config import Config
from hermes_local.core.safe_path import (
    PathTraversalError, assert_within, is_within, safe_join, sanitize_component,
)


def test_is_within_ok(tmp_path):
    root = tmp_path / "base"
    assert is_within(root, root / "a" / "b.txt")
    assert is_within(root, root)


def test_is_within_refuse_echappement(tmp_path):
    root = tmp_path / "base"
    assert not is_within(root, tmp_path / "dehors.txt")
    assert not is_within(root, root / ".." / "dehors.txt")
    assert not is_within(root, tmp_path)


def test_assert_within_leve_sur_traversal(tmp_path):
    root = tmp_path / "base"
    with pytest.raises(PathTraversalError):
        assert_within(root, root / ".." / ".." / "etc" / "passwd")
    p = assert_within(root, root / "sous" / "f.txt")
    assert str(p).endswith("f.txt")


def test_sanitize_component():
    assert sanitize_component("..") == "sans-nom"
    assert sanitize_component("a/b\\c:d") == "abcd"
    assert sanitize_component("rapport 2026.pdf") == "rapport 2026.pdf"


def test_safe_join_reste_dedans(tmp_path):
    root = tmp_path / "base"
    p = safe_join(root, "..", "..", "evil.txt")
    assert is_within(root, p)
    assert p.name == "evil.txt"


def test_chemin_cible_categorie_malveillante_reste_dedans(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri as tri_mod
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", tmp_path / "pro" / "documents")
    monkeypatch.setattr(Config, "PRIVE_DIR", tmp_path / "prive")
    monkeypatch.setattr(Config, "PRIVE_VERROUILLE_DIR", tmp_path / "prive" / "verrouille")
    c = tri_mod.Candidat(axe=tri_mod.AXE_THEME, espace="prive", categorie="../../..", cible="x", score=0.9)
    p = tri_mod.chemin_cible(c)
    assert is_within(tmp_path, p)
    # une catégorie avec séparateurs ne crée pas de sous-dossier implicite
    c2 = tri_mod.Candidat(axe=tri_mod.AXE_THEME, espace="pro", categorie="a/b\\c", cible="", score=0.9)
    p2 = tri_mod.chemin_cible(c2)
    assert is_within(tmp_path, p2)
    assert p2.parent == (tmp_path / "pro" / "documents").resolve() or str(p2.parent).endswith("documents")
