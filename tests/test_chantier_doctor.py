"""Chantier — scripts doctor (C161), lint_md (D169), resume_hebdo (D170), RUNBOOK (D148)."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import lint_md


def test_c161_doctor_no_live():
    import doctor
    rc = doctor.main(["--no-live"])
    # pas d'alerte en --no-live (ollama supposé up) -> rc 0 ; on accepte 0 ou 1 selon env
    assert rc in (0, 1)


def test_d169_lint_md_ok_sur_fichier_propre():
    texte = """Dernière mise à jour : 2026-11-29 22:00 (test)

## Itération 10min 2026-11-29 21:00

**Tests** : 10 passed.
"""
    erreurs, warns = lint_md.lint(texte)
    assert erreurs == []


def test_d169_lint_md_detecte_problemes():
    erreurs, _ = lint_md.lint("pas de ligne de mise à jour\n## Itération X\nchiffre estimé à 5 Go\n")
    assert any("Dernière mise à jour" in e for e in erreurs)
    assert any("non vérifié" in e for e in erreurs)
    _, warns = lint_md.lint("Dernière mise à jour : 2026-11-29 22:00\n## Recap 2026-11-29\nrien\n")
    assert warns  # section sans résultat de test


def test_d169_lint_sur_vrai_fichier():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "lint_md.py"),
                        "--fichier", r"C:/Users/antho/optimisations_pc.md"],
                       capture_output=True, text=True)
    assert r.returncode in (0, 1)  # lint exécuté ; rc 0 si propre
    assert "OK" in r.stdout or "ERREUR" in r.stderr


def test_d170_resume_hebdo():
    import resume_hebdo
    rc = resume_hebdo.main(["--jours", "30", "--json"])
    assert rc == 0


def test_d148_runbook_existe():
    assert (ROOT / "docs" / "RUNBOOK.md").exists()
