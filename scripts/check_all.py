#!/usr/bin/env python3
"""check_all.py — porte de contrôle one-command du projet smart-computer.

Enchaîne, avec le venv du dépôt :
  1. pytest (sélection rapide par défaut : tests/test_iter*.py + test_maintenance.py
     + smoke_test.py ; --full = toute la suite tests/)
  2. scripts/security_check.py (audit secrets/.env)
  3. scripts/gen_cli_doc.py --check (docs/CLI.md à jour)

--quick : saute pytest (utile dans la boucle 30 min), ne garde que sécurité + doc.
Exit code 0 si tout passe, 1 sinon. Chaque étape affiche OK/ECHEC.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = ROOT / ".venv" / "Scripts" / "python.exe"
if not PY.exists():
    PY = Path(sys.executable)


def _run(label: str, argv: list) -> bool:
    print(f"\n=== {label} ===")
    print(" ".join(str(a) for a in argv))
    r = subprocess.run([str(a) for a in argv], cwd=ROOT)
    ok = r.returncode == 0
    print(f"[{label}] {'OK' if ok else 'ECHEC'} (exit {r.returncode})")
    return ok


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Vérifie tests + sécurité + doc CLI")
    ap.add_argument("--full", action="store_true",
                    help="Lance TOUTE la suite tests/ (peut échouer sans Ollama/réseau)")
    ap.add_argument("--quick", action="store_true",
                    help="Saute pytest (sécurité + doc seulement)")
    ap.add_argument("--with-releases", action="store_true",
                    help="Régénère aussi docs/RELEASES.md depuis git log (traçabilité à jour)")
    ap.add_argument("--releases-out", default=str(ROOT / "docs" / "RELEASES.md"),
                    help="Sortie de RELEASES.md (défaut: docs/RELEASES.md)")
    args = ap.parse_args(argv)

    results = {}
    if not args.quick:
        if args.full:
            test_argv = [PY, "-m", "pytest", "tests/", "-q"]
        else:
            tests = sorted(str(p) for p in (ROOT / "tests").glob("test_iter*.py"))
            tests += [str(ROOT / "tests" / "test_maintenance.py"),
                      str(ROOT / "tests" / "smoke_test.py")]
            test_argv = [PY, "-m", "pytest", *tests, "-q"]
        results["pytest"] = _run("pytest", test_argv)
    results["security"] = _run("security_check", [PY, ROOT / "scripts" / "security_check.py"])
    results["cli_doc"] = _run("gen_cli_doc --check", [PY, ROOT / "scripts" / "gen_cli_doc.py", "--check"])
    if args.with_releases:
        results["releases"] = _run("gen_releases", [PY, ROOT / "scripts" / "gen_releases.py",
                                                     "--max", "50", "--out", args.releases_out])

    print("\n=== Bilan check_all ===")
    for k, v in results.items():
        print(f"  {k}: {'OK' if v else 'ECHEC'}")
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
