"""Chantier final — hermes doctor / lint-md en CLI, D174 antivirus (check_env),
D115 rapport_quotidien."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def test_cli_doctor_et_lint_md_parse():
    import hermes_local.cli as cli
    p = cli.build_parser()
    a = p.parse_args(["doctor", "--no-live"])
    assert a.commande == "doctor" and a.no_live is True
    a = p.parse_args(["lint-md", "--fichier", "C:/Users/antho/optimisations_pc.md"])
    assert a.commande == "lint-md"


def test_cmd_doctor_no_live():
    import hermes_local.cli as cli
    p = cli.build_parser()
    args = p.parse_args(["doctor", "--no-live"])
    rc = cli.cmd_doctor(args)
    assert rc in (0, 1)


def test_d174_check_env_retourne_liste(monkeypatch):
    import health_check as hc
    # Defender présent ou non, check_env ne doit jamais lever
    alertes = hc.check_env()
    assert isinstance(alertes, list)


def test_d115_rapport_quotidien(tmp_path, capsys):
    import rapport_quotidien as rq
    out = tmp_path / "quotidien"
    rc = rq.main(["--no-live", "--out-dir", str(out)])
    assert rc == 0  # --no-live : pas d'alerte
    import datetime as dt
    f = out / f"{dt.date.today().isoformat()}.json"
    assert f.exists()
    data = json.loads(f.read_text(encoding="utf-8"))
    assert "score_sante" in data and "kb" in data and "tri" in data
    assert (out / "quotidien.jsonl").exists()
