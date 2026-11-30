"""Itération 10min #24 — C92 : README documente scripts/ (synchro testée)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_c92_readme_liste_tous_les_scripts():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    scripts = sorted(p.name for p in (ROOT / "scripts").glob("*.py"))
    assert scripts, "aucun script trouvé"
    manquants = [s for s in scripts if s not in readme]
    assert not manquants, f"scripts non documentés dans README.md: {manquants}"


def test_c92_section_scripts_presente():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "## 🧰 Scripts utilitaires" in readme
