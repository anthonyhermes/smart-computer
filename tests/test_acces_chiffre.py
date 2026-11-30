"""Accès local aux données chiffrées : decrypt --stdout et grep-enc (aucun clair écrit)."""

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["BASE_DIR"] = str(tmp_path / "base")
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120
    )


def test_decrypt_stdout_aucun_fichier_cree(tmp_path):
    secret = tmp_path / "secret.txt"
    secret.write_text("contenu top secret", encoding="utf-8")
    r = _run_cli("encrypt", "--fichier", str(secret), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    enc = tmp_path / "secret.txt.enc"
    avant = {p for p in tmp_path.rglob("*") if p.is_file()}
    r = _run_cli("decrypt", "--fichier", str(enc), "--stdout", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "contenu top secret" in r.stdout
    assert {p for p in tmp_path.rglob("*") if p.is_file()} == avant  # aucun fichier créé


def test_decrypt_binaire_refuse_stdout(tmp_path):
    src = tmp_path / "scan.pdf"
    src.write_bytes(b"%PDF-1.4\x00\xff binaire \x80")
    r = _run_cli("encrypt", "--fichier", str(src), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    r = _run_cli("decrypt", "--fichier", str(tmp_path / "scan.pdf.enc"), "--stdout", tmp_path=tmp_path)
    assert r.returncode == 2
    # le binaire se déchiffre bien vers un fichier
    r = _run_cli("decrypt", "--fichier", str(tmp_path / "scan.pdf.enc"),
                 "--sortie", str(tmp_path / "scan_out.pdf"), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "scan_out.pdf").read_bytes() == b"%PDF-1.4\x00\xff binaire \x80"


def test_grep_enc_trouve_sans_ecrire_de_clair(tmp_path):
    prive = tmp_path / "base" / "espace_prive" / "medical"
    prive.mkdir(parents=True)
    analyse = prive / "analyse.txt"
    analyse.write_text("Cholestérol total 2,4 g/L en 2025, en hausse.", encoding="utf-8")
    r = _run_cli("encrypt", "--fichier", str(analyse), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    analyse.unlink()  # seul le .enc reste
    enc = prive / "analyse.txt.enc"
    assert "Cholestérol" not in enc.read_text(encoding="ascii")  # le clair n'est pas dans le .enc

    r = _run_cli("grep-enc", "cholestérol", "--dossier", str(prive), "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data["erreurs"] == 0 and len(data["resultats"]) == 1
    assert "Cholestérol" in data["resultats"][0]["texte"]
    assert data["resultats"][0]["fichier"].endswith("analyse.txt.enc")
    assert not analyse.exists()  # aucun clair recréé


def test_decrypt_dir_puis_encrypt_dir_roundtrip(tmp_path):
    import stat
    prive = tmp_path / "base" / "espace_prive" / "banque"
    (prive / "sous").mkdir(parents=True)
    (prive / "releve.txt").write_text("IBAN FR76 solde 1234", encoding="utf-8")
    (prive / "sous" / "scan.pdf").write_bytes(b"%PDF-\x00\xff\x80 binaire")
    for f in (prive / "releve.txt", prive / "sous" / "scan.pdf"):
        r = _run_cli("encrypt", "--fichier", str(f), tmp_path=tmp_path)
        assert r.returncode == 0, r.stderr
        f.unlink()

    # répertoire de travail dédié, existant et non vide -> refus sans --force
    work = tmp_path / "work"
    work.mkdir()
    (work / "deja_la.txt").write_text("x", encoding="utf-8")
    r = _run_cli("decrypt-dir", "--dossier", str(prive), "--sortie", str(work), tmp_path=tmp_path)
    assert r.returncode == 2

    r = _run_cli("decrypt-dir", "--dossier", str(prive), "--sortie", str(work),
                 "--force", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert (work / "releve.txt").read_text(encoding="utf-8") == "IBAN FR76 solde 1234"
    assert (work / "sous" / "scan.pdf").read_bytes() == b"%PDF-\x00\xff\x80 binaire"
    if sys.platform != "win32":  # NTFS ne gère que le bit read-only
        assert stat.S_IMODE((work / "releve.txt").stat().st_mode) == 0o600
    assert not list(work.rglob("*.enc"))  # que du clair dans le dossier de travail

    # on rechiffre le dossier de travail en supprimant les clairs
    r = _run_cli("encrypt-dir", "--dossier", str(work), "--supprimer-clair", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    encs = sorted(p.name for p in work.rglob("*.enc"))
    assert encs == ["deja_la.txt.enc", "releve.txt.enc", "scan.pdf.enc"]
    assert not (work / "releve.txt").exists()

    # et on peut tout rouvrir ensuite
    r = _run_cli("decrypt-dir", "--dossier", str(work), "--sortie", str(tmp_path / "work2"),
                 tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "work2" / "releve.txt").read_text(encoding="utf-8") == "IBAN FR76 solde 1234"


@pytest.mark.skipif(sys.platform == "win32", reason="chmod 0o700 non supporté par NTFS")
def test_decrypt_dir_sortie_permissions_0700(tmp_path):
    """Red team : le répertoire de travail --sortie doit être 0700 (noms de fichiers non listables)."""
    prive = tmp_path / "base" / "espace_prive" / "medical"
    prive.mkdir(parents=True)
    f = prive / "avis_imposition_2024.txt"
    f.write_text("donnée fiscale", encoding="utf-8")
    assert _run_cli("encrypt", "--fichier", str(f), tmp_path=tmp_path).returncode == 0
    f.unlink()
    work = tmp_path / "work"
    r = _run_cli("decrypt-dir", "--dossier", str(prive), "--sortie", str(work), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert stat.S_IMODE(work.stat().st_mode) == 0o700
    assert stat.S_IMODE((work / "avis_imposition_2024.txt").stat().st_mode) == 0o600


def test_decrypt_dir_echec_partiel_code_retour_1(tmp_path):
    """Red team : un .enc corrompu ne doit pas faire retourner 0 (échec partiel visible)."""
    prive = tmp_path / "base" / "espace_prive" / "medical"
    prive.mkdir(parents=True)
    good = prive / "good.txt"
    good.write_text("ok", encoding="utf-8")
    assert _run_cli("encrypt", "--fichier", str(good), tmp_path=tmp_path).returncode == 0
    good.unlink()
    (prive / "corrompu.txt.enc").write_text("gAAAAAcorrompu", encoding="ascii")
    r = _run_cli("decrypt-dir", "--dossier", str(prive), "--sortie", str(tmp_path / "w"),
                 tmp_path=tmp_path)
    assert r.returncode == 1
    assert (tmp_path / "w" / "good.txt").read_text(encoding="utf-8") == "ok"  # le bon est déchiffré


def test_decrypt_dir_ignore_symlink_hors_dossier(tmp_path):
    """Red team : un symlink .enc pointant hors du dossier ne doit pas être suivi."""
    if sys.platform == "win32":
        pytest.skip("symlink Windows requiert un privilège admin (WinError 1314)")
    if not hasattr(os, "symlink"):
        pytest.skip("symlink indisponible sur cette plateforme")
    prive = tmp_path / "base" / "espace_prive" / "medical"
    prive.mkdir(parents=True)
    exterieur = tmp_path / "exterieur.enc"
    exterieur.write_text("gAAAAAxxxx", encoding="ascii")  # token invalide : échouerait si suivi
    os.symlink(exterieur, prive / "lien.enc")
    r = _run_cli("decrypt-dir", "--dossier", str(prive), "--sortie", str(tmp_path / "w2"),
                 tmp_path=tmp_path)
    assert r.returncode == 0  # le lien a été ignoré, pas suivi (sinon échec de déchiffrement)
    assert not list((tmp_path / "w2").rglob("lien*"))
