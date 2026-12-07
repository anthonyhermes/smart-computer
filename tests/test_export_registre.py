"""Tests C10 P3 (lot8f-depot-skills) : export du registre signé vers le dépôt hermes-skills.

Couvre scripts/export_registre_signe.py (API importable + subprocess) :
- export local : structure (skills/<id>.json, registre.json, SHA256SUMS, README.md),
  chaque skill vérifie (verifier_signature), registre globalement signé (cle_publique),
  SHA256SUMS vérifiable, déterminisme de l'export ;
- tests négatifs : manifest modifié -> rejet, registre modifié -> rejet (signature globale
  + verifier_registre strict) ;
- clé depuis HERMES_SKILLS_PRIVATE_KEY ou paire générée (clé privée jamais écrite dans les
  fichiers exportés, affichée une seule fois sur stderr) ;
- push vers HERMES_SKILLS_REPO (dépôt git local factice en test) : clone + commit + push,
  re-run idempotent.

Ne modifie pas hermes_local/espaces/skills.py : uniquement son API publique
(generer_paire_cles, cle_publique_hex, signer_manifest, verifier_signature, verifier_registre).
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import export_registre_signe as export_mod  # noqa: E402
from hermes_local.espaces.skills import (  # noqa: E402
    cle_publique_hex,
    generer_paire_cles,
    verifier_registre,
    verifier_signature,
)

REGISTRE = ROOT / "hermes_local" / "espaces" / "skills_registry.json"


def _registre_source() -> dict:
    return json.loads(REGISTRE.read_text(encoding="utf-8"))


def _export(tmp_path: Path, paire=None, registre: dict = None) -> tuple:
    """Export via l'API importable ; retourne (cible, paire, registre_signé)."""
    paire = paire or generer_paire_cles()
    cible = tmp_path / "depot"
    resume = export_mod.exporter_registre(registre or _registre_source(), paire["privee_hex"], cible)
    reg_signe = json.loads((cible / "registre.json").read_text(encoding="utf-8"))
    return cible, paire, resume, reg_signe


def _verifier_sha256sums(dossier: Path):
    """Vérification pure Python de SHA256SUMS (miroir de `sha256sum -c`)."""
    erreurs = []
    lignes = (dossier / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    assert lignes, "SHA256SUMS vide"
    for ligne in lignes:
        attendu, sep, chemin = ligne.partition("  ")
        assert sep == "  " and len(attendu) == 64, f"ligne mal formée: {ligne!r}"
        cible = dossier / chemin.removeprefix("./")
        if not cible.is_file():
            erreurs.append(f"absent: {chemin}")
        elif hashlib.sha256(cible.read_bytes()).hexdigest() != attendu:
            erreurs.append(f"intégrité rompue: {chemin}")
    return not erreurs, erreurs


# ---------------------------------------------------------------- export local : structure + signatures

def test_export_structure_et_chaque_skill_verifie(tmp_path):
    cible, paire, resume, reg = _export(tmp_path)
    source = _registre_source()
    ids = [s["id"] for s in source["skills"]]

    # structure du dépôt
    assert (cible / "registre.json").is_file()
    assert (cible / "SHA256SUMS").is_file()
    assert (cible / "README.md").is_file()
    assert (cible / "skills").is_dir()
    assert resume["skills"] == len(ids) >= 50
    assert sorted(p.name for p in (cible / "skills").glob("*.json")) == sorted(f"{i}.json" for i in ids)

    # registre global signé : cle_publique + signature globale Ed25519
    assert reg["format"] == "hermes-skills-registre"
    assert reg["cle_publique"] == paire["publique_hex"] == resume["cle_publique"]
    assert verifier_signature(reg, reg["signature"], reg["cle_publique"])

    # chaque entrée du registre signée et vérifiable (verifier_registre strict)
    res = verifier_registre(cible / "registre.json", strict=True)
    assert res["ok"] and res["skills"] == len(ids) and not res["non_signe"]

    # chaque fichier skills/<id>.json = manifeste + signature vérifiable
    for e in source["skills"]:
        m = json.loads((cible / "skills" / f"{e['id']}.json").read_text(encoding="utf-8"))
        assert m["id"] == e["id"] and m["description"] == e["description"]
        assert m["signature"] and verifier_signature(m, m["signature"], reg["cle_publique"])
        # le fichier est identique à l'entrée signée du registre global
        entree = next(x for x in reg["skills"] if x["id"] == e["id"])
        assert m == entree

    # README du dépôt publie la clé publique et les commandes de vérification
    readme = (cible / "README.md").read_text(encoding="utf-8")
    assert paire["publique_hex"] in readme
    assert "sha256sum -c SHA256SUMS" in readme
    assert "skill verify --registre registre.json --strict" in readme


def test_sha256sums_verifiable_puis_tampon_detecte(tmp_path):
    cible, _, _, _ = _export(tmp_path)
    ok, erreurs = _verifier_sha256sums(cible)
    assert ok, erreurs
    # tous les fichiers du dépôt sont couverts (sauf SHA256SUMS lui-même)
    couverts = {l.partition("  ")[2].removeprefix("./")
                for l in (cible / "SHA256SUMS").read_text(encoding="utf-8").splitlines()}
    attendus = {"README.md", "registre.json"} | {f"skills/{p.name}" for p in (cible / "skills").glob("*.json")}
    assert couverts == attendus
    # test négatif : un manifest modifié casse SHA256SUMS
    f = cible / "skills" / sorted(p.name for p in (cible / "skills").glob("*.json"))[0]
    f.write_text(f.read_text(encoding="utf-8").replace('"confiance"', '"confiance_modifie"'), encoding="utf-8")
    ok2, erreurs2 = _verifier_sha256sums(cible)
    assert not ok2 and any("skills/" in e for e in erreurs2)


def test_registre_global_signe_puis_modifie_rejete(tmp_path):
    cible, paire, _, reg = _export(tmp_path)
    # tampering sur une entrée du registre -> signature globale invalide + verifier_registre strict KO
    reg2 = json.loads(json.dumps(reg))
    reg2["skills"][0]["description"] = "modifié"
    assert not verifier_signature(reg2, reg2["signature"], reg2["cle_publique"])
    p = cible / "registre_modifie.json"
    p.write_text(json.dumps(reg2, ensure_ascii=False), encoding="utf-8")
    assert not verifier_registre(p, strict=True)["ok"]
    assert not verifier_registre(p)["ok"]  # invalide aussi en legacy (signature invalide)
    # substitution de clé publique -> rejet
    autre = generer_paire_cles()
    reg3 = json.loads(json.dumps(reg))
    reg3["cle_publique"] = autre["publique_hex"]
    assert not verifier_signature(reg3, reg3["signature"], reg3["cle_publique"])


def test_manifest_skill_modifie_rejete(tmp_path):
    """Test négatif : un fichier skills/<id>.json modifié ne vérifie plus (verifier_signature)."""
    cible, paire, _, reg = _export(tmp_path)
    f = cible / "skills" / f"{reg['skills'][0]['id']}.json"
    m = json.loads(f.read_text(encoding="utf-8"))
    sig = m["signature"]
    assert verifier_signature(m, sig, reg["cle_publique"])
    m["confiance"] = 4  # tampering post-signature
    assert not verifier_signature(m, sig, reg["cle_publique"])
    m2 = json.loads(f.read_text(encoding="utf-8"))
    m2["signature"] = "00" * 64
    assert not verifier_signature(m2, m2["signature"], reg["cle_publique"])


def test_export_deterministe(tmp_path):
    """Même registre + même clé => mêmes octets (SHA256SUMS identiques)."""
    paire = generer_paire_cles()
    c1, _, _, _ = _export(tmp_path / "a", paire)
    c2, _, _, _ = _export(tmp_path / "b", paire)
    assert (c1 / "SHA256SUMS").read_bytes() == (c2 / "SHA256SUMS").read_bytes()
    assert (c1 / "registre.json").read_bytes() == (c2 / "registre.json").read_bytes()
    # une autre clé -> signatures différentes
    c3, _, _, _ = _export(tmp_path / "c")
    assert (c1 / "registre.json").read_bytes() != (c3 / "registre.json").read_bytes()


# ---------------------------------------------------------------- clé + ids

def test_charger_cle_privee_env_ou_generee():
    paire = generer_paire_cles()
    cle, generee = export_mod.charger_cle_privee({"HERMES_SKILLS_PRIVATE_KEY": paire["privee_hex"]})
    assert (cle, generee) == (paire["privee_hex"], False)
    cle2, generee2 = export_mod.charger_cle_privee({})
    assert generee2 and len(bytes.fromhex(cle2)) == 32
    assert cle_publique_hex(cle2)


def test_export_refuse_id_non_sur(tmp_path):
    paire = generer_paire_cles()
    registre = {"version": 1, "skills": [
        {"id": "ok_skill", "description": "d", "params": {}, "write": False, "confiance": 1},
        {"id": "../evil", "description": "d", "params": {}, "write": False, "confiance": 1},
    ]}
    with pytest.raises(ValueError):
        export_mod.exporter_registre(registre, paire["privee_hex"], tmp_path / "depot")
    # doublon aussi refusé
    registre["skills"][1]["id"] = "ok_skill"
    with pytest.raises(ValueError):
        export_mod.exporter_registre(registre, paire["privee_hex"], tmp_path / "depot")


# ---------------------------------------------------------------- CLI subprocess

def _run_export(*args, env_extra=None, tmp_path=None):
    env = dict(os.environ)
    env["CACHE_DIR"] = str((tmp_path or Path("/tmp")) / "cache")
    env["BASE_DIR"] = str((tmp_path or Path("/tmp")) / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    env.pop("HERMES_SKILLS_REPO", None)
    env.pop("HERMES_SKILLS_PRIVATE_KEY", None)
    if env_extra:
        env.update(env_extra)
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "export_registre_signe.py"), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace",
                          cwd=ROOT, env=env, timeout=180)


def test_cli_export_local_avec_cle_env(tmp_path):
    paire = generer_paire_cles()
    cible = tmp_path / "depot"
    r = _run_export("--cible", str(cible),
                    env_extra={"HERMES_SKILLS_PRIVATE_KEY": paire["privee_hex"]}, tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    nb_skills = len(_registre_source()["skills"])  # compté depuis le registre (évolue avec les lots)
    assert f"{nb_skills} skill(s)" in r.stdout and paire["publique_hex"] in r.stdout
    assert "pas de push" in r.stdout
    assert paire["privee_hex"] not in r.stdout + r.stderr  # clé privée jamais affichée si env
    reg = json.loads((cible / "registre.json").read_text(encoding="utf-8"))
    assert reg["cle_publique"] == paire["publique_hex"]
    assert verifier_signature(reg, reg["signature"], reg["cle_publique"])
    # la clé privée n'est écrite dans AUCUN fichier exporté
    for p in cible.rglob("*"):
        if p.is_file():
            assert paire["privee_hex"] not in p.read_text(encoding="utf-8", errors="replace")


def test_cli_export_genere_paire_si_pas_de_env(tmp_path):
    cible = tmp_path / "depot"
    r = _run_export("--cible", str(cible), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "Clé publique Ed25519" in r.stdout
    assert "Clé privée Ed25519" in r.stderr  # affichée une seule fois, sur stderr
    privee = r.stderr.split("jamais dans le dépôt) : ")[1].split()[0]
    assert len(bytes.fromhex(privee)) == 32
    reg = json.loads((cible / "registre.json").read_text(encoding="utf-8"))
    assert reg["cle_publique"] == cle_publique_hex(privee)
    for p in cible.rglob("*"):  # jamais écrite dans un fichier
        if p.is_file():
            assert privee not in p.read_text(encoding="utf-8", errors="replace")


def test_cli_registre_introuvable(tmp_path):
    r = _run_export("--registre", str(tmp_path / "absent.json"), "--cible", str(tmp_path / "d"),
                    tmp_path=tmp_path)
    assert r.returncode == 2


@pytest.mark.skipif(shutil.which("git") is None, reason="git indisponible")
def test_cli_push_vers_hermes_skills_repo_local(tmp_path):
    """HERMES_SKILLS_REPO renseigné -> clone + export + commit + push (dépôt git local factice)."""
    # dépôt "distant" factice : bare + commit initial sur main
    distant = tmp_path / "remote.git"
    subprocess.run(["git", "init", "--bare", "-q", "-b", "main", str(distant)], check=True)
    graine = tmp_path / "graine"
    subprocess.run(["git", "clone", "-q", str(distant), str(graine)], check=True)
    subprocess.run(["git", "-C", str(graine), "config", "user.email", "t@t"], check=True)
    subprocess.run(["git", "-C", str(graine), "config", "user.name", "t"], check=True)
    (graine / "README.md").write_text("init\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(graine), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(graine), "commit", "-qm", "init"], check=True)
    subprocess.run(["git", "-C", str(graine), "push", "-q", "origin", "HEAD:main"], check=True)

    paire = generer_paire_cles()
    cible = tmp_path / "clone"
    env = {"HERMES_SKILLS_PRIVATE_KEY": paire["privee_hex"], "HERMES_SKILLS_REPO": str(distant)}
    r = _run_export("--cible", str(cible), env_extra=env, tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "poussé" in r.stdout and "commit" in r.stdout

    def git(*args):
        return subprocess.run(["git", "-C", str(distant), *args],
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              check=True).stdout
    fichiers = git("ls-tree", "-r", "--name-only", "main").splitlines()
    assert "registre.json" in fichiers and "SHA256SUMS" in fichiers and "README.md" in fichiers
    assert len([f for f in fichiers if f.startswith("skills/")]) == len(_registre_source()["skills"])
    log = git("log", "--oneline", "main")
    assert "export du registre signé" in log
    # le registre poussé vérifie en strict avec la clé publique publiée
    reg = json.loads(git("show", "main:registre.json"))
    assert verifier_signature(reg, reg["signature"], paire["publique_hex"])

    # re-run idempotent : mêmes registre + clé => aucun nouveau commit
    nb_avant = len(log.strip().splitlines())
    r2 = _run_export("--cible", str(cible), env_extra=env, tmp_path=tmp_path)
    assert r2.returncode == 0, r2.stderr
    assert "aucun changement" in r2.stdout
    log2 = git("log", "--oneline", "main")
    assert len(log2.strip().splitlines()) == nb_avant


@pytest.mark.skipif(shutil.which("git") is None, reason="git indisponible")
def test_cli_push_refuse_cible_non_vide_non_git(tmp_path):
    """Sans clone possible (cible non vide et non git), le push échoue proprement (rc=3)."""
    cible = tmp_path / "occupee"
    cible.mkdir()
    (cible / "fichier.txt").write_text("x", encoding="utf-8")
    paire = generer_paire_cles()
    r = _run_export("--cible", str(cible),
                    env_extra={"HERMES_SKILLS_PRIVATE_KEY": paire["privee_hex"],
                               "HERMES_SKILLS_REPO": str(tmp_path / "inexistant.git")},
                    tmp_path=tmp_path)
    assert r.returncode == 3
    assert "impossible" in r.stderr
