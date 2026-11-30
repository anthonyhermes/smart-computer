"""Tests itération 6 : status enrichi (cache), kb ask --hybride, pyproject valide."""
import tomllib
from pathlib import Path


def test_status_inclut_cache(tmp_path, monkeypatch):
    import hermes_local.core.ia_local as ia
    monkeypatch.setattr(ia.IAConfig, "CACHE_DIR", tmp_path / "cache")
    monkeypatch.setattr(ia.IAConfig, "CACHE_DB", tmp_path / "cache" / "ia_cache.db")
    # get_status peut appeler Ollama : on neutralise (monkeypatch = restaure)
    monkeypatch.setattr(ia.ia_manager, "get_status", lambda: {"ollama": "indisponible"})
    from hermes_local.cli import cmd_status

    class A:  # args bidon
        pass

    import io, json
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = cmd_status(A())
    assert rc == 0
    data = json.loads(buf.getvalue())
    assert "cache" in data and "taille_mo" in data["cache"] and "total" in data["cache"]


def test_kb_ask_hybride_parser():
    from hermes_local.cli import build_parser
    p = build_parser()
    a = p.parse_args(["kb", "ask", "question ?", "--hybride", "--alpha", "0.5"])
    assert a.hybride is True and a.alpha == 0.5


def test_pyproject_valide():
    root = Path(__file__).resolve().parents[1]
    data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["name"] == "hermes-local"
    assert data["project"]["requires-python"] == ">=3.12"
    assert "hermes_local.cli:main" in data["project"]["scripts"].values()
