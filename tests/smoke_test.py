#!/usr/bin/env python3
"""
Smoke tests pour la CI : aucun appel réseau requis.

Vérifie :
- le cache SQLite (texte + embeddings en JSON, plus de pickle)
- le gate opt-in du fallback API (Mistral jamais appelé sans HERMES_ALLOW_API_FALLBACK)
- la tâche CUSTOM du bridge
- la substitution des placeholders {..} dans les workflows

Exécution : python tests/smoke_test.py
"""

import os
import sys
import tempfile
from pathlib import Path

# Racine du dépôt sur le path (pour "python tests/smoke_test.py" depuis la racine)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.setdefault("CACHE_DIR", tempfile.mkdtemp(prefix="hermes_ci_"))

try:
    import pytest
    # C139 : ces tests sont marqués "smoke" (pytest -m "not smoke" les exclut)
    pytestmark = pytest.mark.smoke
except ImportError:
    pytest = None  # exécution en script (ci.yml) sans pytest installé

from hermes_local.core.ia_local import IACache, IAConfig, ia_manager
from hermes_local.core.hermes_integration import bridge, TaskConfig, TaskType, HermesWorkflow


def test_cache_json():
    cache = IACache()
    cache.set_text("p", "r", "m", "ollama")
    assert cache.get_text("p", "m") == "r"
    cache.set_embedding("t", [0.1, 0.2, 0.3])
    assert cache.get_embedding("t") == [0.1, 0.2, 0.3]
    assert cache.get_embedding("inconnu") is None


def test_api_fallback_opt_in(monkeypatch):
    assert IAConfig.ALLOW_API_FALLBACK is False
    monkeypatch.setattr(IAConfig, "API_MISTRAL_KEY", "dummy")
    monkeypatch.setattr(ia_manager.ollama, "is_available", lambda: False)
    called = []
    monkeypatch.setattr(ia_manager.mistral, "is_available", lambda: True)
    monkeypatch.setattr(ia_manager.mistral, "chat", lambda *a, **k: called.append(1) or "X")
    # Sans opt-in : l'API externe ne doit jamais être appelée
    assert ia_manager.chat([{"role": "user", "content": "hi"}], use_cache=False) == (None, "unavailable")
    assert not called
    # Avec opt-in explicite : le fallback fonctionne
    monkeypatch.setattr(IAConfig, "ALLOW_API_FALLBACK", True)
    assert ia_manager.chat([{"role": "user", "content": "hi"}], use_cache=False) == ("X", "mistral")
    assert called


def test_bridge_custom():
    result = bridge.execute_task(
        TaskConfig(task_type=TaskType.CUSTOM, name="t"),
        func=lambda a, b: f"{a}-{b}",
        args={"args": (1,), "kwargs": {"b": 2}},
    )
    assert result.success and result.result == "1-2"


def test_workflow_placeholder():
    workflow = HermesWorkflow("w")
    workflow.add_step(
        TaskConfig(task_type=TaskType.CUSTOM, name="s"),
        func=lambda text: text,
        args={"args": (), "kwargs": {"text": "doc={document}"}},
    )
    results = workflow.execute(document="D")
    assert results[0].success and results[0].result == "doc=D"



def test_maintenance_cmd():
    import io
    import json
    from contextlib import redirect_stdout
    from hermes_local.cli import cmd_maintenance

    class A:
        purge_cache = True
        ttl_jours = 30
        vacuum = True
        rebuild_registre = True
        json = True

    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = cmd_maintenance(A())
    assert rc == 0
    rapport = json.loads(buf.getvalue())
    assert "purge" in rapport and "taille_apres_octets" in rapport


def test_tri_stats_cmd():
    import io
    import json
    from contextlib import redirect_stdout
    from hermes_local.cli import cmd_tri

    class A:
        tri_cmd = "stats"
        json = True

    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = cmd_tri(A())
    assert rc == 0
    st = json.loads(buf.getvalue())
    assert "total" in st


def test_sessions_stats_cmd():
    import io
    import json
    from contextlib import redirect_stdout
    from hermes_local.cli import cmd_sessions_stats

    class A:
        dir = None
        json = True

    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = cmd_sessions_stats(A())
    assert rc == 0
    st = json.loads(buf.getvalue())
    assert "sessions" in st and "messages" in st
if __name__ == "__main__":
    class _MonkeyPatch:
        """Shim minimal : la CI exécute ce fichier en script, sans pytest installé."""
        def setattr(self, obj, name, value):
            setattr(obj, name, value)

    test_cache_json()
    test_api_fallback_opt_in(_MonkeyPatch())
    test_bridge_custom()
    test_workflow_placeholder()
    test_maintenance_cmd()
    test_tri_stats_cmd()
    test_sessions_stats_cmd()
    print("SMOKE OK")
