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

import json
import os
import platform
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

_MESURE_REELLE = object()  # sentinelle : snap non fourni -> mesure réelle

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


def _gpu_vulkan() -> Optional[Dict[str, Any]]:
    """GPU via `vulkaninfo --summary` (iGPU Intel/AMD, etc.) — best-effort.

    La VRAM n'est pas fiablement exposée ici : vram_go=None (le budget RAM
    reste appliqué).
    """
    try:
        out = subprocess.run(["vulkaninfo", "--summary"],
                             capture_output=True, text=True, timeout=10)
        if out.returncode == 0:
            import re as _re
            m = _re.search(r"deviceName\s*=\s*(.+)", out.stdout)
            if m and m.group(1).strip():
                return {"type": "vulkan", "vram_go": None,
                        "detail": f"Vulkan : {m.group(1).strip()}"}
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None


def _gpu_windows_cim() -> Optional[Dict[str, Any]]:
    """GPU Windows via CIM (Win32_VideoController) — iGPU, VRAM = AdapterRAM."""
    if os.name != "nt":
        return None
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM "
             "| ConvertTo-Json"],
            capture_output=True, text=True, timeout=20)
        if out.returncode == 0 and out.stdout.strip():
            data = json.loads(out.stdout)
            if isinstance(data, dict):
                data = [data]
            cartes = [c for c in data if isinstance(c, dict) and c.get("Name")]
            if cartes:
                carte = max(cartes, key=lambda c: c.get("AdapterRAM") or 0)
                nom = str(carte.get("Name") or "GPU")
                vram = round((carte.get("AdapterRAM") or 0) / 1e9, 1) or None
                type_ = "intel_igpu" if "intel" in nom.lower() else "windows_gpu"
                return {"type": type_, "vram_go": vram, "detail": f"Windows CIM : {nom}"}
    except (OSError, subprocess.TimeoutExpired, ValueError):
        pass
    return None


def gpu_info() -> Dict[str, Any]:
    """Détection GPU/VRAM (best-effort, stdlib uniquement).

    - NVIDIA : `nvidia-smi --query-gpu=memory.total` (VRAM dédiée, Mo)
    - AMD ROCm : `rocm-smi --showmeminfo vram` (octets)
    - Apple Silicon : mémoire unifiée (VRAM = RAM, accélération Metal auto)
    - Vulkan : `vulkaninfo --summary` (iGPU Intel/AMD..., VRAM inconnue)
    - Windows : CIM `Win32_VideoController` (VRAM = AdapterRAM)
    - sinon : CPU seul ("type": "cpu", vram_go None)

    Retourne {"type", "vram_go", "detail"}. HERMES_VRAM_GO (Go) force la
    valeur — utile pour les GPU exotiques.
    """
    force = os.environ.get("HERMES_VRAM_GO")
    if force:
        try:
            return {"type": "env", "vram_go": float(force), "detail": "HERMES_VRAM_GO"}
        except ValueError:
            pass
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10)
        if out.returncode == 0 and out.stdout.strip():
            mo = [int(x) for x in out.stdout.split() if x.strip().isdigit()]
            if mo:
                return {"type": "nvidia", "vram_go": round(max(mo) / 1024, 1),
                        "detail": f"NVIDIA, {len(mo)} GPU"}
    except (OSError, subprocess.TimeoutExpired):
        pass
    try:
        out = subprocess.run(["rocm-smi", "--showmeminfo", "vram"],
                             capture_output=True, text=True, timeout=10)
        if out.returncode == 0:
            import re as _re
            octets = [int(m) for m in _re.findall(r"(\d{9,})", out.stdout)]
            if octets:
                return {"type": "amd", "vram_go": round(max(octets) / 1e9, 1),
                        "detail": "AMD ROCm"}
    except (OSError, subprocess.TimeoutExpired):
        pass
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        ram = ram_info() or {}
        totale = _go(ram.get("total_octets"))
        return {"type": "apple_unifiee", "vram_go": totale,
                "detail": "Apple Silicon, mémoire unifiée (Metal)"}
    v = _gpu_vulkan()
    if v:
        return v
    w = _gpu_windows_cim()
    if w:
        return w
    return {"type": "cpu", "vram_go": None, "detail": "Pas de GPU détecté"}


def snapshot() -> Dict[str, Any]:
    """Instantané complet des ressources machine."""
    return {
        "plateforme": platform.platform(),
        "cpu": cpu_info(),
        "ram": ram_info(),
        "disque": disque_info(),
        "gpu": gpu_info(),
        "psutil": psutil is not None,
    }


def ram_totale_go(snap: Optional[Dict[str, Any]] = None) -> Optional[float]:
    snap = snap if snap is not None else snapshot()
    ram = snap.get("ram") or {}
    return _go(ram.get("total_octets"))


def ram_libre_go(snap: Optional[Dict[str, Any]] = None) -> Optional[float]:
    # NE PAS appeler snapshot() ici : snapshot() inclut gpu_info() qui shell-out
    # (vulkaninfo/powershell) et peut pendre — le garde-fou RAM du tri ne doit
    # dépendre que d'une lecture mémoire locale (psutil ou ctypes).
    if snap is not None:
        ram = snap.get("ram") or {}
        return _go(ram.get("disponible_octets"))
    ram = ram_info() or {}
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


def _sature(snap: Dict[str, Any]) -> bool:
    """Saturation instantanée : profil "léger" ou RAM libre sous le seuil.

    Même règle que `choisir_modele()` pour rester cohérent.
    """
    libre = ram_libre_go(snap)
    return profil_machine(snap) == "leger" or (libre is not None and libre < Config.RAM_LIBRE_MIN_GO)


def _lire_histoire(chemin: Path) -> List[Dict[str, Any]]:
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            data = json.load(f)
        entrees = data.get("entrees", []) if isinstance(data, dict) else []
        return [e for e in entrees if isinstance(e, dict) and "sature" in e]
    except (OSError, ValueError):
        return []


def _ecrire_histoire(chemin: Path, entrees: List[Dict[str, Any]]) -> None:
    try:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump({"entrees": entrees[-Config.SATURATION_HISTOIRE_MAX:]}, f)
    except OSError:
        pass


def basculer_modele_leger(host: Optional[str] = None) -> Dict[str, Any]:
    """Auto-pilote (Config.AUTO_PILOTE, opt-in) : rend la bascule EFFECTIVE.

    Sur saturation permanente, `chat --model auto` utilise déjà le modèle
    léger — mais seulement s'il est installé. Cette fonction télécharge le
    modèle léger conseillé (`Config.MODELE_GENERATION_LEGER`) via l'API locale
    d'Ollama (POST /api/pull) s'il est absent, pour que la bascule soit
    immédiate. Ne supprime jamais rien ; échec non bloquant.
    """
    import requests

    from hermes_local.core.ia_local import OllamaClient

    leger = Config.MODELE_GENERATION_LEGER
    client = OllamaClient(host=host or Config.OLLAMA_HOST)
    if not client.is_available():
        return {"action": None,
                "message": f"Ollama injoignable — bascule reportée (ollama pull {leger} à relancer)."}
    if leger in client.list_models():
        msg = f"{leger} déjà installé : bascule automatique effective (chat --model auto)."
        if Config.AUTO_PILOTE_CONFIG:
            ecrite = ecrire_recommandation_config(leger)
            if ecrite:
                msg += f" Recommandation écrite dans {ecrite}."
        return {"action": "deja_installe", "message": msg}
    try:
        r = requests.post(f"{client.host}/api/pull",
                          json={"name": leger, "stream": False}, timeout=600)
        if r.status_code == 200 and r.json().get("status") in ("success", None):
            msg = f"{leger} téléchargé : bascule automatique effective (chat --model auto)."
            if Config.AUTO_PILOTE_CONFIG:
                ecrite = ecrire_recommandation_config(leger)
                if ecrite:
                    msg += f" Recommandation écrite dans {ecrite}."
            return {"action": "installe", "message": msg}
        return {"action": None,
                "message": f"Échec du téléchargement de {leger} ({r.status_code}) — ollama pull {leger} manuellement."}
    except Exception as e:
        return {"action": None,
                "message": f"Échec du téléchargement de {leger} ({e}) — ollama pull {leger} manuellement."}


def ecrire_recommandation_config(modele: str, chemin: Optional[Path] = None) -> Optional[Path]:
    """Écrit la recommandation de modèle léger dans config_local.py (opt-in).

    Cible par défaut `Config.BASE_DIR / "config_local.py"` (créé par
    l'installateur, chmod 600) : met à jour la ligne
    `Config.MODELE_GENERATION_LEGER = "..."` de façon idempotente. Ne crée
    jamais le fichier s'il est absent. Retourne le chemin écrit, ou None.
    """
    cible = Path(chemin) if chemin is not None else Config.BASE_DIR / "config_local.py"
    if not cible.exists():
        return None
    ligne = f'Config.MODELE_GENERATION_LEGER = "{modele}"'
    try:
        lignes = cible.read_text(encoding="utf-8").splitlines()
        lignes = [l for l in lignes if not l.startswith("Config.MODELE_GENERATION_LEGER")]
        lignes.append("")
        lignes.append("# Auto-pilote Hermes Local (HERMES_AUTO_PILOTE=1 + HERMES_AUTO_PILOTE_CONFIG=1)")
        lignes.append(ligne)
        cible.write_text("\n".join(lignes) + "\n", encoding="utf-8")
        if os.name == "posix":
            try:
                os.chmod(cible, 0o600)
            except OSError:
                pass
        return cible
    except OSError:
        return None


def saturation_persistante(
    snap: Any = _MESURE_REELLE,
    chemin: Optional[Path] = None,
    enregistrer: Optional[bool] = None,
) -> Dict[str, Any]:
    """Saturation maintenue : historise les contrôles et compte les saturations consécutives.

    Un contrôle est "saturé" si le profil est léger ou la RAM libre sous
    `Config.RAM_LIBRE_MIN_GO`. La saturation est "permanente" quand les
    `Config.SATURATION_CONSECUTIFS_MIN` derniers contrôles enregistrés sont
    tous saturés. Par défaut, seules les mesures réelles (sans `snap` fourni)
    sont historisées, pour ne pas polluer l'historique avec des snapshots
    fictifs (tests) ; passer `enregistrer=True/False` pour forcer.
    """
    mesure_reelle = snap is _MESURE_REELLE
    snap = snapshot() if mesure_reelle else snap
    cible = Path(chemin) if chemin is not None else Config.SATURATION_HISTOIRE_FICHIER
    if enregistrer is None:
        enregistrer = mesure_reelle
    sature = _sature(snap)
    entrees = _lire_histoire(cible)
    if enregistrer:
        entrees.append({"ts": time.time(), "sature": sature})
        entrees = entrees[-Config.SATURATION_HISTOIRE_MAX:]
        _ecrire_histoire(cible, entrees)
    consecutifs = 0
    for e in reversed(entrees):
        if e.get("sature"):
            consecutifs += 1
        else:
            break
    return {
        "sature": sature,
        "consecutifs": consecutifs,
        "seuil_consecutifs": Config.SATURATION_CONSECUTIFS_MIN,
        "permanente": sature and consecutifs >= Config.SATURATION_CONSECUTIFS_MIN,
    }


# Tâches simples routées vers le modèle léger quand la machine est modeste
TACHES_LEGERES = {
    "classification", "ner", "extraction", "resume", "titre",
    "recherche", "traduction", "reformulation", "faq",
}


def modele_pour_tache(tache: str, snap: Any = _MESURE_REELLE) -> Dict[str, Any]:
    """Modèle conseillé pour une tâche donnée (routage léger / lourd).

    Les tâches simples (classification, NER, résumé, recherche...) passent
    par le modèle léger quand la machine est modeste (profil "léger" ou RAM
    libre < 2 x RAM_LIBRE_MIN_GO) : le plus gros modèle reste disponible pour
    les tâches exigeantes via `choisir_modele()` / `chat --model auto`.
    """
    mesure_reelle = snap is _MESURE_REELLE
    snap = snapshot() if mesure_reelle else snap
    tache = (tache or "").strip().lower()
    profil = profil_machine(snap)
    libre = ram_libre_go(snap)
    modeste = profil == "leger" or (libre is not None and libre < 2 * Config.RAM_LIBRE_MIN_GO)
    if tache in TACHES_LEGERES and modeste:
        return {"tache": tache, "modele": Config.MODELE_GENERATION_LEGER,
                "raison": f"tâche légère + machine modeste (profil {profil}, "
                          f"{libre} Go libres) -> modèle léger"}
    return {"tache": tache, "modele": choisir_modele(snap=snap),
            "raison": f"tâche standard/exigeante -> meilleur modèle pour la machine "
                      f"(profil {profil})"}


def choisir_modele(prefere: Optional[str] = None, snap: Optional[Dict[str, Any]] = None) -> str:
    """Modèle de génération adapté à la machine.

    RAM libre < Config.RAM_LIBRE_MIN_GO -> repli immédiat sur le modèle léger
    (Config.MODELE_GENERATION_LEGER, sous pression) ; sinon `prefere` s'il est
    fourni, sinon le meilleur modèle du catalogue vivant (cohérent avec
    `modele_conseille()` / `cli.py ressources modele`).
    """
    snap = snap if snap is not None else snapshot()
    libre = ram_libre_go(snap)
    if libre is not None and libre < Config.RAM_LIBRE_MIN_GO:
        return Config.MODELE_GENERATION_LEGER
    conseille = modele_conseille(snap=snap)
    return prefere or conseille["modele"]


def modele_conseille(snap: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Modèle de génération conseillé selon le profil machine (léger/standard/confort).

    Ordre de priorité :
    1. Surcharge explicite par env selon le profil mesuré :
       - leger    -> HERMES_MODELE_GENERATION_LEGER
       - confort  -> HERMES_MODELE_GENERATION_CONFORT
       (si la variable est définie, elle gagne)
    2. Catalogue vivant (catalogue_modeles.meilleur_modele) : meilleur candidat
       qui rentre dans le budget RAM, trié par qualité puis légèreté —
       rafraîchissable via `cli.py ressources catalogue --actualiser`.
    3. Repli statique : MODELE_GENERATION_LEGER / _CONFORT / défaut du projet.

    Utilisé par `choisir_modele()` (`chat --model auto`), `recommandations()`
    et l'installateur (`setup_hermes.sh` télécharge le modèle conseillé plutôt
    qu'une valeur figée).
    """
    snap = snap if snap is not None else snapshot()
    profil = profil_machine(snap)
    cle_env = {
        "leger": "HERMES_MODELE_GENERATION_LEGER",
        "confort": "HERMES_MODELE_GENERATION_CONFORT",
    }.get(profil)
    if cle_env and os.environ.get(cle_env):
        modele = os.environ[cle_env]
        source = "surcharge env"
        catalogue: Optional[Dict[str, Any]] = None
    else:
        catalogue = None
        try:
            from hermes_local.systeme.catalogue_modeles import meilleur_modele
            catalogue = meilleur_modele(snap=snap)
        except Exception:
            catalogue = None
        if catalogue and catalogue.get("nom"):
            modele = catalogue["nom"]
            source = "catalogue vivant"
        elif profil == "leger":
            modele, source = Config.MODELE_GENERATION_LEGER, "repli config"
        elif profil == "confort":
            modele, source = Config.MODELE_GENERATION_CONFORT, "repli config"
        else:
            modele, source = Config.DEFAULT_MODELS["generation"], "repli config"
    resultat = {
        "profil": profil,
        "modele": modele,
        "cle_env": cle_env or "HERMES_MODELE_GENERATION_LEGER/_CONFORT",
        "ram_totale_go": ram_totale_go(snap),
        "coeurs": (snap.get("cpu") or {}).get("coeurs") or 1,
        "gpu": snap.get("gpu") if isinstance(snap.get("gpu"), dict) else gpu_info(),
        "commande": f"ollama pull {modele}",
        "source": source,
    }
    if catalogue:
        resultat["catalogue"] = catalogue
    return resultat


def recommandations(snap: Any = _MESURE_REELLE) -> Dict[str, Any]:
    """Recommandations d'utilisation déduites des ressources mesurées.

    Avec un `snap` fourni (tests), la saturation est évaluée sans toucher
    l'historique ; sans `snap` (mesure réelle), le contrôle est historisé.
    """
    mesure_reelle = snap is _MESURE_REELLE
    snap = snapshot() if mesure_reelle else snap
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

    if mesure_reelle:
        saturation = saturation_persistante()
    else:
        sature = profil == "leger" or (libre is not None and libre < Config.RAM_LIBRE_MIN_GO)
        saturation = {
            "sature": sature,
            "consecutifs": 0,
            "seuil_consecutifs": Config.SATURATION_CONSECUTIFS_MIN,
            "permanente": False,
        }
    if saturation["permanente"]:
        leger = Config.MODELE_GENERATION_LEGER
        conseils.append(
            f"Saturation permanente ({saturation['consecutifs']} contrôles consécutifs saturés) : "
            f"passer durablement sur le modèle léger {leger} — ollama pull {leger} si absent, "
            f"puis export HERMES_MODELE_GENERATION_LEGER={leger} (ou `chat --model auto`, "
            "qui bascule automatiquement)."
        )

    gpu = snap.get("gpu") if isinstance(snap.get("gpu"), dict) else gpu_info()
    if gpu.get("vram_go") and gpu.get("type") not in ("cpu", "apple_unifiee"):
        conseils.append(
            f"GPU détecté ({gpu.get('detail')}, {gpu.get('vram_go')} Go de VRAM) : "
            "budget VRAM pris en compte pour le choix du modèle (offload complet "
            "si le modèle y tient — Ollama gère num_gpu automatiquement)."
        )
    elif gpu.get("type") == "apple_unifiee":
        conseils.append(
            "Apple Silicon (mémoire unifiée) : accélération Metal automatique, "
            "budget RAM inchangé (VRAM partagée)."
        )
    elif gpu.get("type") in ("vulkan", "intel_igpu", "windows_gpu"):
        conseils.append(
            f"GPU détecté ({gpu.get('detail')}) : accélération possible ; VRAM non "
            "mesurée par cette sonde, le budget RAM reste appliqué."
        )
    try:
        from hermes_local.systeme.benchmark import infos_bench
        bench = infos_bench()
    except Exception:
        bench = None
    if bench is not None and bench["perime"]:
        age_txt = (f" ({bench['age_jours']} j > {bench['max_age_jours']} j)"
                   if bench["age_jours"] is not None else " (absent)")
        conseils.append(
            f"Cache de benchmark périmé{age_txt} : relancer `cli.py ressources bench` "
            "pour affiner la sélection (à qualité égale, le plus rapide MESURÉ gagne)."
        )
    return {
        "profil": profil,
        "cpu": snap.get("cpu"),
        "gpu": gpu,
        "ram_totale_go": totale,
        "ram_libre_go": libre,
        "disque_libre_go": disque_libre_go,
        "modele_generation": choisir_modele(snap=snap),
        "ocr_apercu_max_pages": ocr_max_pages,
        "workers_max": max(1, coeurs // 2),
        "psutil": psutil is not None,
        "bench": bench,
        "saturation": saturation,
        "conseils": conseils,
    }
