#!/usr/bin/env python3
"""
Diagnostic de sante de Hermes Local (chantier C16) : `cli.py doctor [--json]`.

Verifications : Ollama + modeles requis, dependances optionnelles (ChromaDB,
Argos, OCR), clé maître (lisibilité + permissions), token API, port loopback,
espace disque, integrite du dernier backup, politique de cache, appels API
externes du jour, sandbox, integrite de la chaine d'audit du journal (C16).

Compatibilite : Python 3.12+
"""

import json
import logging
import shutil
import socket
import time
from pathlib import Path
from typing import Any, Dict, List

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)


def _check_ollama() -> Dict[str, Any]:
    from hermes_local.core.ia_local import OllamaClient, IAConfig
    client = OllamaClient()
    dispo = client.is_available()
    modeles = client.list_models() if dispo else []
    manquants = [m for m in Config.OLLAMA_MODELS_REQUIRED if m not in modeles]
    return {
        "disponible": dispo,
        "modeles": modeles,
        "requis_manquants": manquants,
        "ok": dispo and not manquants,
    }


def _check_optionnel(nom: str, import_name: str) -> Dict[str, Any]:
    try:
        __import__(import_name)
        return {"disponible": True, "ok": True}
    except ImportError:
        return {"disponible": False, "ok": True}  # optionnel : jamais bloquant


def _check_port(port: int) -> Dict[str, Any]:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", port))
            return {"port": port, "libre": True, "ok": True}
        except OSError:
            return {"port": port, "libre": False, "ok": False}


def _check_disque() -> Dict[str, Any]:
    usage = shutil.disk_usage(Config.BASE_DIR)
    libre_go = usage.free / (1024 ** 3)
    return {"libre_go": round(libre_go, 1), "ok": libre_go > 1.0}


def _check_backup() -> Dict[str, Any]:
    from hermes_local.securite.backup import list_backups
    try:
        from hermes_local.securite.backup import verify_backup
    except ImportError:
        verify_backup = None
    backups = list_backups()
    if not backups:
        return {"dernier": None, "ok": True, "note": "aucune sauvegarde"}
    dernier = backups[-1]["dossier"]
    if verify_backup is None:
        return {"dernier": dernier, "ok": True, "note": "verify_backup indisponible (C5 non fusionné)"}
    try:
        res = verify_backup(dernier)
        return {"dernier": dernier, "verifies": res["verifies"], "ok": res["ok"],
                "erreurs": res["erreurs"][:5]}
    except Exception as e:
        return {"dernier": dernier, "ok": False, "erreurs": [str(e)]}


def _check_audit() -> Dict[str, Any]:
    """C16 : integrite de la chaine d'audit du journal events.jsonl (prev/hash)."""
    from hermes_local.systeme.observabilite import verifier_chaine
    chemin = Config.LOGS_DIR / "events.jsonl"
    if not chemin.exists():
        return {"fichier": str(chemin), "lignes": 0, "rompue_a": None,
                "ok": True, "note": "aucun journal d'evenements"}
    res = verifier_chaine(chemin)
    return {
        "fichier": str(chemin),
        "lignes": res["lignes"],
        "rompue_a": res["rompue_a"],
        "ok": res["ok"],
    }


def _check_suppressions() -> Dict[str, Any]:
    """Lot 8d (C6 finition) : journal des preuves de suppression
    (Config.LOGS_DIR/suppressions.jsonl) — nombre de preuves, dernière preuve,
    vérification des hash."""
    from hermes_local.systeme.suppression import stats_suppressions
    try:
        res = stats_suppressions()
    except Exception as e:
        return {"ok": False, "erreur": str(e)}
    verification = res.get("verification") or {}
    return {
        "fichier": res.get("fichier"),
        "nombre": res.get("nombre", 0),
        "derniere": res.get("derniere"),
        "hash_ok": bool(verification.get("ok", True)),
        "rompue_a": verification.get("rompue_a"),
        "ok": bool(verification.get("ok", True)),
        "note": "aucune preuve de suppression" if res.get("nombre", 0) == 0 else None,
    }


def run_doctor() -> Dict[str, Any]:
    """Lance tous les diagnostics. Retourne un dict avec `ok` global et `alertes`."""
    from hermes_local.core.ia_local import IAConfig
    try:
        from hermes_local.core.ia_local import api_calls_stats
        api_jour = api_calls_stats(jours=1)
    except ImportError:
        api_jour = {"total": 0, "note": "api_calls_stats indisponible (C2 non fusionné)"}
    try:
        from hermes_local.securite.crypto import check_key_permissions
    except ImportError:
        def check_key_permissions(key_file=None):
            return []

    checks: Dict[str, Any] = {
        "ollama": _check_ollama(),
        "chromadb": _check_optionnel("chromadb", "chromadb"),
        "argos": _check_optionnel("argos", "argostranslate"),
        "ocr": _check_optionnel("ocr", "rapidocr_onnxruntime"),
        "port_loopback": _check_port(Config.LOCAL_API_PORT),
        "disque": _check_disque(),
        "backup": _check_backup(),
        "cache_policy": {"policy": getattr(IAConfig, "CACHE_POLICY", "(C1 non fusionné)"), "ok": True},
        "sandbox": {"enabled": Config.SANDBOX_ENABLED,
                    "level": getattr(Config, "SANDBOX_LEVEL", "(C4 non fusionné)"), "ok": True},
        "api_externe_jour": api_jour,
        "audit": _check_audit(),
        "suppressions": _check_suppressions(),
    }
    # clé maître : existe + lisible + permissions
    kf = Config.MASTER_KEY_FILE
    checks["master_key"] = {
        "existe": kf.exists(),
        "ok": kf.exists() and not check_key_permissions(),
        "alertes_permissions": check_key_permissions(),
    }
    alertes: List[str] = []
    for nom, c in checks.items():
        if not c.get("ok", True):
            alertes.append(f"{nom}: {json.dumps(c, ensure_ascii=False, default=str)[:200]}")
    if checks["api_externe_jour"]["total"] > 0 and IAConfig.LOCAL_ONLY:
        alertes.append("appels API externes aujourd'hui alors que LOCAL_ONLY est actif")
    return {
        "date": time.time(),
        "ok": not alertes,
        "alertes": alertes,
        "checks": checks,
    }


def format_texte(res: Dict[str, Any]) -> str:
    lignes = ["# Hermes Local — doctor", ""]
    lignes.append(f"Statut global : {'OK' if res['ok'] else 'ALERTES'}")
    for nom, c in res["checks"].items():
        etat = "OK" if c.get("ok", True) else "KO"
        lignes.append(f"- {nom}: {etat}")
    audit = res["checks"].get("audit")
    if audit is not None:
        detail = f"lignes={audit.get('lignes', 0)}"
        if audit.get("rompue_a"):
            detail += f", chaine rompue a la ligne {audit['rompue_a']}"
        lignes.append(f"  audit: {detail}")
    sup = res["checks"].get("suppressions")
    if sup is not None:
        detail = f"preuves={sup.get('nombre', 0)}"
        der = sup.get("derniere")
        if der:
            detail += (f", derniere ts={der.get('ts')} "
                       f"hash={str(der.get('hash_preuve'))[:12]}")
        if not sup.get("hash_ok", True):
            detail += f", HASH INVALIDE (ligne {sup.get('rompue_a')})"
        lignes.append(f"  suppressions: {detail}")
    for a in res["alertes"]:
        lignes.append(f"  ⚠ {a}")
    return "\n".join(lignes) + "\n"
