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

try:
    import resource as _resource
    _resource.setrlimit(_resource.RLIMIT_AS, ({ram_bytes}, {ram_bytes}))
    _resource.setrlimit(_resource.RLIMIT_CPU, ({cpu_s}, {cpu_s}))
except Exception:
    pass  # rlimits indisponibles (ex. Windows) : le timeout reste actif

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


_IMPORTS_BLOQUES = {"ctypes", "subprocess", "multiprocessing", "importlib", "shutil"}


def _validation_ast(code: str) -> tuple:
    """Filtre AST rapide (C4-P0) : bloque imports/appels manifestement dangereux.

    Ce filtre n'est PAS une frontiere de securite (contournable) : le confinement
    reel reste le sous-processus + rlimits (+ OS strict au niveau P2).
    Retourne (ok, erreur).
    """
    import ast
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, f"syntaxe invalide: {e}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                if a.name.split(".")[0] in _IMPORTS_BLOQUES:
                    return False, f"import interdit dans la sandbox: {a.name}"
        elif isinstance(node, ast.ImportFrom):
            mod = (node.module or "").split(".")[0]
            if mod in _IMPORTS_BLOQUES:
                return False, f"import interdit dans la sandbox: {node.module}"
            if node.module == "os" and any(a.name in ("system", "popen") for a in node.names):
                return False, "os.system/os.popen interdit dans la sandbox"
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id == "__import__":
            return False, "__import__ interdit dans la sandbox"
    return True, ""


def run_code(code: str, timeout: Optional[int] = None,
             allow_network: Optional[bool] = None,
             source: str = "user") -> Dict[str, Any]:
    """
    Exécute du code Python local dans la sandbox.

    source="user" (fourni explicitement) ou "llm" (généré par un modele) :
    le code LLM est toujours traite comme non fiable et tague dans le resultat.
    Retourne {ok, returncode, stdout, stderr, duration, timeout_atteint, source}.
    """
    if not Config.SANDBOX_ENABLED:
        return {"ok": False, "error": "Sandbox désactivée (Config.SANDBOX_ENABLED=False)"}
    timeout = int(timeout or Config.SANDBOX_TIMEOUT)
    allow_network = Config.SANDBOX_ALLOW_NETWORK if allow_network is None else bool(allow_network)
    source = "llm" if source == "llm" else "user"
    if source == "llm":
        logger.warning("Exécution de code généré par un LLM dans la sandbox (traité comme non fiable)")
    ok_ast, err_ast = _validation_ast(code)
    if not ok_ast:
        return {"ok": False, "error": f"code rejeté par le filtre AST: {err_ast}",
                "returncode": -2, "source": source}
    ram_bytes = max(1, Config.SANDBOX_MAX_RAM_MO) * 1024 * 1024
    cpu_s = max(1, Config.SANDBOX_MAX_CPU_S)

    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
        "PYTHONIOENCODING": "utf-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "HOME": tempfile.gettempdir(),
    }
    with tempfile.TemporaryDirectory(prefix="hermes_sandbox_") as tmp:
        script = Path(tmp) / "run.py"
        script.write_text(_WRAPPER.format(code=code, allow_network=allow_network,
                                         ram_bytes=ram_bytes, cpu_s=cpu_s), encoding="utf-8")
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
                "timeout_atteint": False,
                "source": source
            }
        except subprocess.TimeoutExpired as e:
            return {
                "ok": False,
                "returncode": -1,
                "stdout": e.stdout.decode("utf-8", "ignore") if isinstance(e.stdout, bytes) else (e.stdout or ""),
                "stderr": (e.stderr.decode("utf-8", "ignore") if isinstance(e.stderr, bytes) else (e.stderr or ""))
                          + f"\nTimeout après {timeout}s",
                "duration": round(time.monotonic() - debut, 3),
                "timeout_atteint": True,
                "source": source
            }


def run_file(path, timeout: Optional[int] = None,
             allow_network: Optional[bool] = None,
             source: str = "user") -> Dict[str, Any]:
    """Exécute un fichier .py dans la sandbox."""
    path = Path(path)
    if not path.exists():
        return {"ok": False, "error": f"Fichier introuvable : {path}"}
    return run_code(path.read_text(encoding="utf-8"), timeout=timeout,
                    allow_network=allow_network, source=source)
