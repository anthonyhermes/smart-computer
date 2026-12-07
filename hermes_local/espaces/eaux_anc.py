"""
Assainissement non collectif (ANC) ≤ 20 EH et contrôles SPANC (chantier C35, lot 9x).

Calculs 100 % déterministes, stdlib uniquement, aucun appel LLM (règle C19) :
- dimensionnement des filières ANC réglementaires ≤ 20 EH : fosse toutes eaux
  + épandage / filtre à sable / tertre d'infiltration, micro-stations agréées,
  filtres plantés de végétaux (phytoépuration) ;
- choix de filière selon la perméabilité du sol (méthode Porchet, K en mm/h),
  la nappe, la pente et la surface disponible ;
- contrôles SPANC : contrôle de conception avant travaux, contrôle périodique
  de bon fonctionnement (périodicité ≤ 10 ans), diagnostic ANC en cas de vente
  (validité 3 ans), vidange de fosse (seuil 50 % du volume utile).

Toutes les données embarquées sont des ABAQUES INDICATIFS (niveau de confiance 3,
dimensionnement préliminaire) : le dimensionnement réglementaire définitif et le
choix de la filière restent du ressort du bureau d'études et du SPANC, selon
l'arrêté du 7 septembre 2009 modifié et le guide technique ANC en vigueur.

Compatibilité : Python 3.12+.
"""

from __future__ import annotations

import math
import unicodedata
from datetime import date
from typing import Any, Dict, List, Optional


class AncError(Exception):
    """Erreur du domaine ANC (EH hors plage, filière inconnue, perméabilité invalide, dates invalides)."""


# ---------------------------------------------------------------------------
# Sources et constantes réglementaires embarquées (versionnées)
# ---------------------------------------------------------------------------

SOURCES: List[str] = [
    "Arrêté du 7 septembre 2009 modifié (arrêté du 7 mars 2012) fixant les prescriptions "
    "techniques applicables aux installations d'ANC ≤ 20 EH (fosse toutes eaux : 3 m3 pour "
    "5 EH + 1 m3/EH au-delà ; filtres à sable / tertre : 5 m2/EH, min 20 m2 ; épandage "
    "selon perméabilité ; agrément ministériel pour micro-stations et filtres plantés ; "
    "vidange au seuil de 50 % du volume utile)",
    "CGCT art. L.2224-8 : missions du SPANC, contrôle périodique de bon fonctionnement et "
    "d'entretien avec une périodicité fixée par le règlement de service dans la limite de "
    "10 ans, avis sur les projets (permis de construire), redevance de contrôle",
    "CCH art. L.271-4 (décret n° 2012-249) : diagnostic de l'état de l'installation d'ANC "
    "annexé à l'acte de vente, validité 3 ans",
    "Guide technique ANC (ministère / Cerema) : perméabilité par méthode Porchet (K en mm/h), "
    "charges surfaciques d'épandage et surfaces indicatives des filières",
]

EH_MAX = 20                      # arrêté du 7 septembre 2009 modifié : prescriptions ≤ 20 EH
DEBIT_EH_L_J = 150.0             # L/EH/j (charge hydraulique usuelle de dimensionnement ANC)
FOSSE_VOLUME_BASE_M3 = 3.0       # fosse toutes eaux : 3 m3 pour 5 EH
FOSSE_VOLUME_PAR_EH_M3 = 1.0     # + 1 m3 par EH au-delà de 5 EH
FOSSE_EH_SEUIL = 5
FILTRE_SABLE_M2_PAR_EH = 5.0     # filtre à sable vertical / tertre : 5 m2/EH
FILTRE_SABLE_M2_MIN = 20.0       # surface minimale 20 m2
FILTRE_SABLE_EPAISSEUR_M = 0.70  # couche de sable lavé
TERTRE_HAUTEUR_M = 1.0           # hauteur minimale du tertre au-dessus du sol naturel
TERTRE_PENTE_TALUS = 1.0         # pente des talus (H/V), indicatif
TRANCHEE_LARGEUR_M = 0.50        # largeur usuelle d'une tranchée d'épandage
TRANCHEE_LONGUEUR_MAX_M = 30.0   # longueur maximale d'une tranchée (arrêté)
VIDANGE_SEUIL_PCT = 50.0         # vidange fosse lorsque les boues atteignent 50 % du volume utile
CONTROLE_PERIODICITE_MAX_ANS = 10  # CGCT L.2224-8 : contrôle périodique au moins tous les 10 ans
DIAGNOSTIC_VENTE_VALIDITE_ANS = 3  # CCH L.271-4 : diagnostic ANC < 3 ans à la vente

# Charge surfacique admissible d'épandage selon la perméabilité K (mm/h, Porchet)
# (borne_min_mm_h, borne_max_mm_h, charge_L_m2_j) — K < 50 mm/h : pas d'épandage en sol en place
CHARGES_EPANDAGE_L_M2_J: List[Dict[str, float]] = [
    {"k_min_mm_h": 50.0, "k_max_mm_h": 100.0, "charge_l_m2_j": 25.0},
    {"k_min_mm_h": 100.0, "k_max_mm_h": 200.0, "charge_l_m2_j": 40.0},
    {"k_min_mm_h": 200.0, "k_max_mm_h": 500.0, "charge_l_m2_j": 50.0},
]
K_EPANDAGE_MAX_MM_H = 500.0      # au-delà : puits d'infiltration (étude spécifique), épandage déconseillé

# Filières ANC reconnues ≤ 20 EH
FILIERE_FOSSE_EPANDAGE = "fosse_epandage"
FILIERE_FOSSE_FILTRE_SABLE_DRAINE = "fosse_filtre_sable_draine"
FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE = "fosse_filtre_sable_non_draine"
FILIERE_FOSSE_TERTRE = "fosse_tertre"
FILIERE_MICRO_STATION = "micro_station"
FILIERE_FILTRE_PLANTE_VERTICAL = "filtre_plante_vertical"
FILIERE_FILTRE_PLANTE_HORIZONTAL = "filtre_plante_horizontal"

FILIERS: Dict[str, Dict[str, Any]] = {
    FILIERE_FOSSE_EPANDAGE: {
        "libelle": "Fosse toutes eaux + tranchées d'épandage à faible profondeur",
        "pre_traitement": "fosse toutes eaux",
        "agrement_requis": False,
        "k_min_mm_h": 50.0, "k_max_mm_h": 500.0,
        "emprise_indicative": "forte (épandage en sol en place)",
    },
    FILIERE_FOSSE_FILTRE_SABLE_DRAINE: {
        "libelle": "Fosse toutes eaux + filtre à sable vertical drainé (K < 10 mm/h, rejet vers exutoire)",
        "pre_traitement": "fosse toutes eaux",
        "agrement_requis": False,
        "k_min_mm_h": 0.0, "k_max_mm_h": 10.0,
        "emprise_indicative": "moyenne (5 m2/EH)",
    },
    FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE: {
        "libelle": "Fosse toutes eaux + filtre à sable vertical non drainé (10 ≤ K < 50 mm/h)",
        "pre_traitement": "fosse toutes eaux",
        "agrement_requis": False,
        "k_min_mm_h": 10.0, "k_max_mm_h": 50.0,
        "emprise_indicative": "moyenne (5 m2/EH)",
    },
    FILIERE_FOSSE_TERTRE: {
        "libelle": "Fosse toutes eaux + tertre d'infiltration (sol peu perméable, nappe haute ou pente)",
        "pre_traitement": "fosse toutes eaux",
        "agrement_requis": False,
        "k_min_mm_h": 0.0, "k_max_mm_h": 50.0,
        "emprise_indicative": "forte (tertre surélevé)",
    },
    FILIERE_MICRO_STATION: {
        "libelle": "Micro-station d'épuration (culture libre ou fixée) — AGRÉMENT ministériel requis",
        "pre_traitement": "compartiment toutes eaux intégré",
        "agrement_requis": True,
        "k_min_mm_h": None, "k_max_mm_h": None,  # indépendante du sol (rejet vers exutoire ou épandage)
        "emprise_indicative": "faible (compacte)",
    },
    FILIERE_FILTRE_PLANTE_VERTICAL: {
        "libelle": "Filtre planté de végétaux à écoulement vertical — AGRÉMENT ministériel requis",
        "pre_traitement": "fosse toutes eaux ou décanteur-digesteur",
        "agrement_requis": True,
        "k_min_mm_h": None, "k_max_mm_h": None,
        "emprise_indicative": "moyenne (2,5 m2/EH en 2 étages)",
    },
    FILIERE_FILTRE_PLANTE_HORIZONTAL: {
        "libelle": "Filtre planté de végétaux à écoulement horizontal — AGRÉMENT ministériel requis",
        "pre_traitement": "fosse toutes eaux ou décanteur-digesteur",
        "agrement_requis": True,
        "k_min_mm_h": None, "k_max_mm_h": None,
        "emprise_indicative": "forte (5 m2/EH)",
    },
}

ALIAS_FILIERE: Dict[str, str] = {
    "epandage": FILIERE_FOSSE_EPANDAGE,
    "tranchees": FILIERE_FOSSE_EPANDAGE,
    "tranchee_epandage": FILIERE_FOSSE_EPANDAGE,
    "filtre_sable_draine": FILIERE_FOSSE_FILTRE_SABLE_DRAINE,
    "filtre_a_sable_draine": FILIERE_FOSSE_FILTRE_SABLE_DRAINE,
    "filtre_sable_non_draine": FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE,
    "filtre_a_sable": FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE,
    "tertre": FILIERE_FOSSE_TERTRE,
    "tertre_infiltration": FILIERE_FOSSE_TERTRE,
    "tertre_d'infiltration": FILIERE_FOSSE_TERTRE,
    "tertre_d_infiltration": FILIERE_FOSSE_TERTRE,
    "micro_station": FILIERE_MICRO_STATION,
    "microstation": FILIERE_MICRO_STATION,
    "micro-station": FILIERE_MICRO_STATION,
    "filtre_plante": FILIERE_FILTRE_PLANTE_VERTICAL,
    "phytoepuration": FILIERE_FILTRE_PLANTE_VERTICAL,
    "filtre_plante_vertical": FILIERE_FILTRE_PLANTE_VERTICAL,
    "filtre_plante_horizontal": FILIERE_FILTRE_PLANTE_HORIZONTAL,
    "roseaux": FILIERE_FILTRE_PLANTE_VERTICAL,
}

# Surfaces indicatives des filtres plantés (m2/EH, min 10 m2)
FILTRE_PLANTE_M2_PAR_EH: Dict[str, float] = {
    FILIERE_FILTRE_PLANTE_VERTICAL: 2.5,    # filtres verticaux à 2 étages (1 étage : ~1,5 m2/EH)
    FILIERE_FILTRE_PLANTE_HORIZONTAL: 5.0,
}
FILTRE_PLANTE_M2_MIN = 10.0

# Volume indicatif d'une micro-station (m3) : 3 m3 pour 5 EH + 0,6 m3/EH au-delà
MICRO_STATION_VOLUME_BASE_M3 = 3.0
MICRO_STATION_VOLUME_PAR_EH_M3 = 0.6


def _normaliser(texte: str) -> str:
    """Normalise un nom : minuscules, ASCII, espaces/tirets -> underscore."""
    t = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode("ascii")
    return t.strip().lower().replace(" ", "_").replace("-", "_").replace("/", "_")


def normaliser_filiere(filiere: str) -> str:
    """Retourne l'identifiant canonique d'une filière ANC (lève les alias usuels)."""
    n = _normaliser(filiere)
    f = ALIAS_FILIERE.get(n, n)
    if f not in FILIERS:
        raise AncError(
            f"filière inconnue : {filiere!r} (attendu : {', '.join(sorted(FILIERS))})")
    return f


def _verifier_eh(eh: int) -> int:
    """Vérifie que le nombre d'équivalents-habitants est dans [1, 20]."""
    try:
        eh = int(eh)
    except (TypeError, ValueError):
        raise AncError(f"EH invalide : {eh!r} (entier attendu)") from None
    if not 1 <= eh <= EH_MAX:
        raise AncError(f"EH = {eh} hors plage : l'arrêté du 7 septembre 2009 modifié couvre 1 à {EH_MAX} EH")
    return eh


def _parse_date(iso: str) -> date:
    """Parse une date ISO 'AAAA-MM-JJ' (lève AncError si invalide)."""
    try:
        return date.fromisoformat(str(iso).strip()[:10])
    except ValueError:
        raise AncError(f"date invalide : {iso!r} (format attendu AAAA-MM-JJ)") from None


def _ajoute_annees(d: date, annees: int) -> date:
    """Ajoute N années à une date (29 février -> 28 février si l'année cible n'est pas bissextile)."""
    try:
        return d.replace(year=d.year + annees)
    except ValueError:
        return d.replace(year=d.year + annees, day=28)


# ---------------------------------------------------------------------------
# Dimensionnement des ouvrages
# ---------------------------------------------------------------------------

def dimensionner_fosse(eh: int) -> Dict[str, Any]:
    """
    Volume utile minimal d'une fosse toutes eaux (arrêté du 7 septembre 2009 modifié) :
    3 m3 pour 5 EH ou moins, + 1 m3 par EH au-delà de 5 EH.

    Retourne aussi le temps de séjour indicatif (Q = EH x 150 L/j).
    """
    eh = _verifier_eh(eh)
    volume_m3 = FOSSE_VOLUME_BASE_M3 + max(0, eh - FOSSE_EH_SEUIL) * FOSSE_VOLUME_PAR_EH_M3
    debit_m3_j = eh * DEBIT_EH_L_J / 1000.0
    tsj_j = volume_m3 / debit_m3_j if debit_m3_j > 0 else None
    return {
        "ouvrage": "fosse toutes eaux",
        "eh": eh,
        "volume_utile_m3": round(volume_m3, 3),
        "volume_min_reglementaire_m3": round(volume_m3, 3),
        "debit_m3_j": round(debit_m3_j, 3),
        "temps_sejour_j": round(tsj_j, 2) if tsj_j else None,
        "vidange_seuil_pct_volume_utile": VIDANGE_SEUIL_PCT,
        "unites": {"volume_utile_m3": "m3", "debit_m3_j": "m3/j", "temps_sejour_j": "j",
                   "vidange_seuil_pct_volume_utile": "%"},
        "sources": SOURCES[:1],
    }


def charge_epandage(k_mm_h: float) -> Optional[float]:
    """Charge surfacique admissible (L/m2/j) pour une perméabilité K (mm/h) ; None si K < 50 mm/h."""
    if k_mm_h < 0:
        raise AncError(f"perméabilité K négative : {k_mm_h}")
    for plage in CHARGES_EPANDAGE_L_M2_J:
        if plage["k_min_mm_h"] <= k_mm_h < plage["k_max_mm_h"]:
            return plage["charge_l_m2_j"]
    if k_mm_h >= CHARGES_EPANDAGE_L_M2_J[-1]["k_max_mm_h"]:
        return None  # K >= 500 mm/h : épandage déconseillé (puits d'infiltration, étude spécifique)
    return None  # K < 50 mm/h : pas d'épandage en sol en place


def dimensionner_epandage(eh: int, k_mm_h: float, debit_eh_l_j: float = DEBIT_EH_L_J) -> Dict[str, Any]:
    """
    Dimensionnement d'un épandage à faible profondeur (tranchées) : surface du fond
    = Q / charge admissible(K) ; longueur de tranchées (largeur 0,5 m, longueur max 30 m).
    """
    eh = _verifier_eh(eh)
    if debit_eh_l_j <= 0:
        raise AncError(f"débit par EH invalide : {debit_eh_l_j} L/j (strictement positif requis)")
    if k_mm_h < 50.0:
        raise AncError(
            f"K = {k_mm_h} mm/h < 50 mm/h : pas d'épandage en sol en place "
            "(filtre à sable, tertre, micro-station ou filtre planté — voir choisir_filiere)")
    if k_mm_h >= K_EPANDAGE_MAX_MM_H:
        raise AncError(
            f"K = {k_mm_h} mm/h >= {K_EPANDAGE_MAX_MM_H} mm/h : épandage déconseillé "
            "(risque pour la nappe) — puits d'infiltration sur étude spécifique, ou filière compacte")
    q_l_j = eh * debit_eh_l_j
    charge = charge_epandage(k_mm_h)
    surface_fond_m2 = q_l_j / charge
    longueur_totale_m = surface_fond_m2 / TRANCHEE_LARGEUR_M
    nb_tranchees = max(1, math.ceil(longueur_totale_m / TRANCHEE_LONGUEUR_MAX_M))
    longueur_moy_m = longueur_totale_m / nb_tranchees
    return {
        "ouvrage": "tranchées d'épandage à faible profondeur",
        "eh": eh,
        "permeabilite_k_mm_h": k_mm_h,
        "debit_l_j": round(q_l_j, 1),
        "charge_admise_l_m2_j": charge,
        "surface_fond_m2": round(surface_fond_m2, 2),
        "largeur_tranchee_m": TRANCHEE_LARGEUR_M,
        "longueur_totale_tranchees_m": round(longueur_totale_m, 1),
        "nb_tranchees": nb_tranchees,
        "longueur_max_tranchee_m": TRANCHEE_LONGUEUR_MAX_M,
        "longueur_moyenne_tranchee_m": round(longueur_moy_m, 1),
        "unites": {"debit_l_j": "L/j", "charge_admise_l_m2_j": "L/m2/j", "surface_fond_m2": "m2",
                   "longueur_totale_tranchees_m": "m", "longueur_moyenne_tranchee_m": "m",
                   "permeabilite_k_mm_h": "mm/h"},
        "sources": SOURCES[:1] + [SOURCES[3]],
    }


def dimensionner_filtre_sable(eh: int, draine: bool = True) -> Dict[str, Any]:
    """
    Filtre à sable vertical : surface = 5 m2/EH (min 20 m2), couche de sable lavé de 0,70 m.
    Drainé (K < 10 mm/h, rejet vers exutoire) ou non drainé (10 ≤ K < 50 mm/h).
    """
    eh = _verifier_eh(eh)
    surface_m2 = max(FILTRE_SABLE_M2_MIN, FILTRE_SABLE_M2_PAR_EH * eh)
    volume_sable_m3 = surface_m2 * FILTRE_SABLE_EPAISSEUR_M
    return {
        "ouvrage": "filtre à sable vertical " + ("drainé" if draine else "non drainé"),
        "eh": eh,
        "draine": bool(draine),
        "surface_m2": round(surface_m2, 2),
        "epaisseur_sable_m": FILTRE_SABLE_EPAISSEUR_M,
        "volume_sable_m3": round(volume_sable_m3, 2),
        "k_recommandee_mm_h": "< 10" if draine else "10 à 50",
        "unites": {"surface_m2": "m2", "epaisseur_sable_m": "m", "volume_sable_m3": "m3"},
        "sources": SOURCES[:1],
    }


def dimensionner_tertre(eh: int) -> Dict[str, Any]:
    """
    Tertre d'infiltration : surface au sommet = 5 m2/EH (min 20 m2), hauteur ≥ 1 m,
    talus indicatif 1H/1V ; surface à la base pour un tertre carré.
    """
    eh = _verifier_eh(eh)
    surface_sommet_m2 = max(FILTRE_SABLE_M2_MIN, FILTRE_SABLE_M2_PAR_EH * eh)
    cote_sommet_m = math.sqrt(surface_sommet_m2)
    cote_base_m = cote_sommet_m + 2.0 * TERTRE_HAUTEUR_M * TERTRE_PENTE_TALUS
    return {
        "ouvrage": "tertre d'infiltration",
        "eh": eh,
        "surface_sommet_m2": round(surface_sommet_m2, 2),
        "hauteur_m": TERTRE_HAUTEUR_M,
        "pente_talus_h_v": TERTRE_PENTE_TALUS,
        "cote_sommet_m": round(cote_sommet_m, 2),
        "surface_base_m2": round(cote_base_m ** 2, 2),
        "unites": {"surface_sommet_m2": "m2", "hauteur_m": "m", "surface_base_m2": "m2",
                   "cote_sommet_m": "m"},
        "sources": SOURCES[:1],
    }


def dimensionner_micro_station(eh: int) -> Dict[str, Any]:
    """Micro-station agréée : volume indicatif (3 m3 pour 5 EH + 0,6 m3/EH au-delà), agrément requis."""
    eh = _verifier_eh(eh)
    volume_m3 = MICRO_STATION_VOLUME_BASE_M3 + max(0, eh - FOSSE_EH_SEUIL) * MICRO_STATION_VOLUME_PAR_EH_M3
    return {
        "ouvrage": "micro-station d'épuration (culture libre ou fixée)",
        "eh": eh,
        "volume_indicatif_m3": round(volume_m3, 3),
        "agrement_ministeriel_requis": True,
        "avertissement": "volume indicatif — le dimensionnement définitif est celui du constructeur "
                          "du modèle agréé (arrêté du 7 septembre 2009 modifié)",
        "unites": {"volume_indicatif_m3": "m3"},
        "sources": SOURCES[:1],
    }


def dimensionner_filtre_plante(eh: int, filiere: str = FILIERE_FILTRE_PLANTE_VERTICAL) -> Dict[str, Any]:
    """Filtre planté de végétaux (phytoépuration) : surface indicative selon le type (agrément requis)."""
    eh = _verifier_eh(eh)
    f = normaliser_filiere(filiere)
    if f not in FILTRE_PLANTE_M2_PAR_EH:
        raise AncError(f"pas de surface embarquée pour la filière {f!r} (filtre planté attendu)")
    m2_par_eh = FILTRE_PLANTE_M2_PAR_EH[f]
    surface_m2 = max(FILTRE_PLANTE_M2_MIN, m2_par_eh * eh)
    return {
        "ouvrage": FILIERS[f]["libelle"],
        "eh": eh,
        "surface_m2": round(surface_m2, 2),
        "m2_par_eh": m2_par_eh,
        "agrement_ministeriel_requis": True,
        "avertissement": "surface indicative — le dimensionnement définitif est celui du procédé agréé",
        "unites": {"surface_m2": "m2", "m2_par_eh": "m2/EH"},
        "sources": SOURCES[:1],
    }


def dimensionner_traitement(filiere: str, eh: int, k_mm_h: Optional[float] = None,
                            debit_eh_l_j: float = DEBIT_EH_L_J) -> Dict[str, Any]:
    """Dimensionne l'ouvrage de traitement (aval de la fosse) d'une filière ANC ≤ 20 EH."""
    eh = _verifier_eh(eh)
    f = normaliser_filiere(filiere)
    if f == FILIERE_FOSSE_EPANDAGE:
        if k_mm_h is None:
            raise AncError("perméabilité K (mm/h, méthode Porchet) requise pour un épandage")
        return dimensionner_epandage(eh, k_mm_h, debit_eh_l_j=debit_eh_l_j)
    if f == FILIERE_FOSSE_FILTRE_SABLE_DRAINE:
        return dimensionner_filtre_sable(eh, draine=True)
    if f == FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE:
        return dimensionner_filtre_sable(eh, draine=False)
    if f == FILIERE_FOSSE_TERTRE:
        return dimensionner_tertre(eh)
    if f == FILIERE_MICRO_STATION:
        return dimensionner_micro_station(eh)
    if f in (FILIERE_FILTRE_PLANTE_VERTICAL, FILIERE_FILTRE_PLANTE_HORIZONTAL):
        return dimensionner_filtre_plante(eh, f)
    raise AncError(f"filière non traitée : {f!r}")


def dimensionner_anc(eh: int, filiere: str, k_mm_h: Optional[float] = None,
                     debit_eh_l_j: float = DEBIT_EH_L_J) -> Dict[str, Any]:
    """
    Dimensionnement complet d'une installation ANC ≤ 20 EH : prétraitement (fosse toutes
    eaux, sauf micro-station qui l'intègre) + ouvrage de traitement de la filière choisie.
    """
    eh = _verifier_eh(eh)
    f = normaliser_filiere(filiere)
    info = FILIERS[f]
    resultat: Dict[str, Any] = {
        "filiere": f,
        "filiere_libelle": info["libelle"],
        "eh": eh,
        "agrement_ministeriel_requis": info["agrement_requis"],
        "avertissements": [],
        "unites": {},
        "sources": list(SOURCES),
    }
    if info["agrement_requis"]:
        resultat["avertissements"].append(
            "Dispositif soumis à agrément ministériel (arrêté du 7 septembre 2009 modifié) : "
            "vérifier l'agrément du modèle retenu et son domaine d'emploi (EH, rejet).")
    resultat["avertissements"].append(
        "Dimensionnement préliminaire (confiance 3) : valider par le bureau d'études et le SPANC "
        "selon l'arrêté du 7 septembre 2009 modifié et le guide technique ANC en vigueur.")
    if f == FILIERE_MICRO_STATION:
        resultat["micro_station"] = dimensionner_micro_station(eh)
    else:
        resultat["fosse_toutes_eaux"] = dimensionner_fosse(eh)
        resultat["traitement"] = dimensionner_traitement(f, eh, k_mm_h=k_mm_h, debit_eh_l_j=debit_eh_l_j)
    resultat["unites"] = {
        "eh": "EH",
        "fosse_toutes_eaux.volume_utile_m3": "m3",
        "traitement.surface_m2": "m2",
        "traitement.volume_indicatif_m3": "m3",
        "traitement.permeabilite_k_mm_h": "mm/h",
    }
    return resultat


# ---------------------------------------------------------------------------
# Choix de filière selon le site
# ---------------------------------------------------------------------------

def choisir_filiere(eh: int, k_mm_h: Optional[float] = None, nappe_haute: bool = False,
                    pente_pct: float = 0.0, surface_disponible_m2: Optional[float] = None) -> Dict[str, Any]:
    """
    Choisit la filière ANC ≤ 20 EH la plus adaptée au site (perméabilité K en mm/h,
    nappe haute, pente, surface disponible) et liste les alternatives avec justifications.
    """
    eh = _verifier_eh(eh)
    if pente_pct < 0:
        raise AncError(f"pente négative : {pente_pct} %")
    recommandee: Optional[str] = None
    alternatives: List[str] = []
    justifications: List[str] = []

    if k_mm_h is not None and k_mm_h < 0:
        raise AncError(f"perméabilité K négative : {k_mm_h} mm/h")

    if k_mm_h is not None:
        if k_mm_h < 10.0:
            recommandee = FILIERE_FOSSE_FILTRE_SABLE_DRAINE
            alternatives = [FILIERE_MICRO_STATION, FILIERE_FILTRE_PLANTE_VERTICAL]
            justifications.append(f"K = {k_mm_h} mm/h < 10 mm/h : sol imperméable, filtre à sable vertical drainé (rejet vers exutoire).")
        elif k_mm_h < 50.0:
            if nappe_haute:
                recommandee = FILIERE_FOSSE_TERTRE
                alternatives = [FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE, FILIERE_MICRO_STATION]
                justifications.append(f"K = {k_mm_h} mm/h (10-50) avec nappe haute : tertre d'infiltration surélevé.")
            else:
                recommandee = FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE
                alternatives = [FILIERE_FOSSE_TERTRE, FILIERE_MICRO_STATION]
                justifications.append(f"K = {k_mm_h} mm/h (10-50) : filtre à sable vertical non drainé (5 m2/EH).")
        elif k_mm_h < 200.0:
            recommandee = FILIERE_FOSSE_EPANDAGE
            alternatives = [FILIERE_FOSSE_TERTRE, FILIERE_MICRO_STATION]
            justifications.append(f"K = {k_mm_h} mm/h (50-200) : tranchées d'épandage à faible profondeur en sol en place.")
        elif k_mm_h < K_EPANDAGE_MAX_MM_H:
            recommandee = FILIERE_FOSSE_EPANDAGE
            alternatives = [FILIERE_MICRO_STATION, FILIERE_FILTRE_PLANTE_VERTICAL]
            justifications.append(f"K = {k_mm_h} mm/h (200-500) : lit d'épandage à faible profondeur (charge 50 L/m2/j).")
        else:
            recommandee = FILIERE_MICRO_STATION
            alternatives = [FILIERE_FILTRE_PLANTE_VERTICAL]
            justifications.append(f"K = {k_mm_h} mm/h >= 500 mm/h : sol très perméable, épandage déconseillé (risque nappe) ; filière compacte.")
    else:
        recommandee = FILIERE_FOSSE_EPANDAGE
        alternatives = [FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE, FILIERE_FOSSE_TERTRE,
                        FILIERE_MICRO_STATION, FILIERE_FILTRE_PLANTE_VERTICAL]
        justifications.append("Perméabilité K non renseignée : filière traditionnelle par défaut (fosse + épandage) si le sol le permet (K 50-500 mm/h).")

    if pente_pct > 15.0 and recommandee in (FILIERE_FOSSE_EPANDAGE,):
        recommandee = FILIERE_FOSSE_TERTRE
        alternatives = list(dict.fromkeys(
            [FILIERE_MICRO_STATION, FILIERE_FILTRE_PLANTE_VERTICAL] + alternatives))
        alternatives = [a for a in alternatives if a != FILIERE_FOSSE_TERTRE]
        justifications.append(f"Pente {pente_pct} % > 15 % : épandage en sol en place déconseillé, tertre ou filière compacte.")

    # Vérification d'emprise si surface disponible renseignée
    emprise_m2: Optional[float] = None
    if recommandee is not None and surface_disponible_m2 is not None:
        if surface_disponible_m2 < 0:
            raise AncError(f"surface disponible négative : {surface_disponible_m2} m2")
        try:
            if recommandee == FILIERE_FOSSE_EPANDAGE and k_mm_h is not None:
                emprise_m2 = dimensionner_epandage(eh, k_mm_h)["surface_fond_m2"]
            elif recommandee in (FILIERE_FOSSE_FILTRE_SABLE_DRAINE, FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE, FILIERE_FOSSE_TERTRE):
                emprise_m2 = max(FILTRE_SABLE_M2_MIN, FILTRE_SABLE_M2_PAR_EH * eh)
            elif recommandee == FILIERE_MICRO_STATION:
                emprise_m2 = 10.0  # ordre de grandeur d'une micro-station compacte
            elif recommandee in FILTRE_PLANTE_M2_PAR_EH:
                emprise_m2 = max(FILTRE_PLANTE_M2_MIN, FILTRE_PLANTE_M2_PAR_EH[recommandee] * eh)
        except AncError:
            emprise_m2 = None
        if emprise_m2 is not None and emprise_m2 > surface_disponible_m2:
            justifications.append(
                f"Emprise nécessaire ~{round(emprise_m2, 1)} m2 > surface disponible {surface_disponible_m2} m2 : "
                "envisager une filière compacte (micro-station agréée).")
            if FILIERE_MICRO_STATION in alternatives:
                alternatives.remove(FILIERE_MICRO_STATION)
            alternatives.insert(0, FILIERE_MICRO_STATION)

    return {
        "eh": eh,
        "k_mm_h": k_mm_h,
        "nappe_haute": bool(nappe_haute),
        "pente_pct": pente_pct,
        "filiere_recommandee": recommandee,
        "filiere_recommandee_libelle": FILIERS[recommandee]["libelle"] if recommandee else None,
        "agrement_requis": FILIERS[recommandee]["agrement_requis"] if recommandee else None,
        "alternatives": alternatives,
        "emprise_indicative_m2": round(emprise_m2, 2) if emprise_m2 is not None else None,
        "justifications": justifications,
        "avertissements": [
            "Choix préliminaire (confiance 3) fondé sur la perméabilité mesurée (méthode Porchet) : "
            "l'étude de sol et le choix définitif de la filière sont validés par le bureau d'études / le SPANC.",
            "Toute filière autre que fosse + épandage/filtre à sable/tertre (micro-station, filtre planté) "
            "doit disposer d'un agrément ministériel (arrêté du 7 septembre 2009 modifié).",
        ],
        "unites": {"eh": "EH", "k_mm_h": "mm/h", "pente_pct": "%", "emprise_indicative_m2": "m2",
                   "surface_disponible_m2": "m2"},
        "sources": list(SOURCES),
    }


# ---------------------------------------------------------------------------
# SPANC : contrôles, vidange, diagnostic vente
# ---------------------------------------------------------------------------

def vidange_fosse(hauteur_boue_m: float, hauteur_utile_m: float) -> Dict[str, Any]:
    """
    Seuil de vidange d'une fosse toutes eaux : boues ≥ 50 % du volume utile
    (arrêté du 7 septembre 2009 modifié) — vidange par un vidangeur agréé, avec
    bordereau de suivi des déchets (BSD).
    """
    if hauteur_utile_m <= 0:
        raise AncError(f"hauteur utile invalide : {hauteur_utile_m} m (strictement positive requise)")
    if hauteur_boue_m < 0:
        raise AncError(f"hauteur de boues négative : {hauteur_boue_m} m")
    ratio_pct = 100.0 * hauteur_boue_m / hauteur_utile_m
    return {
        "hauteur_boue_m": hauteur_boue_m,
        "hauteur_utile_m": hauteur_utile_m,
        "niveau_boue_pct_volume_utile": round(ratio_pct, 1),
        "seuil_vidange_pct": VIDANGE_SEUIL_PCT,
        "vidange_requise": ratio_pct >= VIDANGE_SEUIL_PCT,
        "prestataire": "vidangeur agréé par le département, traçabilité par bordereau de suivi des déchets (BSD)",
        "unites": {"hauteur_boue_m": "m", "hauteur_utile_m": "m", "niveau_boue_pct_volume_utile": "%"},
        "sources": SOURCES[:1],
    }


def prochaine_echeance_controle(date_dernier_controle: str,
                                periodicite_max_ans: int = CONTROLE_PERIODICITE_MAX_ANS) -> Dict[str, Any]:
    """Prochaine échéance de contrôle périodique SPANC = dernier contrôle + périodicité (max 10 ans)."""
    d = _parse_date(date_dernier_controle)
    if not 1 <= int(periodicite_max_ans) <= CONTROLE_PERIODICITE_MAX_ANS:
        raise AncError(
            f"périodicité {periodicite_max_ans} ans hors limite : le règlement de service ne peut "
            f"excéder {CONTROLE_PERIODICITE_MAX_ANS} ans (CGCT L.2224-8)")
    echeance = _ajoute_annees(d, int(periodicite_max_ans))
    return {
        "date_dernier_controle": d.isoformat(),
        "periodicite_ans": int(periodicite_max_ans),
        "periodicite_max_ans": CONTROLE_PERIODICITE_MAX_ANS,
        "prochaine_echeance": echeance.isoformat(),
        "unites": {"periodicite_ans": "ans"},
        "sources": [SOURCES[1]],
    }


def controle_spanc(eh: int, date_dernier_controle: str = "", age_installation_ans: int = 0,
                   vente_prevue: bool = False, niveau_boue_pct: Optional[float] = None,
                   travaux_prevus: bool = False,
                   periodicite_max_ans: int = CONTROLE_PERIODICITE_MAX_ANS) -> Dict[str, Any]:
    """
    Obligations et fréquences de contrôle SPANC d'une installation ANC ≤ 20 EH :
    - contrôle de conception/exécution avant tout travaux (avis SPANC sur permis de construire) ;
    - contrôle périodique de bon fonctionnement et d'entretien, périodicité ≤ 10 ans ;
    - diagnostic ANC obligatoire en cas de vente (validité 3 ans) ;
    - vidange de fosse si boues ≥ 50 % du volume utile ;
    - redevance de contrôle votée par la collectivité.
    """
    eh = _verifier_eh(eh)
    if age_installation_ans < 0:
        raise AncError(f"âge négatif : {age_installation_ans} ans")
    obligations: List[Dict[str, Any]] = []

    if travaux_prevus or age_installation_ans == 0:
        obligations.append({
            "controle": "conception et exécution (installation neuve ou réhabilitée)",
            "detail": "Avis du SPANC avant travaux (permis de construire / déclaration préalable) puis "
                      "contrôle de bonne exécution avant remblaiement — arrêté du 7 septembre 2009 modifié, "
                      "art. 3-4 ; CGCT L.2224-8 III.",
            "echeance": "avant travaux",
        })

    if date_dernier_controle:
        ech = prochaine_echeance_controle(date_dernier_controle, periodicite_max_ans)
        obligations.append({
            "controle": "périodique de bon fonctionnement et d'entretien",
            "detail": "Périodicité fixée par le règlement de service du SPANC, dans la limite de "
                      f"{CONTROLE_PERIODICITE_MAX_ANS} ans (CGCT L.2224-8 ; arrêté du 7 septembre 2009 modifié, art. 6).",
            "date_dernier_controle": ech["date_dernier_controle"],
            "prochaine_echeance": ech["prochaine_echeance"],
        })
    else:
        obligations.append({
            "controle": "périodique de bon fonctionnement et d'entretien",
            "detail": "Au plus tard 10 ans après la mise en service (ou le dernier contrôle) — "
                      "renseigner date_dernier_controle pour calculer l'échéance exacte.",
            "echeance": f"installation + {periodicite_max_ans} ans (max {CONTROLE_PERIODICITE_MAX_ANS} ans)",
        })

    if vente_prevue:
        obligations.append({
            "controle": "diagnostic de l'installation d'ANC (vente immobilière)",
            "detail": f"Document obligatoire annexé à l'acte de vente, datant de moins de "
                      f"{DIAGNOSTIC_VENTE_VALIDITE_ANS} ans (CCH art. L.271-4).",
            "validite_ans": DIAGNOSTIC_VENTE_VALIDITE_ANS,
        })

    if niveau_boue_pct is not None:
        if not 0.0 <= niveau_boue_pct <= 100.0:
            raise AncError(f"niveau de boues {niveau_boue_pct} % hors [0, 100]")
        obligations.append({
            "controle": "vidange de la fosse toutes eaux",
            "detail": "Vidange obligatoire lorsque les boues atteignent 50 % du volume utile "
                      "(arrêté du 7 septembre 2009 modifié) ; vidangeur agréé + BSD.",
            "niveau_boue_pct_volume_utile": niveau_boue_pct,
            "vidange_requise": niveau_boue_pct >= VIDANGE_SEUIL_PCT,
        })

    obligations.append({
        "controle": "redevance SPANC",
        "detail": "Redevance pour le contrôle des installations, votée par la collectivité "
                  "(CGCT L.2224-8) — montant fixé par délibération.",
    })

    return {
        "eh": eh,
        "age_installation_ans": age_installation_ans,
        "vente_prevue": bool(vente_prevue),
        "periodicite_max_ans": CONTROLE_PERIODICITE_MAX_ANS,
        "obligations": obligations,
        "avertissements": [
            "Fréquences indicatives (confiance 3) : la périodicité exacte est celle du règlement de "
            "service du SPANC compétent (≤ 10 ans) et les montants de redevance sont votés localement.",
        ],
        "unites": {"eh": "EH", "age_installation_ans": "ans", "periodicite_max_ans": "ans",
                   "niveau_boue_pct_volume_utile": "%"},
        "sources": list(SOURCES),
    }
