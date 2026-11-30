"""Itération 13 — D28-lite : scripts/rapport_hebdo.py (dashboard HTML, lecture seule)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_rapport():
    spec = importlib.util.spec_from_file_location("rapport_hebdo", ROOT / "scripts" / "rapport_hebdo.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FIXTURE = """# Suivi

## Recap 2026-11-29 10:00

| Métrique | Valeur |
|---|---|
| RAM disponible | 8 000 Mo |
| Disque C: | 48,4 Go (10,6 %) |

## Recap 2026-11-29 10:30

| Métrique | Valeur |
|---|---|
| RAM disponible | 7 000 Mo |
| Disque C: | 48,2 Go (10,5 %) |

## Recap 2026-11-29 11:00

| Métrique | Valeur |
|---|---|
| RAM disponible | 6 689 Mo |
| Disque C: | 48,1 Go (10,5 %) |
"""


def test_extraire_recaps_limite_n():
    mod = _load_rapport()
    recaps = mod.extraire_recaps(FIXTURE, 2)
    assert len(recaps) == 2
    assert "10:30" in recaps[0] and "11:00" in recaps[-1]
    assert all(r.startswith("## Recap ") for r in recaps)


def test_rapport_hebdo_genere_html(tmp_path):
    mod = _load_rapport()
    md = tmp_path / "pc.md"
    md.write_text(FIXTURE, encoding="utf-8")
    out = tmp_path / "rapport.html"
    rc = mod.main(["--pc-md", str(md), "--out", str(out), "--no-live", "--recaps", "2"])
    assert rc == 0
    content = out.read_text(encoding="utf-8")
    assert "<table>" in content
    assert "Recap 2026-11-29 11:00" in content
    assert "Recap 2026-11-29 10:30" in content
    assert "Recap 2026-11-29 10:00" not in content  # limité à 2 recaps
    assert "6 689 Mo" in content
    assert "Métriques live" not in content  # --no-live


def test_rapport_hebdo_echappe_html(tmp_path):
    mod = _load_rapport()
    md = tmp_path / "pc.md"
    md.write_text("## Recap 2026-11-29 11:00\n\n| M | V |\n|---|---|\n| X | <script>alert(1)</script> |\n", encoding="utf-8")
    out = tmp_path / "r.html"
    assert mod.main(["--pc-md", str(md), "--out", str(out), "--no-live"]) == 0
    content = out.read_text(encoding="utf-8")
    assert "<script>alert(1)</script>" not in content
    assert "&lt;script&gt;" in content


# ---------- D95 : dernier health_check dans le rapport ----------

def test_d95_dernier_health(tmp_path):
    mod = _load_rapport()
    log = tmp_path / "health.log"
    assert mod.dernier_health(log) is None  # absent
    log.write_text('{"ts": "2026-11-29T16:00:00", "alertes": [], "saturation_recente": false}\n'
                   '{"ts": "2026-11-29T16:10:00", "alertes": ["RAM libre 500 Mo < seuil 1024 Mo"], "saturation_recente": true}\n',
                   encoding="utf-8")
    h = mod.dernier_health(log)
    assert h["ts"] == "2026-11-29T16:10:00" and h["saturation_recente"] is True
    assert any("RAM" in a for a in h["alertes"])
