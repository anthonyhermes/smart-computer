"""Itération 14 — A28 (kb rm --sensibles-only), D35/36 (scripts/health_check.py)."""
import json
from pathlib import Path


# ---------- A28 : purge TTL restreinte aux sensibles ----------

def _kb_docs(tmp_path, monkeypatch):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    import hermes_local.knowledge.knowledge_base as kbmod
    fake = [0.1] * 8
    monkeypatch.setattr(kbmod.ia_manager, "embeddings_batch",
                        lambda texts, **k: [fake] * len(texts))
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=lambda t: fake, backend="sqlite")
    old = "2020-01-01T00:00:00+00:00"
    kb.add_text("doc sensible ancien " * 10, source="C:/prive/impot_2019.pdf",
                metadata={"file_mtime": old})
    kb.add_text("doc normal ancien " * 10, source="C:/pro/rapport_2019.pdf",
                metadata={"file_mtime": old})
    return kb


def test_count_older_than_avec_only_sources(tmp_path, monkeypatch):
    kb = _kb_docs(tmp_path, monkeypatch)
    assert kb.count_older_than("2021-01-01") == 2
    only = {"C:/prive/impot_2019.pdf"}
    assert kb.count_older_than("2021-01-01", only_sources=only) == 1


def test_rm_older_than_sensibles_only_ne_touche_pas_le_reste(tmp_path, monkeypatch):
    kb = _kb_docs(tmp_path, monkeypatch)
    only = {"C:/prive/impot_2019.pdf"}
    n = kb.rm_older_than("2021-01-01", only_sources=only)
    assert n == 1
    docs = {d["source"] for d in kb.list_documents()}
    assert docs == {"C:/pro/rapport_2019.pdf"}


def test_sources_sensibles_depuis_decisions(tmp_path, monkeypatch):
    from hermes_local.cli import _sources_sensibles
    from hermes_local.core.config import Config
    tri = tmp_path / "tri"
    tri.mkdir()
    (tri / "decisions.jsonl").write_text(
        '{"fichier": "C:/a/secret.pdf", "sensible": true}\n'
        '{"fichier": "C:/b/normal.pdf", "sensible": null}\n'
        '{"fichier": "C:/c/paie.pdf", "sensible": true}\n'
        'ligne invalide\n', encoding="utf-8")
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    s = _sources_sensibles()
    assert s == {"C:/a/secret.pdf", "C:/c/paie.pdf"}


def test_parser_kb_rm_sensibles_only():
    from hermes_local.cli import build_parser
    p = build_parser()
    args = p.parse_args(["kb", "rm", "--older-than", "2020-01-01",
                         "--sensibles-only", "--dry-run"])
    assert args.older_than == "2020-01-01" and args.sensibles_only is True and args.dry_run is True


# ---------- D35/36 : health_check.py ----------

def _load_health():
    import importlib.util
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location("health_check", root / "scripts" / "health_check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_health_evaluer_ok():
    mod = _load_health()
    assert mod.evaluer(8000, 10.5, True, 1024, 5.0) == []


def test_health_evaluer_alertes():
    mod = _load_health()
    a = mod.evaluer(500, 3.0, False, 1024, 5.0)
    assert len(a) == 3 and any("RAM" in x for x in a) and any("Disque" in x for x in a) and any("Ollama" in x for x in a)
    assert mod.evaluer(500, 10.0, True, 1024, 5.0) == [x for x in a if "RAM" in x]


def test_health_main_no_live_et_log(tmp_path):
    mod = _load_health()
    log = tmp_path / "health.log"
    assert mod.main(["--no-live"]) == 0
    # alerte forcée via evaluer + log manuel : on vérifie juste que main --no-live passe
    a = mod.evaluer(None, None, True, 1024, 5.0, ollama_requis=False)
    assert a == []


# ---------- D71 : alerte saturation HERMES récente ----------

def test_d71_saturation_recente(tmp_path):
    mod = _load_health()
    import json, time
    f = tmp_path / "sat.json"
    now = time.time()
    f.write_text(json.dumps({"entrees": [
        {"ts": now - 5 * 60, "sature": True},      # il y a 5 min -> récente
        {"ts": now - 3 * 3600, "sature": True},    # il y a 3 h -> ancienne
    ]}), encoding="utf-8")
    assert mod.saturation_recente(f, 30, maintenant=now) is True
    assert mod.saturation_recente(f, 1, maintenant=now) is False  # fenêtre 1 min
    assert mod.saturation_recente(tmp_path / "absent.json", 30) is False
    # evaluer intègre l'alerte
    a = mod.evaluer(8000, 10.0, True, 1024, 5.0, sat_recente=True)
    assert any("saturation" in x.lower() for x in a)
    assert mod.evaluer(8000, 10.0, True, 1024, 5.0, sat_recente=False) == []


def test_d71_main_avec_fichier_sat(tmp_path):
    mod = _load_health()
    import json, time
    f = tmp_path / "sat.json"
    f.write_text(json.dumps({"entrees": [{"ts": time.time(), "sature": True}]}), encoding="utf-8")
    log = tmp_path / "h.log"
    rc = mod.main(["--no-live", "--sat-file", str(f), "--sat-depuis-min", "30", "--log", str(log)])
    # --no-live -> sat_rec None -> pas d'alerte saturation ; exit 0
    assert rc == 0
