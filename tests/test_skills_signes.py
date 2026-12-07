"""Tests C10 P3 (lot7c-skills-signes) : skills signés Ed25519, registre contrôlé, pack/verify.

Couvre : signer_manifest/verifier_signature (roundtrip, manifest modifié, mauvaise clé),
verifier_registre legacy (tolère non signé, marqué non_signe) vs strict (rejette),
signature invalide rejetée dans les deux modes, fabriquer_pack/verifier_pack,
cmd_skill_verify / cmd_skill_pack (appel direct + CLI subprocess), scripts/signer_registre.py.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from hermes_local.espaces.skills import (
    cle_publique_hex,
    fabriquer_pack,
    generer_paire_cles,
    signer_manifest,
    signer_registre_data,
    verifier_pack,
    verifier_registre,
    verifier_signature,
)

ROOT = Path(__file__).resolve().parent.parent
REGISTRE = ROOT / "hermes_local" / "espaces" / "skills_registry.json"

MANIFEST = {"nom": "x", "version": "1.0", "entrypoint": "x:main",
            "permissions": [], "entrees": {}, "sorties": {}}


def _registre_tmp(tmp_path: Path, paire=None) -> Path:
    """Copie du registre embarqué dans tmp_path, signée si une paire est fournie."""
    data = json.loads(REGISTRE.read_text(encoding="utf-8"))
    if paire is not None:
        data = signer_registre_data(data, paire["privee_hex"])
    p = tmp_path / "registre.json"
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return p


# ---------------------------------------------------------------- signature Ed25519

def test_generer_paire_cles_et_roundtrip():
    paire = generer_paire_cles()
    assert len(bytes.fromhex(paire["privee_hex"])) == 32
    assert len(bytes.fromhex(paire["publique_hex"])) == 32
    assert cle_publique_hex(paire["privee_hex"]) == paire["publique_hex"]
    m = dict(MANIFEST)
    sig = signer_manifest(m, paire["privee_hex"])
    assert len(bytes.fromhex(sig)) == 64
    assert verifier_signature(m, sig, paire["publique_hex"])
    # le champ "signature" est exclu du contenu signé : il peut être embarqué
    assert verifier_signature({**m, "signature": sig}, sig, paire["publique_hex"])
    # la clé privée peut aussi être passée en bytes
    assert verifier_signature(m, signer_manifest(m, bytes.fromhex(paire["privee_hex"])),
                              paire["publique_hex"])


def test_manifest_modifie_invalide():
    paire = generer_paire_cles()
    sig = signer_manifest(dict(MANIFEST), paire["privee_hex"])
    modifie = dict(MANIFEST, version="2.0")
    assert not verifier_signature(modifie, sig, paire["publique_hex"])
    modifie2 = dict(MANIFEST, permissions=["write"])
    assert not verifier_signature(modifie2, sig, paire["publique_hex"])


def test_mauvaise_cle_rejet():
    p1, p2 = generer_paire_cles(), generer_paire_cles()
    sig = signer_manifest(dict(MANIFEST), p1["privee_hex"])
    assert not verifier_signature(dict(MANIFEST), sig, p2["publique_hex"])
    # signature ou clé mal formées -> False, jamais d'exception
    assert not verifier_signature(dict(MANIFEST), "zz", p1["publique_hex"])
    assert not verifier_signature(dict(MANIFEST), sig, "00" * 32)
    assert not verifier_signature(dict(MANIFEST), "abcd", p1["publique_hex"])


# ---------------------------------------------------------------- registre legacy / strict

def test_registre_embarque_legacy_ok_non_signe():
    """Le registre embarqué (non signé) passe en legacy et est marqué non_signe."""
    res = verifier_registre()
    assert res["ok"] and res["skills"] >= 50
    assert len(res["non_signe"]) == res["skills"]
    assert all(res["signatures"][s]["non_signe"] for s in res["non_signe"])


def test_registre_strict_rejette_non_signe(tmp_path):
    p = _registre_tmp(tmp_path)
    res = verifier_registre(p, strict=True)
    assert not res["ok"]
    assert res["erreurs"] and len(res["non_signe"]) == res["skills"]
    # legacy reste tolérant sur le même fichier
    assert verifier_registre(p, strict=False)["ok"]


def test_registre_signe_strict_ok(tmp_path):
    paire = generer_paire_cles()
    p = _registre_tmp(tmp_path, paire=paire)
    res = verifier_registre(p, strict=True)
    assert res["ok"] and not res["non_signe"]
    assert res["cle_publique"] == paire["publique_hex"]
    assert all(s["signee"] and s["valide"] for s in res["signatures"].values())


def test_registre_signe_puis_modifie_rejette(tmp_path):
    paire = generer_paire_cles()
    p = _registre_tmp(tmp_path, paire=paire)
    data = json.loads(p.read_text(encoding="utf-8"))
    data["skills"][0]["confiance"] = 4  # tampering post-signature
    p.write_text(json.dumps(data), encoding="utf-8")
    assert not verifier_registre(p, strict=True)["ok"]
    assert not verifier_registre(p)["ok"]  # invalide aussi en legacy


def test_registre_signe_mauvaise_cle_publique_rejette(tmp_path):
    paire = generer_paire_cles()
    autre = generer_paire_cles()
    p = _registre_tmp(tmp_path, paire=paire)
    data = json.loads(p.read_text(encoding="utf-8"))
    data["cle_publique"] = autre["publique_hex"]  # substitution de clé
    p.write_text(json.dumps(data), encoding="utf-8")
    assert not verifier_registre(p)["ok"]


def test_registre_introuvable():
    res = verifier_registre(Path("/nonexistent/registre.json"))
    assert not res["ok"] and res["skills"] == 0


# ---------------------------------------------------------------- pack signé

def test_pack_roundtrip_et_tampering():
    paire = generer_paire_cles()
    data = json.loads(REGISTRE.read_text(encoding="utf-8"))
    pack = fabriquer_pack(data, paire["privee_hex"])
    assert pack["format"] == "hermes-skills-pack"
    assert pack["cle_publique"] == paire["publique_hex"]
    res = verifier_pack(pack)
    assert res["ok"] and res["skills"] >= 50 and res["pack"]
    # tampering sur une entrée du registre embarqué -> rejet (signature globale)
    pack2 = json.loads(json.dumps(pack))
    pack2["registre"]["skills"][0]["description"] = "modifié"
    assert not verifier_pack(pack2)["ok"]
    # tampering sur la signature globale
    pack3 = json.loads(json.dumps(pack))
    pack3["signature"] = "00" * 64
    assert not verifier_pack(pack3)["ok"]
    # format inconnu
    assert not verifier_pack({"format": "autre"})["ok"]


# ---------------------------------------------------------------- CLI (handlers + subprocess)

def test_cmd_skill_verify_legacy_ok_strict_ko():
    from hermes_local.cli_skills import cmd_skill_verify

    class A:
        registre = None
        strict = False
        json = True

    class B:
        registre = None
        strict = True
        json = False

    assert cmd_skill_verify(A()) == 0          # registre embarqué non signé, legacy
    assert cmd_skill_verify(B()) == 1          # même registre, strict -> rejeté


def test_cmd_skill_verify_registre_signe_ok(tmp_path):
    from hermes_local.cli_skills import cmd_skill_verify
    p = _registre_tmp(tmp_path, paire=generer_paire_cles())

    class A:
        registre = str(p)
        strict = True
        json = False

    assert cmd_skill_verify(A()) == 0


def test_cmd_skill_pack_puis_verify(tmp_path, monkeypatch):
    from hermes_local.cli_skills import cmd_skill_pack, cmd_skill_verify
    paire = generer_paire_cles()
    monkeypatch.setenv("HERMES_SKILLS_PRIVATE_KEY", paire["privee_hex"])
    pack_path = tmp_path / "pack.json"

    class P:
        registre = None
        sortie = str(pack_path)

    assert cmd_skill_pack(P()) == 0
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    assert pack["format"] == "hermes-skills-pack" and pack["signature"]
    assert pack["cle_publique"] == paire["publique_hex"]

    class V:
        registre = str(pack_path)
        strict = True
        json = True

    assert cmd_skill_verify(V()) == 0


def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    return subprocess.run([sys.executable, str(ROOT / "cli.py"), *args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120)


def test_cli_skill_verify_subprocess(tmp_path):
    r = _run_cli("skill", "verify", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr  # legacy : registre embarqué non signé toléré
    assert "62" in r.stdout or "skill(s)" in r.stdout
    r_strict = _run_cli("skill", "verify", "--strict", tmp_path=tmp_path)
    assert r_strict.returncode == 1  # strict : non signé rejeté
    r_json = _run_cli("skill", "verify", "--json", tmp_path=tmp_path)
    assert r_json.returncode == 0
    data = json.loads(r_json.stdout)
    assert data["ok"] and data["non_signe"]


def test_cli_help_mentionne_skill(tmp_path):
    r = _run_cli("--help", tmp_path=tmp_path)
    assert r.returncode == 0 and "skill" in r.stdout


def test_cli_skill_pack_subprocess_puis_verify(tmp_path):
    paire = generer_paire_cles()
    env = dict(os.environ)
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env["BASE_DIR"] = str(tmp_path / "base")
    env["HERMES_SKILLS_PRIVATE_KEY"] = paire["privee_hex"]
    pack_path = tmp_path / "pack.json"
    r = subprocess.run([sys.executable, str(ROOT / "cli.py"), "skill", "pack",
                        "--sortie", str(pack_path)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120)
    assert r.returncode == 0, r.stderr
    assert paire["publique_hex"] in r.stdout
    r2 = _run_cli("skill", "verify", "--registre", str(pack_path), tmp_path=tmp_path)
    assert r2.returncode == 0, r2.stderr


# ---------------------------------------------------------------- script signer_registre.py

def test_signer_registre_script(tmp_path, monkeypatch):
    paire = generer_paire_cles()
    monkeypatch.setenv("HERMES_SKILLS_PRIVATE_KEY", paire["privee_hex"])
    src = tmp_path / "reg.json"
    src.write_text(json.dumps({"version": 5, "skills": [
        {"id": "s1", "description": "d", "params": {}, "write": False, "confiance": 1}]}),
        encoding="utf-8")
    dst = tmp_path / "signe.json"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "signer_registre.py"),
                        "--registre", str(src), "--sortie", str(dst)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, timeout=120)
    assert r.returncode == 0, r.stderr
    assert paire["publique_hex"] in r.stdout  # clé publique affichée
    data = json.loads(dst.read_text(encoding="utf-8"))
    assert data["cle_publique"] == paire["publique_hex"]
    assert data["skills"][0]["signature"]
    res = verifier_registre(dst, strict=True)
    assert res["ok"] and res["skills"] == 1


def test_signer_registre_script_genere_paire_si_pas_de_env(tmp_path, monkeypatch):
    monkeypatch.delenv("HERMES_SKILLS_PRIVATE_KEY", raising=False)
    src = tmp_path / "reg.json"
    src.write_text(json.dumps({"version": 5, "skills": [
        {"id": "s1", "description": "d", "params": {}, "write": False, "confiance": 1}]}),
        encoding="utf-8")
    dst = tmp_path / "signe.json"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "signer_registre.py"),
                        "--registre", str(src), "--sortie", str(dst)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, timeout=120)
    assert r.returncode == 0, r.stderr
    assert "Clé publique Ed25519" in r.stdout
    assert "Clé privée Ed25519" in r.stderr  # affichée une seule fois, jamais écrite dans le fichier
    data = json.loads(dst.read_text(encoding="utf-8"))
    assert "privee" not in json.dumps(data)
    assert verifier_registre(dst, strict=True)["ok"]
