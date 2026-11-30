"""Itération 10min #16 — A70 : kb ask --out (export Markdown Q/R + citations)."""


class _FakeKB:
    def ask(self, question, top_k=3, hybride=False, alpha=0.3, with_results=False, **kwargs):
        results = [
            {"source": "C:/pro/contrat.pdf", "chunk_index": 3, "text": "clause X", "score": 0.87},
        ]
        if with_results:
            return ("réponse RAG", "ollama/test", results)
        return ("réponse RAG", "ollama/test")


def test_a70_kb_ask_out_md_avec_citations(tmp_path, monkeypatch):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    p = cli.build_parser()
    out = tmp_path / "qa.md"
    args = p.parse_args(["kb", "ask", "Quelle clause ?", "--citations", "--out", str(out)])
    assert cli.cmd_kb_ask(args) == 0
    md = out.read_text(encoding="utf-8")
    assert md.startswith("# Quelle clause ?")
    assert "réponse RAG" in md
    assert "## Citations" in md
    assert "C:/pro/contrat.pdf" in md and "chunk 3" in md and "0.870" in md


def test_a70_sans_citations_pas_de_section(tmp_path, monkeypatch):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    p = cli.build_parser()
    out = tmp_path / "qa.md"
    args = p.parse_args(["kb", "ask", "Q ?", "--out", str(out)])
    assert cli.cmd_kb_ask(args) == 0
    md = out.read_text(encoding="utf-8")
    assert "réponse RAG" in md and "## Citations" not in md
