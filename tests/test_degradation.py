"""Tests de degradation (lot 7b) : aucun crash en mode dégrade.

Couvre : Ollama arrete (connexion refusee -> erreurs propres), disque plein
simule (monkeypatch -> log_event ne leve rien), cache corrompu (JSON casse
dans le cache d'embeddings ou dans le cache JSON de benchmark -> cache miss
propre, aucune exception).
"""

import json
import socket
import sqlite3

import pytest

from hermes_local.core.ia_local import IAManager, IACache, IAConfig
from hermes_local.core.providers import OllamaClient
from hermes_local.systeme.observabilite import log_event, verifier_chaine


def _port_ferme():
    """Retourne un numero de port loopback ferme (connexion refusee)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    return port


# ---------------------------------------------------------------- Ollama down

def test_ollama_arrete_client_propre():
    client = OllamaClient(host=f"http://127.0.0.1:{_port_ferme()}", timeout=2)
    assert client.is_available() is False
    assert client.list_models() == []
    assert client.generate("bonjour") is None
    assert client.chat([{"role": "user", "content": "bonjour"}]) is None


def test_ollama_arrete_chat_retourne_unavailable_sans_crash(monkeypatch, tmp_path):
    monkeypatch.setattr(IAConfig, "ALLOW_API_FALLBACK", False)
    monkeypatch.setattr(IAConfig, "CACHE_DB", tmp_path / "cache" / "ia_cache.db")
    mgr = IAManager()
    mgr.ollama = OllamaClient(host=f"http://127.0.0.1:{_port_ferme()}", timeout=2)
    reponse, source = mgr.chat([{"role": "user", "content": "question sans ollama"}],
                               use_cache=False)
    assert reponse is None and source == "unavailable"


def test_embedding_indisponible_leve_erreur_propre(tmp_path):
    # Embedding indisponible (Ollama arrêté) : RuntimeError explicite, pas de crash
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    kb = KnowledgeBase(collection="degrad", persist_dir=tmp_path / "vs",
                       embedding_fn=lambda t: None, backend="sqlite")
    with pytest.raises(RuntimeError, match="Embedding indisponible"):
        kb.add_text("un texte quelconque", source="test")


def test_bench_sans_ollama_retourne_erreur_propre(tmp_path):
    from hermes_local.systeme.benchmark import bench_catalogue
    res = bench_catalogue(modeles=["modele-inexistant"],
                          host=f"http://127.0.0.1:{_port_ferme()}",
                          chemin=tmp_path / "bench.json", runs=1)
    assert res["resultats"] == {}
    assert "erreur" in res  # Ollama injoignable : signale, ne leve rien


# ------------------------------------------------------------- disque plein

def test_log_event_disque_plein_ne_crash_pas(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    # LOGS_DIR est un FICHIER : mkdir leve FileExistsError (OSError) -> journal illisible
    faux_logs = tmp_path / "logs"
    faux_logs.write_text("deja un fichier", encoding="utf-8")
    monkeypatch.setattr(Config, "LOGS_DIR", faux_logs)
    trace_id = log_event(commande="chat")  # ne doit PAS lever
    assert len(trace_id) == 16
    assert not (faux_logs / "events.jsonl").exists()


def test_log_event_open_en_oserror_enospc(tmp_path, monkeypatch, caplog):
    from hermes_local.core.config import Config
    import builtins
    logs = tmp_path / "logs"
    logs.mkdir(parents=True)
    monkeypatch.setattr(Config, "LOGS_DIR", logs)
    vrai_open = builtins.open

    def open_degrade(*args, **kwargs):
        if str(args[0]).endswith("events.jsonl") and args[1] == "a":
            raise OSError(28, "No space left on device")
        return vrai_open(*args, **kwargs)

    monkeypatch.setattr(builtins, "open", open_degrade)
    with caplog.at_level("WARNING"):
        trace_id = log_event(commande="chat")  # OSError attrapee -> warning, pas de crash
    assert len(trace_id) == 16
    assert "illisible" in caplog.text


def test_verifier_chaine_fichier_illisible(tmp_path):
    res = verifier_chaine(tmp_path / "absent.jsonl")
    assert res["ok"] is False and res["rompue_a"] == 0 and "erreur" in res


# ----------------------------------------------------------- cache corrompu

def test_cache_embedding_json_casse_cache_miss_propre(tmp_path):
    cache = IACache(db_path=tmp_path / "c.db", policy="clear")
    cache.set_embedding("texte", [0.1, 0.2, 0.3], "bge-m3")
    assert cache.get_embedding("texte", "bge-m3") == [0.1, 0.2, 0.3]
    # Corruption : JSON invalide dans la colonne embedding
    with sqlite3.connect(tmp_path / "c.db") as conn:
        conn.execute("UPDATE embeddings SET embedding = ? WHERE model = 'bge-m3'",
                     (b"{{json casse",))
        conn.commit()
    assert cache.get_embedding("texte", "bge-m3") is None  # miss propre, pas de crash


def test_cache_bench_json_casse_fichier_corrompu(tmp_path):
    from hermes_local.systeme.benchmark import (
        age_bench_jours, bench_perime, charger_bench, date_cache_bench, infos_bench,
    )
    cible = tmp_path / "bench_modeles.json"
    cible.write_text('{"date": "2026-01-01T00:00:00", "resultats": {"m": {"tok', encoding="utf-8")
    # JSON tronqué/corrompu : lecture propre (dict vide), cache considere perime
    assert charger_bench(cible) == {}
    assert date_cache_bench(cible) is None
    assert age_bench_jours(cible) is None
    assert bench_perime(cible) is True
    infos = infos_bench(cible)
    assert infos["date"] is None and infos["perime"] is True


def test_cache_bench_resultats_invalides_filtres(tmp_path):
    from hermes_local.systeme.benchmark import charger_bench
    cible = tmp_path / "bench.json"
    cible.write_text(json.dumps({"date": "2026-01-01T00:00:00",
                                 "resultats": {"m1": {"tok_s": 12.5}, "m2": "pas un dict",
                                               "m3": {"sans_tok_s": 1}}}),
                     encoding="utf-8")
    assert charger_bench(cible) == {"m1": {"tok_s": 12.5}}
