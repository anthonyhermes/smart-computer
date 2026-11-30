"""Chantier D lot 1 — health_check : score_sante (D142), --json/--check-env/--temp-max (D143/D144/D129),
historique 30 j + sparkline (D113/D114), température CPU (D110)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import health_check as hc
import pytest


def test_d142_score_sante_parfait():
    s = hc.score_sante(ram_libre_mo=16000, disque_pct=50, ollama_up=True, temp_c=40)
    assert s == 100


def test_d142_score_sante_degrade():
    s = hc.score_sante(ram_libre_mo=500, disque_pct=2, ollama_up=False, temp_c=95)
    assert s is not None and s < 40
    assert hc.score_sante(None, None, False) is not None


def test_d114_sparkline():
    sp = hc.sparkline([100, 200, 300, 400])
    assert len(sp) == 4 and sp[0] == "▁" and sp[-1] == "█"
    assert hc.sparkline([]) == ""
    assert hc.sparkline([5, 5, 5]) == "▁▁▁"


def test_d113_historique_30j_et_sparkline(tmp_path, capsys):
    hist = tmp_path / "hist.jsonl"
    rc = hc.main(["--no-live", "--historique", str(hist), "--sparkline"])
    assert rc == 0
    out = capsys.readouterr().out
    lignes = hist.read_text(encoding="utf-8").strip().splitlines()
    assert len(lignes) == 1
    etat = json.loads(lignes[0])
    assert "score_sante" in etat and etat["temp_cpu_c"] is None
    # 2e passage -> 2 lignes, sparkline affichée (RAM None en --no-live -> pas de sparkline)
    hc.main(["--no-live", "--historique", str(hist)])
    assert len(hist.read_text(encoding="utf-8").strip().splitlines()) == 2


def test_d110_d129_temperature(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(hc, "collecter", lambda: (8000, 20.0, True))
    monkeypatch.setattr(hc, "collecter_temp_cpu", lambda: 85.0)  # > 80 -> alerte
    rc = hc.main(["--sat-file", str(tmp_path / "inexistant.json"), "--json"])
    assert rc == 1
    out = capsys.readouterr().out
    etat = json.loads(out.strip().splitlines()[-1])
    assert etat["temp_cpu_c"] == 85.0
    assert any("Température" in a for a in etat["alertes"])


def test_d144_check_env(capsys):
    import sys
    from pathlib import Path
    racine = Path(__file__).resolve().parents[1]
    if Path(sys.executable).resolve().parent != (racine / ".venv" / "Scripts").resolve():
        pytest.skip("uniquement dans le .venv du projet (machine locale)")
    alertes = hc.check_env()
    assert isinstance(alertes, list)  # dans le venv projet : aucune alerte
    assert alertes == []
