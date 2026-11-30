#!/usr/bin/env python3
"""rapport_hebdo.py — génère un dashboard HTML de l'état du PC + projets HERMES.

Sources (lecture seule) :
  - les derniers recaps `## Recap ...` de optimisations_pc.md (tableaux copiés tels quels)
  - métriques live optionnelles (--live, défaut) : RAM/disque via systeminfo/powershell,
    saturations HERMES, lignes decisions.jsonl, modèles Ollama chargés, stats cache SQLite

Usage:
  python scripts/rapport_hebdo.py                          # rapports/rapport_pc_YYYY-MM-DD.html, live
  python scripts/rapport_hebdo.py --no-live --recaps 8      # sans appels système (rapide)
  python scripts/rapport_hebdo.py --pc-md C:/Users/antho/optimisations_pc.md --out rapports/x.html
"""
import argparse
import datetime as dt
import html
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PC_MD = Path(r"C:/Users/antho/optimisations_pc.md")


def extraire_recaps(md_text: str, n: int):
    """Retourne les n derniers blocs `## Recap ...` (titre + lignes du tableau)."""
    blocs = re.split(r"(?m)^(?=## Recap )", md_text)
    recaps = [b for b in blocs if b.startswith("## Recap ")]
    return recaps[-n:] if n else recaps


def md_table_en_lignes(bloc: str):
    lignes = [l for l in bloc.splitlines() if l.startswith("|")]
    return lignes


def dernier_health(log_path):
    """Dernière ligne JSON de rapports/health.log (écrit par le watchdog via
    health_check.py --log) -> dict, ou None si absent/illisible."""
    p = Path(log_path)
    if not p.exists():
        return None
    try:
        lignes = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
        return json.loads(lignes[-1]) if lignes else None
    except (ValueError, OSError):
        return None


def metriques_live():
    """Métriques live (lecture seule). Chaque appel est isolé : un échec -> valeur 'n/a'."""
    out = {}
    # D95 : dernier health_check (watchdog) — alertes + saturation récente
    h = dernier_health(ROOT / "rapports" / "health.log")
    if h:
        out["Dernier health_check"] = (f"{h.get('ts')} — alertes: {h.get('alertes') or 'aucune'}"
                                        f" — saturation_recente: {h.get('saturation_recente')}")
    def run(cmd):
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=30)
            return (r.stdout + r.stderr).decode("utf-8", errors="replace")
        except Exception as e:
            return f"n/a ({e})"
    si = run(["systeminfo"])
    m = {}
    for line in si.splitlines():
        if "moire" in line.lower():
            k, _, v = line.partition(":")
            m[k.strip()] = v.strip()
    out["RAM"] = m or "n/a"
    d = run(["powershell", "-NoProfile", "-Command",
             "$d=Get-CimInstance Win32_LogicalDisk -Filter \"DeviceID='C:'\"; "
             "\"C: libre {0:N1} Go / {1:N1} Go ({2:N1} pct)\" -f ($d.FreeSpace/1GB),($d.Size/1GB),(100*$d.FreeSpace/$d.Size)"])
    out["Disque C:"] = d.strip() or "n/a"
    try:
        sat = json.loads(Path(r"C:/Users/antho/.hermes_local/ressources_saturation.json").read_text(encoding="utf-8"))
        e = sat.get("entrees", []) if isinstance(sat, dict) else sat
        out["Saturations HERMES"] = f"{sum(1 for x in e if x.get('sature') is True)} / {len(e)} entrées"
    except Exception as e:
        out["Saturations HERMES"] = f"n/a ({e})"
    try:
        fp = Path(r"C:/Users/antho/.hermes_local/tri/decisions.jsonl")
        n = sum(1 for _ in fp.open(errors="ignore"))
        out["Décisions de tri"] = f"{n} lignes ({fp.stat().st_mtime and dt.datetime.fromtimestamp(fp.stat().st_mtime):%Y-%m-%d %H:%M})"
    except Exception as e:
        out["Décisions de tri"] = f"n/a ({e})"
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/ps", timeout=5) as r:
            models = [m["name"] for m in json.loads(r.read().decode()).get("models", [])]
        out["Ollama chargé"] = ", ".join(models) if models else "aucun modèle chargé"
    except Exception:
        out["Ollama chargé"] = "Ollama arrêté"
    try:
        sys.path.insert(0, str(ROOT))
        from hermes_local.core.ia_local import IACache
        c = IACache()
        st = c.stats()
        db = Path(c.db_path)
        out["Cache IA"] = f"{st} | db {round(db.stat().st_size/1e6,1)} Mo" if db.exists() else f"{st} | db absent"
    except Exception as e:
        out["Cache IA"] = f"n/a ({e})"
    return out


def generer_html(recaps, live, titre_date):
    h = ["<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>",
         f"<title>Rapport PC — {titre_date}</title>",
         "<style>body{font-family:Segoe UI,Arial,sans-serif;margin:2em;background:#fafafa}"
         "table{border-collapse:collapse;margin:1em 0;background:#fff}"
         "th,td{border:1px solid #ccc;padding:4px 10px;font-size:13px;text-align:left}"
         "th{background:#e8e8e8}h1{color:#333}h2{color:#555;border-bottom:1px solid #ddd}</style>",
         "</head><body>",
         f"<h1>Rapport PC — Inspiron 16 5620 — {html.escape(titre_date)}</h1>",
         "<p>Généré automatiquement (lecture seule) par scripts/rapport_hebdo.py.</p>"]
    if live:
        h.append("<h2>Métriques live</h2><table><tr><th>Métrique</th><th>Valeur</th></tr>")
        for k, v in live.items():
            h.append(f"<tr><td>{html.escape(str(k))}</td><td>{html.escape(str(v))}</td></tr>")
        h.append("</table>")
    h.append(f"<h2>Derniers recaps ({len(recaps)})</h2>")
    for bloc in reversed(recaps):
        lignes = md_table_en_lignes(bloc)
        titre = bloc.splitlines()[0]
        h.append(f"<h3>{html.escape(titre)}</h3>")
        if lignes:
            h.append("<table>")
            for i, l in enumerate(lignes):
                cells = [c.strip() for c in l.strip().strip("|").split("|")]
                tag = "th" if i == 0 else "td"
                h.append("<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>")
            h.append("</table>")
    h.append("</body></html>")
    return "\n".join(h)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Dashboard HTML de l'état du PC (lecture seule)")
    ap.add_argument("--pc-md", default=str(DEFAULT_PC_MD), help="Chemin de optimisations_pc.md")
    ap.add_argument("--out", default=None, help="HTML de sortie (défaut: rapports/rapport_pc_YYYY-MM-DD_HHMM.html)")
    ap.add_argument("--recaps", type=int, default=6, help="Nombre de recaps à inclure (défaut 6, 0 = tous)")
    ap.add_argument("--no-live", action="store_true", help="Ne collecte pas les métriques live (rapide)")
    args = ap.parse_args(argv)

    now = dt.datetime.now()
    md = Path(args.pc_md).read_text(encoding="utf-8")
    recaps = extraire_recaps(md, args.recaps)
    live = None if args.no_live else metriques_live()
    out = Path(args.out) if args.out else ROOT / "rapports" / f"rapport_pc_{now:%Y-%m-%d_%H%M}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(generer_html(recaps, live, now.strftime("%Y-%m-%d %H:%M")), encoding="utf-8")
    print(f"Rapport écrit : {out} ({len(recaps)} recaps, live={'oui' if live else 'non'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
