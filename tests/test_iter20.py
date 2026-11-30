"""Itération 10min #10 — A45 : kb ask --session persiste Q/R dans une session."""


class _FakeKB:
    def ask(self, question, top_k=3, hybride=False, alpha=0.3, with_results=False, **kwargs):
        if with_results:
            return ("réponse simulée", "ollama/test", [])
        return ("réponse simulée", "ollama/test")


def test_a45_kb_ask_persiste_session(tmp_path, monkeypatch):
    import hermes_local.cli as cli
    from hermes_local.espaces.sessions import SessionManager
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    p = cli.build_parser()
    args = p.parse_args(["kb", "ask", "ma question ?", "--session", "last", "--dir", str(tmp_path)])
    assert cli.cmd_kb_ask(args) == 0
    sm = SessionManager(sessions_dir=tmp_path)
    lst = sm.list()
    assert len(lst) == 1
    msgs = sm.messages(lst[0]["id"])
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[0]["content"] == "ma question ?" and msgs[1]["content"] == "réponse simulée"
    # deuxième appel sur "last" : même session, 2 messages de plus
    args2 = p.parse_args(["kb", "ask", "question 2", "--session", "last", "--dir", str(tmp_path)])
    assert cli.cmd_kb_ask(args2) == 0
    sm = SessionManager(sessions_dir=tmp_path)
    assert len(sm.list()) == 1
    assert len(sm.messages(lst[0]["id"])) == 4


def test_a45_kb_ask_sans_session_ne_cree_rien(tmp_path, monkeypatch):
    import hermes_local.cli as cli
    monkeypatch.setattr(cli, "_get_kb", lambda args: _FakeKB())
    p = cli.build_parser()
    args = p.parse_args(["kb", "ask", "q", "--dir", str(tmp_path)])
    assert cli.cmd_kb_ask(args) == 0
    from hermes_local.espaces.sessions import SessionManager
    assert SessionManager(sessions_dir=tmp_path).list() == []
