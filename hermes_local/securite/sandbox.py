"""
Sandbox d'exécution de code Python local (Hermes Local).

Exécute un extrait de code dans un sous-processus isolé :
    - répertoire temporaire dédié (cwd)
    - variables d'environnement réduites (aucune clé HERMES_MASTER_KEY / API)
    - réseau désactivé par défaut (socket bloqué), sauf SANDBOX_ALLOW_NETWORK
    - timeout configurable (Config.SANDBOX_TIMEOUT)
    - activable/désactivable via Config.SANDBOX_ENABLED

⚠ Le code exécuté reste du code local fourni par l'utilisateur : la sandbox
limite le réseau et les secrets, elle n'est pas une prison de sécurité absolue.

Compatibilité : Python 3.12+
"""

import logging
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

_WRAPPER = """import socket as _socket

class _BlockedSocket:
    def __init__(self, *a, **k):
        raise OSError("réseau désactivé dans la sandbox Hermes Local")
    def __getattr__(self, name):
        raise OSError("réseau désactivé dans la sandbox Hermes Local")

if not {allow_network!r}:
    _socket.socket = _BlockedSocket
    _socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(
        OSError("réseau désactivé dans la sandbox Hermes Local"))
    _socket.getaddrinfo = lambda *a, **k: (_ for _ in ()).throw(
        OSError("réseau désactivé dans la sandbox Hermes Local"))

exec(compile({code!r}, "<hermes-sandbox>", "exec"), {{"__name__": "__main__"}})
"""


def run_code(code: str, timeout: Optional[int] = None,
             allow_network: Optional[bool] = None) -> Dict[str, Any]:
    """
    Exécute du code Python local dans la sandbox.
    Retourne {ok, returncode, stdout, stderr, duration, timeout_atteint}.
    """
    if not Config.SANDBOX_ENABLED:
        return {"ok": False, "error": "Sandbox désactivée (Config.SANDBOX_ENABLED=False)"}
    timeout = int(timeout or Config.SANDBOX_TIMEOUT)
    allow_network = Config.SANDBOX_ALLOW_NETWORK if allow_network is None else bool(allow_network)

    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "HOME": tempfile.gettempdir(),
    }
    with tempfile.TemporaryDirectory(prefix="hermes_sandbox_") as tmp:
        script = Path(tmp) / "run.py"
        script.write_text(_WRAPPER.format(code=code, allow_network=allow_network), encoding="utf-8")
        debut = time.monotonic()
        try:
            proc = subprocess.run(
                [sys.executable, str(script)],
                capture_output=True, text=True, cwd=tmp, env=env, timeout=timeout
            )
            return {
                "ok": proc.returncode == 0,
                "returncode": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "duration": round(time.monotonic() - debut, 3),
                "timeout_atteint": False
            }
        except subprocess.TimeoutExpired as e:
            return {
                "ok": False,
                "returncode": -1,
                "stdout": e.stdout.decode("utf-8", "ignore") if isinstance(e.stdout, bytes) else (e.stdout or ""),
                "stderr": (e.stderr.decode("utf-8", "ignore") if isinstance(e.stderr, bytes) else (e.stderr or ""))
                          + f"\nTimeout après {timeout}s",
                "duration": round(time.monotonic() - debut, 3),
                "timeout_atteint": True
            }


def run_file(path, timeout: Optional[int] = None,
             allow_network: Optional[bool] = None) -> Dict[str, Any]:
    """Exécute un fichier .py dans la sandbox."""
    path = Path(path)
    if not path.exists():
        return {"ok": False, "error": f"Fichier introuvable : {path}"}
    return run_code(path.read_text(encoding="utf-8"), timeout=timeout, allow_network=allow_network)
