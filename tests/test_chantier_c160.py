"""Chantier — C160 (rapport d'erreur auto dans main), C182 (taille max add_file),
D107 (dashboard.py)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def test_c160_main_attrape_erreur(monkeypatch, capsys, tmp_path):
    import logging
    import hermes_local.cli as cli
    from hermes_local.core.config import Config
    monkeypatch.setattr(logging.root, "handlers", [])  # isolé : setup_logging ne pollue pas les autres tests
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")

    def boom(args):
        raise RuntimeError("boom-test")
    monkeypatch.setattr(cli, "build_parser", lambda: _parser_boom(boom))
    monkeypatch.setattr(sys, "argv", ["hermes", "boom"])
    rc = cli.main()
    assert rc == 1
    err = capsys.readouterr().err
    assert "boom-test" in err and "erreur_" in err
    fichiers = list((tmp_path / "logs" / "erreurs").glob("erreur_*.log"))
    assert fichiers and "RuntimeError: boom-test" in fichiers[0].read_text(encoding="utf-8")


def _parser_boom(func):
    import argparse
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="commande", required=True)
    sp = sub.add_parser("boom")
    sp.set_defaults(func=func)
    return p


def test_c160_main_ok_ne_cree_pas_de_rapport(monkeypatch, tmp_path):
    import logging
    import hermes_local.cli as cli
    from hermes_local.core.config import Config
    monkeypatch.setattr(logging.root, "handlers", [])
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(cli, "build_parser", lambda: _parser_ok())
    monkeypatch.setattr(sys, "argv", ["hermes", "ok"])
    assert cli.main() == 0
    assert not (tmp_path / "logs" / "erreurs").exists()


def _parser_ok():
    import argparse
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="commande", required=True)
    sp = sub.add_parser("ok")
    sp.set_defaults(func=lambda args: 0)
    return p


def test_c182_add_file_trop_gros_refuse(tmp_path, monkeypatch, kb_sqlite):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "KB_FILE_MAX_MO", 0.000001)  # 1 octet
    gros = tmp_path / "gros.txt"
    gros.write_text("x" * 100)
    import pytest
    with pytest.raises(ValueError, match="trop gros"):
        kb_sqlite.add_file(gros)


def test_c182_add_file_taille_ok(tmp_path, kb_sqlite):
    from hermes_local.core.config import Config
    import hermes_local.core.config as cfg
    # défaut 500 Mo : un petit fichier passe
    f = tmp_path / "petit.txt"
    f.write_text("contenu 2026 " * 50)
    r = kb_sqlite.add_file(f)
    assert r.get("chunks", 0) >= 1 or r.get("doc_id")


def test_d107_dashboard(tmp_path):
    import dashboard
    out = tmp_path / "dash.html"
    hist = tmp_path / "hist.jsonl"
    hist.write_text("\n".join(json.dumps({"ts": f"2026-11-2{i}T10:00:00", "ram_libre_mo": 8000 + i * 100}) for i in range(5)) + "\n",
                    encoding="utf-8")
    rc = dashboard.main(["--no-live", "--historique", str(hist), "--out", str(out)])
    assert rc == 0
    doc = out.read_text(encoding="utf-8")
    assert "Score santé" in doc and "Dashboard HERMES" in doc
