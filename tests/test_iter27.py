"""Itération 10min #20 — A87 : kb list --ext/--annee (filtres sur le listing)."""
import json


class _FakeKB:
    def list_documents(self, ext=None, annee=None, **kwargs):
        docs = [
            {"doc_id": "d1", "chunks": 4, "source": "C:/pro/a.pdf",
             "metadata": {"file_ext": "pdf", "annees_json": "[2024]"}},
            {"doc_id": "d2", "chunks": 2, "source": "C:/prive/b.txt",
             "metadata": {"file_ext": "txt", "annees_json": "[2019, 2024]"}},
            {"doc_id": "d3", "chunks": 1, "source": "C:/pro/c.pdf",
             "metadata": {"file_ext": "pdf", "annees_json": "[2019]"}},
        ]
        if ext:
            docs = [d for d in docs if d["metadata"].get("file_ext") == ext.lower().lstrip(".")]
        if annee is not None:
            docs = [d for d in docs
                    if annee in json.loads(d["metadata"].get("annees_json") or "[]")]
        return docs


def _args(cli, extra):
    p = cli.build_parser()
    return p.parse_args(["kb", "list"] + extra)


def test_a87_filtre_ext(monkeypatch, capsys):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    assert cli.cmd_kb_list(_args(cli, ["--ext", "pdf"])) == 0
    out = capsys.readouterr().out
    assert "a.pdf" in out and "c.pdf" in out and "b.txt" not in out


def test_a87_filtre_annee(monkeypatch, capsys):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    assert cli.cmd_kb_list(_args(cli, ["--annee", "2019"])) == 0
    out = capsys.readouterr().out
    assert "b.txt" in out and "c.pdf" in out and "a.pdf" not in out


def test_a87_filtre_combine_json(monkeypatch, capsys):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    args = _args(cli, ["--ext", "pdf", "--annee", "2024", "--json"])
    assert cli.cmd_kb_list(args) == 0
    data = json.loads(capsys.readouterr().out)
    assert [d["doc_id"] for d in data] == ["d1"]
