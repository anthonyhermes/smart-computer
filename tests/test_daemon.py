"""Tests du daemon local (boucle autonome : jobs dus du scheduler, verrou, état).

Pas de boucle infinie testée : on couvre run_once(), le verrou anti-double
instance, le nettoyage de pidfile périmé, stop/status et les handlers CLI.
"""

import json
import os
from datetime import datetime, timedelta
from types import SimpleNamespace

from hermes_local.espaces.scheduler import Scheduler
from hermes_local.systeme.daemon import DaemonLocal
from hermes_local import cli_daemon


def _daemon_avec_rappel(tmp_path):
    jobs = tmp_path / "jobs.json"
    sc = Scheduler(jobs_file=jobs)
    quand = (datetime.now() - timedelta(minutes=5)).strftime("%Y-%m-%d %H:%M")
    sc.add_rappel(quand, "rappel de test")
    return DaemonLocal(interval=1, base_dir=tmp_path, scheduler=sc), sc


def test_run_once_execute_le_job_du_et_persiste_l_etat(tmp_path):
    d, _ = _daemon_avec_rappel(tmp_path)
    res = d.run_once()
    assert res["ok"] is True and res["notifs"] == 1
    etat = json.loads((tmp_path / "daemon_state.json").read_text(encoding="utf-8"))
    assert etat["runs"] == 1 and etat["dernier_run"] and etat["dernieres_notifs"]
    # deuxième tour : le rappel déjà exécuté n'est pas rejoué (reprise propre)
    res2 = d.run_once()
    assert res2["notifs"] == 0
    etat2 = json.loads((tmp_path / "daemon_state.json").read_text(encoding="utf-8"))
    assert etat2["runs"] == 2


def test_verrou_anti_double_instance_et_pid_perime(tmp_path):
    import subprocess, sys, time
    autre = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        time.sleep(0.3)
        (tmp_path / "daemon.pid").write_text(str(autre.pid), encoding="utf-8")
        d = DaemonLocal(base_dir=tmp_path)
        assert d.verrouiller() is False  # autre processus vivant : verrou refusé
    finally:
        autre.terminate()
        autre.wait(timeout=5)
    # pidfile périmé (pid mort) : nettoyé et repris
    (tmp_path / "daemon.pid").write_text(str(autre.pid), encoding="utf-8")
    d3 = DaemonLocal(base_dir=tmp_path)
    assert d3.verrouiller() is True
    assert (tmp_path / "daemon.pid").read_text(encoding="utf-8").strip() == str(os.getpid())
    d3.liberer()
    # même process : le verrou reste la propriété du pid courant
    d1 = DaemonLocal(base_dir=tmp_path)
    assert d1.verrouiller() is True
    d1.liberer()


def test_stop_sans_instance_et_status(tmp_path):
    res = DaemonLocal.stop(base_dir=tmp_path)
    assert res["ok"] is False
    st = DaemonLocal.status(base_dir=tmp_path)
    assert st["en_cours"] is False and st["runs"] == 0
    d = DaemonLocal(base_dir=tmp_path)
    d.verrouiller()
    st2 = DaemonLocal.status(base_dir=tmp_path)
    assert st2["en_cours"] is True and st2["pid"] == os.getpid()
    d.liberer()


def test_cli_daemon_handlers(tmp_path, monkeypatch):
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    args_once = SimpleNamespace(interval=1, once=True)
    assert cli_daemon.cmd_daemon_start(args_once) == 0
    assert cli_daemon.cmd_daemon_status(SimpleNamespace(json=False)) == 0
    assert cli_daemon.cmd_daemon_stop(SimpleNamespace(json=False)) == 1  # rien à arrêter
