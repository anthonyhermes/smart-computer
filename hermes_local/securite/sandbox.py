"""
Sandbox d'exécution de code Python local (Hermes Local).

Exécute un extrait de code dans un sous-processus isolé :
    - répertoire temporaire dédié (cwd)
    - variables d'environnement réduites (aucune clé HERMES_MASTER_KEY / API)
    - réseau désactivé par défaut (socket bloqué), sauf SANDBOX_ALLOW_NETWORK
    - timeout configurable (Config.SANDBOX_TIMEOUT)
    - activable/désactivable via Config.SANDBOX_ENABLED

Niveaux de confinement (C4) :
    - "basic"  (P0, défaut) : rlimits RAM/CPU + socket bloqué + filtre AST.
    - "strict" (P2) : basic + confinement OS — Linux : bwrap puis nsjail si
      disponible, Windows : Job Object (KILL_ON_JOB_CLOSE), macOS :
      sandbox-exec. Si aucun binaire de confinement n'est présent, repli
      gracieux sur "basic" + log (jamais d'échec brutal).
    Le niveau se lit via Config.SANDBOX_LEVEL (ou HERMES_SANDBOX_LEVEL).

Politique source="llm" (P2) : du code généré par un modèle est refusé hors
niveau "strict" (SandboxError), sauf opt-in explicite documenté
HERMES_SANDBOX_STRICT_OPTIN=1 (à vos risques, pour les profils qui savent
ce qu'ils font).

⚠ Le code exécuté reste du code local fourni par l'utilisateur ou un LLM :
la sandbox limite le réseau, les secrets et les ressources, elle n'est pas
une prison de sécurité absolue. Le filtre AST n'est PAS une frontière de
sécurité (contournable) : le confinement réel reste le sous-processus +
rlimits (+ confinement OS en niveau strict). Voir docs/adr/0007-sandbox-strict.md.

Compatibilité : Python 3.12+
"""

import logging
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)


class SandboxError(RuntimeError):
    """Erreur de politique de sandbox (ex. code LLM refusé hors niveau strict)."""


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


def _niveau_sandbox() -> str:
    """Niveau de confinement demandé : Config.SANDBOX_LEVEL puis env, défaut "basic"."""
    niveau = getattr(Config, "SANDBOX_LEVEL", None) or os.environ.get("HERMES_SANDBOX_LEVEL", "basic")
    return str(niveau).strip().lower() or "basic"


def _optin_strict() -> bool:
    """Opt-in documenté : autorise le code LLM hors niveau strict (déconseillé)."""
    return os.environ.get("HERMES_SANDBOX_STRICT_OPTIN", "").strip().lower() in ("1", "true", "oui", "yes")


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


def _prefix_confinement(cmd: List[str], cwd: str) -> Optional[List[str]]:
    """Préfixe de confinement OS pour le niveau strict, ou None si indisponible.

    Linux : bwrap (préféré) puis nsjail si disponible.
    macOS : sandbox-exec avec un profil deny network + écritures limitées au tmp.
    Windows : géré séparément par Job Object (voir _lancer_job_object_windows).
    """
    if sys.platform.startswith("linux"):
        bwrap = shutil.which("bwrap")
        if bwrap:
            # Tout le système en lecture seule, réseau coupé (unshare-net),
            # tmp privé en écriture, mort du parent propagée.
            return [bwrap,
                    "--ro-bind", "/", "/",
                    "--dev", "/dev", "--proc", "/proc",
                    "--tmpfs", cwd, "--chdir", cwd,
                    "--unshare-net", "--die-with-parent",
                    "--"] + cmd
        nsjail = shutil.which("nsjail")
        if nsjail:
            return [nsjail, "--mode", "o", "--cwd", cwd,
                    "--disable_clone_newnet", "--disable_proc",
                    "--"] + cmd
        return None
    if sys.platform == "darwin":
        sandbox_exec = shutil.which("sandbox-exec")
        if sandbox_exec:
            # Profil Seatbelt : tout autorisé sauf réseau et écritures disque,
            # sauf le répertoire temporaire de la sandbox.
            profil = ("(version 1)(allow default)(deny network*)"
                      "(deny file-write* (subpath \"/\"))"
                      f"(allow file-write* (subpath \"{cwd}\"))")
            return [sandbox_exec, "-p", profil, "--"] + cmd
        return None
    return None


def _lancer_job_object_windows(cmd: List[str], cwd: str, env: Dict[str, str],
                               timeout: int) -> subprocess.CompletedProcess:
    """Exécute cmd dans un Job Object Windows avec KILL_ON_JOB_CLOSE.

    Le processus fils (et ses descendants éventuels) est tué à la fermeture
    du handle du job, y compris en cas de timeout. Lève OSError si l'API
    Job Object est indisponible (le caller retombe alors sur basic + log).
    """
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.windll.kernel32
    JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
    JOB_OBJECT_EXTENDED_LIMIT_INFORMATION = 9

    class _IO_COUNTERS(ctypes.Structure):
        _fields_ = [(n, wintypes.DWORDLONG) for n in (
            "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
            "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]

    class _BASIC_LIMIT(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", wintypes.LARGE_INTEGER),
                    ("PerJobUserTimeLimit", wintypes.LARGE_INTEGER),
                    ("LimitFlags", wintypes.DWORD),
                    ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t),
                    ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t),
                    ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD)]

    class _EXTENDED_LIMIT(ctypes.Structure):
        _fields_ = [("BasicLimitInformation", _BASIC_LIMIT),
                    ("IoInfo", _IO_COUNTERS),
                    ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]

    kernel32.CreateJobObjectW.restype = wintypes.HANDLE
    kernel32.CreateJobObjectW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    job = kernel32.CreateJobObjectW(None, None)
    if not job:
        raise OSError("CreateJobObjectW a échoué")
    try:
        info = _EXTENDED_LIMIT()
        info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        ok = kernel32.SetInformationJobObject(
            job, JOB_OBJECT_EXTENDED_LIMIT_INFORMATION,
            ctypes.byref(info), ctypes.sizeof(info))
        if not ok:
            raise OSError("SetInformationJobObject a échoué")
        proc = subprocess.Popen(cmd, cwd=cwd, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if not kernel32.AssignProcessToJobObject(job, proc._handle):
            proc.kill()
            proc.wait()
            raise OSError("AssignProcessToJobObject a échoué")
        try:
            out, err = proc.communicate(timeout=timeout)
        finally:
            # KILL_ON_JOB_CLOSE : fermer le job tue le processus restant (timeout...)
            kernel32.CloseHandle(job)
        return subprocess.CompletedProcess(cmd, proc.returncode, out, err)
    except Exception:
        kernel32.CloseHandle(job)
        raise


def _lancer(cmd: List[str], cwd: str, env: Dict[str, str], timeout: int,
            niveau: str) -> Tuple[subprocess.CompletedProcess, str]:
    """Lance la commande sandbox ; en niveau strict, ajoute le confinement OS.

    Retourne (CompletedProcess, mode) avec mode dans
    {"basic", "bwrap", "nsjail", "sandbox-exec", "job-object", "basic-fallback"}.
    """
    if niveau == "strict":
        prefix = _prefix_confinement(cmd, cwd)
        if prefix is not None:
            mode = Path(prefix[0]).name
            logger.info("sandbox strict : confinement OS via %s", mode)
            return (subprocess.run(prefix, capture_output=True, text=True,
                                   cwd=cwd, env=env, timeout=timeout), mode)
        if sys.platform == "win32":
            try:
                return (_lancer_job_object_windows(cmd, cwd, env, timeout), "job-object")
            except OSError as e:
                logger.warning("Job Object Windows indisponible (%s) : repli sur basic", e)
        else:
            logger.warning(
                "niveau strict demandé mais aucun binaire de confinement OS "
                "(bwrap/nsjail sur Linux, sandbox-exec sur macOS) trouvé : "
                "repli gracieux sur basic")
        return (subprocess.run(cmd, capture_output=True, text=True,
                               cwd=cwd, env=env, timeout=timeout), "basic-fallback")
    return (subprocess.run(cmd, capture_output=True, text=True,
                           cwd=cwd, env=env, timeout=timeout), "basic")


def run_code(code: str, timeout: Optional[int] = None,
             allow_network: Optional[bool] = None,
             source: str = "user") -> Dict[str, Any]:
    """
    Exécute du code Python local dans la sandbox.

    source="user" (fourni explicitement) ou "llm" (généré par un modele) :
    le code LLM est toujours traité comme non fiable et tagué dans le résultat.
    Hors niveau "strict", le code LLM est REFUSÉ (SandboxError) sauf opt-in
    HERMES_SANDBOX_STRICT_OPTIN=1.
    Retourne {ok, returncode, stdout, stderr, duration, timeout_atteint, source,
              niveau, confinement}.
    """
    if not Config.SANDBOX_ENABLED:
        return {"ok": False, "error": "Sandbox désactivée (Config.SANDBOX_ENABLED=False)"}
    timeout = int(timeout or Config.SANDBOX_TIMEOUT)
    allow_network = Config.SANDBOX_ALLOW_NETWORK if allow_network is None else bool(allow_network)
    source = "llm" if source == "llm" else "user"
    niveau = _niveau_sandbox()

    if source == "llm" and niveau != "strict" and not _optin_strict():
        raise SandboxError(
            "code généré par un LLM refusé hors niveau 'strict' : passez "
            "HERMES_SANDBOX_LEVEL=strict (recommandé) ou HERMES_SANDBOX_STRICT_OPTIN=1 "
            "(opt-in documenté, déconseillé)")
    if source == "llm":
        logger.warning("Exécution de code généré par un LLM dans la sandbox (traité comme non fiable)")
    ok_ast, err_ast = _validation_ast(code)
    if not ok_ast:
        return {"ok": False, "error": f"code rejeté par le filtre AST: {err_ast}",
                "returncode": -2, "source": source, "niveau": niveau}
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
            proc, mode = _lancer([sys.executable, str(script)], tmp, env, timeout, niveau)
            return {
                "ok": proc.returncode == 0,
                "returncode": proc.returncode,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "duration": round(time.monotonic() - debut, 3),
                "timeout_atteint": False,
                "source": source,
                "niveau": niveau,
                "confinement": mode,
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
                "source": source,
                "niveau": niveau,
                "confinement": "timeout",
            }


def run_file(path, timeout: Optional[int] = None,
             allow_network: Optional[bool] = None,
             source: str = "user") -> Dict[str, Any]:
    """Exécute un fichier .py dans la sandbox (mêmes règles que run_code)."""
    path = Path(path)
    if not path.exists():
        return {"ok": False, "error": f"Fichier introuvable : {path}"}
    return run_code(path.read_text(encoding="utf-8"), timeout=timeout,
                    allow_network=allow_network, source=source)
