"""Tests C16 : audit chaine du journal JSONL (prev/hash) + verifier_chaine.

Couvre : chaine OK sur plusieurs evenements, detection d'une ligne modifiee
(test negatif), suppression d'une ligne, lignes legacy non chainees tolerees,
et integration dans run_doctor()/format_texte (section "audit").
"""

import json

import pytest

from hermes_local.systeme.observabilite import (
    GENESIS,
    _hash_contenu,
    _serialise,
    log_event,
    verifier_chaine,
)


def _journal(tmp_path, monkeypatch):
    """Redirige le journal vers un LOGS_DIR temporaire ; retourne le chemin."""
    from hermes_local.core.config import Config
    logs = tmp_path / "logs"
    monkeypatch.setattr(Config, "LOGS_DIR", logs)
    return logs / "events.jsonl"


def _lignes(chemin):
    return [json.loads(l) for l in chemin.read_text(encoding="utf-8").splitlines() if l.strip()]


def test_chaine_ok_sur_plusieurs_events(tmp_path, monkeypatch):
    chemin = _journal(tmp_path, monkeypatch)
    for i in range(5):
        log_event(commande="chat", iteration=i)
    res = verifier_chaine(chemin)
    assert res == {"ok": True, "lignes": 5, "rompue_a": None}
    lignes = _lignes(chemin)
    # Chaque ligne embarque prev + hash ; hash = sha256(prev + contenu)
    assert lignes[0]["prev"] == GENESIS
    for i, entry in enumerate(lignes):
        assert len(entry["hash"]) == 64 and len(entry["prev"]) == 64
        contenu = _serialise({k: v for k, v in entry.items() if k not in ("prev", "hash")})
        assert entry["hash"] == _hash_contenu(entry["prev"], contenu)
        if i > 0:
            assert entry["prev"] == lignes[i - 1]["hash"]


def test_modification_d_une_ligne_detectee(tmp_path, monkeypatch):
    chemin = _journal(tmp_path, monkeypatch)
    for i in range(4):
        log_event(commande="chat", iteration=i)
    # Simule une edition frauduleuse de la 2e ligne (contenu change, hash conserve)
    lignes_brutes = chemin.read_text(encoding="utf-8").splitlines()
    entry = json.loads(lignes_brutes[1])
    entry["commande"] = "commande_modifiee"
    lignes_brutes[1] = json.dumps(entry, ensure_ascii=False)
    chemin.write_text("\n".join(lignes_brutes) + "\n", encoding="utf-8")
    res = verifier_chaine(chemin)
    assert res["ok"] is False
    assert res["lignes"] == 4
    assert res["rompue_a"] == 2  # numero de ligne 1-based


def test_suppression_d_une_ligne_detectee(tmp_path, monkeypatch):
    chemin = _journal(tmp_path, monkeypatch)
    for i in range(4):
        log_event(commande="tri", iteration=i)
    lignes_brutes = [l for l in chemin.read_text(encoding="utf-8").splitlines() if l.strip()]
    del lignes_brutes[1]  # on fait disparaitre une ligne du milieu
    chemin.write_text("\n".join(lignes_brutes) + "\n", encoding="utf-8")
    res = verifier_chaine(chemin)
    assert res["ok"] is False
    assert res["rompue_a"] == 2  # la ligne 2 (ex-3e) ne pointe plus vers la bonne prev


def test_lignes_legacy_non_chainees_tolerees(tmp_path, monkeypatch):
    chemin = _journal(tmp_path, monkeypatch)
    # Deux anciennes lignes ecrites avant le chaînage (pas de prev/hash)
    legacy = [
        json.dumps({"ts": 1.0, "trace_id": "aaaa", "commande": "chat"}, ensure_ascii=False),
        json.dumps({"ts": 2.0, "trace_id": "bbbb", "commande": "tri"}, ensure_ascii=False),
    ]
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(legacy) + "\n", encoding="utf-8")
    # Les nouveaux evenements se chaînent a la suite sans casser la verification
    log_event(commande="chat", iteration=0)
    log_event(commande="chat", iteration=1)
    res = verifier_chaine(chemin)
    assert res["ok"] is True
    assert res["lignes"] == 4
    assert res["rompue_a"] is None
    # La 3e ligne (1re chainee) pointe vers le hash brut de la 2e ligne legacy
    lignes = _lignes(chemin)
    import hashlib
    hash_legacy = hashlib.sha256(legacy[1].encode("utf-8")).hexdigest()
    assert lignes[2]["prev"] == hash_legacy


def test_fichier_absent_et_journal_vide(tmp_path):
    res = verifier_chaine(tmp_path / "inexistant.jsonl")
    assert res["ok"] is False and res["rompue_a"] == 0  # illisible
    vide = tmp_path / "vide.jsonl"
    vide.write_text("", encoding="utf-8")
    assert verifier_chaine(vide) == {"ok": True, "lignes": 0, "rompue_a": None}


def test_section_audit_dans_doctor(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    from hermes_local.systeme.doctor import format_texte, run_doctor
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(Config, "MASTER_KEY_FILE", tmp_path / ".master_key")
    monkeypatch.setattr(Config, "LOCAL_API_TOKEN_FILE", tmp_path / ".api_token")
    log_event(commande="chat")
    log_event(commande="tri")
    res = run_doctor()
    assert "audit" in res["checks"]
    assert res["checks"]["audit"]["ok"] is True
    assert res["checks"]["audit"]["lignes"] == 2
    texte = format_texte(res)
    assert "- audit: OK" in texte
    assert "lignes=2" in texte


def test_doctor_alerte_si_chaine_rompue(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    from hermes_local.systeme.doctor import run_doctor
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(Config, "MASTER_KEY_FILE", tmp_path / ".master_key")
    monkeypatch.setattr(Config, "LOCAL_API_TOKEN_FILE", tmp_path / ".api_token")
    log_event(commande="chat")
    chemin = tmp_path / "logs" / "events.jsonl"
    entry = json.loads(chemin.read_text(encoding="utf-8").strip())
    entry["commande"] = "falsifie"
    chemin.write_text(json.dumps(entry, ensure_ascii=False) + "\n", encoding="utf-8")
    res = run_doctor()
    assert res["checks"]["audit"]["ok"] is False
    assert res["checks"]["audit"]["rompue_a"] == 1
    assert res["ok"] is False
    assert any("audit" in a for a in res["alertes"])
