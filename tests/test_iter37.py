"""Itération 10min #31 — A126 : kb dedup --dry-run (compte sans supprimer)."""


def test_a126_dedup_dry_run_puis_apply(kb_sqlite):
    kb_sqlite.add_text("texte identique alpha beta gamma " * 20, source="C:/a.txt")
    kb_sqlite.add_text("texte identique alpha beta gamma " * 20, source="C:/b.txt")  # doublon
    kb_sqlite.add_text("texte différent delta epsilon zeta " * 20, source="C:/c.txt")
    n_avant = kb_sqlite.stats()["chunks"]
    # dry-run : compte sans supprimer
    n = kb_sqlite.deduplicate(threshold=0.95, dry_run=True)
    assert n >= 1
    assert kb_sqlite.stats()["chunks"] == n_avant  # rien supprimé
    # apply : supprime
    n2 = kb_sqlite.deduplicate(threshold=0.95, dry_run=False)
    assert n2 == n
    assert kb_sqlite.stats()["chunks"] == n_avant - n2


def test_a126_cli_dedup_dry_run(monkeypatch, capsys, kb_sqlite):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: kb_sqlite)
    kb_sqlite.add_text("doublon un deux trois " * 20, source="C:/x.txt")
    kb_sqlite.add_text("doublon un deux trois " * 20, source="C:/y.txt")
    p = cli.build_parser()
    args = p.parse_args(["kb", "dedup", "--dry-run"])
    assert cli.cmd_kb_dedup(args) == 0
    assert "dry-run" in capsys.readouterr().out
