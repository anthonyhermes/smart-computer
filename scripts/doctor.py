#!/usr/bin/env python3
"""doctor.py — C161 : diagnostic complet unifié (lecture seule).

Agrège : health_check (RAM/disque/Ollama/temp/score), kb stats, tri stats,
sessions stats. Sortie JSON. Exit 1 si une alerte.

Usage : python scripts/doctor.py [--json] [--no-live]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Diagnostic complet hermes-local (lecture seule)")
    ap.add_argument("--json", action="store_true", help="Sortie JSON (défaut)")
    ap.add_argument("--no-live", action="store_true", help="Pas d'appels système externes")
    args = ap.parse_args(argv)

    import datetime as dt
    rapport = {"ts": dt.datetime.now().isoformat(timespec="seconds"), "composants": {}}

    # 1) health système
    try:
        import health_check as hc
        if args.no_live:
            ram, disque, ollama, temp = None, None, True, None
        else:
            ram, disque, ollama = hc.collecter()
            temp = hc.collecter_temp_cpu()
        alertes = hc.evaluer(ram, disque, ollama, 1024, 5.0, ollama_requis=not args.no_live,
                             sat_recente=None)
        if temp is not None and temp > 80:
            alertes.append(f"Température CPU {temp} °C > 80 °C")
        rapport["composants"]["health"] = {
            "ram_libre_mo": ram, "disque_pct": disque, "ollama_up": ollama,
            "temp_cpu_c": temp, "score_sante": hc.score_sante(ram, disque, ollama, temp),
            "alertes": alertes}
    except Exception as e:
        rapport["composants"]["health"] = {"erreur": str(e)}

    # 2) KB (backend par défaut)
    try:
        from hermes_local.knowledge.knowledge_base import KnowledgeBase
        kb = KnowledgeBase()
        rapport["composants"]["kb"] = kb.stats()
        rapport["composants"]["kb_health"] = kb.health()
    except Exception as e:
        rapport["composants"]["kb"] = {"erreur": str(e)}

    # 3) tri (journal)
    try:
        from hermes_local.knowledge.ingestion import stats_decisions
        rapport["composants"]["tri"] = stats_decisions()
    except Exception as e:
        rapport["composants"]["tri"] = {"erreur": str(e)}

    alertes = rapport["composants"].get("health", {}).get("alertes", [])
    rapport["alertes"] = alertes
    print(json.dumps(rapport, ensure_ascii=False, indent=1, default=str))
    return 1 if alertes else 0


if __name__ == "__main__":
    sys.exit(main())
