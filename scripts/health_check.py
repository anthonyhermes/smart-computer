#!/usr/bin/env python3
"""health_check.py — surveillance lecture seule du PC (Inspiron 16 5620).

Vérifie : RAM libre >= --ram-min-mo (défaut 1024), disque C: >= --disque-min-pct
(défaut 5 %), Ollama joignable (--no-ollama pour désactiver ce contrôle).
Exit code 0 si tout va bien, 1 sinon. Avec --log, ajoute une ligne d'alerte
au fichier log quand un seuil est franchi (jamais de modification système).

Usage:
  python scripts/health_check.py                          # live, seuils par défaut
  python scripts/health_check.py --ram-min-mo 2048 --disque-min-pct 8 --log rapports/health.log
  python scripts/health_check.py --no-live                # test/self-check sans appels système
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
import urllib.request
from pathlib import Path


def saturation_recente(sat_path, depuis_min: float, maintenant=None) -> bool:
    """True si une entrée saturé:true de ressources_saturation.json est récente
    (< depuis_min minutes). False si fichier absent ou aucune récente."""
    import time
    p = Path(sat_path)
    if not p.exists():
        return False
    maintenant = maintenant if maintenant is not None else time.time()
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        entrees = data.get("entrees", []) if isinstance(data, dict) else data
    except (ValueError, OSError):
        return False
    limite = maintenant - depuis_min * 60
    return any(x.get("sature") is True and x.get("ts", 0) > limite for x in entrees)


def evaluer(ram_libre_mo, disque_pct, ollama_up, ram_min, disque_min,
            ollama_requis=True, sat_recente=None):
    """Fonction pure : retourne la liste des alertes (chaînes). Vide = tout va bien."""
    alertes = []
    if ram_libre_mo is not None and ram_libre_mo < ram_min:
        alertes.append(f"RAM libre {ram_libre_mo} Mo < seuil {ram_min} Mo")
    if disque_pct is not None and disque_pct < disque_min:
        alertes.append(f"Disque C: {disque_pct} % libre < seuil {disque_min} %")
    if ollama_requis and not ollama_up:
        alertes.append("Ollama ne répond pas (http://127.0.0.1:11434)")
    if sat_recente:
        alertes.append("Nouvelle saturation HERMES récente (ressources_saturation.json)")
    return alertes


def collecter_temp_cpu():
    """D110 : température CPU (°C) via WMI MSAcpi_ThermalZoneTemperature.
    Lecture seule ; None si indisponible."""
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "Get-WmiObject MSAcpi_ThermalZoneTemperature "
                            "-Namespace \"root/wmi\" | Select-Object -First 1 -ExpandProperty CurrentTemperature"],
                           capture_output=True, timeout=30)
        raw = (r.stdout or b"").decode("utf-8", errors="replace").strip().replace(",", ".")
        if raw:
            return round((float(raw) - 2732) / 10.0, 1)  # dixièmes de K -> °C
    except Exception:
        pass
    return None


def score_sante(ram_libre_mo, disque_pct, ollama_up, temp_c=None,
                ram_min=1024, disque_min=5.0, temp_max=80.0):
    """D142 : score global 0-100 (100 = parfait). Pondéré : RAM 35, disque 25,
    Ollama 25, température 15. Valeurs inconnues = neutres."""
    score = 0.0
    poids_total = 0.0
    if ram_libre_mo is not None:
        score += 35 * min(1.0, ram_libre_mo / max(ram_min * 4, 1))
        poids_total += 35
    if disque_pct is not None:
        score += 25 * min(1.0, disque_pct / max(disque_min * 4, 1))
        poids_total += 25
    if ollama_up:
        score += 25
    poids_total += 25
    if temp_c is not None:
        # plein score si temp <= temp_max/2, linéaire ensuite, 0 à temp_max
        score += 15 * min(1.0, max(0.0, (temp_max - temp_c) / (temp_max * 0.5)))
        poids_total += 15
    if poids_total == 0:
        return None
    return round(100 * score / poids_total)


def sparkline(valeurs, largeur=20):
    """D114 : sparkline CLI ▁▂▃▄▅▆▇█ des dernières valeurs (RAM libre Mo)."""
    if not valeurs:
        return ""
    blocs = "▁▂▃▄▅▆▇█"
    v = valeurs[-largeur:]
    mn, mx = min(v), max(v)
    if mx == mn:
        return blocs[0] * len(v)
    return "".join(blocs[min(7, int(8 * (x - mn) / (mx - mn)))] for x in v)


def collecter():
    """Collecte live (lecture seule). Retourne (ram_libre_mo, disque_pct, ollama_up)."""
    ram = None
    try:
        r = subprocess.run(["systeminfo"], capture_output=True, timeout=30)
        txt = (r.stdout + r.stderr).decode("utf-8", errors="replace")
        for line in txt.splitlines():
            if "disponible" in line.lower() and "moire" in line.lower():
                ram = int("".join(c for c in line.split(":")[1] if c.isdigit()))
                break
    except Exception:
        pass
    disque = None
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "$d=Get-CimInstance Win32_LogicalDisk -Filter \"DeviceID='C:'\"; "
                            "[math]::Round(100*$d.FreeSpace/$d.Size,1)"],
                           capture_output=True, timeout=30)
        disque = float((r.stdout + r.stderr).decode("utf-8", errors="replace").strip().replace(",", "."))
    except Exception:
        pass
    ollama = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=5) as r:
            ollama = r.status == 200
    except Exception:
        ollama = False
    return ram, disque, ollama


def check_env():
    """D144 : vérifie l'environnement d'exécution (lecture seule) : venv du projet
    et dépendances importables. Retourne la liste des alertes."""
    alertes = []
    racine = Path(__file__).resolve().parents[1]
    if Path(sys.executable).resolve().parent != (racine / ".venv" / "Scripts").resolve():
        alertes.append(f"Python hors .venv projet : {sys.executable}")
    try:
        import requests  # noqa: F401
    except ImportError:
        alertes.append("Dépendance 'requests' non importable dans ce venv")
    # D174 : statut antivirus (Windows Defender) en LECTURE SEULE — aucun scan
    # déclenché, aucune modification
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command",
                            "Get-MpComputerStatus | Select-Object -Property "
                            "RealTimeProtectionEnabled, AntivirusEnabled, "
                            "QuickScanAge, FullScanAge | ConvertTo-Json -Compress"],
                           capture_output=True, timeout=30)
        raw = (r.stdout or b"").decode("utf-8", errors="replace").strip()
        if raw:
            st = json.loads(raw)
            if st.get("AntivirusEnabled") is False:
                alertes.append("Antivirus désactivé (Get-MpComputerStatus)")
            elif st.get("RealTimeProtectionEnabled") is False:
                alertes.append("Protection temps réel ANTIVIRUS DÉSACTIVÉE (lecture seule)")
    except Exception:
        pass  # non bloquant (hors Windows ou Defender absent)
    return alertes


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Health check lecture seule (RAM, disque, Ollama)")
    ap.add_argument("--ram-min-mo", type=int, default=1024, help="Seuil RAM libre en Mo (défaut 1024)")
    ap.add_argument("--disque-min-pct", type=float, default=5.0, help="Seuil % libre C: (défaut 5)")
    ap.add_argument("--no-ollama", action="store_true", help="Ne pas vérifier Ollama")
    ap.add_argument("--sat-file", default=r"C:/Users/antho/.hermes_local/ressources_saturation.json",
                    help="Fichier des saturations HERMES à surveiller")
    ap.add_argument("--sat-depuis-min", type=float, default=30.0,
                    help="Alerte si une saturation saturé:true date de moins de N minutes (défaut 30)")
    ap.add_argument("--no-live", action="store_true", help="Aucun appel système (valeurs None)")
    ap.add_argument("--temp-max-c", type=float, default=80.0,
                    help="D129 : alerte si température CPU > N °C (défaut 80)")
    ap.add_argument("--no-temp", action="store_true", help="Ne pas lire la température CPU")
    ap.add_argument("--check-env", action="store_true",
                    help="D144 : vérifie aussi l'environnement (venv, dépendances importables)")
    ap.add_argument("--historique", metavar="JSONL",
                    help="D113 : ajoute l'état à cet historique JSONL (30 j glissants)")
    ap.add_argument("--sparkline", action="store_true",
                    help="D114 : affiche la sparkline RAM des 20 dernières entrées de l'historique")
    ap.add_argument("--json", action="store_true", help="Sortie JSON (déjà le défaut ; flag explicite D143)")
    ap.add_argument("--log", help="Fichier log : une ligne d'alerte y est ajoutée si seuil franchi")
    args = ap.parse_args(argv)

    if args.no_live:
        ram, disque, ollama, temp = None, None, True, None
        sat_rec = None
    else:
        ram, disque, ollama = collecter()
        temp = None if args.no_temp else collecter_temp_cpu()
        sat_rec = saturation_recente(args.sat_file, args.sat_depuis_min)
    alertes = evaluer(ram, disque, ollama, args.ram_min_mo, args.disque_min_pct,
                      ollama_requis=not args.no_ollama, sat_recente=sat_rec)
    if temp is not None and temp > args.temp_max_c:
        alertes.append(f"Température CPU {temp} °C > seuil {args.temp_max_c} °C")
    if args.check_env:
        alertes += check_env()

    etat = {"ts": dt.datetime.now().isoformat(timespec="seconds"),
            "ram_libre_mo": ram, "disque_pct": disque, "ollama_up": ollama,
            "temp_cpu_c": temp,
            "score_sante": score_sante(ram, disque, ollama, temp,
                                        args.ram_min_mo, args.disque_min_pct, args.temp_max_c),
            "saturation_recente": sat_rec,
            "alertes": alertes}
    # D113/D114 : historique JSONL (30 j glissants) + sparkline RAM
    hist_path = args.historique
    if hist_path:
        hp = Path(hist_path)
        hp.parent.mkdir(parents=True, exist_ok=True)
        lignes = []
        if hp.exists():
            try:
                lignes = [json.loads(l) for l in hp.read_text(encoding="utf-8").splitlines() if l.strip()]
            except (ValueError, OSError):
                lignes = []
        lignes.append(etat)
        limite = dt.datetime.now() - dt.timedelta(days=30)
        lignes = [l for l in lignes
                  if dt.datetime.fromisoformat(l["ts"]) >= limite]
        hp.write_text("\n".join(json.dumps(l, ensure_ascii=False) for l in lignes) + "\n",
                      encoding="utf-8")
        if args.sparkline:
            rams = [l["ram_libre_mo"] for l in lignes if l.get("ram_libre_mo") is not None]
            print(f"RAM (Mo) : {sparkline(rams)}")
    print(json.dumps(etat, ensure_ascii=False))
    if alertes:
        if args.log:
            p = Path(args.log)
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("a", encoding="utf-8") as f:
                f.write(json.dumps(etat, ensure_ascii=False) + "\n")
        for a in alertes:
            print(f"ALERTE: {a}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
