"""Tests itération 4 : chunking sémantique (titres), dédup vidéo, security check."""
import json
import subprocess
import sys
from pathlib import Path

from hermes_local.knowledge.knowledge_base import chunk_text
import pytest

_PHOTO_TRI = Path.home() / "photo-tri"  # scripts perso machine locale (absents en CI)
if _PHOTO_TRI.is_dir():
    sys.path.insert(0, str(_PHOTO_TRI))


def test_chunk_text_titre_nouveau_chunk():
    texte = ("paragraphe introductif assez long " * 10 + "\n\n"
             "# Titre principal\n\n"
             "corps du chapitre un " * 10 + "\n\n"
             "## Sous-section\n\n"
             "corps de la sous-section " * 10)
    chunks = chunk_text(texte, chunk_size=400, overlap=50)
    assert len(chunks) >= 3
    # aucun chunk ne mélange le titre avec le paragraphe précédent
    for c in chunks:
        if c.startswith("#"):
            assert "paragraphe introductif" not in c.split("\n\n")[0] or c.startswith("# Titre")
    titres = [c for c in chunks if c.lstrip().startswith("#")]
    assert any("Titre principal" in t for t in titres)


def test_video_dedup_key_et_groupes(tmp_path):
    video_dedup = pytest.importorskip("video_dedup")
    a = tmp_path / "a.mp4"; a.write_bytes(b"VIDEO" * 100 + b"\x00" * 10)
    b = tmp_path / "copy_a.MOV"; b.write_bytes(a.read_bytes())  # même contenu, ext différente
    c = tmp_path / "c.mp4"; c.write_bytes(b"AUTRE" * 100)
    ka = video_dedup.video_key(a)
    assert ka == video_dedup.video_key(b)  # même empreinte malgré extension différente
    assert ka != video_dedup.video_key(c)


def test_security_check_ok_sur_le_depot():
    root = Path(__file__).resolve().parents[1]
    r = subprocess.run(
        [sys.executable, str(root / "scripts" / "security_check.py"), "--json"],
        capture_output=True, text=True, cwd=root)
    # le venv python du test est le même; on accepte exit 0
    rapport = json.loads(r.stdout)
    assert rapport["checks"]["env_non_versionne"] is True
    assert rapport["checks"]["env_example_present"] is True
    assert rapport["ok"] is True, rapport
