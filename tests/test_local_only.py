"""Tests du garde-fou local-only (HERMES_LOCAL_ONLY=1) et du mode --sensible."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import fake_embed  # noqa: F401
from hermes_local.core.config import Config
from hermes_local.core.ia_local import IAConfig, MistralAPIClient, ia_manager

ROOT = Path(__file__).resolve().parent.parent


def test_mistral_bloquee_par_local_only(monkeypatch):
    """Même avec une clé valide, LOCAL_ONLY rend l'API externe indisponible."""
    monkeypatch.setattr(IAConfig, "LOCAL_ONLY", True)
    assert MistralAPIClient(api_key="cle-de-test").is_available() is False


def test_mistral_disponible_hors_local_only(monkeypatch):
    monkeypatch.setattr(IAConfig, "LOCAL_ONLY", False)
    assert MistralAPIClient(api_key="cle-de-test").is_available() is True


def test_env_hermes_local_only_charge(monkeypatch):
    monkeypatch.setenv("HERMES_LOCAL_ONLY", "1")
    IAConfig.load_from_env()
    assert IAConfig.LOCAL_ONLY is True
    monkeypatch.setattr(IAConfig, "LOCAL_ONLY", False)  # restore pour les autres tests


def test_chat_ne_fuit_pas_sur_api_externe_en_local_only(monkeypatch):
    """Ollama arrêté + clé Mistral définie + LOCAL_ONLY=1 -> aucun appel externe, réponse None."""
    monkeypatch.setattr(IAConfig, "LOCAL_ONLY", True)
    monkeypatch.setattr(ia_manager.ollama, "is_available", lambda: False)
    ia_manager.mistral.api_key = "cle-de-test"
    try:
        reponse, source = ia_manager.chat(
            [{"role": "user", "content": "donnée fiscale secrète"}], use_cache=False)
        assert reponse is None
        assert source == "unavailable"
        assert ia_manager.get_status()["local_only"] is True
        assert ia_manager.get_status()["mistral"]["available"] is False
    finally:
        ia_manager.mistral.api_key = None
        monkeypatch.setattr(IAConfig, "LOCAL_ONLY", False)


def test_web_refuse_le_reseau_en_local_only(monkeypatch):
    import hermes_local.interfaces.web as web
    monkeypatch.setattr(Config, "LOCAL_ONLY", True)
    with pytest.raises(ValueError, match="local-only"):
        web.fetch_url("https://www.impots.gouv.fr")
    with pytest.raises(ValueError, match="local-only"):
        web.search_web("cerfa 2042")
    with pytest.raises(ValueError, match="local-only"):
        web.summarize_url("https://exemple.fr", local_only=False)


def test_veille_refuse_le_reseau_en_local_only(monkeypatch):
    import hermes_local.espaces.veille as veille
    monkeypatch.setattr(Config, "LOCAL_ONLY", True)
    with pytest.raises(ValueError, match="local-only"):
        veille.fetch_flux("https://exemple.fr/feed.xml")


def _run_cli(*args, tmp_path, extra_env=None):
    env = dict(os.environ)
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    env.pop("HERMES_LOCAL_ONLY", None)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120
    )


def test_cli_chat_sensible_ne_persiste_rien(tmp_path):
    """chat --sensible : pas de session persistée, et avec HERMES_LOCAL_ONLY=1
    aucune fuite possible même si une clé API était présente."""
    r = _run_cli("chat", "--sensible", "ma déclaration fiscale secrète",
                 tmp_path=tmp_path, extra_env={"MISTRAL_API_KEY": "cle-test",
                                               "HERMES_LOCAL_ONLY": "1"})
    assert r.returncode == 1  # Ollama absent + local-only -> échec propre, pas d'appel externe
    assert "mode sensible" in r.stderr
    sessions_dir = tmp_path / "base" / "sessions"
    assert not sessions_dir.exists() or list(sessions_dir.glob("*.json")) == []


def test_cli_kb_ask_sensible_accepte_le_flag(tmp_path):
    r = _run_cli("kb", "ask", "--sensible", "question test", "--collection", "test_sensible",
                 tmp_path=tmp_path)
    assert "mode sensible" in r.stderr
