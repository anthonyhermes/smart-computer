"""Itération 10min #11 — D51 : watchdog.ps1 intègre health_check.py + bench_auto.py."""
import subprocess
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
WATCHDOG = ROOT / "prototype" / "watchdog.ps1"


def test_d51_watchdog_contient_les_appels():
    txt = WATCHDOG.read_text(encoding="utf-8")
    assert "scripts\\health_check.py" in txt and "--log" in txt
    assert "scripts\\bench_auto.py" in txt and "--max-jours 7" in txt
    assert txt.count("{") == txt.count("}")  # accolades équilibrées


def test_d51_watchdog_parse_powershell():
    """Parse AST réel du ps1 via powershell (disponible sur cette machine Windows)."""
    import shutil
    if shutil.which("powershell") is None:
        pytest.skip("powershell absent (hors Windows)")
    ps_cmd = (
        "$e=$null; $t=$null; "
        "[void][System.Management.Automation.Language.Parser]::ParseFile('" + str(WATCHDOG) + "', [ref]$t, [ref]$e); "
        "if ($e.Count -gt 0) { $e | ForEach-Object { $_.Message }; exit 1 } else { 'PARSE_OK' }"
    )
    r = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_cmd],
        capture_output=True)
    out = (r.stdout + r.stderr).decode("utf-8", errors="replace")
    assert "PARSE_OK" in out, out
