"""Itération 10min #29 — A110 : kb backup --list (lister les sauvegardes kb_*)."""
import json


def test_a110_backup_list(tmp_path, monkeypatch, capsys):
    import hermes_local.cli as cli
    from hermes_local.core.config import Config
    backups = tmp_path / "backups"
    b1 = backups / "kb_20260101-120000"
    b1.mkdir(parents=True)
    (b1 / "manifest.json").write_text(json.dumps({
        "date": "20260101-120000", "fichiers": 42, "taille_octets": 6_300_000_000,
        "collection": "hermes_kb_pro"}), encoding="utf-8")
    b2 = backups / "kb_20260201-090000"
    b2.mkdir()
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    p = cli.build_parser()
    args = p.parse_args(["kb", "backup", "--list"])
    assert cli.cmd_kb_backup(args) == 0
    out = capsys.readouterr().out
    assert "kb_20260201-090000" in out and "kb_20260101-120000" in out
    assert "42 fichiers" in out and "6300.0 Mo" in out and "hermes_kb_pro" in out


def test_a110_backup_list_sans_dossier(tmp_path, monkeypatch, capsys):
    import hermes_local.cli as cli
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)  # pas de backups/
    p = cli.build_parser()
    args = p.parse_args(["kb", "backup", "--list"])
    assert cli.cmd_kb_backup(args) == 0
    assert "Aucune sauvegarde" in capsys.readouterr().err
