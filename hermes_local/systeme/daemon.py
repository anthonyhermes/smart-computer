"""
Daemon local Hermes — boucle autonome côté machine (sans session Hermes ouverte).

Exécute périodiquement les jobs dus du scheduler local (rappels, tâches
récurrentes : veille, backup, ingest_dossier, surveillance_ressources,
consolidation_memoire...) et persiste un état JSON à chaque passage, ce qui rend
la reprise après crash naturelle : `Scheduler.run_due()` étant basé sur les
échéances, tout job manqué pendant l'arrêt est exécuté au prochain réveil.

Garanties :
- une seule instance : verrou par pidfile (O_CREAT|O_EXCL), pidfile périmé
  nettoyé automatiquement (pid mort) ;
- arrêt propre sur SIGTERM/SIGINT (flag d'arrêt, libération du verrou) ;
- une erreur d'un tour n'arrête pas la boucle (journalisée, tour suivant) ;
- 100 % local : aucun port réseau, aucune dépendance externe.

Compatibilité : Python 3.12+, POSIX + Windows.
"""

import json
import logging
import os
import signal
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_INTERVAL_S = int(os.environ.get("HERMES_DAEMON_INTERVAL_S", "60"))


class DaemonError(Exception):
    pass


def _pid_vivant(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return True


class DaemonLocal:
    """Boucle autonome locale : exécute les jobs dus du scheduler à intervalle régulier."""

    def __init__(self, interval: Optional[int] = None, base_dir: Optional[Path] = None,
                 scheduler=None):
        self.interval = int(interval or DEFAULT_INTERVAL_S)
        base = Path(base_dir or Config.BASE_DIR)
        base.mkdir(parents=True, exist_ok=True)
        self.pid_file = base / "daemon.pid"
        self.state_file = base / "daemon_state.json"
        self._scheduler = scheduler
        self._stop = False

    # ------------------------------------------------------------- verrou
    def verrouiller(self) -> bool:
        """Prend le verrou d'instance (pidfile). False si une autre instance tourne."""
        if self.pid_file.exists():
            try:
                pid = int(self.pid_file.read_text(encoding="utf-8").strip())
            except (ValueError, OSError):
                pid = -1
            if pid > 0 and _pid_vivant(pid) and pid != os.getpid():
                return False
            try:
                self.pid_file.unlink()  # pidfile périmé (pid mort)
            except OSError:
                pass
        fd = os.open(self.pid_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, str(os.getpid()).encode())
        os.close(fd)
        return True

    def liberer(self) -> None:
        try:
            if self.pid_file.exists() and self.pid_file.read_text(encoding="utf-8").strip() == str(os.getpid()):
                self.pid_file.unlink()
        except OSError:
            pass

    # ------------------------------------------------------------- état
    def _lire_etat(self) -> Dict[str, Any]:
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return {"runs": 0, "dernier_run": None, "dernieres_notifs": []}

    def _ecrire_etat(self, notifs: list) -> Dict[str, Any]:
        etat = self._lire_etat()
        etat["runs"] = int(etat.get("runs", 0)) + 1
        etat["dernier_run"] = datetime.now().isoformat(timespec="seconds")
        etat["dernieres_notifs"] = [
            {"ts": n.get("ts"), "titre": n.get("titre"), "message": n.get("message")}
            for n in notifs
        ]
        etat["intervalle_s"] = self.interval
        etat["pid"] = os.getpid()
        self.state_file.write_text(json.dumps(etat, indent=2, ensure_ascii=False), encoding="utf-8")
        return etat

    # ------------------------------------------------------------- boucle
    def run_once(self) -> Dict[str, Any]:
        """Un tour : exécute les jobs dus, met à jour l'état. Retourne le résumé."""
        if self._scheduler is not None:
            notifs = self._scheduler.run_due()
        else:
            from hermes_local.espaces.scheduler import Scheduler
            notifs = Scheduler().run_due()
        etat = self._ecrire_etat(notifs)
        return {"ok": True, "notifs": len(notifs), "etat": etat}

    def start(self) -> int:
        """Boucle foreground jusqu'à SIGTERM/SIGINT. Retourne 0 (arrêt propre)."""
        if not self.verrouiller():
            raise DaemonError("une autre instance du daemon tourne déjà (voir daemon.pid)")
        precedent = {}
        for sig in (signal.SIGTERM, signal.SIGINT):
            precedent[sig] = signal.signal(sig, self._on_signal)
        logger.info("Daemon démarré (pid %s, intervalle %ss)", os.getpid(), self.interval)
        try:
            while not self._stop:
                try:
                    res = self.run_once()
                    if res["notifs"]:
                        logger.info("Tour : %s notification(s)", res["notifs"])
                except Exception as e:  # un tour en erreur n'arrête pas la boucle
                    logger.error("Tour daemon en erreur (%s) — on continue", e)
                # attente interruptible par signal (tranches de 1 s)
                for _ in range(self.interval):
                    if self._stop:
                        break
                    time.sleep(1)
        finally:
            for sig, h in precedent.items():
                signal.signal(sig, h)
            self.liberer()
        logger.info("Daemon arrêté proprement")
        return 0

    def _on_signal(self, signum, frame) -> None:
        self._stop = True

    # ------------------------------------------------------------- contrôle externe
    @staticmethod
    def status(base_dir: Optional[Path] = None) -> Dict[str, Any]:
        """État du daemon : en cours (pid vivant) + dernier état persisté."""
        base = Path(base_dir or Config.BASE_DIR)
        pid_file = base / "daemon.pid"
        state_file = base / "daemon_state.json"
        en_cours = False
        pid = None
        if pid_file.exists():
            try:
                pid = int(pid_file.read_text(encoding="utf-8").strip())
                en_cours = _pid_vivant(pid)
            except (ValueError, OSError):
                en_cours = False
        etat = {}
        if state_file.exists():
            try:
                etat = json.loads(state_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                etat = {}
        return {"en_cours": en_cours, "pid": pid if en_cours else None,
                "dernier_run": etat.get("dernier_run"), "runs": etat.get("runs", 0),
                "dernieres_notifs": etat.get("dernieres_notifs", [])}

    @staticmethod
    def stop(base_dir: Optional[Path] = None, timeout: float = 10.0) -> Dict[str, Any]:
        """Arrête une instance en cours (SIGTERM)."""
        base = Path(base_dir or Config.BASE_DIR)
        pid_file = base / "daemon.pid"
        if not pid_file.exists():
            return {"ok": False, "raison": "aucune instance en cours (pas de daemon.pid)"}
        try:
            pid = int(pid_file.read_text(encoding="utf-8").strip())
        except (ValueError, OSError) as e:
            return {"ok": False, "raison": f"pidfile illisible ({e})"}
        if not _pid_vivant(pid):
            pid_file.unlink(missing_ok=True)
            return {"ok": True, "raison": "pidfile périmé nettoyé", "pid": pid}
        os.kill(pid, signal.SIGTERM)
        debut = time.time()
        while time.time() - debut < timeout:
            if not _pid_vivant(pid):
                break
            time.sleep(0.2)
        encore = _pid_vivant(pid)
        return {"ok": not encore, "pid": pid,
                "raison": "arrêté" if not encore else "toujours vivant après timeout"}
