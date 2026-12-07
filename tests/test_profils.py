"""Tests des profils multi-utilisateurs (C20 P3, ADR-0006).

Couvre hermes_local/core/profils.py (création, switch, isolation A/B,
permissions, journal d'audit) et la CLI `profil add|list|use` de bout en bout
(BASE_DIR effectif par profil via HERMES_PROFIL, isolement des clés maître).
"""

import json
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

POSIX_ONLY = pytest.mark.skipif(sys.platform == "win32",
                                reason="chmod 0700/0600 non applicable sur Windows/NTFS")

ROOT = Path(__file__).resolve().parent.parent


def _run_cli(*args, tmp_path, extra_env=None):
    env = dict(os.environ)
    env["BASE_DIR"] = str(tmp_path / "base")
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    env.pop("HERMES_PROFIL", None)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=120,
    )


@pytest.fixture(autouse=True)
def _pas_de_profil_env(monkeypatch):
    """Aucun HERMES_PROFIL hérité de l'environnement pendant les tests unitaires."""
    monkeypatch.delenv("HERMES_PROFIL", raising=False)


# ----------------------------------------------------------------
# Tests unitaires de hermes_local.core.profils
# ----------------------------------------------------------------

def test_creer_profil_structure(tmp_path):
    from hermes_local.core.profils import creer_profil
    res = creer_profil("alice", base_dir=tmp_path)
    dossier = tmp_path / "profils" / "alice"
    assert dossier.is_dir()
    assert (dossier / ".master_key").is_file()
    assert res["nom"] == "alice"
    assert res["dossier"] == str(dossier)
    # La clé maître du profil est une clé Fernet valide
    from hermes_local.securite.crypto import LocalCrypto
    cle = (dossier / ".master_key").read_text(encoding="ascii").strip()
    LocalCrypto(key=cle, key_file=dossier / ".master_key")


def test_creer_profil_refuse_doublon_et_noms_invalides(tmp_path):
    from hermes_local.core.profils import ProfilError, creer_profil
    creer_profil("alice", base_dir=tmp_path)
    with pytest.raises(ProfilError):
        creer_profil("alice", base_dir=tmp_path)
    for nom in ("../escape", "a/b", "", ".", "..", "x" * 65, "espace ici"):
        with pytest.raises(ProfilError):
            creer_profil(nom, base_dir=tmp_path)
    # aucun dossier créé hors de profils/
    assert not (tmp_path / "escape").exists()


def test_lister_et_utiliser_profil(tmp_path):
    from hermes_local.core.profils import (creer_profil, lister_profils,
                                           profil_actif, utiliser_profil)
    assert lister_profils(base_dir=tmp_path) == []
    assert profil_actif(base_dir=tmp_path) is None
    creer_profil("alice", base_dir=tmp_path)
    creer_profil("bob", base_dir=tmp_path)
    noms = [p["nom"] for p in lister_profils(base_dir=tmp_path)]
    assert noms == ["alice", "bob"]
    assert all(not p["actif"] for p in lister_profils(base_dir=tmp_path))
    res = utiliser_profil("alice", base_dir=tmp_path)
    assert res["profil"] == "alice"
    assert profil_actif(base_dir=tmp_path) == "alice"
    actifs = [p["nom"] for p in lister_profils(base_dir=tmp_path) if p["actif"]]
    assert actifs == ["alice"]
    # actif.json à la racine de profils/, jamais dans un profil
    actif_file = tmp_path / "profils" / "actif.json"
    assert actif_file.is_file()
    assert json.loads(actif_file.read_text(encoding="utf-8"))["profil"] == "alice"


def test_utiliser_profil_inconnu_refuse(tmp_path):
    from hermes_local.core.profils import ProfilError, utiliser_profil
    with pytest.raises(ProfilError):
        utiliser_profil("inconnu", base_dir=tmp_path)


def test_hermes_profil_env_prioritaire(tmp_path, monkeypatch):
    from hermes_local.core.profils import creer_profil, profil_actif, utiliser_profil
    creer_profil("alice", base_dir=tmp_path)
    creer_profil("bob", base_dir=tmp_path)
    utiliser_profil("alice", base_dir=tmp_path)
    monkeypatch.setenv("HERMES_PROFIL", "bob")
    assert profil_actif(base_dir=tmp_path) == "bob"


def test_isolation_cles_a_b(tmp_path):
    """Aucune fuite entre profils : clés maître différentes, chiffrement croisé impossible."""
    from hermes_local.core.profils import creer_profil
    from hermes_local.securite.crypto import CryptoError, LocalCrypto
    creer_profil("alice", base_dir=tmp_path)
    creer_profil("bob", base_dir=tmp_path)
    ka = (tmp_path / "profils" / "alice" / ".master_key").read_text(encoding="ascii").strip()
    kb = (tmp_path / "profils" / "bob" / ".master_key").read_text(encoding="ascii").strip()
    assert ka != kb  # clés différentes
    alice = LocalCrypto(key=ka, key_file=tmp_path / "profils" / "alice" / ".master_key")
    bob = LocalCrypto(key=kb, key_file=tmp_path / "profils" / "bob" / ".master_key")
    token = alice.encrypt_text("donnée secrète d'alice")
    assert alice.decrypt_text(token) == "donnée secrète d'alice"
    with pytest.raises(CryptoError):
        bob.decrypt_text(token)  # bob ne peut PAS déchiffrer les données d'alice


def test_isolation_cles_meme_avec_hermes_master_key_partagee(tmp_path, monkeypatch):
    """Même avec HERMES_MASTER_KEY définie, chaque profil garde sa propre clé."""
    from hermes_local.core.profils import creer_profil
    from hermes_local.securite.crypto import LocalCrypto
    monkeypatch.setenv("HERMES_MASTER_KEY", LocalCrypto.generate_key())
    creer_profil("alice", base_dir=tmp_path)
    creer_profil("bob", base_dir=tmp_path)
    ka = (tmp_path / "profils" / "alice" / ".master_key").read_text(encoding="ascii").strip()
    kb = (tmp_path / "profils" / "bob" / ".master_key").read_text(encoding="ascii").strip()
    assert ka != kb
    assert ka != os.environ["HERMES_MASTER_KEY"]


def test_journal_audit(tmp_path):
    from hermes_local.core.profils import (creer_profil, lire_audit,
                                           utiliser_profil)
    creer_profil("alice", base_dir=tmp_path)
    creer_profil("bob", base_dir=tmp_path)
    utiliser_profil("alice", base_dir=tmp_path)
    audit = lire_audit(base_dir=tmp_path)
    actions = [(e["action"], e["profil"]) for e in audit]
    assert actions == [("creer", "alice"), ("creer", "bob"), ("utiliser", "alice")]
    assert all(e["ts"] for e in audit)  # horodaté
    # le journal est à la racine de profils/, en JSONL
    f = tmp_path / "profils" / "profils.jsonl"
    assert f.is_file()
    for ligne in f.read_text(encoding="utf-8").splitlines():
        json.loads(ligne)


@POSIX_ONLY
def test_permissions_fichiers(tmp_path):
    from hermes_local.core.profils import creer_profil, utiliser_profil
    creer_profil("alice", base_dir=tmp_path)
    utiliser_profil("alice", base_dir=tmp_path)
    pdir = tmp_path / "profils"
    dossier = pdir / "alice"
    assert stat.S_IMODE(pdir.stat().st_mode) == 0o700
    assert stat.S_IMODE(dossier.stat().st_mode) == 0o700
    assert stat.S_IMODE((dossier / ".master_key").stat().st_mode) == 0o600
    assert stat.S_IMODE((pdir / "actif.json").stat().st_mode) == 0o600
    assert stat.S_IMODE((pdir / "profils.jsonl").stat().st_mode) == 0o600


# ----------------------------------------------------------------
# Tests CLI de bout en bout (sous-processus, BASE_DIR isolé)
# ----------------------------------------------------------------

def test_cli_profil_add_list_use_cycle(tmp_path):
    r = _run_cli("profil", "add", "alice", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "alice" in r.stdout
    assert _run_cli("profil", "add", "alice", tmp_path=tmp_path).returncode == 1  # doublon
    assert _run_cli("profil", "add", "../x", tmp_path=tmp_path).returncode == 1  # nom invalide
    r = _run_cli("profil", "list", tmp_path=tmp_path)
    assert r.returncode == 0 and "alice" in r.stdout
    r = _run_cli("profil", "use", "alice", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    r = _run_cli("profil", "list", "--json", tmp_path=tmp_path)
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert data["actif"] == "alice"
    assert data["profils"][0]["actif"] is True
    assert _run_cli("profil", "use", "inconnu", tmp_path=tmp_path).returncode == 1
    # audit écrit à la racine de profils/
    audit = (tmp_path / "base" / "profils" / "profils.jsonl").read_text(encoding="utf-8")
    assert '"creer"' in audit and '"utiliser"' in audit


def test_cli_base_dir_effectif_par_profil(tmp_path):
    """HERMES_PROFIL=<nom> -> Config.BASE_DIR = <base>/profils/<nom> (sous-processus)."""
    assert _run_cli("profil", "add", "alice", tmp_path=tmp_path).returncode == 0
    assert _run_cli("profil", "add", "bob", tmp_path=tmp_path).returncode == 0
    code = ("import sys; sys.path.insert(0, '.'); "
            "from hermes_local.core.config import Config; "
            "print(Config.BASE_DIR); print(Config.profil_actif()); print(Config.MASTER_KEY_FILE)")
    for nom in ("alice", "bob"):
        r = subprocess.run(
            [sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT,
            env={**os.environ, "BASE_DIR": str(tmp_path / "base"),
                 "CACHE_DIR": str(tmp_path / "cache"),
                 "HERMES_PROFIL": nom},
            timeout=120,
        )
        assert r.returncode == 0, r.stderr
        base, actif, key = r.stdout.strip().splitlines()
        assert base == str(tmp_path / "base" / "profils" / nom)
        assert actif == nom
        assert key == str(tmp_path / "base" / "profils" / nom / ".master_key")
    # sans HERMES_PROFIL mais actif.json présent -> profil actif lu depuis le fichier
    assert _run_cli("profil", "use", "bob", tmp_path=tmp_path).returncode == 0
    env = {k: v for k, v in os.environ.items()
           if k not in ("HERMES_PROFIL", "HERMES_MASTER_KEY", "MISTRAL_API_KEY")}
    env["BASE_DIR"] = str(tmp_path / "base")
    env["CACHE_DIR"] = str(tmp_path / "cache")
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       cwd=ROOT, env=env, timeout=120)
    assert r.returncode == 0, r.stderr
    base, actif, _key = r.stdout.strip().splitlines()
    assert actif == "bob" and base.endswith(os.path.join("profils", "bob"))


def test_cli_isolation_chiffrement_a_b(tmp_path):
    """Un fichier chiffré sous le profil A est illisible sous le profil B (CLI réelle)."""
    assert _run_cli("profil", "add", "alice", tmp_path=tmp_path).returncode == 0
    assert _run_cli("profil", "add", "bob", tmp_path=tmp_path).returncode == 0
    secret = tmp_path / "secret.txt"
    secret.write_text("contenu secret d'alice", encoding="utf-8")
    r = _run_cli("encrypt", "--fichier", str(secret), tmp_path=tmp_path,
                 extra_env={"HERMES_PROFIL": "alice"})
    assert r.returncode == 0, r.stderr
    enc = tmp_path / "secret.txt.enc"
    assert enc.is_file()
    # alice peut relire
    r = _run_cli("decrypt", "--fichier", str(enc), "--stdout", tmp_path=tmp_path,
                 extra_env={"HERMES_PROFIL": "alice"})
    assert r.returncode == 0 and "contenu secret d'alice" in r.stdout
    # bob ne peut PAS (clé maître différente) : aucun clair ne fuite
    r = _run_cli("decrypt", "--fichier", str(enc), "--stdout", tmp_path=tmp_path,
                 extra_env={"HERMES_PROFIL": "bob"})
    assert r.returncode == 1
    assert "contenu secret" not in r.stdout


def test_cli_hermes_profil_inconnu_echoue_explicitement(tmp_path):
    r = _run_cli("status", tmp_path=tmp_path, extra_env={"HERMES_PROFIL": "inexistant"})
    assert r.returncode != 0
    assert "inexistant" in r.stderr  # message explicite, pas de repli silencieux


def test_cli_hermes_profil_nom_invalide_refuse(tmp_path):
    r = _run_cli("status", tmp_path=tmp_path, extra_env={"HERMES_PROFIL": "../x"})
    assert r.returncode != 0
    assert "invalide" in r.stderr


def test_cli_donnees_separees_par_profil(tmp_path):
    """Les tâches écrites sous un profil ne sont pas visibles sous l'autre.

    Sans --db explicite, le chemin par défaut dérive de Config (donc du profil
    actif) : la tâche d'alice atterrit dans profils/alice/, jamais à la racine.
    """
    assert _run_cli("profil", "add", "alice", tmp_path=tmp_path).returncode == 0
    assert _run_cli("profil", "add", "bob", tmp_path=tmp_path).returncode == 0
    r = _run_cli("taches", "add", "tache d'alice", tmp_path=tmp_path,
                 extra_env={"HERMES_PROFIL": "alice"})
    assert r.returncode == 0, r.stderr
    db_racine = tmp_path / "base" / "espace_prive" / "taches" / "taches.json"
    db_alice = tmp_path / "base" / "profils" / "alice" / "espace_prive" / "taches" / "taches.json"
    assert db_alice.is_file() and not db_racine.exists()
    # relue sous alice : la tâche est là
    r = _run_cli("taches", "list", tmp_path=tmp_path, extra_env={"HERMES_PROFIL": "alice"})
    assert r.returncode == 0 and "tache d'alice" in r.stdout
    # sous bob : la tâche d'alice n'apparaît pas (espace séparé)
    r = _run_cli("taches", "list", tmp_path=tmp_path, extra_env={"HERMES_PROFIL": "bob"})
    assert r.returncode == 0
    assert "tache d'alice" not in r.stdout
