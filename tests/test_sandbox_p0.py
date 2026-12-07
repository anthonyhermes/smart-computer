"""Tests du chantier C4 (niveau P0) : rlimits RAM/CPU, filtre AST, source user/llm."""
import pytest

from hermes_local.core.config import Config
from hermes_local.securite.sandbox import run_code, _validation_ast


def test_filtre_ast_bloque_imports_dangereux():
    assert run_code("import ctypes")["ok"] is False
    assert run_code("import subprocess")["ok"] is False
    assert "interdit" in run_code("from os import system")["error"]
    assert run_code("x = __import__('os')")["ok"] is False


def test_filtre_ast_syntaxe_invalide():
    res = run_code("def broken(:")
    assert res["ok"] is False and "syntaxe" in res["error"]


def test_code_sain_passe_et_source_user():
    res = run_code("print(6*7)")
    assert res["ok"] and "42" in res["stdout"] and res["source"] == "user"


def test_source_llm_taggue(monkeypatch):
    # P2 (C4 strict) : hors niveau strict, le code LLM exige l'opt-in documente
    monkeypatch.setenv("HERMES_SANDBOX_STRICT_OPTIN", "1")
    res = run_code("print('ok')", source="llm")
    assert res["ok"] and res["source"] == "llm"


def test_rlimit_ram_tue_allocation(monkeypatch):
    monkeypatch.setattr(Config, "SANDBOX_MAX_RAM_MO", 128)
    res = run_code("x = bytearray(1_500_000_000)", timeout=20)
    assert res["ok"] is False  # tué par la limite mémoire (ou MemoryError)


def test_rlimit_cpu_ou_timeout(monkeypatch):
    monkeypatch.setattr(Config, "SANDBOX_MAX_CPU_S", 1)
    res = run_code("while True: pass", timeout=10)
    assert res["ok"] is False  # SIGXCPU (rlimit) ou timeout subprocess


def test_reseau_bloque_par_defaut():
    res = run_code("import socket\ntry:\n    socket.create_connection(('127.0.0.1', 80), timeout=1)\nexcept OSError as e:\n    print('BLOQUE')", allow_network=False)
    assert "BLOQUE" in res["stdout"]


def test_validation_ast_unitaire():
    assert _validation_ast("print(1)") == (True, "")
    ok, err = _validation_ast("import ctypes")
    assert ok is False and "ctypes" in err
