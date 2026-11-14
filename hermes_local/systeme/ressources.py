#!/usr/bin/env python3
"""
Ressources machine (CPU, RAM, disque) et intelligence d'utilisation.

Objectif : adapter le comportement d'Hermes Local aux capacités réelles de la
machine (profil "léger" / "standard" / "confort") pour ne jamais la saturer :
choix d'un modèle de génération plus sobre, limite de l'aperçu OCR, nombre de
travaux parallèles suggéré.

Aucune dépendance obligatoire :
- `psutil` si installé (métriques riches : % CPU instantané, RAM détaillée) ;
- sinon repli 100 % stdlib : `os.cpu_count()`, `os.getloadavg()` (Unix),
  `/proc/meminfo` (Linux), `ctypes` GlobalMemoryStatusEx (Windows),
  `shutil.disk_usage` (disque, toutes plateformes).

Exposition CLI : `python cli.py ressources [--json]` et section "machine" dans
`python cli.py status`. `chat --model auto` choisit le modèle via
`choisir_modele()`.
"""

import os
import platform
import shutil
from typing import Any, Dict, Optional

from hermes_local.core.config import Config

try:
    import psutil  # type: ignore
except ImportError:
    psutil = None  # type: ignore


def _go(octets: Optional[float]) -> Optional[float]:
    if octets is None:
        return None
    return round(octets / (1024 ** 3), 1)


def cpu_info() -> Dict[str, Any]:
    """Coeurs logiques, charge (loadavg Unix) et % CPU (psutil si dispo)."""
    info: Dict[str, Any] = {"coeurs": os.cpu_count() or 1, "charge": None, "pourcent": None}
    if psutil is not None:
        try:
            info["pourcent"] = psutil.cpu_percent(interval=0.1)
        except Exception:
            info["pourcent"] = None
    if hasattr(os, "getloadavg"):
        try:
            info["charge"] = [round(x, 2) for x in os.getloadavg()]
        except OSError:
            info["charge"] = None
    return info


def _ram_proc() -> Optional[Dict[str, int]]:
    """Linux : /proc/meminfo (total / disponible en octets)."""
    try:
        vals = {}
        with open("/proc/meminfo", "r", encoding="ascii") as f:
            for line in f:
                if line.startswith("MemTotal:"):
                    vals["total"] = int(line.split()[1]) * 1024
                elif line.startswith("MemAvailable:"):
                    vals["dispo"] = int(line.split()[1]) * 1024
        if "total" in vals and "dispo" in vals:
            return vals
    except OSError:
        pass
    return None


def _ram_windows() -> Optional[Dict[str, int]]:
    """Windows : GlobalMemoryStatusEx via ctypes (total / disponible en octets)."""
    if not os.name == "nt":
        return None
    try:
        import ctypes

        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            return {"total": stat.ullTotalPhys, "dispo": stat.ullAvailPhys}
    except Exception:
        pass
    return None


def ram_info() -> Optional[Dict[str, Any]]:
    """RAM totale / disponible / % utilisée, ou None si indéterminable."""
    if psutil is not None:
        try:
            vm = psutil.virtual_memory()
            return {
                "total_octets": vm.total,
                "disponible_octets": vm.available,
                "pourcent_utilise": round(vm.percent, 1),
            }
        except Exception:
            pass
    raw = _ram_proc() or _ram_windows()
    if raw is None:
        return None
    total, dispo = raw["total"], raw["dispo"]
    return {
        "total_octets": total,
        "disponible_octets": dispo,
        "pourcent_utilise": round(100.0 * (total - dispo) / total, 1) if total else None,
    }


def disque_info(chemin: Optional[str] = None) -> Dict[str, Any]:
    """Espace disque du volume de `chemin` (défaut : BASE_DIR, sinon racine)."""
    cible = chemin or str(Config.BASE_DIR)
    if not os.path.exists(cible):
        cible = os.path.expanduser("~") or os.sep
    u = shutil.disk_usage(cible)
    return {
        "chemin": cible,
        "total_octets": u.total,
        "libre_octets": u.free,
        "pourcent_utilise": round(100.0 * u.used / u.total, 1) if u.total else None,
    }


def snapshot() -> Dict[str, Any]:
    """Instantané complet des ressources machine."""
    return {
        "plateforme": platform.platform(),
        "cpu": cpu_info(),
        "ram": ram_info(),
        "disque": disque_info(),
        "psutil": psutil is not None,
    }


def ram_totale_go(snap: Optional[Dict[str, Any]] = None) -> Optional[float]:
    snap = snap if snap is not None else snapshot()
    ram = snap.get("ram") or {}
    return _go(ram.get("total_octets"))


def ram_libre_go(snap: Optional[Dict[str, Any]] = None) -> Optional[float]:
    snap = snap if snap is not None else snapshot()
    ram = snap.get("ram") or {}
    return _go(ram.get("disponible_octets"))


def profil_machine(snap: Optional[Dict[str, Any]] = None) -> str:
    """"confort" / "standard" / "léger" selon RAM totale et nombre de coeurs.

    Si la RAM est indéterminable, le profil ne repose que sur les coeurs.
    """
    snap = snap if snap is not None else snapshot()
    coeurs = (snap.get("cpu") or {}).get("coeurs") or 1
    ram_go = ram_totale_go(snap)
    if ram_go is not None:
        if ram_go >= Config.PROFIL_CONFORT_RAM_GO and coeurs >= Config.PROFIL_CONFORT_CPU:
            return "confort"
        if ram_go >= Config.PROFIL_STANDARD_RAM_GO and coeurs >= Config.PROFIL_STANDARD_CPU:
            return "standard"
        return "leger"
    return "standard" if coeurs >= Config.PROFIL_STANDARD_CPU else "leger"


def choisir_modele(prefere: Optional[str] = None, snap: Optional[Dict[str, Any]] = None) -> str:
    """Modèle de génération adapté à la machine.

    Profil "léger" ou RAM libre < Config.RAM_LIBRE_MIN_GO -> modèle léger
    (Config.MODELE_GENERATION_LEGER) ; sinon `prefere` s'il est fourni, sinon
    le modèle de génération par défaut.
    """
    snap = snap if snap is not None else snapshot()
    libre = ram_libre_go(snap)
    if profil_machine(snap) == "leger" or (libre is not None and libre < Config.RAM_LIBRE_MIN_GO):
        return Config.MODELE_GENERATION_LEGER
    return prefere or Config.DEFAULT_MODELS["generation"]


def recommandations(snap: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Recommandations d'utilisation déduites des ressources mesurées."""
    snap = snap if snap is not None else snapshot()
    profil = profil_machine(snap)
    coeurs = (snap.get("cpu") or {}).get("coeurs") or 1
    libre = ram_libre_go(snap)
    totale = ram_totale_go(snap)
    disque = snap.get("disque") or {}
    disque_libre_go = _go(disque.get("libre_octets"))

    ram_suffisante = libre is None or libre >= Config.RAM_LIBRE_MIN_GO
    ocr_max_pages = Config.OCR_PREVIEW_MAX_PAGES if ram_suffisante else max(1, Config.OCR_PREVIEW_MAX_PAGES // 2)

    conseils = []
    if profil == "leger":
        conseils.append(
            f"Machine légère ({totale} Go de RAM, {coeurs} coeur(s)) : utiliser le modèle "
            f"{Config.MODELE_GENERATION_LEGER} (ollama pull {Config.MODELE_GENERATION_LEGER} si absent), "
            "éviter glm-ocr et les grosses ingestions simultanées."
        )
    elif not ram_suffisante:
        conseils.append(
            f"RAM libre faible ({libre} Go < {Config.RAM_LIBRE_MIN_GO} Go) : fermer les applications "
            f"lourdes ou passer sur {Config.MODELE_GENERATION_LEGER}."
        )
    else:
        conseils.append("Ressources suffisantes : modèles par défaut utilisables (qwen3.5, bge-m3, glm-ocr).")
    if disque_libre_go is not None and disque_libre_go < 10:
        conseils.append(f"Disque presque plein ({disque_libre_go} Go libres) : vider ~/.hermes_local (cache, backups) ou déplacer la KB.")
    if psutil is None:
        conseils.append("psutil non installé : métriques CPU/RAM partielles (uv pip install psutil pour des mesures complètes).")

    return {
        "profil": profil,
        "cpu": snap.get("cpu"),
        "ram_totale_go": totale,
        "ram_libre_go": libre,
        "disque_libre_go": disque_libre_go,
        "modele_generation": choisir_modele(snap=snap),
        "ocr_apercu_max_pages": ocr_max_pages,
        "workers_max": max(1, coeurs // 2),
        "psutil": psutil is not None,
        "conseils": conseils,
    }
