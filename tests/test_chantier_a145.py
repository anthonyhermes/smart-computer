"""Chantier A145-A148 — kb stats enrichi (top_ext/top_annees/gros_docs) et
kb list --tri/--cherche/--taille-min."""
import json


def _kb_3docs(kb_sqlite):
    # add_text recalcule annees_json depuis le texte : années dans le contenu
    kb_sqlite.add_text("rapport annuel 2024 " * 50, source="C:/docs/rapport_2024.pdf", metadata={"file_ext": "pdf", "file_size": 5000})
    kb_sqlite.add_text("notes 2025 et 2024 " * 50, source="C:/docs/notes.md", metadata={"file_ext": "md", "file_size": 100})
    kb_sqlite.add_text("photo de 2023 " * 50, source="C:/img/photo.jpg", metadata={"file_ext": "jpg", "file_size": 900000})
    return kb_sqlite


def test_a145_stats_top_ext_annees_gros_docs(kb_sqlite):
    st = _kb_3docs(kb_sqlite).stats()
    assert st["documents"] == 3
    assert st["top_ext"]["jpg"] == 1 and st["top_ext"]["pdf"] == 1
    assert st["top_annees"]["2024"] == 2  # 2024 présent dans 2 docs
    assert st["gros_docs"][0]["source"].endswith("photo.jpg")  # plus gros d'abord
    assert st["gros_docs"][0]["taille_mo"] == 0.9


def test_a146_list_tri_chunks_taille(kb_sqlite):
    kb = _kb_3docs(kb_sqlite)
    par_taille = kb.list_documents(tri="taille")
    assert par_taille[0]["source"].endswith("photo.jpg")
    par_source = kb.list_documents(tri="source")
    assert par_source[0]["source"].endswith("notes.md")


def test_a147_list_cherche(kb_sqlite):
    kb = _kb_3docs(kb_sqlite)
    res = kb.list_documents(cherche="RAPPORT")  # insensible à la casse
    assert len(res) == 1 and res[0]["source"].endswith("rapport_2024.pdf")
    assert kb.list_documents(cherche="inexistant") == []


def test_a148_list_taille_min(kb_sqlite):
    kb = _kb_3docs(kb_sqlite)
    res = kb.list_documents(taille_min=1000)
    assert len(res) == 2  # pdf 5000 + jpg 900000
    assert all((d["metadata"].get("file_size") or 0) >= 1000 for d in res)


def test_cli_kb_list_options(monkeypatch, capsys, kb_sqlite):
    import hermes_local.cli as cli
    kb = _kb_3docs(kb_sqlite); monkeypatch.setattr(cli, "_get_kb", lambda args: kb)
    p = cli.build_parser()
    args = p.parse_args(["kb", "list", "--cherche", "rapport", "--tri", "taille", "--taille-min", "10", "--json"])
    assert cli.cmd_kb_list(args) == 0
    out = json.loads(capsys.readouterr().out)
    assert len(out) == 1 and out[0]["source"].endswith("rapport_2024.pdf")
