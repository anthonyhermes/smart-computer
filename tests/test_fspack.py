"""Tests du dernier jalon `distribution` : spec fspack + build installateurs (dry-run)."""
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "scripts/packaging/fspack/fspack.json"
BUILD = ROOT / "scripts/packaging/build_installers.sh"
CHECK = ROOT / "scripts/packaging/check_installers.py"


def test_spec_fspack_valide():
    r = subprocess.run(["python3", str(CHECK), str(SPEC)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    assert spec["product"]["name"] == "hermes-local"
    assert {t["format"] for t in spec["targets"]} == {"deb", "nsis-exe"}


def test_build_installers_dry_run_par_defaut():
    r = subprocess.run(["sh", str(BUILD)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "DRY-RUN" in r.stdout
    assert "--apply" in r.stdout


def test_check_installers_dossier_vide_en_erreur(tmp_path):
    r = subprocess.run(["python3", str(CHECK), str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 1
    assert "aucun installateur" in r.stderr


def test_check_installers_artifacts_et_manifest(tmp_path):
    art = tmp_path / "hermes-local_0.6.0_amd64.deb"
    art.write_bytes(b"FAKE-DEB-NON-VIDE")
    import hashlib
    h = hashlib.sha256(art.read_bytes()).hexdigest()
    (tmp_path / "SHA256SUMS").write_text(f"{h}  {art.name}\n", encoding="utf-8")
    r = subprocess.run(["python3", str(CHECK), str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    # manifeste corrompu -> échec
    (tmp_path / "SHA256SUMS").write_text(f"{'0'*64}  {art.name}\n", encoding="utf-8")
    r2 = subprocess.run(["python3", str(CHECK), str(tmp_path)], capture_output=True, text=True)
    assert r2.returncode == 1 and "intégrité" in r2.stderr


def test_distribution_sortie_des_futurs():
    from hermes_local.espaces.registry import DOMAINES_FUTURS
    assert "distribution" not in DOMAINES_FUTURS
