"""Tests du chantier C4 niveau strict (P2) : confinement OS, refus LLM hors strict, opt-in.

Le fallback sans binaire OS (bwrap/nsjail/sandbox-exec) est testé en simulant
l'absence des binaires : aucun test ne requiert bwrap/nsjail/sandbox-exec.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from hermes_local.core.config import Config
from hermes_local.securite import sandbox
from hermes_local.securite.sandbox import (
    SandboxError,
    _niveau_sandbox,
    _prefix_confinement,
    run_code,
    run_file,
)


@pytest.fixture(autouse=True)
def _niveau_basic_par_defaut(monkeypatch):
    """Isole chaque test : niveau basic, pas d'opt-in, sauf surcharge explicite."""
    monkeypatch.setattr(Config, "SANDBOX_LEVEL", "basic")
    monkeypatch.delenv("HERMES_SANDBOX_STRICT_OPTIN", raising=False)
    monkeypatch.delenv("HERMES_SANDBOX_LEVEL", raising=False)


def test_sandbox_error_est_une_exception():
    assert issubclass(SandboxError, Exception)


def test_niveau_lu_via_config_puis_env(monkeypatch):
    monkeypatch.setattr(Config, "SANDBOX_LEVEL", "strict")
    assert _niveau_sandbox() == "strict"
    # Sans attribut Config : repli sur la variable d'environnement
    monkeypatch.delattr(Config, "SANDBOX_LEVEL", raising=False)
    monkeypatch.setenv("HERMES_SANDBOX_LEVEL", "strict")
    assert _niveau_sandbox() == "strict"
    monkeypatch.setenv("HERMES_SANDBOX_LEVEL", "  BASIC ")
    assert _niveau_sandbox() == "basic"
    monkeypatch.delenv("HERMES_SANDBOX_LEVEL")
    assert _niveau_sandbox() == "basic"  # défaut


def test_basic_inchange_source_user():
    res = run_code("print(6*7)")
    assert res["ok"] and "42" in res["stdout"]
    assert res["source"] == "user"
    assert res["niveau"] == "basic"
    assert res["confinement"] == "basic"


def test_source_llm_refuse_hors_strict():
    with pytest.raises(SandboxError, match="strict"):
        run_code("print('ok')", source="llm")


def test_source_llm_refuse_via_run_file_hors_strict(tmp_path):
    f = tmp_path / "x.py"
    f.write_text("print('ok')", encoding="utf-8")
    with pytest.raises(SandboxError):
        run_file(f, source="llm")


def test_source_llm_optin_documente(monkeypatch):
    monkeypatch.setenv("HERMES_SANDBOX_STRICT_OPTIN", "1")
    res = run_code("print('ok')", source="llm")
    assert res["ok"] and res["source"] == "llm"
    assert res["niveau"] == "basic"  # l'opt-in n'élève pas le niveau


def test_source_llm_accepte_en_strict(monkeypatch):
    monkeypatch.setattr(Config, "SANDBOX_LEVEL", "strict")
    # Pas d'opt-in nécessaire en strict ; on simule l'absence de binaire OS
    monkeypatch.setattr(sandbox, "_prefix_confinement", lambda cmd, cwd: None)
    monkeypatch.setattr(sandbox, "_lancer_job_object_windows",
                        lambda *a, **k: (_ for _ in ()).throw(OSError("indispo")))
    res = run_code("print('ok')", source="llm")
    assert res["ok"] and res["source"] == "llm"
    assert res["niveau"] == "strict"


def test_strict_sans_binaire_os_repli_propre(monkeypatch, caplog):
    """Aucun binaire de confinement -> repli gracieux sur basic + log, pas d'exception."""
    monkeypatch.setattr(Config, "SANDBOX_LEVEL", "strict")
    monkeypatch.setattr(sandbox, "_prefix_confinement", lambda cmd, cwd: None)
    monkeypatch.setattr(sandbox, "_lancer_job_object_windows",
                        lambda *a, **k: (_ for _ in ()).throw(OSError("indispo")))
    with caplog.at_level("WARNING", logger="hermes_local.securite.sandbox"):
        res = run_code("print(6*7)")
    assert res["ok"] and "42" in res["stdout"]
    assert res["niveau"] == "strict"
    assert res["confinement"] == "basic-fallback"
    assert any("repli" in r.message.lower() for r in caplog.records)


def test_strict_avec_bwrap_si_dispo(monkeypatch):
    """Linux + bwrap présent -> préfixe bwrap avec unshare-net."""
    monkeypatch.setattr(sandbox.sys, "platform", "linux")
    monkeypatch.setattr(sandbox.shutil, "which",
                        lambda name: "/usr/bin/bwrap" if name == "bwrap" else None)
    prefix = _prefix_confinement(["/usr/bin/python3", "run.py"], "/tmp/sbx")
    assert prefix is not None
    assert prefix[0] == "/usr/bin/bwrap"
    assert "--unshare-net" in prefix and "--die-with-parent" in prefix
    assert prefix[-3:] == ["--", "/usr/bin/python3", "run.py"]


def test_strict_avec_nsjail_si_pas_bwrap(monkeypatch):
    """Linux sans bwrap mais avec nsjail -> préfixe nsjail, réseau coupé."""
    monkeypatch.setattr(sandbox.sys, "platform", "linux")
    monkeypatch.setattr(sandbox.shutil, "which",
                        lambda name: "/usr/bin/nsjail" if name == "nsjail" else None)
    prefix = _prefix_confinement(["/usr/bin/python3", "run.py"], "/tmp/sbx")
    assert prefix is not None
    assert prefix[0] == "/usr/bin/nsjail"
    assert "--disable_clone_newnet" in prefix


def test_strict_sans_binaire_linux_retourne_none(monkeypatch):
    monkeypatch.setattr(sandbox.sys, "platform", "linux")
    monkeypatch.setattr(sandbox.shutil, "which", lambda name: None)
    assert _prefix_confinement(["/usr/bin/python3"], "/tmp/sbx") is None


def test_strict_macos_sandbox_exec(monkeypatch):
    monkeypatch.setattr(sandbox.sys, "platform", "darwin")
    monkeypatch.setattr(sandbox.shutil, "which",
                        lambda name: "/usr/bin/sandbox-exec" if name == "sandbox-exec" else None)
    prefix = _prefix_confinement(["/usr/bin/python3", "run.py"], "/tmp/sbx")
    assert prefix is not None
    assert prefix[0] == "/usr/bin/sandbox-exec"
    profil = prefix[prefix.index("-p") + 1]
    assert "deny network*" in profil and "/tmp/sbx" in profil


def test_strict_windows_sans_prefix_ne_tente_pas_job_object_hors_win(monkeypatch):
    """Sur Linux/macOS, _prefix_confinement ne renvoie jamais de préfixe Windows."""
    for platform in ("linux", "darwin"):
        monkeypatch.setattr(sandbox.sys, "platform", platform)
        monkeypatch.setattr(sandbox.shutil, "which", lambda name: None)
        assert _prefix_confinement(["python"], "/tmp/sbx") is None


def test_lancer_strict_avec_prefix_fictif(monkeypatch):
    """Si un préfixe existe, _lancer l'utilise (mode = nom du binaire)."""
    prefix = [sys.executable, "-c", "print('CONFINE')"]
    monkeypatch.setattr(sandbox, "_prefix_confinement",
                        lambda cmd, cwd: prefix + cmd)
    proc, mode = sandbox._lancer(["x"], tempfile.gettempdir(), {}, 10, "strict")
    assert mode == Path(sys.executable).name
    assert isinstance(proc, subprocess.CompletedProcess)
    assert "CONFINE" in proc.stdout


def test_lancer_basic_ignore_le_confinement(monkeypatch):
    monkeypatch.setattr(sandbox, "_prefix_confinement",
                        lambda cmd, cwd: pytest.fail("ne doit pas être appelé en basic"))
    proc, mode = sandbox._lancer([sys.executable, "-c", "print('BASIC')"], tempfile.gettempdir(), {}, 10, "basic")
    assert mode == "basic" and "BASIC" in proc.stdout


def test_timeout_en_strict(monkeypatch):
    monkeypatch.setattr(Config, "SANDBOX_LEVEL", "strict")
    monkeypatch.setattr(sandbox, "_prefix_confinement", lambda cmd, cwd: None)
    monkeypatch.setattr(sandbox, "_lancer_job_object_windows",
                        lambda *a, **k: (_ for _ in ()).throw(OSError("indispo")))
    res = run_code("import time; time.sleep(5)", timeout=1)
    assert res["ok"] is False and res["timeout_atteint"] is True
    assert res["niveau"] == "strict"


def test_reseau_bloque_aussi_en_strict(monkeypatch):
    monkeypatch.setattr(Config, "SANDBOX_LEVEL", "strict")
    monkeypatch.setattr(sandbox, "_prefix_confinement", lambda cmd, cwd: None)
    monkeypatch.setattr(sandbox, "_lancer_job_object_windows",
                        lambda *a, **k: (_ for _ in ()).throw(OSError("indispo")))
    res = run_code(
        "import socket\n"
        "try:\n"
        "    socket.create_connection(('127.0.0.1', 80), timeout=1)\n"
        "except OSError:\n"
        "    print('BLOQUE')",
        allow_network=False,
    )
    assert res["ok"] and "BLOQUE" in res["stdout"]
