import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run_cli(*args, tmp_path, env_extra=None):
    env = dict(os.environ)
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    env.update(env_extra or {})
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=120
    )


def test_cli_status(tmp_path):
    r = _run_cli("status", tmp_path=tmp_path)
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert "ollama" in data and "cache" in data


def test_cli_taches_add_list_done(tmp_path):
    db = tmp_path / "base" / "espace_prive" / "taches" / "taches.json"
    r = _run_cli("taches", "add", "Tester la CLI", "--priorite", "haute", "--db", str(db), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "Tester la CLI" in r.stdout
    task_id = r.stdout.split("[")[1].split("]")[0]

    r = _run_cli("taches", "list", "--db", str(db), tmp_path=tmp_path)
    assert r.returncode == 0
    assert "Tester la CLI" in r.stdout

    r = _run_cli("taches", "done", task_id, "--db", str(db), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr

    r = _run_cli("taches", "list", "--statut", "faite", "--json", "--db", str(db), tmp_path=tmp_path)
    data = json.loads(r.stdout)
    assert data[0]["titre"] == "Tester la CLI"
    assert data[0]["statut"] == "faite"


def test_cli_taches_stats(tmp_path):
    db = tmp_path / "taches.json"
    _run_cli("taches", "add", "a", "--db", str(db), tmp_path=tmp_path)
    r = _run_cli("taches", "stats", "--db", str(db), tmp_path=tmp_path)
    assert r.returncode == 0
    assert json.loads(r.stdout)["total"] == 1


def test_cli_encrypt_decrypt(tmp_path):
    base = tmp_path / "base"
    base.mkdir(parents=True, exist_ok=True)
    secret = tmp_path / "secret.txt"
    secret.write_text("contenu top secret", encoding="utf-8")
    r = _run_cli("encrypt", "--fichier", str(secret), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    enc = tmp_path / "secret.txt.enc"
    assert enc.exists()
    assert "contenu top secret" not in enc.read_text(encoding="ascii")
    r = _run_cli("decrypt", "--fichier", str(enc), "--sortie", str(tmp_path / "out.txt"), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "out.txt").read_text(encoding="utf-8") == "contenu top secret"


def test_cli_kb_stats_vide(tmp_path):
    r = _run_cli("kb", "stats", "--collection", "test_cli", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data["documents"] == 0
    assert data["chunks"] == 0


def test_cli_translate_dry_run(tmp_path):
    r = _run_cli("translate", "--text", "Hello world", "--lang", "en-fr", "--dry-run", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data["mode"] == "dry-run"
    assert data["caracteres"] == len("Hello world")
    assert data["chunks_estimes"] >= 1


def test_cli_translate_simulate_no_backend(tmp_path):
    out = tmp_path / "out.txt"
    r = _run_cli(
        "translate", "--text", "Hello world", "--lang", "en-fr",
        "--simulate", "--sortie", str(out), tmp_path=tmp_path,
    )
    assert r.returncode == 0, r.stderr
    assert out.exists()
    contenu = out.read_text(encoding="utf-8")
    assert "SIMULATION en->fr" in contenu and "Hello world" in contenu


def test_cli_translate_help_sensible(tmp_path):
    r = _run_cli("translate", "--help", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "--sensible" in r.stdout
    assert "--dry-run" in r.stdout


def test_cli_privacy(tmp_path):
    f = tmp_path / "contrat_confidentiel.txt"
    f.write_text("Contact jean.dupont@example.com", encoding="utf-8")
    r = _run_cli("privacy", "--fichier", str(f), "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data["confidentiel"] is True
    assert data["nb_pii"] >= 1
    assert all("jean.dupont@example.com" not in str(p["valeur_masquee"]) for p in data["pii"])


def test_cli_status_cache_stats(tmp_path):
    r = _run_cli("status", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert "stats" in data["cache"] and "total" in data["cache"]["stats"]


def test_cli_ressources_modele_tache_json(tmp_path):
    r = _run_cli("ressources", "modele", "--tache", "resume", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert data["tache"] == "resume" and data["modele"]


def test_cli_ressources_modele_draft_json(tmp_path):
    r = _run_cli("ressources", "modele", "--draft", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert "draft" in data and "modele" in data


def test_cli_ressources_bench_si_perime_sans_cache(tmp_path):
    # pas de cache de bench sous le BASE_DIR temporaire -> le bench se lance,
    # Ollama étant absent en test -> erreur propre (exit 1, message clair)
    # test hermétique : Ollama rendu indisponible (port fermé) même si un serveur tourne localement
    r = _run_cli("ressources", "bench", "--si-perime", tmp_path=tmp_path,
                 env_extra={"OLLAMA_HOST": "http://127.0.0.1:9"})
    assert r.returncode == 1 and "Ollama" in r.stderr
