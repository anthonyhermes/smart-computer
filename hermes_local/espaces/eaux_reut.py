"""REUT — réutilisation des eaux usées traitées et des eaux recyclées (chantier C39, lot 9x).

Trois briques déterministes, 100 % locales (stdlib uniquement) :

- ``classe_qualite`` : classe de qualité atteinte (A > B > C > D, « H » = hors classe)
  par une eau selon les seuils embarqués (règlement (UE) 2020/741 annexe I, arrêtés
  du 14/12/2023 (espaces verts) et du 18/12/2023 (irrigation), décret n° 2023-835
  codifié R. 211-123 à R. 211-137) et usages compatibles ;
- ``bilan_reuse`` : bilan de reuse d'eau industrielle — appariement par classe de
  qualité entre sources (STEP, eaux de process...) et demandes par usage, complété
  par la cascade par concentration de ``eaux_phase3.pinch`` (import) quand les
  concentrations sont fournies ;
- ``barrieres`` : barrières sanitaires et exigences d'exploitation pour un usage
  (traitements complémentaires, signalétique, disconnection du réseau AEP, distances,
  délais, fréquences d'analyses, plan de gestion des risques).

> ⚠️ Cadre réglementaire **en évolution** (décret n° 2024-769 du 8 juillet 2024 et
> arrêté du 8 juillet 2024 pour les usages industriels / IAA). Toutes les tables sont
> indicatives : valider avec les textes en vigueur et l'arrêté préfectoral du projet.

Niveaux de confiance : 2 (tables réglementaires embarquées + décision déterministe),
3 (bilan de cascade, hypothèse de régime permanent, non calé sur site).

Compatibilité : Python 3.12+
"""

import json
from typing import Any, Dict, List, Optional


class EauxReutError(Exception):
    pass


# ---------------------------------------------------------------------------
# Tables embarquées (source + révision en fin de fichier)
# ---------------------------------------------------------------------------

# Ordre de qualité : A est la meilleure classe.
CLASSE_ORDRE: Dict[str, int] = {"A": 4, "B": 3, "C": 2, "D": 1}
CLASSES = ("A", "B", "C", "D")
HORS_CLASSE = "H"  # valeur dépassant le seuil de la classe D

# Seuils par classe et par paramètre (règlement (UE) 2020/741 annexe I + arrêtés
# irrigation/espaces verts du 14 et 18 décembre 2023). None = pas d'exigence pour
# cette classe. Unités explicites dans les clés.
SEUILS_CLASSE: Dict[str, Dict[str, Optional[float]]] = {
    "A": {"ecoli_ufc_100ml": 10.0, "dbo5_mg_l": 10.0, "mes_mg_l": 10.0,
          "turbidite_ntu": 5.0, "phages_arn_f_ufp_100ml": 10.0,
          "spores_c_perfringens_ufp_100ml": 10.0, "legionella_ufc_l": 1000.0,
          "nematodes_oeufs_l": 1.0},
    "B": {"ecoli_ufc_100ml": 100.0, "dbo5_mg_l": 25.0, "mes_mg_l": 35.0,
          "turbidite_ntu": None, "phages_arn_f_ufp_100ml": 100.0,
          "spores_c_perfringens_ufp_100ml": 100.0, "legionella_ufc_l": 1000.0,
          "nematodes_oeufs_l": 1.0},
    "C": {"ecoli_ufc_100ml": 1000.0, "dbo5_mg_l": 25.0, "mes_mg_l": 35.0,
          "turbidite_ntu": None, "phages_arn_f_ufp_100ml": 1000.0,
          "spores_c_perfringens_ufp_100ml": 1000.0, "legionella_ufc_l": 1000.0,
          "nematodes_oeufs_l": 1.0},
    "D": {"ecoli_ufc_100ml": 10000.0, "dbo5_mg_l": 25.0, "mes_mg_l": 35.0,
          "turbidite_ntu": None, "phages_arn_f_ufp_100ml": 10000.0,
          "spores_c_perfringens_ufp_100ml": 10000.0, "legionella_ufc_l": 1000.0,
          "nematodes_oeufs_l": 1.0},
}

# Paramètres microbiologiques conditionnels : seuils identiques quelle que soit la
# classe, mais exigés seulement si le contexte l'exige (risque d'aérosols pour
# Legionella, pâturage / fourrage frais pour les nématodes intestinaux).
PARAMETRES_CONDITIONNELS = ("legionella_ufc_l", "nematodes_oeufs_l")

# Usages et classe minimale requise (règlement (UE) 2020/741 annexe I pour
# l'irrigation agricole ; décret n° 2023-835 et décret n° 2024-769 / arrêté du
# 8 juillet 2024 pour les usages urbains et industriels — indicatif).
USAGES: Dict[str, Dict[str, Any]] = {
    "irrigation_cultures_crues": {
        "classe_min": "A", "categorie": "cultures consommées crues (contact direct)",
        "aerosols": True, "note": "aspersion soumise à conditions (pas d'aérosols vers le public)"},
    "espaces_verts_publics": {
        "classe_min": "A", "categorie": "espaces verts ouverts au public",
        "aerosols": True, "note": "arrosage hors présence du public ou sans aérosols"},
    "irrigation_cultures_cuites": {
        "classe_min": "B", "categorie": "cultures consommées après cuisson / transformation",
        "aerosols": False, "note": "délai avant récolte selon l'arrêté irrigation"},
    "fourrage_paturage": {
        "classe_min": "B", "categorie": "fourrages et pâturages",
        "aerosols": False, "note": "délai avant pâturage / récolte (nématodes ≤ 1 œuf/L exigé)"},
    "ensilage_fourrage": {
        "classe_min": "C", "categorie": "fourrages destinés à l'ensilage (non pâturés)",
        "aerosols": False, "note": "pas de pâturage direct"},
    "cultures_industrielles": {
        "classe_min": "D", "categorie": "cultures industrielles, énergétiques, semences, pépinières",
        "aerosols": False, "note": "hors alimentation humaine et animale"},
    "sylviculture_espaces_verts_fermes": {
        "classe_min": "D", "categorie": "forêts irriguées et espaces verts non ouverts au public",
        "aerosols": False, "note": "accès restreint"},
    "lavage_voirie": {
        "classe_min": "C", "categorie": "lavage de voirie et de véhicules (hors contact alimentaire)",
        "aerosols": True, "note": "pas d'aérosols vers le public ; Legionella < 1 000 UFC/L exigé"},
    "arrosage_espaces_verts_fermes": {
        "classe_min": "D", "categorie": "arrosage d'espaces verts fermés au public",
        "aerosols": False, "note": "accès restreint"},
    "refroidissement_tar": {
        "classe_min": "C", "categorie": "eau d'appoint de tours de refroidissement (boucle ouverte)",
        "aerosols": True, "note": "risque aérosols = Legionella < 1 000 UFC/L exigé ; traitement biocide"},
    "lavage_equipements_process": {
        "classe_min": "B", "categorie": "lavage d'équipements de process hors contact alimentaire",
        "aerosols": False, "note": "selon analyse de risque du site"},
    "process_agroalimentaire_contact": {
        "classe_min": "A", "categorie": "process agroalimentaire en contact avec les aliments",
        "aerosols": False, "note": "arrêté du 8 juillet 2024 (eaux recyclées IAA) — validation réglementaire requise"},
}

# Barrières sanitaires types par familles (règlement (UE) 2020/741 annexe I,
# décret n° 2023-835 R. 211-123 à R. 211-137, arrêtés des 14/18 décembre 2023).
BARRIERES_TRAITEMENT = {
    "filtration": "Filtration tertiaire (sable / membrane) pour tenir MES et turbidité",
    "desinfection_uv": "Désinfection UV (dose validée, suivi turbidité en continu)",
    "desinfection_chlore": "Désinfection au chlore (résiduel contrôlé en ligne)",
    "traitement_quaternaire": "Traitement quaternaire (ozonation / charbon actif) si micropolluants ciblés",
}
BARRIERES_PHYSIQUES = [
    "Signalétique « eau non potable — ne pas boire » sur les points de puisage",
    "Disconnection physique du réseau d'eau potable (rupture de charge / disconnecteur) — aucun raccordement direct",
    "Réseau de distribution REUT identifié (couleur violette) et séparé du réseau AEP",
    "Robinets de puisage sécurisés (clé ou borne spécifique)",
]
BARRIERES_DISTANCES = [
    "Distances de sécurité réglementaires : puits, forages, habitations, cours d'eau et berges (arrêté du projet)",
    "Pas d'aspersion à proximité des zones fréquentées par le public (risque d'aérosols)",
]
BARRIERES_EXPLOITATION = [
    "Analyses de routine selon fréquences réglementaires (E. coli, MES, DBO5, turbidité + paramètres conditionnels)",
    "Arrêt immédiat de l'utilisation si dépassement d'un seuil, jusqu'à retour à la conformité (décret n° 2023-835)",
    "Carnet de suivi sanitaire et plan de gestion des risques (PGDR) du projet de REUT",
    "Personnel formé ; consignes écrites affichées sur le site",
]

SOURCE_REGLEMENTAIRE = (
    "Règlement (UE) 2020/741 annexe I (classes A-D, applicable 26/06/2023) ; "
    "décret n° 2023-835 du 29/08/2023 (C. env. R. 211-123 à R. 211-137) ; "
    "arrêté du 14/12/2023 (espaces verts) et arrêté du 18/12/2023 (irrigation) ; "
    "décret n° 2024-769 du 08/07/2024 et arrêté du 08/07/2024 (usages industriels/IAA)"
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _classe_parametre(param: str, valeur: float) -> str:
    """Meilleure classe tenue par un paramètre (ou HORS_CLASSE si aucun seuil tenu)."""
    for classe in CLASSES:  # A -> D : première classe dont le seuil est tenu (ou absent)
        seuil = SEUILS_CLASSE[classe].get(param)
        if seuil is None or valeur <= seuil:
            return classe
    return HORS_CLASSE


def _classe_requise_ordre(classe: str) -> int:
    if classe not in CLASSE_ORDRE:
        raise EauxReutError(f"classe inconnue : {classe!r} (attendu A, B, C ou D)")
    return CLASSE_ORDRE[classe]


def _parse_json_liste(valeur: str, champ: str) -> List[Dict[str, Any]]:
    try:
        data = json.loads(valeur)
    except (json.JSONDecodeError, TypeError) as e:
        raise EauxReutError(f"{champ} : JSON invalide ({e})") from e
    if not isinstance(data, list) or not data:
        raise EauxReutError(f"{champ} : liste JSON non vide requise")
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise EauxReutError(f"{champ}[{i}] : objet JSON requis")
    return data


# ---------------------------------------------------------------------------
# 1) Classe de qualité atteinte par une eau
# ---------------------------------------------------------------------------

def classe_qualite(ecoli_ufc_100ml: Optional[float] = None,
                   dbo5_mg_l: Optional[float] = None,
                   mes_mg_l: Optional[float] = None,
                   turbidite_ntu: Optional[float] = None,
                   phages_arn_f_ufp_100ml: Optional[float] = None,
                   spores_c_perfringens_ufp_100ml: Optional[float] = None,
                   legionella_ufc_l: Optional[float] = None,
                   nematodes_oeufs_l: Optional[float] = None,
                   risque_aerosols: bool = False,
                   usage: str = "") -> Dict[str, Any]:
    """Classe de qualité atteinte (A > B > C > D, « H » = hors classe) et usages compatibles.

    Chaque paramètre mesuré (None = non mesuré, ignoré) borne la classe ; la classe
    atteinte est la plus exigeante des classes tenues par paramètre. Si ``usage``
    est fourni, renvoie aussi ``usage_autorise`` (classe atteinte >= classe requise).
    ``risque_aerosols=True`` active l'exigence Legionella < 1 000 UFC/L.
    """
    mesures: Dict[str, float] = {}
    for cle, val in (("ecoli_ufc_100ml", ecoli_ufc_100ml), ("dbo5_mg_l", dbo5_mg_l),
                     ("mes_mg_l", mes_mg_l), ("turbidite_ntu", turbidite_ntu),
                     ("phages_arn_f_ufp_100ml", phages_arn_f_ufp_100ml),
                     ("spores_c_perfringens_ufp_100ml", spores_c_perfringens_ufp_100ml),
                     ("legionella_ufc_l", legionella_ufc_l),
                     ("nematodes_oeufs_l", nematodes_oeufs_l)):
        if val is not None:
            if val < 0:
                raise EauxReutError(f"{cle} >= 0 requis")
            mesures[cle] = float(val)
    if not mesures:
        raise EauxReutError("au moins un paramètre de qualité requis")

    detail: Dict[str, Any] = {}
    clases_params: List[str] = []
    for param, valeur in mesures.items():
        if param in PARAMETRES_CONDITIONNELS:
            # seuils conditionnels : exigés seulement si le contexte l'impose
            if param == "legionella_ufc_l" and not risque_aerosols:
                detail[param] = {"valeur": valeur, "exigence": "non requise (hors risque aérosols)",
                                 "classe_param": None}
                continue
            if param == "nematodes_oeufs_l" and usage not in ("fourrage_paturage",):
                detail[param] = {"valeur": valeur, "exigence": "non requise (hors pâturage/fourrage frais)",
                                 "classe_param": None}
                continue
        c = _classe_parametre(param, valeur)
        detail[param] = {"valeur": valeur, "seuil_classe_atteinte": SEUILS_CLASSE.get(c, {}).get(param)
                         if c != HORS_CLASSE else None,
                         "classe_param": c}
        if c is not None:
            clases_params.append(c)
    # classe atteinte = la moins bonne des classes tenues par paramètre (« H » si un seuil D est dépassé)
    pire = min(clases_params, key=lambda c: CLASSE_ORDRE.get(c, 0)) if clases_params else "A"

    usages_compatibles = [u for u, d in USAGES.items()
                          if pire != HORS_CLASSE and _classe_requise_ordre(d["classe_min"]) <= CLASSE_ORDRE[pire]]
    resultat: Dict[str, Any] = {
        "classe_atteinte": pire,
        "conforme_reut": pire != HORS_CLASSE,
        "detail_parametres": detail,
        "parametres_non_mesures": [p for p in SEUILS_CLASSE["A"] if p not in mesures],
        "usages_compatibles": usages_compatibles,
        "source": SOURCE_REGLEMENTAIRE,
        "note": "Seuils embarqués indicatifs ; cadre en évolution (décret n° 2024-769, arrêté du 08/07/2024). "
                "Valider avec les textes en vigueur et l'arrêté préfectoral du projet.",
    }
    if usage:
        if usage not in USAGES:
            raise EauxReutError(f"usage inconnu : {usage!r} (voir USAGES : {', '.join(sorted(USAGES))})")
        requise = USAGES[usage]["classe_min"]
        resultat["usage"] = usage
        resultat["classe_requise"] = requise
        resultat["usage_autorise"] = (pire != HORS_CLASSE
                                       and CLASSE_ORDRE[pire] >= _classe_requise_ordre(requise))
    return resultat


# ---------------------------------------------------------------------------
# 2) Bilan de reuse d'eau industrielle (complète eaux_pinch par les classes qualité)
# ---------------------------------------------------------------------------

def bilan_reuse(demandes_json: str, sources_json: str,
                limite_reuse_mg_l: float = 0.0) -> Dict[str, Any]:
    """Bilan de reuse : appariement par classe de qualité entre sources et demandes.

    - ``demandes_json`` : liste ``[{"usage": "lavage_voirie", "debit_m3_j": 60}, ...]``
      (ou ``"classe_min": "B"`` explicite à la place de ``usage``).
    - ``sources_json`` : liste ``[{"nom": "STEP", "debit_m3_j": 100, "classe": "B",
      "dco_mg_l": 30}, ...]`` — ``dco_mg_l`` optionnel (utilisé pour la cascade pinch).
    - ``limite_reuse_mg_l`` : si > 0 et que toutes les sources ont ``dco_mg_l``,
      ``eaux_phase3.pinch`` est appelé en complément (cascade par concentration).

    Stratégie : demandes triées par classe requise décroissante ; chaque demande
    prélève d'abord sur la source de PLUS BASSE classe suffisante (préserve les
    hautes classes pour les usages exigeants — cascade par qualité, complémentaire
    du pinch par concentration). Le reste non réutilisé part en rejet ; le besoin
    non couvert est de l'eau neuve.
    """
    demandes = _parse_json_liste(demandes_json, "demandes_json")
    sources = _parse_json_liste(sources_json, "sources_json")
    if limite_reuse_mg_l < 0:
        raise EauxReutError("limite_reuse_mg_l >= 0 requis")

    # Normalisation des demandes
    dem_norm: List[Dict[str, Any]] = []
    for i, d in enumerate(demandes):
        debit = d.get("debit_m3_j")
        if not isinstance(debit, (int, float)) or isinstance(debit, bool) or debit <= 0:
            raise EauxReutError(f"demandes_json[{i}].debit_m3_j > 0 requis")
        if "classe_min" in d:
            classe_min = str(d["classe_min"]).upper()
            _classe_requise_ordre(classe_min)
            usage = str(d.get("usage", f"classe_{classe_min}"))
        elif "usage" in d:
            usage = str(d["usage"])
            if usage not in USAGES:
                raise EauxReutError(f"demandes_json[{i}].usage inconnu : {usage!r}")
            classe_min = USAGES[usage]["classe_min"]
        else:
            raise EauxReutError(f"demandes_json[{i}] : 'usage' ou 'classe_min' requis")
        dem_norm.append({"usage": usage, "debit_m3_j": float(debit),
                         "classe_min": classe_min,
                         "ordre": _classe_requise_ordre(classe_min)})

    # Normalisation des sources
    src_norm: List[Dict[str, Any]] = []
    for i, s in enumerate(sources):
        debit = s.get("debit_m3_j")
        if not isinstance(debit, (int, float)) or isinstance(debit, bool) or debit <= 0:
            raise EauxReutError(f"sources_json[{i}].debit_m3_j > 0 requis")
        classe = str(s.get("classe", "")).upper()
        _classe_requise_ordre(classe)
        dco = s.get("dco_mg_l")
        if dco is not None and (not isinstance(dco, (int, float)) or isinstance(dco, bool) or dco < 0):
            raise EauxReutError(f"sources_json[{i}].dco_mg_l >= 0 requis")
        src_norm.append({"nom": str(s.get("nom", f"source_{i+1}")), "debit_m3_j": float(debit),
                         "classe": classe, "ordre": CLASSE_ORDRE[classe], "reste_m3_j": float(debit),
                         "dco_mg_l": float(dco) if dco is not None else None})

    # Appariement glouton : demandes par classe requise décroissante, puis débit décroissant
    dem_norm.sort(key=lambda d: (-d["ordre"], -d["debit_m3_j"]))
    detail_demandes: List[Dict[str, Any]] = []
    neuf_total = 0.0
    reuti_total = 0.0
    for d in dem_norm:
        reste_demande = d["debit_m3_j"]
        alloue: List[Dict[str, Any]] = []
        # sources éligibles (classe >= requise), de la plus basse classe suffisante à la meilleure
        eligibles = sorted((s for s in src_norm if s["ordre"] >= d["ordre"]),
                           key=lambda s: s["ordre"])
        for s in eligibles:
            if reste_demande <= 0:
                break
            pris = min(s["reste_m3_j"], reste_demande)
            if pris > 0:
                s["reste_m3_j"] -= pris
                reste_demande -= pris
                alloue.append({"source": s["nom"], "classe": s["classe"], "m3_j": round(pris, 3)})
        neuf = reste_demande
        neuf_total += neuf
        reuti = d["debit_m3_j"] - neuf
        reuti_total += reuti
        detail_demandes.append({"usage": d["usage"], "debit_m3_j": d["debit_m3_j"],
                                "classe_min": d["classe_min"],
                                "reutilise_m3_j": round(reuti, 3),
                                "eau_neuve_m3_j": round(neuf, 3),
                                "sources": alloue})

    demande_totale = sum(d["debit_m3_j"] for d in dem_norm)
    source_totale = sum(s["debit_m3_j"] for s in src_norm)
    rejet_total = sum(s["reste_m3_j"] for s in src_norm)

    resultat: Dict[str, Any] = {
        "demande_totale_m3_j": round(demande_totale, 3),
        "source_totale_m3_j": round(source_totale, 3),
        "reutilise_m3_j": round(reuti_total, 3),
        "eau_neuve_m3_j": round(neuf_total, 3),
        "rejet_m3_j": round(rejet_total, 3),
        "taux_reuse_pct": round(100.0 * reuti_total / demande_totale, 2) if demande_totale else 0.0,
        "taux_couverture_source_pct": round(100.0 * reuti_total / source_totale, 2) if source_totale else 0.0,
        "detail_demandes": detail_demandes,
        "sources_restantes": [{"nom": s["nom"], "classe": s["classe"],
                               "reste_m3_j": round(s["reste_m3_j"], 3)} for s in src_norm],
        "strategie": "cascade par classe de qualité (plus basse classe suffisante d'abord) ; "
                     "complète eaux_pinch (cascade par concentration)",
        "source": SOURCE_REGLEMENTAIRE,
    }

    # Complément : cascade par concentration via eaux_phase3.pinch (import)
    if limite_reuse_mg_l > 0:
        if any(s["dco_mg_l"] is None for s in src_norm):
            raise EauxReutError("limite_reuse_mg_l > 0 exige dco_mg_l sur toutes les sources")
        from hermes_local.espaces.eaux_phase3 import pinch  # import local (module cœur existant)
        demandes_m3_j = ",".join(str(d["debit_m3_j"]) for d in dem_norm)
        concentrations = ",".join(str(s["dco_mg_l"]) for s in src_norm)
        try:
            res_pinch = pinch(demandes_m3_j, concentrations, limite_reuse_mg_l)
        except Exception as e:
            raise EauxReutError(f"cascade pinch indisponible : {e}") from e
        resultat["cascade_pinch"] = {
            "limite_reuse_mg_l": limite_reuse_mg_l,
            "eau_neuve_m3_j": res_pinch["eau_neuve_m3_j"],
            "reutilise_m3_j": res_pinch["reutilisee_m3_j"],
            "taux_reuse_pct": res_pinch["taux_reuse_pct"],
            "note": "cascade par concentration DCO (eaux_phase3.pinch) ; la cascade par classe ci-dessus fait foi",
        }
    return resultat


# ---------------------------------------------------------------------------
# 3) Barrières sanitaires pour un usage
# ---------------------------------------------------------------------------

def barrieres(usage: str, classe: str = "A") -> Dict[str, Any]:
    """Barrières sanitaires et exigences d'exploitation pour un ``usage`` avec une
    eau de ``classe`` fournie.

    Renvoie la conformité (classe fournie >= classe requise), les barrières
    physiques / d'exploitation toujours exigées, et — si la classe est
    insuffisante — les traitements complémentaires (barrières de traitement)
    permettant de monter à la classe requise.
    """
    if usage not in USAGES:
        raise EauxReutError(f"usage inconnu : {usage!r} (voir USAGES : {', '.join(sorted(USAGES))})")
    classe = str(classe).upper()
    _classe_requise_ordre(classe)
    d = USAGES[usage]
    requise = d["classe_min"]
    conforme = CLASSE_ORDRE[classe] >= _classe_requise_ordre(requise)

    barrieres_physiques = list(BARRIERES_PHYSIQUES)
    if d.get("aerosols"):
        barrieres_physiques.append("Pas d'aérosols vers les zones fréquentées (aspersion basse pression "
                                   "ou irrigation localisée) — risque Legionella")
    barrieres_physiques.extend(BARRIERES_DISTANCES)

    traitements: List[str] = []
    if not conforme:
        # barrières de traitement pour monter de la classe fournie à la classe requise
        traitements = [
            BARRIERES_TRAITEMENT["filtration"],
            BARRIERES_TRAITEMENT["desinfection_uv"],
            BARRIERES_TRAITEMENT["desinfection_chlore"],
        ]
        if _classe_requise_ordre(requise) == CLASSE_ORDRE["A"]:
            traitements.append(BARRIERES_TRAITEMENT["traitement_quaternaire"])

    return {
        "usage": usage,
        "categorie": d["categorie"],
        "classe_requise": requise,
        "classe_fournie": classe,
        "conforme": conforme,
        "si_non_conforme": ("usage INTERDIT avec cette classe ; traitements complémentaires requis : "
                            + " | ".join(traitements)) if not conforme else None,
        "barrieres_traitement": traitements if not conforme else [
            "Traitement tertiaire + désinfection conforme à la classe visée (arrêté du projet)"],
        "barrieres_physiques": barrieres_physiques,
        "barrieres_exploitation": list(BARRIERES_EXPLOITATION),
        "note_usage": d.get("note"),
        "source": SOURCE_REGLEMENTAIRE,
        "note": "Barrières indicatives (règlement UE 2020/741 annexe I, décret n° 2023-835, "
                "arrêtés du 14/18 décembre 2023, décret n° 2024-769 + arrêté du 08/07/2024) ; "
                "le plan de gestion des risques du projet fait foi.",
    }


# ---------------------------------------------------------------------------
# Source et révision des tables embarquées
# ---------------------------------------------------------------------------

SOURCES_TABLES = {
    "seuils_classes": SOURCE_REGLEMENTAIRE,
    "usages": "Règlement (UE) 2020/741 annexe I (irrigation) ; décret n° 2023-835 du 29/08/2023 "
              "(usages urbains non domestiques) ; décret n° 2024-769 du 08/07/2024 + arrêté du "
              "08/07/2024 (usages industriels / IAA) — mapping indicatif, à valider",
    "barrieres": "Règlement (UE) 2020/741 annexe I (barrières et PGDR) ; décret n° 2023-835 "
                 "(C. env. R. 211-123 à R. 211-137) ; arrêtés des 14/12/2023 et 18/12/2023",
    "revision": "2026-02 — chantier C39 (lot 9x), branche vibe/lot9x-c39-reut",
}
