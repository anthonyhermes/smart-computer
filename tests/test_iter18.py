"""Itération 10min #8 — A24-lite : scripts/bench_auto.py (bench auto si cache périmé)."""
import importlib.util
import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_bench():
    spec = importlib.util.spec_from_file_location("bench_auto", ROOT / "scripts" / "bench_auto.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_a24_age_bench(tmp_path):
    mod = _load_bench()
    b = tmp_path / "bench_modeles.json"
    assert mod.age_bench_jours(b) is None  # absent
    b.write_text("{}", encoding="utf-8")
    old = time.time() - 10 * 86400
    os.utime(b, (old, old))
    assert mod.age_bench_jours(b) > 9


def test_a24_skip_si_recent(tmp_path, capsys):
    mod = _load_bench()
    b = tmp_path / "bench.json"
    b.write_text("{}", encoding="utf-8")  # mtime = maintenant
    log = tmp_path / "b.log"
    rc = mod.main(["--bench", str(b), "--max-jours", "7", "--log", str(log), "--dry-run"])
    assert rc == 0
    assert "skip" in capsys.readouterr().out
    ligne = json.loads(log.read_text(encoding="utf-8").strip().splitlines()[-1])
    assert ligne["action"] == "skip" and ligne["perime"] is False


def test_a24_relance_si_perime(tmp_path, monkeypatch, capsys):
    mod = _load_bench()
    b = tmp_path / "bench.json"
    b.write_text("{}", encoding="utf-8")
    old = time.time() - 30 * 86400
    os.utime(b, (old, old))
    log = tmp_path / "b.log"
    # dry-run : décide de relancer sans appeler subprocess
    rc = mod.main(["--bench", str(b), "--max-jours", "7", "--log", str(log), "--dry-run"])
    assert rc == 0
    assert "relancerait" in capsys.readouterr().out
    ligne = json.loads(log.read_text(encoding="utf-8").strip().splitlines()[-1])
    assert ligne["perime"] is True and ligne["action"] == "dry-run" and ligne["age_jours"] > 29
