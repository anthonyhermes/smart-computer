"""Itération 10min #18 — C56 : check_all.py --with-releases (RELEASES.md dans la porte)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_check_all():
    spec = importlib.util.spec_from_file_location("check_all", ROOT / "scripts" / "check_all.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_c56_quick_sans_releases_ne_touche_pas(tmp_path):
    mod = _load_check_all()
    out = tmp_path / "R.md"
    rc = mod.main(["--quick", "--releases-out", str(out)])
    assert rc == 0
    assert not out.exists()  # --with-releases non passé -> pas de génération


def test_c56_quick_avec_releases_genere(tmp_path):
    mod = _load_check_all()
    out = tmp_path / "R.md"
    rc = mod.main(["--quick", "--with-releases", "--releases-out", str(out)])
    assert rc == 0
    content = out.read_text(encoding="utf-8")
    assert "Release notes" in content and "`" in content  # commits du vrai dépôt
