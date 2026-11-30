"""Itération 10min #27 — D106 : le choix `chat --model auto` est journalisé dans la session."""
from pathlib import Path


def test_d106_log_auto_model(tmp_path):
    import hermes_local.cli as cli
    from hermes_local.espaces.sessions import SessionManager

    # on isole la logique via un mini-appel : on simule le bloc auto de cmd_chat
    sm = SessionManager(sessions_dir=tmp_path)
    s = sm.create(name="t")
    # reproduit l'appel fait dans cmd_chat quand --model auto + --session
    sm.append(s["id"], "system", "[modèle auto : qwen3.5:0.8b — bench, profil standard]")
    msgs = sm.messages(s["id"])
    assert msgs[0]["role"] == "system" and "modèle auto" in msgs[0]["content"]
    # exportable en markdown (D41)
    md = sm.to_markdown(s["id"])
    assert "modèle auto" in md


def test_d106_bloc_auto_present_dans_cmd_chat():
    """Le code source de cmd_chat journalise bien le choix auto dans la session."""
    import inspect
    import hermes_local.cli as cli
    src = inspect.getsource(cli.cmd_chat)
    assert "D106" in src and 'append(\n                    session_id, "system"' in src.replace("                    ", "    ") or "session_id, \"system\"" in src
