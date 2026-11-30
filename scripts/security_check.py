#!/usr/bin/env python3
"""security_check.py — audit rapide de sécurité du dépôt smart-computer.

Vérifie (lecture seule, via git) :
  1. `.env` n'est PAS versionné (gitignore + git ls-files)
  2. aucun secret obvious dans les fichiers versionnés (patterns API key/token)
  3. `.env.example` présent (doc des variables)
  4. `tests/` présent
  5. `~/.hermes/.env` (hors dépôt) existe ou non — information seule

Usage : .venv/Scripts/python.exe scripts/security_check.py [--json]
Exit 0 si tout passe, 1 sinon.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECRET_PATTERNS = [
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"]([^'\"]{8,})['\"]"),
    re.compile(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{32,}(?![A-Za-z0-9_-])"),
    re.compile(r"(?i)(mistral[_-]?api[_-]?key)\s*[:=]\s*['\"]([^'\"]{8,})['\"]"),
]
PLACEHOLDER_WORDS = ("votre", "xxx", "example", "changeme", "placeholder",
                     "dummy", "sample", "todo", "1234", "abcdef", "test",
                     "mot-de-passe", "mot de passe", "cle-secrete", "cle secrète")
SKIP_FILES = {".env.example", "scripts/security_check.py"}
SKIP_DIRS = ("_doublons", "prototype/lots")  # textes extraits de documents, pas du code


def _is_placeholder(val: str) -> bool:
    v = val.lower()
    return any(w in v for w in PLACEHOLDER_WORDS)


def _git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args],
                          capture_output=True, text=True).stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    checks = {}
    tracked = _git("ls-files").splitlines()
    checks["env_non_versionne"] = ".env" not in tracked and ".env.local" not in tracked
    secrets = []
    for f in tracked:
        if f in SKIP_FILES or any(f.startswith(d) or f"/{d}/" in f"/{f}" for d in SKIP_DIRS):
            continue
        if not f.endswith((".py", ".md", ".txt", ".ps1", ".sh", ".json", ".yml", ".yaml", ".cmd")):
            continue
        try:
            content = (ROOT / f).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for pat in SECRET_PATTERNS:
            for m in pat.finditer(content):
                val = m.group(2) if m.lastindex and m.lastindex >= 2 else m.group(0)
                if _is_placeholder(val):
                    continue
                secrets.append(f"{f}: {m.group(0)[:40]}...")
    checks["aucun_secret_versionne"] = not secrets
    checks["env_example_present"] = (ROOT / ".env.example").exists() or ".env.example" in tracked
    checks["tests_presents"] = any(f.startswith("tests/") for f in tracked)
    env_home = Path.home() / ".hermes" / ".env"
    checks["env_hermes_existe"] = env_home.exists()  # info seule

    ok = checks["env_non_versionne"] and checks["aucun_secret_versionne"] \
        and checks["env_example_present"] and checks["tests_presents"]
    rapport = {"ok": ok, "checks": checks,
               "secrets_trouves": secrets[:10],
               "dossier": str(ROOT)}
    if args.json:
        print(json.dumps(rapport, ensure_ascii=False, indent=2))
    else:
        for k, v in checks.items():
            print(f"  [{'OK' if v else 'ECHEC' if k != 'env_hermes_existe' else 'INFO'}] {k}: {v}")
        if secrets:
            print("  secrets potentiels:")
            for s in secrets[:10]:
                print(f"    - {s}")
        print(f"RESULTAT: {'OK' if ok else 'ECHEC'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
