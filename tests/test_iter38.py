"""Itération 10min #32 — A127 : tri stats --depuis AAAA-MM-JJ (filtre par date)."""
import json
from pathlib import Path

from hermes_local.knowledge.ingestion import stats_decisions


def _journal(tmp_path: Path) -> Path:
    p = tmp_path / "decisions.jsonl"
    lignes = [
        {"etat": "classe", "categorie": "factures", "espace": "pro", "methode": "regle", "ts": "2026-11-20T10:00:00", "hash": "h1"},
        {"etat": "classe", "categorie": "rh", "espace": "perso", "methode": "ia", "ts": "2026-11-28T09:30:00", "hash": "h2", "sensible": True},
        {"etat": "attente", "categorie": "?", "espace": "pro", "methode": "doute", "ts": "2026-11-29T19:00:00", "hash": "h1"},
        {"etat": "classe", "categorie": "divers", "espace": "perso", "methode": "regle"},  # sans ts
    ]
    p.write_text("\n".join(json.dumps(l) for l in lignes) + "\n", encoding="utf-8")
    return p


def test_a127_sans_filtre(tmp_path):
    st = stats_decisions(path=_journal(tmp_path))
    assert st["total"] == 4
    assert st["sensibles"] == 1
    assert st["doublons_hash"] == 1  # h1 vu 2 fois
    assert st["depuis"] is None


def test_a127_depuis_filtre_les_anciennes(tmp_path):
    p = _journal(tmp_path)
    st = stats_decisions(path=p, depuis="2026-11-25")
    assert st["depuis"] == "2026-11-25"
    assert st["total"] == 2  # 28/11 + 29/11 ; celle sans ts est exclue avec filtre
    assert st["sensibles"] == 1
    assert st["doublons_hash"] == 0  # h1 n'apparaît qu'une fois dans la fenêtre
    assert set(st["par_jour_7j"]) == {"2026-11-28", "2026-11-29"}


def test_a127_depuis_tout_recent(tmp_path):
    st = stats_decisions(path=_journal(tmp_path), depuis="2026-11-29")
    assert st["total"] == 1
    assert st["par_etat"] == {"attente": 1}


def test_a127_cli_depuis(monkeypatch, capsys, tmp_path):
    import hermes_local.cli as cli
    p = _journal(tmp_path)
    monkeypatch.setattr("hermes_local.knowledge.ingestion.Config.TRI_DIR", tmp_path)
    args = cli.build_parser().parse_args(["tri", "stats", "--depuis", "2026-11-25", "--json"])
    assert cli.cmd_tri(args) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["total"] == 2
    assert out["depuis"] == "2026-11-25"
