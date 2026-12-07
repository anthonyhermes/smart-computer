"""
Supervision / télégestion 100 % locale (chantier C30, lot 9x).

Ingestion de télérelèves (compteurs, sondes — exports CSV/TSV/JSON), calcul
d'indicateurs temps réel (débits, niveaux, qualité), seuils d'alerte/alarmes
et tableau de bord de site. Complète `eaux_consignes_automate`
(`hermes_local.espaces.eaux_exploitation`, importé ici, jamais modifié) :
les seuils d'alerte sont exportables en consignes automate au même format.

100 % déterministe, stdlib uniquement, aucune connexion SCADA obligatoire :
les données entrent par fichiers d'export (principe « local par défaut »,
ADR-0012) et ne quittent jamais la machine.

Conventions :
- Python 3.12+ ;
- docstrings/commentaires en français ;
- handlers/fonctions renvoient des dicts JSON-sérialisables, avec unités
  explicites dans les noms de clés (`debit_m3_h`, `niveau_m`, ...) et
  champ `sources` (fichiers d'origine) ;
- confiance 1 (calculs exacts : bilans de conservation, statistiques) ;
- horodatages normalisés en ISO 8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`) ; un
  horodatage sans fuseau est supposé UTC (champ `fuseau_hypothese`).

Compatibilité : Python 3.12+. Aucun appel LLM dans les calculs métier.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import os
import re
import unicodedata
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple


class SupervisionError(Exception):
    """Erreur du domaine supervision (fichier illisible, format inconnu, paramètres invalides)."""


# ---------------------------------------------------------------------------
# Référentiel des grandeurs télérelevées : alias -> (paramètre canonique, unité par défaut)
# ---------------------------------------------------------------------------

# alias (minuscule, sans accents) -> (paramètre canonique, unité SI usuelle)
ALIAS_PARAMETRES: Dict[str, Tuple[str, str]] = {
    "debit": ("debit_m3_h", "m3/h"), "q": ("debit_m3_h", "m3/h"),
    "debit_m3_h": ("debit_m3_h", "m3/h"), "debit_m3h": ("debit_m3_h", "m3/h"),
    "niveau": ("niveau_m", "m"), "hauteur": ("niveau_m", "m"), "niveau_m": ("niveau_m", "m"),
    "ph": ("ph", "-"), "ph_": ("ph", "-"),
    "conductivite": ("conductivite_us_cm", "µS/cm"), "cond": ("conductivite_us_cm", "µS/cm"),
    "conductivite_us_cm": ("conductivite_us_cm", "µS/cm"), "conductivite_ms_cm": ("conductivite_ms_cm", "mS/cm"),
    "turbidite": ("turbidite_ntu", "NTU"), "turbidite_ntu": ("turbidite_ntu", "NTU"),
    "chlore": ("chlore_mg_l", "mg/L"), "cl2": ("chlore_mg_l", "mg/L"), "chlore_mg_l": ("chlore_mg_l", "mg/L"),
    "chlore_residuel": ("chlore_mg_l", "mg/L"),
    "pression": ("pression_bar", "bar"), "pression_bar": ("pression_bar", "bar"),
    "temperature": ("temperature_c", "°C"), "temp": ("temperature_c", "°C"), "temperature_c": ("temperature_c", "°C"),
    "compteur": ("compteur_m3", "m3"), "compteur_m3": ("compteur_m3", "m3"), "index": ("compteur_m3", "m3"),
    "volume": ("volume_m3", "m3"), "volume_m3": ("volume_m3", "m3"),
    "o2": ("o2_mg_l", "mg/L"), "oxygene": ("o2_mg_l", "mg/L"), "o2_mg_l": ("o2_mg_l", "mg/L"),
    "redox": ("redox_mv", "mV"), "redox_mv": ("redox_mv", "mV"),
    "dco": ("dco_mg_l", "mg/L"), "dco_mg_l": ("dco_mg_l", "mg/L"),
    "mes": ("mes_mg_l", "mg/L"), "mes_mg_l": ("mes_mg_l", "mg/L"),
}

# paramètres de type « compteur » (index cumulé) : on en déduit un volume et un débit
COMPTEURS = {"compteur_m3", "volume_m3"}

# en-têtes reconnus (minuscule, sans accents) pour les exports CSV/TSV
_COL_HORODATAGE = {"horodatage", "date_heure", "dateheure", "timestamp", "date", "instant"}
_COL_HEURE = {"heure", "hour", "time"}
_COL_POINT = {"point", "point_mesure", "sonde", "capteur", "tag", "id_capteur", "station", "site"}
_COL_PARAMETRE = {"parametre", "param", "grandeur", "mesure", "type", "libelle", "voie"}
_COL_VALEUR = {"valeur", "value", "val"}
_COL_UNITE = {"unite", "unit", "u"}
_COL_QUALITE = {"qualite", "quality", "code_qualite", "q"}

_FORMATS_HORODATAGE = (
    "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M",
    "%d/%m/%Y %H:%M:%S", "%d/%m/%Y %H:%M", "%d/%m/%Y %Hh%M", "%d/%m/%Y",
    "%Y/%m/%d %H:%M:%S", "%d-%m-%Y %H:%M:%S",
)


def _ascii_min(s: str) -> str:
    """Minuscules sans accents, espaces normalisés (pour comparer libellés)."""
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()


def normaliser_horodatage(valeur: Any) -> str:
    """Normalise un horodatage en ISO 8601 UTC ('YYYY-MM-DDTHH:MM:SSZ').

    Accepte : ISO 8601 (avec 'Z' ou offset), 'AAAA-MM-JJ HH:MM[:SS]',
    'JJ/MM/AAAA HH:MM[:SS]', 'JJ/MM/AAAA', et l'epoch Unix (secondes).
    Sans fuseau explicite, l'horodatage est supposé UTC.
    """
    if isinstance(valeur, (int, float)) and not isinstance(valeur, bool):
        return datetime.fromtimestamp(float(valeur), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    s = str(valeur).strip().replace("T", " ").replace("Z", "")
    s = re.sub(r"([+-]\d{2}:?\d{2})$", "", s).strip()  # offset ignoré -> converti ci-dessous si ISO
    brut = str(valeur).strip()
    # ISO avec offset explicite : conversion UTC via fromisoformat (Python 3.11+ gère 'Z')
    try:
        dt = datetime.fromisoformat(brut.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        pass
    s = s.replace("h", ":").replace("H", ":")
    if s.isdigit():  # epoch Unix en secondes (chaîne)
        return datetime.fromtimestamp(float(s), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for fmt in _FORMATS_HORODATAGE:
        try:
            dt = datetime.strptime(s, fmt)
            return dt.replace(tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            continue
    raise SupervisionError(f"horodatage non reconnu : {valeur!r}")


def _parse_float(s: Any) -> Optional[float]:
    """Parse un flottant (virgule ou point, espaces insécables), None si invalide."""
    if isinstance(s, (int, float)) and not isinstance(s, bool):
        return float(s)
    t = str(s).strip().replace(" ", "").replace("\u00a0", "").replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def _canon_parametre(label: str, unite: str = "") -> Tuple[str, str]:
    """Retourne (paramètre canonique, unité) pour un libellé de voie/sonde."""
    cle = _ascii_min(label).replace(" ", "_")
    if cle in ALIAS_PARAMETRES:
        p, u = ALIAS_PARAMETRES[cle]
        return p, (unite.strip() or u)
    # libellé libre : conservé tel quel (normalisé), unité fournie ou vide
    return (re.sub(r"[^a-z0-9_]+", "_", cle).strip("_") or "inconnu"), unite.strip()


def _norm_point(label: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "_", _ascii_min(label)).strip("_") or "site"


# ---------------------------------------------------------------------------
# Lecture des fichiers de télérelève (CSV/TSV/TXT ou JSON)
# ---------------------------------------------------------------------------

def _lire_texte(chemin: str) -> str:
    with open(chemin, "rb") as f:
        brut = f.read()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return brut.decode(enc)
        except UnicodeDecodeError:
            continue
    return brut.decode("latin-1", errors="replace")


def _detecter_delimiteur(ligne: str) -> str:
    for d in (";", "\t", ","):
        if d in ligne:
            return d
    return ";"


def _records_depuis_csv(texte: str) -> List[Dict[str, str]]:
    """Parse un CSV/TSV (délimiteur auto) en liste de dicts bruts (en-têtes normalisés)."""
    lignes = [ln for ln in texte.splitlines() if ln.strip()]
    if not lignes:
        raise SupervisionError("fichier CSV vide")
    delim = _detecter_delimiteur(lignes[0])
    lecteur = csv.reader(io.StringIO(texte), delimiter=delim)
    rows = [r for r in lecteur if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise SupervisionError("CSV sans lignes de données")
    entetes = [_ascii_min(h) for h in rows[0]]

    def col(row: List[str], noms: set) -> str:
        for i, h in enumerate(entetes):
            if h in noms and i < len(row):
                return row[i].strip()
        return ""

    out: List[Dict[str, str]] = []
    for row in rows[1:]:
        rec = {
            "horodatage": col(row, _COL_HORODATAGE),
            "heure": col(row, _COL_HEURE),
            "point": col(row, _COL_POINT),
            "parametre": col(row, _COL_PARAMETRE),
            "valeur": col(row, _COL_VALEUR),
            "unite": col(row, _COL_UNITE),
            "qualite": col(row, _COL_QUALITE),
        }
        out.append(rec)
    return out


def _records_depuis_json(texte: str) -> List[Dict[str, Any]]:
    """Parse un JSON de télérelève : liste de mesures, ou {'mesures'|'telemesures'|'releves': [...]},
    ou {point: [mesures...]}."""
    data = json.loads(texte)
    if isinstance(data, dict):
        for cle in ("mesures", "telemesures", "releves", "data", "records"):
            if cle in data and isinstance(data[cle], list):
                data = data[cle]
                break
        else:
            # dict point -> liste de mesures
            out: List[Dict[str, Any]] = []
            for point, lst in data.items():
                if not isinstance(lst, list):
                    continue
                for m in lst:
                    if isinstance(m, dict):
                        m = dict(m)
                        m.setdefault("point", point)
                        out.append(m)
            return out
    if not isinstance(data, list):
        raise SupervisionError("JSON de télérelève : liste ou objet attendu")
    return [m for m in data if isinstance(m, dict)]


def _cle_record(rec: Dict[str, str]) -> Optional[Tuple[str, str, str]]:
    """Normalise un enregistrement brut -> (horodatage_iso, point, parametre, valeur, unite, qualite)
    ou None si rejeté (valeur non numérique ou horodatage illisible)."""
    brut_h = (rec.get("horodatage") or "").strip()
    heure = (rec.get("heure") or "").strip()
    if brut_h and heure:  # colonnes date et heure séparées
        brut_h = f"{brut_h} {heure}".strip()
    if not brut_h:
        return None
    try:
        h_iso = normaliser_horodatage(brut_h)
    except SupervisionError:
        return None
    valeur = _parse_float(rec.get("valeur", ""))
    if valeur is None:
        return None
    parametre, unite = _canon_parametre(rec.get("parametre", ""), rec.get("unite", ""))
    if not rec.get("parametre", "").strip():
        return None
    point = _norm_point(rec.get("point", "") or "site")
    return (h_iso, point, parametre, valeur, unite, (rec.get("qualite") or "").strip())


def _normaliser_mesures(records_bruts: List[Dict[str, Any]], source: str) -> Dict[str, Any]:
    """Normalise, déduplique (clé horodatage+point+paramètre, dernier conservé) et trie."""
    mesures: List[Dict[str, Any]] = []
    nb_rejetees = 0
    vus: Dict[Tuple[str, str, str], int] = {}
    nb_doublons = 0
    for rec in records_bruts:
        cle = _cle_record({k: ("" if v is None else str(v)) for k, v in rec.items()})
        if cle is None:
            nb_rejetees += 1
            continue
        h_iso, point, parametre, valeur, unite, qualite = cle
        cle3 = (h_iso, point, parametre)
        if cle3 in vus:
            # doublon : on remplace la valeur précédente (dernier arrivé gagne)
            mesures[vus[cle3]]["valeur"] = valeur
            if unite:
                mesures[vus[cle3]]["unite"] = unite
            nb_doublons += 1
            continue
        vus[cle3] = len(mesures)
        mesures.append({
            "horodatage": h_iso, "point": point, "parametre": parametre,
            "valeur": valeur, "unite": unite, "qualite": qualite,
        })
    mesures.sort(key=lambda m: (m["horodatage"], m["point"], m["parametre"]))
    empreinte = hashlib.sha256(
        json.dumps(mesures, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {
        "mesures": mesures,
        "nb_rejetees": nb_rejetees,
        "nb_doublons": nb_doublons,
        "empreinte_sha256": empreinte,
        "source": source,
    }


def ingerer_telemesure(chemin_fichier: str, id_site: str = "", format: str = "auto") -> Dict[str, Any]:
    """Ingère un fichier de télérelève (CSV/TSV ou JSON) : compteurs, sondes.

    Retourne les mesures normalisées (horodatage ISO UTC, paramètre canonique,
    unité), dédupliquées, triées, avec empreinte SHA-256 (idempotence) et
    statistiques de lecture. Niveau 1 (lecture + normalisation exactes).

    - chemin_fichier : chemin local du fichier d'export ;
    - id_site : identifiant du site supervisé (optionnel) ;
    - format : 'auto' (déduit de l'extension/contenu), 'csv' ou 'json'.
    """
    if not chemin_fichier or not os.path.isfile(chemin_fichier):
        raise SupervisionError(f"fichier introuvable : {chemin_fichier!r}")
    texte = _lire_texte(chemin_fichier)
    ext = os.path.splitext(chemin_fichier)[1].lower()
    fmt = (format or "auto").strip().lower()
    if fmt == "auto":
        fmt = "json" if (ext == ".json" or texte.lstrip().startswith(("[", "{"))) else "csv"
    if fmt == "json":
        try:
            records = _records_depuis_json(texte)
        except json.JSONDecodeError as e:
            raise SupervisionError(f"JSON invalide : {e}") from e
    elif fmt in ("csv", "tsv", "txt"):
        records = _records_depuis_csv(texte)
    else:
        raise SupervisionError(f"format non supporté : {format!r} (csv, tsv, txt, json, auto)")
    if not records:
        raise SupervisionError("aucune ligne de télérelève lisible")
    norm = _normaliser_mesures(records, source=os.path.basename(chemin_fichier))
    mesures = norm["mesures"]
    if not mesures:
        raise SupervisionError("aucune mesure valide (valeur/horodatage illisibles)")
    points = sorted({m["point"] for m in mesures})
    parametres = sorted({m["parametre"] for m in mesures})
    unites = {m["parametre"]: m["unite"] for m in mesures if m["unite"]}
    return {
        "id_site": id_site or None,
        "fichier": os.path.basename(chemin_fichier),
        "format_detecte": fmt,
        "nb_lignes_lues": len(records),
        "nb_mesures": len(mesures),
        "nb_rejetees": norm["nb_rejetees"],
        "nb_doublons": norm["nb_doublons"],
        "empreinte_sha256": norm["empreinte_sha256"],
        "points": points,
        "parametres": parametres,
        "unites": unites,
        "plage_horaire": {"debut": mesures[0]["horodatage"], "fin": mesures[-1]["horodatage"]},
        "fuseau_hypothese": "UTC (horodatages sans fuseau supposés UTC)",
        "mesures": mesures,
        "sources": [chemin_fichier],
        "confiance": 1,
    }


# ---------------------------------------------------------------------------
# Indicateurs temps réel
# ---------------------------------------------------------------------------

def _parse_telemesures(telemesures_json: str) -> Dict[str, Any]:
    """Accepte la sortie de `ingerer_telemesure` (dict avec 'mesures') ou une liste JSON de mesures."""
    try:
        data = json.loads(telemesures_json)
    except (json.JSONDecodeError, TypeError) as e:
        raise SupervisionError("telemesures_json invalide (JSON attendu)") from e
    if isinstance(data, dict):
        if "mesures" in data and isinstance(data["mesures"], list):
            return data
        raise SupervisionError("dict sans clé 'mesures' : passer la sortie de eaux_ingerer_telemesure")
    if isinstance(data, list):
        return {"id_site": None, "mesures": data}
    raise SupervisionError("telemesures_json : dict avec 'mesures' ou liste attendu")


def _parse_filtre_parametres(parametres: str) -> Optional[set]:
    """Filtre 'point|parametre;point2|parametre2' -> set de tuples."""
    if not parametres or not parametres.strip():
        return None
    out = set()
    for item in parametres.split(";"):
        item = item.strip()
        if not item:
            continue
        if "|" in item:
            p, prm = item.split("|", 1)
            out.add((_norm_point(p), _canon_parametre(prm)[0]))
        else:
            out.add(("*", _canon_parametre(item)[0]))
    return out or None


def _serie_stats(valeurs: List[float], temps_h: List[float]) -> Dict[str, Any]:
    """Statistiques déterministes d'une série temporelle (valeurs, temps en heures)."""
    n = len(valeurs)
    moyenne = sum(valeurs) / n
    if n >= 2:
        var = sum((v - moyenne) ** 2 for v in valeurs) / n
        ecart_type = math.sqrt(var)
        t_moy = sum(temps_h) / n
        var_t = sum((t - t_moy) ** 2 for t in temps_h)
        if var_t > 0:
            pente = sum((t - t_moy) * (v - moyenne) for t, v in zip(temps_h, valeurs)) / var_t
        else:
            pente = 0.0
    else:
        ecart_type = 0.0
        pente = 0.0
    return {
        "nb": n,
        "dernier": valeurs[-1],
        "min": min(valeurs),
        "max": max(valeurs),
        "moyenne": round(moyenne, 6),
        "ecart_type": round(ecart_type, 6),
        "tendance_par_h": round(pente, 6),
    }


def _indicateurs_series(mesures: List[Dict[str, Any]], fenetre_h: float,
                       filtre: Optional[set]) -> List[Dict[str, Any]]:
    """Regroupe par (point, paramètre) et calcule les indicateurs de supervision."""
    # référence temporelle = horodatage max du jeu (déterministe, pas d'horloge système)
    try:
        h_max = max(normaliser_horodatage(m["horodatage"]) for m in mesures)
    except SupervisionError as e:
        raise SupervisionError(f"mesure avec horodatage illisible : {e}") from e
    t_max = datetime.strptime(h_max, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() / 3600.0
    t_min_fenetre = t_max - fenetre_h

    series: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for m in mesures:
        point = _norm_point(str(m.get("point", "")))
        parametre = _canon_parametre(str(m.get("parametre", "")), str(m.get("unite", "")))[0]
        if filtre is not None and not any(
            (p == "*" or p == point) and prm == parametre for p, prm in filtre
        ):
            continue
        valeur = _parse_float(m.get("valeur"))
        if valeur is None:
            continue
        try:
            h = normaliser_horodatage(m.get("horodatage"))
        except SupervisionError:
            continue
        t_h = datetime.strptime(h, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() / 3600.0
        if t_h < t_min_fenetre:
            continue
        series.setdefault((point, parametre), []).append(
            {"horodatage": h, "t_h": t_h, "valeur": valeur, "unite": str(m.get("unite", "")),
             "qualite": str(m.get("qualite", ""))}
        )

    out: List[Dict[str, Any]] = []
    for (point, parametre), pts in sorted(series.items()):
        pts.sort(key=lambda p: p["horodatage"])
        valeurs = [p["valeur"] for p in pts]
        temps_h = [p["t_h"] for p in pts]
        stats = _serie_stats(valeurs, temps_h)
        unite = next((p["unite"] for p in pts if p["unite"]), "")
        if not unite:
            unite = ALIAS_PARAMETRES.get(parametre, (parametre, ""))[1]
        serie: Dict[str, Any] = {
            "point": point,
            "parametre": parametre,
            "unite": unite,
            "plage": {"debut": pts[0]["horodatage"], "fin": pts[-1]["horodatage"]},
            **stats,
            "dernier_horodatage": pts[-1]["horodatage"],
        }
        if parametre in COMPTEURS and len(valeurs) >= 2:
            # compteur cumulé : volume consommé sur la fenêtre (gestion des remises à zéro)
            volume_m3 = 0.0
            for v0, v1 in zip(valeurs, valeurs[1:]):
                delta = v1 - v0
                if delta < 0:  # reset compteur : on repart de la nouvelle valeur
                    delta = v1
                volume_m3 += delta
            duree_h = temps_h[-1] - temps_h[0]
            serie["volume_m3"] = round(volume_m3, 6)
            serie["debit_m3_h"] = round(volume_m3 / duree_h, 6) if duree_h > 0 else None
            serie["debit_m3_j"] = round(volume_m3 / duree_h * 24.0, 6) if duree_h > 0 else None
            serie["nb_resets_compteur"] = sum(1 for v0, v1 in zip(valeurs, valeurs[1:]) if v1 - v0 < 0)
        out.append(serie)
    return out


def indicateurs_supervision(telemesures_json: str, parametres: str = "",
                            fenetre_h: float = 24.0) -> Dict[str, Any]:
    """Calcule les indicateurs temps réel par point et par paramètre (niveau 1).

    - telemesures_json : sortie JSON de `eaux_ingerer_telemesure` (ou liste de mesures) ;
    - parametres : filtre optionnel 'point|parametre;...' (ex. 'compteur_aep|debit') ;
    - fenetre_h : fenêtre d'analyse en heures (rétroactive depuis l'horodatage max
      du jeu — déterministe) ; défaut 24 h.

    Indicateurs : dernier, min, max, moyenne, écart-type, tendance (pente/h) ;
    pour les compteurs (index m3) : volume_m3, debit_m3_h, debit_m3_j, resets.
    """
    if fenetre_h <= 0:
        raise SupervisionError("fenetre_h > 0 requis")
    data = _parse_telemesures(telemesures_json)
    mesures = data["mesures"]
    if not mesures:
        raise SupervisionError("aucune mesure dans telemesures_json")
    filtre = _parse_filtre_parametres(parametres)
    series = _indicateurs_series(mesures, fenetre_h, filtre)
    if not series:
        raise SupervisionError("aucune série après filtrage (parametres/fenetre_h)")
    h_max = max(normaliser_horodatage(m["horodatage"]) for m in mesures)
    return {
        "id_site": data.get("id_site"),
        "fenetre_h": fenetre_h,
        "reference_horodatage": h_max,
        "nb_series": len(series),
        "series": series,
        "sources": data.get("sources", []),
        "confiance": 1,
    }


# ---------------------------------------------------------------------------
# Seuils d'alerte / alarmes
# ---------------------------------------------------------------------------

def _parse_seuils(seuils_json: str) -> Dict[Tuple[str, str], Dict[str, Any]]:
    """Parse les seuils : liste de dicts {point, parametre, seuil_haut, seuil_bas, ...}
    ou dict {'point|parametre': {...}}. Clés flexibles (haut/bas aussi acceptées)."""
    try:
        data = json.loads(seuils_json) if isinstance(seuils_json, str) else seuils_json
    except (json.JSONDecodeError, TypeError) as e:
        raise SupervisionError("seuils_json invalide (JSON attendu)") from e
    if isinstance(data, list):
        entrees = [(f"{v.get('point', '')}|{v.get('parametre', '')}", v)
                   for v in data if isinstance(v, dict)]
    elif isinstance(data, dict):
        if isinstance(data.get("seuils"), list):
            entrees = [(f"{v.get('point', '')}|{v.get('parametre', '')}", v)
                       for v in data["seuils"] if isinstance(v, dict)]
        elif isinstance(data.get("points"), list):
            entrees = [(f"{v.get('point', '')}|{v.get('parametre', '')}", v)
                       for v in data["points"] if isinstance(v, dict)]
        else:  # dict 'point|parametre' -> {seuil_haut, ...}
            entrees = list(data.items())
    else:
        raise SupervisionError("seuils_json : liste ou dict attendu")
    items = entrees
    seuils: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for cle, v in items:
        if not isinstance(v, dict):
            continue
        if "|" in cle and ("point" not in v or "parametre" not in v):
            p, prm = cle.split("|", 1)
        else:
            p, prm = str(v.get("point", "")), str(v.get("parametre", ""))
        point = _norm_point(p)
        parametre = _canon_parametre(prm)[0]
        if not prm:
            continue
        s = {
            "seuil_haut": _parse_float(v.get("seuil_haut", v.get("haut", v.get("max")))),
            "seuil_bas": _parse_float(v.get("seuil_bas", v.get("bas", v.get("min")))),
            "hysteresis": _parse_float(v.get("hysteresis", v.get("hyst", 0.0))) or 0.0,
            "gravite_haut": str(v.get("gravite_haut", v.get("gravite", "alerte"))).lower(),
            "gravite_bas": str(v.get("gravite_bas", v.get("gravite", "alerte"))).lower(),
            "commentaire": str(v.get("commentaire", v.get("comment", ""))),
        }
        if s["seuil_haut"] is None and s["seuil_bas"] is None:
            continue
        seuils[(point, parametre)] = s
    if not seuils:
        raise SupervisionError("aucun seuil exploitable dans seuils_json")
    return seuils


def _parse_acquitter(acquitter: str) -> set:
    """Liste d'acquittement : 'point|parametre;...' ou JSON list."""
    if not acquitter or not str(acquitter).strip():
        return set()
    s = str(acquitter).strip()
    if s.startswith("["):
        try:
            lst = json.loads(s)
            return {_norm_point(str(i).split("|")[0]) + "|" + _canon_parametre(str(i).split("|", 1)[1])[0]
                    for i in lst if "|" in str(i)}
        except json.JSONDecodeError:
            return set()
    out = set()
    for item in s.split(";"):
        item = item.strip()
        if "|" in item:
            p, prm = item.split("|", 1)
            out.add(_norm_point(p) + "|" + _canon_parametre(prm)[0])
    return out


def alarmes(indicateurs_json: str, seuils_json: str = "", acquitter: str = "",
            delai_alerte_absence_h: float = 24.0, maintenant: str = "") -> Dict[str, Any]:
    """Évalue les alarmes d'un jeu d'indicateurs contre des seuils (niveau 1).

    - indicateurs_json : sortie JSON de `eaux_indicateurs_supervision` ;
    - seuils_json : seuils {point, parametre, seuil_haut, seuil_bas, hysteresis,
      gravite_haut, gravite_bas, commentaire} (liste ou dict 'point|parametre') ;
    - acquitter : alarmes à acquitter ('point|parametre;...' ou liste JSON) ;
    - delai_alerte_absence_h : durée de silence (h) déclenchant une alarme
      'absence_donnees' sur une série sans mesure récente ;
    - maintenant : horodatage de référence ISO (défaut : horodatage max des
      indicateurs — déterministe).

    États : 'seuil_haut', 'seuil_bas', 'proche_haut'/'proche_bas' (dans
    l'hystérésis, gravité 'info'), 'ok'. Sans seuil sur une série : 'ok'.
    """
    try:
        ind = json.loads(indicateurs_json)
    except (json.JSONDecodeError, TypeError) as e:
        raise SupervisionError("indicateurs_json invalide (JSON attendu)") from e
    if not isinstance(ind, dict) or "series" not in ind:
        raise SupervisionError("dict avec 'series' attendu (sortie de eaux_indicateurs_supervision)")
    series = ind.get("series", [])
    if not series:
        raise SupervisionError("aucune série dans indicateurs_json")
    seuils = _parse_seuils(seuils_json) if seuils_json else {}
    acquittables = _parse_acquitter(acquitter)

    ref = normaliser_horodatage(maintenant) if maintenant else ind.get("reference_horodatage")
    if not ref:
        ref = max(s["dernier_horodatage"] for s in series)
    t_ref = datetime.strptime(ref, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp() / 3600.0

    actives: List[Dict[str, Any]] = []
    acquittees: List[Dict[str, Any]] = []
    for s in series:
        point, parametre = s["point"], s["parametre"]
        cle = f"{point}|{parametre}"
        valeur = s.get("dernier")
        seuil = seuils.get((point, parametre))
        alarme: Dict[str, Any] = {
            "point": point, "parametre": parametre, "unite": s.get("unite", ""),
            "valeur": valeur, "horodatage_mesure": s.get("dernier_horodatage"),
            "etat": "ok", "gravite": "info", "seuil_applique": None,
            "depassement": None, "depassement_pct": None, "commentaire": "",
        }
        if seuil:
            haut, bas = seuil["seuil_haut"], seuil["seuil_bas"]
            hyst = seuil["hysteresis"]
            if haut is not None and valeur > haut:
                alarme.update(etat="seuil_haut", gravite=seuil["gravite_haut"],
                              seuil_applique=haut, depassement=round(valeur - haut, 6),
                              depassement_pct=round(100.0 * (valeur - haut) / haut, 4) if haut else None,
                              commentaire=seuil["commentaire"])
            elif haut is not None and valeur > haut - hyst:
                alarme.update(etat="proche_haut", gravite="info", seuil_applique=haut,
                              commentaire=seuil["commentaire"])
            elif bas is not None and valeur < bas:
                alarme.update(etat="seuil_bas", gravite=seuil["gravite_bas"],
                              seuil_applique=bas, depassement=round(valeur - bas, 6),
                              depassement_pct=round(100.0 * (valeur - bas) / bas, 4) if bas else None,
                              commentaire=seuil["commentaire"])
            elif bas is not None and valeur < bas + hyst:
                alarme.update(etat="proche_bas", gravite="info", seuil_applique=bas,
                              commentaire=seuil["commentaire"])
            else:
                alarme.update(etat="ok", gravite="info", commentaire=seuil["commentaire"])
        # alarme d'absence de données (télégestion : silence anormal d'une voie)
        t_dernier = datetime.strptime(s["dernier_horodatage"], "%Y-%m-%dT%H:%M:%SZ") \
            .replace(tzinfo=timezone.utc).timestamp() / 3600.0
        silence_h = t_ref - t_dernier
        if silence_h > delai_alerte_absence_h:
            alarme.update(etat="absence_donnees", gravite="alerte",
                          commentaire=f"aucune mesure depuis {round(silence_h, 3)} h "
                                      f"(> {delai_alerte_absence_h} h)")
        alarme["silence_h"] = round(silence_h, 4)
        if alarme["etat"] != "ok" and cle in acquittables:
            alarme["acquitte_le"] = ref
            acquittees.append(alarme)
        elif alarme["etat"] != "ok":
            actives.append(alarme)

    par_gravite = {"critique": 0, "alerte": 0, "info": 0}
    for a in actives:
        par_gravite[a["gravite"]] = par_gravite.get(a["gravite"], 0) + 1
    return {
        "id_site": ind.get("id_site"),
        "evalue_le": ref,
        "nb_series_evaluees": len(series),
        "nb_alarmes_actives": len(actives),
        "par_gravite": par_gravite,
        "alarmes_actives": actives,
        "alarmes_acquittees": acquittees,
        "delai_alerte_absence_h": delai_alerte_absence_h,
        "sources": ind.get("sources", []),
        "confiance": 1,
    }


# ---------------------------------------------------------------------------
# Chaînage avec eaux_consignes_automate (importé, non modifié)
# ---------------------------------------------------------------------------

def consignes_depuis_seuils(seuils_json: str) -> Dict[str, Any]:
    """Convertit des seuils de supervision en consignes automate (niveau 1).

    Construit une fiche synthétique et la fait traduire par
    `eaux_exploitation.consignes_automate` (importé ici, non modifié), puis
    réenrichit chaque consigne avec point/paramètre/type de seuil. Le format
    de sortie (consignes + format_export csv/json) est celui attendu par la
    supervision amont.
    """
    from hermes_local.espaces.eaux_exploitation import consignes_automate  # import local : chantier C30

    seuils = _parse_seuils(seuils_json)
    resultat: Dict[str, float] = {}
    meta: Dict[str, Dict[str, str]] = {}
    for (point, parametre), s in sorted(seuils.items()):
        if s["seuil_haut"] is not None:
            cle = f"{point}|{parametre}|seuil_haut"
            resultat[cle] = s["seuil_haut"]
            meta[cle] = {"point": point, "parametre": parametre, "type": "seuil_haut"}
        if s["seuil_bas"] is not None:
            cle = f"{point}|{parametre}|seuil_bas"
            resultat[cle] = s["seuil_bas"]
            meta[cle] = {"point": point, "parametre": parametre, "type": "seuil_bas"}
    if not resultat:
        raise SupervisionError("aucun seuil_haut/seuil_bas dans seuils_json")
    fiche = json.dumps({"modele": "eaux_supervision", "confiance": 1, "resultat": resultat},
                       ensure_ascii=False)
    base = consignes_automate(fiche)
    consignes = []
    for c in base.get("consignes", []):
        cle = c.get("cle", "")
        consignes.append({**c, **meta.get(cle, {})})
    return {
        "source": "eaux_supervision (via eaux_consignes_automate)",
        "confiance": 1,
        "nb_consignes": len(consignes),
        "consignes": consignes,
        "format_export": base.get("format_export", ["csv", "json"]),
        "note": "seuils de supervision prêts à importer en automate/supervision (complète eaux_consignes_automate)",
    }


# ---------------------------------------------------------------------------
# Tableau de bord de site
# ---------------------------------------------------------------------------

def tableau_bord_site(id_site: str = "", telemesures_json: str = "", seuils_json: str = "",
                      fenetre_h: float = 24.0, delai_alerte_absence_h: float = 24.0,
                      acquitter: str = "") -> Dict[str, Any]:
    """Tableau de bord d'un site supervisé : indicateurs + alarmes + consignes (niveau 1).

    Compose `indicateurs_supervision` + `alarmes` (+ `consignes_depuis_seuils`
    si seuils_json fourni). État global : 'critique' si alarme critique active,
    'alerte' si alarme 'alerte' active, 'info' si infos seules, sinon 'ok'.
    """
    if not telemesures_json:
        raise SupervisionError("telemesures_json requis (sortie de eaux_ingerer_telemesure)")
    ind = indicateurs_supervision(telemesures_json, fenetre_h=fenetre_h)
    ind["id_site"] = id_site or ind.get("id_site")
    alm = alarmes(json.dumps(ind, ensure_ascii=False), seuils_json=seuils_json,
                  acquitter=acquitter, delai_alerte_absence_h=delai_alerte_absence_h)
    consignes = consignes_depuis_seuils(seuils_json) if seuils_json else None

    par_point: Dict[str, Dict[str, Any]] = {}
    for s in ind["series"]:
        p = par_point.setdefault(s["point"], {"point": s["point"], "nb_series": 0,
                                              "parametres": [], "dernier_horodatage": None})
        p["nb_series"] += 1
        p["parametres"].append(s["parametre"])
        if p["dernier_horodatage"] is None or s["dernier_horodatage"] > p["dernier_horodatage"]:
            p["dernier_horodatage"] = s["dernier_horodatage"]

    grav = alm["par_gravite"]
    if grav.get("critique", 0) > 0:
        etat = "critique"
    elif grav.get("alerte", 0) > 0:
        etat = "alerte"
    elif grav.get("info", 0) > 0:
        etat = "info"
    else:
        etat = "ok"

    return {
        "id_site": ind.get("id_site"),
        "genere_le": alm["evalue_le"],
        "fenetre_h": fenetre_h,
        "etat_global": etat,
        "resume": {
            "nb_points": len(par_point),
            "nb_series": ind["nb_series"],
            "nb_alarmes_actives": alm["nb_alarmes_actives"],
            "par_gravite": alm["par_gravite"],
            "nb_consignes": consignes["nb_consignes"] if consignes else 0,
        },
        "points": sorted(par_point.values(), key=lambda p: p["point"]),
        "series": ind["series"],
        "alarmes_actives": alm["alarmes_actives"],
        "alarmes_acquittees": alm["alarmes_acquittees"],
        "consignes": consignes["consignes"] if consignes else [],
        "sources": ind.get("sources", []),
        "confiance": 1,
    }
