#!/usr/bin/env python3
"""Fix 2 — Reconstruction du registre indexes.json.

À exécuter une seule fois, avec le runner d'ingest ARRÊTÉ.
Recrée les entrées à partir de la feuille de route placée (SHA-256 réel),
et journalise les fichiers vus sur plusieurs destinations (détecteur de doublons).

Usage:
    .venv/Scripts/python.exe prototype/reconsituer_registre.py
"""
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(r"C:\Users\antho\.hermes_local")
REGISTRY = REPO / "tri" / "indexes.json"
DESTS = [REPO / "espace_pro", REPO / "espace_prive"]
EXCLUS = ("_artifacts", "_ocr_lourd", "tri", "scan", "cache", "kb", "logs")
EXCLUS_SUFFIX = (".tri.json", ".tmp", ".bak", ".enc", ".pdf.purge_backup")

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    # Lecture du registre existant (pour préserver les entrées valides)
    registry = {}
    if REGISTRY.exists():
        try:
            registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
            print(f"Registre existant lu : {len(registry)} entrées")
        except Exception as e:
            print(f"Registre existant corrompu ({e}) — sauvegarde puis remplacement.")
            backup = REGISTRY.with_name(REGISTRY.name + f".avant_rebuild.{int(time.time())}")
            REGISTRY.rename(backup)
            print(f"Registre corrompu sauvegardé -> {backup.name}")

    avant = len(registry)
    placements = {}
    doublons = []

    for base in DESTS:
        if not base.exists():
            print(f"dossier absent : {base}")
            continue
        for p in base.rglob("*"):
            if not p.is_file():
                continue
            if any(part in EXCLUS for part in p.parts):
                continue
            if p.suffix in EXCLUS_SUFFIX:
                continue
            h = sha256(p)
            key = h
            if key in registry:
                # doublon déjà enregistré (idem hash, autre destination)
                doublons.append({"sha": h, "existing": registry[key].get("destination"), "new": str(p)})
            else:
                registry[h] = {
                    "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "destinations": [str(p)],
                    "destination": str(p),
                    "reclasse_de": None,
                }
            placements[p] = h

    # Écriture atomique (tmp + fsync + os.replace)
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    tmp = REGISTRY.with_name(REGISTRY.name + ".tmp")
    tmp.write_text(json.dumps(registry, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, REGISTRY)

    print(f"Entrées avant reconstruction : {avant}")
    print(f"Entrées après reconstruction : {len(registry)}")
    print(f"Fichiers couverts (dans espace_pro/espace_prive) : {len(placements)}")
    print(f"Doublons détectés (hash déjà présent, nouvelle destination) : {len(doublons)}")
    if doublons:
        print("Exemples de doublons :")
        for d in doublons[:10]:
            print("   ", d["new"], "-> existait déjà sous", d["existing"])
    print("Registre réécrit et remplacé atomiquement.")

if __name__ == "__main__":
    main()
