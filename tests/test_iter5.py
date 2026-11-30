"""Tests itération 5 : --ocr-workers, appariement RAW/JPEG, carte HTML."""
import csv
import json
import os
import sys
from pathlib import Path
import pytest

_PHOTO_TRI = Path.home() / "photo-tri"  # scripts perso machine locale (absents en CI)
if _PHOTO_TRI.is_dir():
    sys.path.insert(0, str(_PHOTO_TRI))


def test_ocr_workers_flag_parser():
    from hermes_local.cli import build_parser
    p = build_parser()
    args = p.parse_args(["tri", "traiter", "--ocr-workers", "3"])
    assert args.ocr_workers == 3
    args2 = p.parse_args(["tri", "traiter"])
    assert args2.ocr_workers is None


def test_raw_jpeg_link(tmp_path):
    import os
    raw_jpeg_link = pytest.importorskip("raw_jpeg_link")
    d = tmp_path / "photos"
    d.mkdir()
    (d / "IMG_0001.ARW").write_bytes(b"RAW" * 100)
    (d / "IMG_0001.JPG").write_bytes(b"JPG" * 100)  # même nom de base -> paire
    (d / "IMG_0002.JPG").write_bytes(b"JPG2" * 100)  # sans RAW
    (d / "solo.DNG").write_bytes(b"RAW2" * 100)     # sans JPEG
    # mtimes explicites : IMG_0002.JPG et solo.DNG loins de tout (pas de match ±2 s)
    old = 1_600_000_000
    os.utime(d / "IMG_0002.JPG", (old, old))
    os.utime(d / "solo.DNG", (old + 3600, old + 3600))
    pairs, raws_sans, jpegs_sans = raw_jpeg_link.apparier(d)
    assert len(pairs) == 1 and pairs[0][0].name == "IMG_0001.ARW" and pairs[0][1].name == "IMG_0001.JPG"
    assert len(raws_sans) == 1 and raws_sans[0].name == "solo.DNG"
    assert len(jpegs_sans) == 1 and jpegs_sans[0].name == "IMG_0002.JPG"


def test_rapport_carte_html(tmp_path):
    rapport_carte = pytest.importorskip("rapport_carte")
    plan = tmp_path / "plan.csv"
    with open(plan, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["action", "src", "dst", "annee", "lieu"])
        for i in range(5):
            w.writerow(["copier", f"s{i}.jpg", f"d{i}.jpg", "2024", "Lyon, France"])
        w.writerow(["copier", "x.jpg", "y.jpg", "2024", "Paris, France"])
    lieux = tmp_path / "lieux.json"
    lieux.write_text(json.dumps({
        "45.7640,4.8357": "Lyon, France",
        "48.8566,2.3522": "Paris, France",
    }), encoding="utf-8")
    out = tmp_path / "carte.html"
    import subprocess
    r = subprocess.run([sys.executable, str(Path.home() / "photo-tri" / "rapport_carte.py"),
                        "--plan", str(plan), "--lieux", str(lieux), "--out", str(out)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    html = out.read_text(encoding="utf-8")
    assert "Lyon, France" in html and "Paris, France" in html and "<circle" in html
    assert "6 fichiers" in html
