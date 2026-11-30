"""Chantier A149-A152, A156-A157 — kb rm --par-ext, export --filtre-*/--chiffrer,
dedup --seuil/--apply/--intra-doc/--rapport."""
import json


def _kb_docs(kb_sqlite):
    kb_sqlite.add_text("rapport 2024 pdf contenu " * 30, source="C:/a.pdf", metadata={"file_ext": "pdf"})
    kb_sqlite.add_text("notes 2025 md contenu " * 30, source="C:/b.md", metadata={"file_ext": "md"})
    kb_sqlite.add_text("autre pdf 2023 " * 30, source="C:/c.pdf", metadata={"file_ext": "pdf"})
    return kb_sqlite


def test_a149_rm_by_ext_dry_puis_apply(kb_sqlite):
    kb = _kb_docs(kb_sqlite)
    assert kb.rm_by_ext("pdf", dry_run=True) == 2
    assert kb.stats()["documents"] == 3  # rien supprimé
    assert kb.rm_by_ext("pdf") == 2
    assert kb.stats()["documents"] == 1


def test_a149_cli_rm_par_ext_garde_fou(monkeypatch, capsys, kb_sqlite):
    import hermes_local.cli as cli
    kb = _kb_docs(kb_sqlite)
    monkeypatch.setattr(cli, "_get_kb", lambda args: kb)
    p = cli.build_parser()
    # sans --dry-run ni --confirmer -> refus (exit 2)
    args = p.parse_args(["kb", "rm", "--par-ext", "pdf"])
    assert cli.cmd_kb_rm(args) == 2
    # dry-run compte
    args = p.parse_args(["kb", "rm", "--par-ext", "pdf", "--dry-run"])
    assert cli.cmd_kb_rm(args) == 0
    assert "2 document(s)" in capsys.readouterr().out
    # confirmer applique
    args = p.parse_args(["kb", "rm", "--par-ext", "pdf", "--confirmer"])
    assert cli.cmd_kb_rm(args) == 0
    assert "2 document(s) .pdf supprimé(s)" in capsys.readouterr().out


def test_a151_export_filtres(tmp_path, kb_sqlite):
    kb = _kb_docs(kb_sqlite)
    out = tmp_path / "exp.json"
    resume = kb.export_json(out, ext="pdf")
    assert resume["documents"] == 2
    data = json.loads(out.read_text(encoding="utf-8"))
    assert all(d["source"].endswith(".pdf") for d in data["documents"])


def test_a156_dedup_apply_explicite_et_rapport(monkeypatch, capsys, tmp_path, kb_sqlite):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: kb_sqlite)
    kb_sqlite.add_text("identique alpha beta " * 30, source="C:/x.txt")
    kb_sqlite.add_text("identique alpha beta " * 30, source="C:/y.txt")
    rap = tmp_path / "dedup.json"
    p = cli.build_parser()
    # sans --dry-run ni --apply -> refus
    args = p.parse_args(["kb", "dedup"])
    assert cli.cmd_kb_dedup(args) == 2
    capsys.readouterr()
    # dry-run + rapport
    args = p.parse_args(["kb", "dedup", "--dry-run", "--seuil", "0.9", "--rapport", str(rap)])
    assert cli.cmd_kb_dedup(args) == 0
    data = json.loads(rap.read_text(encoding="utf-8"))
    assert data["dry_run"] is True and data["threshold"] == 0.9 and data["chunks_supprimes_ou_a_supprimer"] >= 1
    # apply
    args = p.parse_args(["kb", "dedup", "--apply"])
    assert cli.cmd_kb_dedup(args) == 0


def test_a157_dedup_intra_doc(kb_sqlite):
    # même texte dans 2 documents -> doublon cross-doc ; intra-doc ne le voit pas
    kb_sqlite.add_text("uniquement dans deux docs " * 30, source="C:/x.txt")
    kb_sqlite.add_text("uniquement dans deux docs " * 30, source="C:/y.txt")
    assert kb_sqlite.deduplicate(threshold=0.95, dry_run=True) >= 1
    assert kb_sqlite.deduplicate(threshold=0.95, dry_run=True, intra_doc=True) == 0
