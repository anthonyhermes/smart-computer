"""Tests C17 : artefacts de release signée.

- SHA256SUMS vérifiable (test pur Python cross-platform + scripts/verify_release.sh
  quand un shell POSIX est disponible) ;
- workflow .github/workflows/release.yml présent et complet (tags v*, cosign
  OIDC keyless, fallback GPG, attestation) ;
- scripts/verify_release.sh présent et fonctionnel.
"""

import hashlib
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _ecrire_sha256sums(dossier: Path) -> Path:
    """Génère un manifeste SHA256SUMS (format sha256sum) pour les fichiers du dossier."""
    lignes = []
    for f in sorted(dossier.iterdir()):
        if f.is_file() and f.name != "SHA256SUMS":
            h = hashlib.sha256(f.read_bytes()).hexdigest()
            lignes.append(f"{h}  ./{f.name}")
    man = dossier / "SHA256SUMS"
    # LF impératif (comme la CI Linux) : write_text avec newline explicite
    man.write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
    return man


def _verifier_sha256sums_python(manifeste: Path):
    """Vérification pure Python, cross-platform (miroir de scripts/verify_release.sh)."""
    dossier = manifeste.parent
    erreurs = []
    for ligne in manifeste.read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne:
            continue
        attendu, _, chemin = ligne.partition("  ")
        cible = dossier / chemin.removeprefix("./")
        if not cible.is_file():
            erreurs.append(f"absent: {chemin}")
        elif hashlib.sha256(cible.read_bytes()).hexdigest() != attendu:
            erreurs.append(f"intégrité rompue: {chemin}")
    return not erreurs, erreurs


def _fabrique_release(tmp_path: Path) -> Path:
    """Dossier 'release' factice : 2 artefacts + SHA256SUMS."""
    (tmp_path / "setup_hermes_ubuntu.sh").write_bytes(b"#!/bin/sh\necho ubuntu\n")
    (tmp_path / "setup_hermes.exe").write_bytes(b"MZ...fake\n")
    return _ecrire_sha256sums(tmp_path)


def test_sha256sums_verifiable_python(tmp_path):
    man = _fabrique_release(tmp_path)
    ok, erreurs = _verifier_sha256sums_python(man)
    assert ok, erreurs


def test_sha256sums_detecte_tampon(tmp_path):
    man = _fabrique_release(tmp_path)
    (tmp_path / "setup_hermes.exe").write_bytes(b"MZ...MODIFIE\n")
    ok, erreurs = _verifier_sha256sums_python(man)
    assert not ok and any("setup_hermes.exe" in e for e in erreurs)


def test_sha256sums_detecte_fichier_absent(tmp_path):
    man = _fabrique_release(tmp_path)
    (tmp_path / "setup_hermes_ubuntu.sh").unlink()
    ok, erreurs = _verifier_sha256sums_python(man)
    assert not ok and any("absent" in e for e in erreurs)


@pytest.mark.skipif(shutil.which("sh") is None, reason="pas de shell POSIX (sh) disponible")
def test_verify_release_sh_valide(tmp_path):
    """Le script shell accepte un manifeste correct."""
    man = _fabrique_release(tmp_path)
    script = ROOT / "scripts" / "verify_release.sh"
    assert script.is_file()
    res = subprocess.run(["sh", str(script), str(man), str(tmp_path)],
                         capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr
    assert "OK" in res.stdout


@pytest.mark.skipif(shutil.which("sh") is None, reason="pas de shell POSIX (sh) disponible")
def test_verify_release_sh_rejette_tampon(tmp_path):
    """Le script shell rejette un artefact modifié (code de sortie non nul)."""
    man = _fabrique_release(tmp_path)
    (tmp_path / "setup_hermes.exe").write_bytes(b"MZ...MODIFIE\n")
    script = ROOT / "scripts" / "verify_release.sh"
    res = subprocess.run(["sh", str(script), str(man), str(tmp_path)],
                         capture_output=True, text=True, timeout=60)
    assert res.returncode != 0


@pytest.mark.skipif(shutil.which("sh") is None, reason="pas de shell POSIX (sh) disponible")
def test_verify_release_sh_manifeste_absent(tmp_path):
    script = ROOT / "scripts" / "verify_release.sh"
    res = subprocess.run(["sh", str(script), str(tmp_path / "NOPE"), str(tmp_path)],
                         capture_output=True, text=True, timeout=60)
    assert res.returncode == 2


def test_verify_release_sh_present_et_syntaxe():
    script = ROOT / "scripts" / "verify_release.sh"
    txt = script.read_text(encoding="utf-8")
    assert "sha256sum" in txt and "shasum" in txt  # Linux + macOS
    assert "SHA256SUMS" in txt
    if shutil.which("sh") is not None:
        res = subprocess.run(["sh", "-n", str(script)], capture_output=True, text=True)
        assert res.returncode == 0, res.stderr


def test_workflow_release_yml_present_et_complet():
    wf = ROOT / ".github" / "workflows" / "release.yml"
    assert wf.is_file(), "workflow release.yml absent"
    txt = wf.read_text(encoding="utf-8")
    # Déclenchement sur tags v*
    assert "tags:" in txt and "'v*'" in txt
    # Manifeste SHA256SUMS généré et vérifié
    assert "SHA256SUMS" in txt
    assert "verify_release.sh" in txt
    # Signature cosign OIDC keyless (id-token: write) + attestation
    assert "id-token: write" in txt
    assert "cosign sign-blob" in txt
    assert "attest-blob" in txt
    # Fallback GPG
    assert "GPG_PRIVATE_KEY" in txt and "gpg" in txt.lower()
    # Publication sur la release
    assert "gh release upload" in txt
    # tests.yml reste présent et intact (workflow release.yml est un fichier neuf dédié)
    assert (ROOT / ".github" / "workflows" / "tests.yml").is_file()


def test_workflow_release_yml_yaml_valide():
    yaml = pytest.importorskip("yaml")
    wf = ROOT / ".github" / "workflows" / "release.yml"
    d = yaml.safe_load(wf.read_text(encoding="utf-8"))
    assert "signer" in d["jobs"]
    on = d.get("on", d.get(True))
    assert "v*" in on["push"]["tags"]
    assert d["permissions"]["id-token"] == "write"
