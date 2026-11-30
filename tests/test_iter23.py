"""Itération 10min #15 — A50 : kb search --out CSV (export des résultats)."""
import csv


class _FakeKB:
    def search(self, requete, top_k=5, **kw):
        return [
            {"score": 0.87, "source": "C:/pro/contrat.pdf", "chunk_index": 3, "text": "clause X"},
            {"score": 0.71, "source": "C:/pro/note.md", "chunk_index": 0, "text": "note Y"},
        ]


def test_a50_kb_search_out_csv(tmp_path, monkeypatch):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    p = cli.build_parser()
    out = tmp_path / "res.csv"
    args = p.parse_args(["kb", "search", "clause", "--out", str(out)])
    assert cli.cmd_kb_search(args) == 0
    rows = list(csv.reader(out.read_text(encoding="utf-8").splitlines(), delimiter=";"))
    assert rows[0] == ["score", "source", "chunk_index", "text"]
    assert len(rows) == 3
    assert rows[1][1] == "C:/pro/contrat.pdf" and rows[1][2] == "3" and rows[1][3] == "clause X"
    assert rows[1][0] == "0.8700"


def test_a50_sans_out_comportement_texte(tmp_path, monkeypatch, capsys):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    p = cli.build_parser()
    args = p.parse_args(["kb", "search", "clause"])
    assert cli.cmd_kb_search(args) == 0
    out = capsys.readouterr().out
    assert "[0.870] C:/pro/contrat.pdf (chunk 3)" in out
