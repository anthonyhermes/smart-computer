"""Tests du lanceur setup_hermes.sh : --check (dernières releases + compatibilité) et --dry-run.

Le réseau est simulé par un faux `curl` placé en tête de PATH : il renvoie des
JSON de releases GitHub fictifs (et des réponses Ollama vides).
"""
import os
import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "setup_hermes.sh"

STUB_CURL = """#!/bin/sh
# Faux curl pour les tests : ne fait aucun appel réseau.
# Variables STUB_* (le script assigne lui-même UV_TAG/OLLAMA_TAG/HERMES_TAG).
url=""
for a in "$@"; do
    case "$a" in
        http://*|https://*) url="$a" ;;
    esac
done
case "$url" in
    *api.github.com/repos/astral-sh/uv/releases/latest*)
        echo '{"tag_name":"'"$STUB_UV_TAG"'"}' ;;
    *api.github.com/repos/ollama/ollama/releases/latest*)
        echo '{"tag_name":"'"$STUB_OLLAMA_TAG"'"}' ;;
    *api.github.com/repos/NousResearch/hermes-agent/releases/latest*)
        echo '{"tag_name":"'"$STUB_HERMES_TAG"'"}' ;;
    */api/tags*) echo '{"models":[]}' ;;
    *) echo '{}' ;;
esac
exit 0
"""


STUB_HERMES = """#!/bin/sh
echo "$*" >> "$STUB_HERMES_LOG"
if [ "$1" = "--version" ]; then echo "hermes-agent 0.51.0"; fi
exit 0
"""


def _run_launcher(tmp_path, args, uv_tag="v0.9.9", ollama_tag="v0.99.0", hermes_tag="v0.51.0", ui=None, hermes=False):
    stub_bin = tmp_path / "bin"
    stub_bin.mkdir(exist_ok=True)
    curl = stub_bin / "curl"
    curl.write_text(STUB_CURL, encoding="utf-8")
    curl.chmod(curl.stat().st_mode | stat.S_IEXEC)
    if hermes:
        h = stub_bin / "hermes"
        h.write_text(STUB_HERMES, encoding="utf-8")
        h.chmod(h.stat().st_mode | stat.S_IEXEC)
        env_log = str(tmp_path / "hermes_calls.log")
    env = dict(os.environ)
    env["PATH"] = f"{stub_bin}{os.pathsep}{env['PATH']}"
    env["HOME"] = str(tmp_path / "home")
    if hermes:
        env["STUB_HERMES_LOG"] = env_log
    env["STUB_UV_TAG"] = uv_tag
    env["STUB_OLLAMA_TAG"] = ollama_tag
    env["STUB_HERMES_TAG"] = hermes_tag
    env.pop("MISTRAL_API_KEY", None)
    env.pop("SETUP_HERMES_UI", None)
    if ui is not None:
        env["SETUP_HERMES_UI"] = ui
    return subprocess.run(
        ["sh", str(SCRIPT), *args],
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=60,
    )


def test_launcher_syntax_posix():
    r = subprocess.run(["bash", "-n", str(SCRIPT)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_launcher_check_resolves_latest_and_compatible(tmp_path):
    r = _run_launcher(tmp_path, ["--check"])
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "uv" in out and "v0.9.9" in out
    assert "ollama" in out and "v0.99.0" in out
    assert "hermes" in out and "v0.51.0" in out
    assert "compatible projet" in out
    assert "rien n'a été installé" in out


def test_launcher_check_fails_on_incompatible_uv(tmp_path):
    r = _run_launcher(tmp_path, ["--check"], uv_tag="v0.1.0")
    out = r.stdout + r.stderr
    assert r.returncode == 1, out
    assert "v0.1.0" in out and "0.4.0" in out
    assert "NON vérifiée" in out


def test_launcher_check_offline_falls_back(tmp_path):
    # Sans balise de version dans les réponses -> repli gracieux, pas de crash
    r = _run_launcher(tmp_path, ["--check"], uv_tag="", ollama_tag="", hermes_tag="")
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "inconnue" in out


def test_launcher_dry_run_installs_nothing(tmp_path):
    home = tmp_path / "home"
    r = _run_launcher(tmp_path, ["--dry-run", "-y", "--skip-keys"])
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "[dry-run]" in out
    assert "MODE DRY-RUN" in out
    assert not (home / ".hermes_local").exists()


def test_launcher_ui_window_progress(tmp_path):
    r = _run_launcher(tmp_path, ["--dry-run", "-y", "--skip-keys"], ui="1")
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "+--" in out                      # bordure de la fenêtre
    assert "Global" in out                   # barre globale
    for name in ["Prerequis", "Versions", "uv", "Agent Hermes", "Ollama",
                 "Modeles", "Venv", "Dossiers", "Methodologie", "Verification"]:
        assert name in out, (name, out)      # une barre par tâche
    assert "100%" in out                     # tâches terminées à 100%
    assert "[####" in out                    # barres remplies
    assert "activite:" in out                # ligne d'activité


def test_launcher_no_window_when_not_tty(tmp_path):
    r = _run_launcher(tmp_path, ["--dry-run", "-y", "--skip-keys"])
    assert r.returncode == 0, r.stderr
    assert "+--" not in r.stdout and "Global" not in r.stdout
    assert "[dry-run]" in r.stdout           # mode texte classique


def test_launcher_plain_progress_bar(tmp_path):
    # Mode texte (sans TTY) : étapes numérotées N/12 + barre de progression globale
    r = _run_launcher(tmp_path, ["--dry-run", "-y", "--skip-keys"])
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "1/12" in out and "12/12" in out          # numérotation sur 12 étapes
    assert "[progression]" in r.stdout                # barre globale en mode texte
    assert "+--" not in r.stdout and "Global" not in r.stdout


def test_launcher_run_capture_stderr_cleanly():
    # run() capture le stderr des outils : succès -> stdout filtré (la progression
    # "pulling ..." de ollama est retirée), aucune fuite stderr ("ERROR:" des lanceurs)
    probe = (
        f'. "{SCRIPT}"; UI=0; DRY_RUN=0; '
        'run sh -c \'echo sortie-normale; echo "pulling deadbeef01: 45% 100 MB" >&2; echo " Downloaded foo" >&2\'; '
        'echo "rc=$?"'
    )
    r = subprocess.run(["sh", "-c", probe], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    assert "rc=0" in r.stdout
    assert " Downloaded foo" in r.stdout          # info stderr rejouée sur stdout
    assert "pulling deadbeef01" not in r.stdout   # barre de progression filtrée
    assert r.stderr == ""                         # rien ne fuit sur stderr


def test_launcher_run_failure_replays_stderr_as_erreur():
    # Échec d'une commande : son stderr est rejoué avec [ERREUR] et le code de
    # retour est propagé tel quel
    probe = (
        f'. "{SCRIPT}"; UI=0; DRY_RUN=0; '
        'run sh -c \'echo boom >&2; exit 7\'; '
        'echo "rc=$?"'
    )
    r = subprocess.run(["sh", "-c", probe], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    assert "[ERREUR] boom" in r.stdout
    assert "rc=7" in r.stdout


def test_launcher_bar_str():
    probe = f'. "{SCRIPT}"; bar_str 0; echo; bar_str 50; echo; bar_str 100; echo; bar_str 250; echo'
    r = subprocess.run(["sh", "-c", probe], capture_output=True, text=True, timeout=30)
    lines = r.stdout.splitlines()
    assert lines[0] == "[--------------------]"
    assert lines[1] == "[##########----------]"
    assert lines[2] == "[####################]"
    assert lines[3] == "[####################]"  # borné à 100%


def test_launcher_hermes_config_dry_run(tmp_path):
    r = _run_launcher(
        tmp_path,
        ["--dry-run", "-y", "--skip-keys", "--hermes-provider", "mistral", "--hermes-model", "mistral/mistral-small"],
        hermes=True,
    )
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert "hermes config set provider mistral" in out
    assert "hermes config set model mistral/mistral-small" in out
    assert "hermes doctor" in out


def test_launcher_hermes_configure_exec(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "hermes_calls.log"
    h = bin_dir / "hermes"
    h.write_text('#!/bin/sh\necho "$*" >> "%s"\nif [ "$1" = "--version" ]; then echo "hermes-agent 0.51.0"; fi\nexit 0\n' % log)
    h.chmod(0o755)
    probe = (
        f'. "{SCRIPT}"; UI=0; DRY_RUN=0; AGENT_OK=1; '
        'HERMES_PROVIDER=mistral; HERMES_MODEL=mistral/mistral-small; '
        f'PATH="{bin_dir}:$PATH"; hermes_configure'
    )
    r = subprocess.run(["sh", "-c", probe], capture_output=True, text=True, timeout=30)
    calls = log.read_text(encoding="utf-8")
    assert "config set provider mistral" in calls, calls
    assert "config set model mistral/mistral-small" in calls, calls
    assert "doctor" in calls, calls


def test_launcher_hermes_configure_sans_flags_ne_fait_rien(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "hermes_calls.log"
    h = bin_dir / "hermes"
    h.write_text('#!/bin/sh\necho "$*" >> "%s"\nexit 0\n' % log)
    h.chmod(0o755)
    probe = f'. "{SCRIPT}"; UI=0; DRY_RUN=0; AGENT_OK=1; HERMES_PROVIDER=; HERMES_MODEL=; PATH="{bin_dir}:$PATH"; hermes_configure'
    subprocess.run(["sh", "-c", probe], capture_output=True, text=True, timeout=30)
    assert not log.exists() or log.read_text(encoding="utf-8") == ""


def test_launcher_skill_genere_cli_et_windows(tmp_path):
    # Le skill méthodologie généré par le lanceur doit référencer la CLI unifiée
    # (cli.py, voie recommandée par le README) ET les chemins Windows — pas
    # seulement des commandes examples/ Linux.
    probe = (
        f'. "{SCRIPT}"; UI=0; DRY_RUN=0; '
        f'HERMES_HOME="{tmp_path}/.hermes"; HERMES_BASE_DIR="{tmp_path}/.hermes_local"; '
        'step_methodo'
    )
    r = subprocess.run(["sh", "-c", probe], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stdout + r.stderr
    skill = (tmp_path / ".hermes" / "skills" / "hermes-local" / "SKILL.md").read_text(encoding="utf-8")
    assert "cli.py" in skill                      # CLI unifiée documentée
    assert "Activate.ps1" in skill                # activation du venv sous Windows
    assert "LOCALAPPDATA" in skill               # chemins Windows du dépôt
    assert 'description: "' in skill             # frontmatter YAML valide (valeur quotée)
    assert "127.0.0.1:11434" in skill            # Ollama local
    assert "hermes_local.core.hermes_integration" in skill  # pont Python : bon module
    assert "from hermes_integration import" not in skill    # l'ancien module racine n'existe pas


def test_launcher_ver_ge():
    # On source le script sans lancer main (le garde "${0##*/}" vaut "sh" ici).
    probe = (
        f'. "{SCRIPT}"; '
        'ver_ge v1.2.3 1.2.0 && echo GE_OK; '
        'ver_ge 1.2.0 1.2.0 && echo EQ_OK; '
        'ver_ge v0.9.9 1.0 || echo LT_OK; '
        'ver_ge 1.10.0 1.9.0 && echo NUM_OK; '
        'ver_ge 0.5 0.5.0 && echo PAD_OK'
    )
    r = subprocess.run(["sh", "-c", probe], capture_output=True, text=True, timeout=30)
    out = r.stdout
    assert "GE_OK" in out and "EQ_OK" in out and "LT_OK" in out and "NUM_OK" in out and "PAD_OK" in out, out + r.stderr
