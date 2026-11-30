"""Tests itération 3 : recherche hybride FTS5, geo offline, session last."""
import json
import math
import sys
from pathlib import Path

from hermes_local.knowledge.knowledge_base import KnowledgeBase, SQLiteVectorStore
import pytest

_PHOTO_TRI = Path.home() / "photo-tri"  # scripts perso machine locale (absents en CI)
if _PHOTO_TRI.is_dir():
    sys.path.insert(0, str(_PHOTO_TRI))


def _fake_embed(text: str):
    v = [0.0] * 8
    for w in text.lower().split():
        v[hash(w) % 8] += 1.0
    return v


def test_recherche_hybride_bm25_et_vectoriel(tmp_path):
    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=_fake_embed, backend="sqlite")
    kb.add_text("contrat de bail commercial loyer mensuel révision indice ILAT " * 20,
                source="bail.pdf", metadata={"file_ext": "pdf"})
    kb.add_text("recette cuisine tarte aux pommes sucre farine beurre " * 20,
                source="cuisine.txt", metadata={"file_ext": "txt"})
    # hybride : le mot-clé exact "bail" doit faire remonter le bon doc
    res = kb.search("bail commercial", top_k=2, hybride=True, alpha=0.5)
    assert res and res[0]["source"] == "bail.pdf"
    assert "score_bm25" in res[0] and "score_vectoriel" in res[0]
    # FTS trouve un terme absent de la requête vectorielle bien calée
    res2 = kb.search("tarte pommes", top_k=2, hybride=True, alpha=0.8)
    assert res2[0]["source"] == "cuisine.txt"


def test_geo_offline_lookup(tmp_path):
    geo_offline = pytest.importorskip("geo_offline")
    cache = tmp_path / "lieux.json"
    cache.write_text(json.dumps({
        "45.7640,4.8357": "Lyon, France",
        "cluster:45,4": "Lyon, France",
        "48.8566,2.3522": "Paris, France",
    }), encoding="utf-8")
    coords, clusters = geo_offline.load_cache(cache)
    lieu, dist = geo_offline.lookup(coords, clusters, 45.7641, 4.8358)
    assert lieu == "Lyon, France" and dist < 0.2
    lieu2, _ = geo_offline.lookup(coords, clusters, 48.8567, 2.3523)
    assert lieu2 == "Paris, France"
    lieu3, _ = geo_offline.lookup(coords, clusters, 0.0, 0.0)
    assert lieu3 is None


def test_session_last_id(tmp_path):
    import json as _json
    from hermes_local.espaces.sessions import SessionManager
    from hermes_local.cli import _session_last_id
    sm = SessionManager(sessions_dir=tmp_path)
    assert _session_last_id(sm) is None
    s1 = sm.create(name="vieille")
    s2 = sm.create(name="recente")
    # created_at identique possible (même seconde) : on force des dates distinctes
    for sid, ts in ((s1["id"], "2026-01-01T10:00:00"), (s2["id"], "2026-11-29T10:00:00")):
        p = tmp_path / f"{sid}.json"
        data = _json.loads(p.read_text(encoding="utf-8"))
        data["created_at"] = ts
        p.write_text(_json.dumps(data), encoding="utf-8")
    assert _session_last_id(sm) == s2["id"]
