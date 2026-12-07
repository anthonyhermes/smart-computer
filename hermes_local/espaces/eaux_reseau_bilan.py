"""Bilan eau de réseau & détection de fuites (chantier C29, lot 9x) — 100 % local, stdlib.

Calculs déterministes du « smart water » côté réseau de distribution :
- bilan eau IWA (VMD, VCA, VNC, pertes réelles, rendement réseau) ;
- indicateurs de pertes ILP (indice linéaire de pertes) et ILV (indice linéaire
  des volumes non comptés) en m³/j/km, avec classes embarquées ;
- sectorisation en DMA (District Metered Areas) : indicateurs par secteur,
  cohérence de la somme des secteurs vs le global, règle de Pareto (80 % des
  pertes) ;
- hiérarchisation des secteurs fuyards par consommation nocturne minimale
  (CNM / minimum night flow) : fuites estimées m³/j et m³/j/km, part de la
  nuit, score de priorité et action suggérée.

Aucune dépendance lourde (pas de WNTR/EPANET ici : la modélisation hydraulique
avancée relève du chantier C28, en import différé). Tableaux de seuils embarqués,
sourcés et indicatifs. Niveaux de confiance 1-3 (voir core.fiche.NIVEAUX_CONFIANCE).

Compatibilité : Python 3.12+
"""

import json
from typing import Any, Dict, List, Union

from hermes_local.espaces.eaux import EauxError


class EauxReseauBilanError(EauxError):
    """Erreur de calcul de bilan de réseau / détection de fuites (paramètres invalides...)."""


# ---------------------------------------------------------------------------
# Tables embarquées (source + révision)
# ---------------------------------------------------------------------------

SOURCE_SEUILS = (
    "Circulaire n° 12/DE du 28/04/2008 (indicateurs de performance des réseaux "
    "d'eau potable) — seuils usuels indicatifs, à confronter à l'arrêté local / "
    "au contrat de délégation"
)
SOURCE_BILAN = (
    "Bilan eau IWA (International Water Association) : VMD = volume mis en "
    "distribution, VCA = volume consommé autorisé, VNC = VMD − VCA, "
    "pertes réelles = VNC − pertes apparentes"
)
SOURCE_CNM = (
    "Méthode du débit de nuit minimal (CNM / minimum night flow, IWA Water Loss "
    "Specialist Group) : fuites = (CNM − consommation légitime de nuit) × 24 h — "
    "corrélation empirique NON calée sur site"
)

# Seuils ILP (m³/j/km) : liste de (borne_supérieure_exclue, classe).
SEUILS_ILP_M3_J_KM: List[tuple] = [
    (1.5, "bon"),
    (4.0, "moyen"),
    (10.0, "mauvais"),
]
CLASSE_ILP_DEFAUT = "tres_mauvais"

# Seuils ILV (m³/j/km) selon le type de réseau (urbain = seuils plus hauts).
SEUILS_ILV_M3_J_KM: Dict[str, List[tuple]] = {
    "rural": [(1.5, "bon"), (4.0, "moyen"), (10.0, "mauvais")],
    "urbain": [(3.0, "bon"), (7.0, "moyen"), (15.0, "mauvais")],
}
CLASSE_ILV_DEFAUT = "tres_mauvais"

TYPES_RESEAU = ("urbain", "rural")

# Hypothèse standard de consommation légitime de nuit (% de la consommation
# journalière moyenne) — à caler sur site (niveau 3).
CONSO_NUIT_LEGITIME_PCT_DEFAUT = 5.0

# Seuil de part de la consommation nocturne attribuable aux fuites au-delà duquel
# un secteur est déclaré « fuyard » (pratique IWA — indicatif).
SEUIL_PART_NUIT_FUYARD_PCT = 20.0

# Seuil ILP (m³/j/km) au-delà duquel une recherche de fuites active est suggérée.
SEUIL_ILP_RECHERCHE_ACTIVE = 4.0


def _classe_seuils(valeur: float, seuils: List[tuple], classe_defaut: str) -> str:
    """Classe d'une valeur selon une liste de (borne_sup_exclue, classe)."""
    for borne, classe in seuils:
        if valeur < borne:
            return classe
    return classe_defaut


def classe_ilp(ilp_m3_j_km: float) -> str:
    """Classe ILP (m³/j/km) : bon < 1,5 ; moyen < 4 ; mauvais < 10 ; sinon très mauvais."""
    if ilp_m3_j_km < 0:
        raise EauxReseauBilanError("ILP négatif impossible")
    return _classe_seuils(ilp_m3_j_km, SEUILS_ILP_M3_J_KM, CLASSE_ILP_DEFAUT)


def classe_ilv(ilv_m3_j_km: float, type_reseau: str = "urbain") -> str:
    """Classe ILV (m³/j/km) selon le type de réseau (urbain/rural)."""
    t = (type_reseau or "urbain").strip().lower()
    if t not in TYPES_RESEAU:
        raise EauxReseauBilanError(f"type_reseau inconnu : {type_reseau} (attendu {'/'.join(TYPES_RESEAU)})")
    if ilv_m3_j_km < 0:
        raise EauxReseauBilanError("ILV négatif impossible")
    return _classe_seuils(ilv_m3_j_km, SEUILS_ILV_M3_J_KM[t], CLASSE_ILV_DEFAUT)


def _check_type_reseau(type_reseau: str) -> str:
    t = (type_reseau or "urbain").strip().lower()
    if t not in TYPES_RESEAU:
        raise EauxReseauBilanError(f"type_reseau inconnu : {type_reseau} (attendu {'/'.join(TYPES_RESEAU)})")
    return t


# ---------------------------------------------------------------------------
# Bilan global du réseau + ILP/ILV
# ---------------------------------------------------------------------------

def bilan_reseau(volume_mis_en_distribution_m3: float,
                 volume_consomme_autorise_m3: float,
                 periode_jours: float = 365.0,
                 pertes_apparentes_m3: float = 0.0,
                 longueur_reseau_km: float = 0.0,
                 type_reseau: str = "urbain",
                 rendement_cible_pct: float = 80.0) -> Dict[str, Any]:
    """Bilan eau IWA d'un réseau sur une période (niveau 1 si données complètes).

    volume_mis_en_distribution_m3 : VMD (production + achats − ventes en gros), m³ sur la période.
    volume_consomme_autorise_m3    : VCA (consommations facturées + volumes de service), m³ sur la période.
    pertes_apparentes_m3           : détournements + erreurs de comptage, m³ sur la période (>= 0).
    longueur_reseau_km             : longueur du réseau HORS branchements, km (> 0 pour ILP/ILV).
    type_reseau                   : "urbain" ou "rural" (classes ILV).
    rendement_cible_pct            : objectif de rendement (%) fixé par l'autorité organisatrice.

    Renvoie VNC, pertes réelles, rendement (%), ILP et ILV (m³/j/km) avec classes.
    """
    t = _check_type_reseau(type_reseau)
    if volume_mis_en_distribution_m3 <= 0:
        raise EauxReseauBilanError("volume_mis_en_distribution_m3 doit être > 0")
    if volume_consomme_autorise_m3 < 0:
        raise EauxReseauBilanError("volume_consomme_autorise_m3 doit être >= 0")
    if volume_consomme_autorise_m3 > volume_mis_en_distribution_m3:
        raise EauxReseauBilanError("VCA > VMD : incohérent (VCA inclus dans VMD)")
    if periode_jours <= 0:
        raise EauxReseauBilanError("periode_jours doit être > 0")
    if pertes_apparentes_m3 < 0:
        raise EauxReseauBilanError("pertes_apparentes_m3 doit être >= 0")
    if longueur_reseau_km <= 0:
        raise EauxReseauBilanError("longueur_reseau_km doit être > 0 (ILP/ILV en m³/j/km)")

    vnc_m3 = volume_mis_en_distribution_m3 - volume_consomme_autorise_m3
    if pertes_apparentes_m3 > vnc_m3:
        raise EauxReseauBilanError("pertes_apparentes > VNC : incohérent (les pertes réelles seraient négatives)")
    pertes_reelles_m3 = vnc_m3 - pertes_apparentes_m3

    rendement_pct = 100.0 * volume_consomme_autorise_m3 / volume_mis_en_distribution_m3
    ilp = pertes_reelles_m3 / (periode_jours * longueur_reseau_km)
    ilv = vnc_m3 / (periode_jours * longueur_reseau_km)

    return {
        "periode_jours": periode_jours,
        "type_reseau": t,
        "volume_mis_en_distribution_m3": volume_mis_en_distribution_m3,
        "volume_mis_en_distribution_m3_j": round(volume_mis_en_distribution_m3 / periode_jours, 4),
        "volume_consomme_autorise_m3": volume_consomme_autorise_m3,
        "volume_consomme_autorise_m3_j": round(volume_consomme_autorise_m3 / periode_jours, 4),
        "volume_non_compté_m3": vnc_m3,
        "volume_non_compté_m3_j": round(vnc_m3 / periode_jours, 4),
        "pertes_apparentes_m3": pertes_apparentes_m3,
        "pertes_reelles_m3": pertes_reelles_m3,
        "pertes_reelles_m3_j": round(pertes_reelles_m3 / periode_jours, 4),
        "rendement_pct": round(rendement_pct, 4),
        "rendement_cible_pct": rendement_cible_pct,
        "ecart_rendement_cible_pct": round(rendement_pct - rendement_cible_pct, 4),
        "longueur_reseau_km": longueur_reseau_km,
        "ilp_m3_j_km": round(ilp, 6),
        "classe_ilp": classe_ilp(ilp),
        "ilv_m3_j_km": round(ilv, 6),
        "classe_ilv": classe_ilv(ilv, t),
        "unites": {"volumes": "m3 (période) et m3/j", "rendement": "%",
                   "ilp_ilv": "m3/j/km", "longueur": "km (hors branchements)"},
        "sources": [SOURCE_BILAN, SOURCE_SEUILS],
    }


def ilp_ilv(pertes_m3: float,
            volume_non_compté_m3: float,
            longueur_km: float,
            periode_jours: float = 365.0,
            type_reseau: str = "urbain") -> Dict[str, Any]:
    """ILP et ILV (m³/j/km) à partir des volumes annuels (niveau 1, tables embarquées).

    ILP = pertes réelles / (période × longueur hors branchements) ; ILV = VNC / (période × longueur).
    """
    t = _check_type_reseau(type_reseau)
    if pertes_m3 < 0 or volume_non_compté_m3 < 0:
        raise EauxReseauBilanError("pertes_m3 et volume_non_compté_m3 doivent être >= 0")
    if pertes_m3 > volume_non_compté_m3:
        raise EauxReseauBilanError("pertes > VNC : incohérent (pertes réelles ⊂ VNC)")
    if longueur_km <= 0 or periode_jours <= 0:
        raise EauxReseauBilanError("longueur_km et periode_jours doivent être > 0")

    ilp = pertes_m3 / (periode_jours * longueur_km)
    ilv = volume_non_compté_m3 / (periode_jours * longueur_km)
    return {
        "periode_jours": periode_jours,
        "type_reseau": t,
        "pertes_m3": pertes_m3,
        "volume_non_compté_m3": volume_non_compté_m3,
        "longueur_km": longueur_km,
        "ilp_m3_j_km": round(ilp, 6),
        "classe_ilp": classe_ilp(ilp),
        "ilv_m3_j_km": round(ilv, 6),
        "classe_ilv": classe_ilv(ilv, t),
        "seuils_ilp_m3_j_km": [{"<": b, "classe": c} for b, c in SEUILS_ILP_M3_J_KM] + [{">=": SEUILS_ILP_M3_J_KM[-1][0], "classe": CLASSE_ILP_DEFAUT}],
        "seuils_ilv_m3_j_km": [{"<": b, "classe": c} for b, c in SEUILS_ILV_M3_J_KM[t]] + [{">=": SEUILS_ILV_M3_J_KM[t][-1][0], "classe": CLASSE_ILV_DEFAUT}],
        "unites": {"ilp_ilv": "m3/j/km", "longueur": "km (hors branchements)", "volumes": "m3 (période)"},
        "sources": [SOURCE_BILAN, SOURCE_SEUILS],
    }


# ---------------------------------------------------------------------------
# Sectorisation DMA
# ---------------------------------------------------------------------------

def parse_secteurs(secteurs: Union[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """Normalise une liste de secteurs DMA (JSON str ou liste de dicts).

    Chaque secteur : {"nom": str, "volume_entree_m3_j": float, "volume_consomme_autorise_m3_j": float (opt),
    "pertes_apparentes_m3_j": float (opt), "longueur_km": float (opt, > 0 si fournie),
    "debit_nuit_mini_m3_h": float (opt), "conso_nuit_legitime_m3_h": float (opt),
    "branchements": int (opt)}.
    """
    if isinstance(secteurs, str):
        try:
            secteurs = json.loads(secteurs)
        except json.JSONDecodeError as e:
            raise EauxReseauBilanError(f"secteurs : JSON invalide — {e}") from e
    if not isinstance(secteurs, list) or not secteurs:
        raise EauxReseauBilanError("secteurs : liste non vide requise (dicts ou JSON)")
    out: List[Dict[str, Any]] = []
    for i, s in enumerate(secteurs):
        if not isinstance(s, dict):
            raise EauxReseauBilanError(f"secteur #{i} : dict attendu, reçu {type(s).__name__}")
        nom = str(s.get("nom", f"secteur_{i + 1}"))
        ve = float(s.get("volume_entree_m3_j", 0.0))
        if ve <= 0:
            raise EauxReseauBilanError(f"secteur '{nom}' : volume_entree_m3_j doit être > 0")
        vca = s.get("volume_consomme_autorise_m3_j")
        vca = float(vca) if vca is not None else None
        if vca is not None and (vca < 0 or vca > ve):
            raise EauxReseauBilanError(f"secteur '{nom}' : VCA doit être dans [0, volume_entree_m3_j]")
        pa = float(s.get("pertes_apparentes_m3_j", 0.0))
        if pa < 0 or pa > ve - (vca or 0.0):
            raise EauxReseauBilanError(f"secteur '{nom}' : pertes_apparentes_m3_j incohérentes (>= 0 et <= VNC)")
        lk = float(s.get("longueur_km", 0.0))
        if lk < 0:
            raise EauxReseauBilanError(f"secteur '{nom}' : longueur_km doit être >= 0")
        dn = s.get("debit_nuit_mini_m3_h")
        dn = float(dn) if dn is not None else None
        if dn is not None and dn < 0:
            raise EauxReseauBilanError(f"secteur '{nom}' : debit_nuit_mini_m3_h doit être >= 0")
        cnl = s.get("conso_nuit_legitime_m3_h")
        cnl = float(cnl) if cnl is not None else None
        if cnl is not None and cnl < 0:
            raise EauxReseauBilanError(f"secteur '{nom}' : conso_nuit_legitime_m3_h doit être >= 0")
        br = s.get("branchements")
        out.append({
            "nom": nom,
            "volume_entree_m3_j": ve,
            "volume_consomme_autorise_m3_j": vca,
            "pertes_apparentes_m3_j": pa,
            "longueur_km": lk,
            "debit_nuit_mini_m3_h": dn,
            "conso_nuit_legitime_m3_h": cnl,
            "branchements": int(br) if br is not None else None,
        })
    return out


def secteur_indicateurs(s: Dict[str, Any], periode_jours: float = 365.0,
                        type_reseau: str = "urbain") -> Dict[str, Any]:
    """Indicateurs d'un secteur DMA (rendement, VNC, pertes, ILP, ILV, classes)."""
    t = _check_type_reseau(type_reseau)
    ve = s["volume_entree_m3_j"]
    vca = s["volume_consomme_autorise_m3_j"]
    vnc = ve - (vca or 0.0)
    pertes = vnc - s["pertes_apparentes_m3_j"]
    res: Dict[str, Any] = {
        "nom": s["nom"],
        "volume_entree_m3_j": ve,
        "volume_non_compté_m3_j": round(vnc, 4),
        "pertes_reelles_m3_j": round(pertes, 4),
        "longueur_km": s["longueur_km"],
        "branchements": s["branchements"],
    }
    if vca is not None:
        res["volume_consomme_autorise_m3_j"] = vca
        res["rendement_pct"] = round(100.0 * vca / ve, 4)
    if s["longueur_km"] > 0:
        ilp = pertes / s["longueur_km"]
        ilv = vnc / s["longueur_km"]
        res["ilp_m3_j_km"] = round(ilp, 6)
        res["classe_ilp"] = classe_ilp(ilp)
        res["ilv_m3_j_km"] = round(ilv, 6)
        res["classe_ilv"] = classe_ilv(ilv, t)
    if s["debit_nuit_mini_m3_h"] is not None:
        res["debit_nuit_mini_m3_h"] = s["debit_nuit_mini_m3_h"]
    return res


def sectorisation_dma(secteurs: Union[str, List[Dict[str, Any]]],
                      volume_total_m3_j: float = 0.0,
                      periode_jours: float = 365.0,
                      type_reseau: str = "urbain") -> Dict[str, Any]:
    """Sectorisation DMA : indicateurs par secteur + cohérence vs global + Pareto 80 % (niveau 2).

    secteurs : liste (ou JSON) de dicts (voir parse_secteurs).
    volume_total_m3_j : débit d'entrée global du réseau (m³/j) pour contrôle de cohérence
                       (somme des entrées des secteurs) ; 0 = pas de contrôle.
    """
    t = _check_type_reseau(type_reseau)
    if periode_jours <= 0:
        raise EauxReseauBilanError("periode_jours doit être > 0")
    if volume_total_m3_j < 0:
        raise EauxReseauBilanError("volume_total_m3_j doit être >= 0")
    secs = parse_secteurs(secteurs)

    indicateurs = [secteur_indicateurs(s, periode_jours=periode_jours, type_reseau=t) for s in secs]
    total_pertes = sum(i["pertes_reelles_m3_j"] for i in indicateurs)
    for i in indicateurs:
        i["part_pertes_pct"] = round(100.0 * i["pertes_reelles_m3_j"] / total_pertes, 4) if total_pertes > 0 else 0.0

    # Pareto : secteurs cumulant 80 % des pertes (triés par pertes décroissantes)
    tries = sorted(indicateurs, key=lambda i: -i["pertes_reelles_m3_j"])
    cumul = 0.0
    pareto: List[str] = []
    for i in tries:
        if total_pertes > 0 and cumul >= 80.0:
            break
        pareto.append(i["nom"])
        cumul += i["part_pertes_pct"]

    # Cohérence somme des entrées vs global
    somme_entrees = sum(i["volume_entree_m3_j"] for i in indicateurs)
    coherence: Dict[str, Any] = {"somme_volume_entree_m3_j": round(somme_entrees, 4)}
    warnings: List[str] = []
    if volume_total_m3_j > 0:
        ecart = 100.0 * (somme_entrees - volume_total_m3_j) / volume_total_m3_j
        coherence["volume_total_m3_j"] = volume_total_m3_j
        coherence["ecart_pct"] = round(ecart, 4)
        if abs(ecart) > 2.0:
            warnings.append(
                f"somme des entrées des secteurs ({somme_entrees:.4f} m3/j) incohérente avec le "
                f"volume total ({volume_total_m3_j} m3/j) : écart {ecart:.2f} % > 2 % — vérifier les compteurs de sectorisation"
            )

    vca_tot = sum(i.get("volume_consomme_autorise_m3_j") or 0.0 for i in indicateurs)
    rendement_global = round(100.0 * vca_tot / somme_entrees, 4) if somme_entrees > 0 else None

    return {
        "nb_secteurs": len(indicateurs),
        "type_reseau": t,
        "periode_jours": periode_jours,
        "secteurs": indicateurs,
        "total_pertes_reelles_m3_j": round(total_pertes, 4),
        "rendement_global_pct": rendement_global,
        "secteurs_pareto_80_pct": pareto,
        "coherence": coherence,
        "warnings": warnings,
        "unites": {"volumes": "m3/j", "ilp_ilv": "m3/j/km", "rendement": "%", "longueur": "km"},
        "sources": [SOURCE_BILAN, SOURCE_SEUILS],
    }


# ---------------------------------------------------------------------------
# Hiérarchisation des secteurs fuyards (consommation nocturne minimale)
# ---------------------------------------------------------------------------

def fuites_priorisation(secteurs: Union[str, List[Dict[str, Any]]],
                         conso_nuit_legitime_pct: float = CONSO_NUIT_LEGITIME_PCT_DEFAUT,
                         seuil_part_nuit_pct: float = SEUIL_PART_NUIT_FUYARD_PCT,
                         periode_jours: float = 365.0,
                         type_reseau: str = "urbain") -> Dict[str, Any]:
    """Hiérarchise les secteurs fuyards à partir de la conso de nuit minimale (niveau 3).

    Pour chaque secteur avec debit_nuit_mini_m3_h (CNM, m³/h moyen sur la fenêtre de nuit) :
    - conso légitime de nuit = conso_nuit_legitime_m3_h explicite, sinon
      conso_nuit_legitime_pct (%) × (volume_entree_m3_j / 24) ;
    - fuites_m3_h = max(0, CNM − conso légitime de nuit) ; fuites_m3_j = fuites_m3_h × 24 ;
    - pertes_m3_j_km = fuites_m3_j / longueur_km (ILP du secteur) ;
    - part_nuit_fuites_pct = 100 × fuites_m3_h / CNM ;
    - score_priorite = fuites_m3_j × (1 + part_nuit_fuites_pct / 100) ;
    - action : "recherche_active" (ILP >= 4 ou part >= seuil), "surveillance", sinon "pas_action".

    Classement par score_priorite décroissant. Estimation NON calée sur site (niveau 3).
    """
    t = _check_type_reseau(type_reseau)
    if periode_jours <= 0:
        raise EauxReseauBilanError("periode_jours doit être > 0")
    if not 0.0 <= conso_nuit_legitime_pct <= 100.0:
        raise EauxReseauBilanError("conso_nuit_legitime_pct doit être dans [0, 100]")
    if not 0.0 <= seuil_part_nuit_pct <= 100.0:
        raise EauxReseauBilanError("seuil_part_nuit_pct doit être dans [0, 100]")
    secs = parse_secteurs(secteurs)

    lignes: List[Dict[str, Any]] = []
    for s in secs:
        if s["debit_nuit_mini_m3_h"] is None:
            continue
        cnm = s["debit_nuit_mini_m3_h"]
        q_jour_m3_h = s["volume_entree_m3_j"] / 24.0
        if s["conso_nuit_legitime_m3_h"] is not None:
            q_leg = s["conso_nuit_legitime_m3_h"]
            mode = "explicite"
        else:
            q_leg = conso_nuit_legitime_pct / 100.0 * q_jour_m3_h
            mode = f"hypothèse {conso_nuit_legitime_pct} % de la conso journalière moyenne"
        fuites_h = max(0.0, cnm - q_leg)
        fuites_j = fuites_h * 24.0
        part_nuit = 100.0 * fuites_h / cnm if cnm > 0 else 0.0
        ilp = fuites_j / s["longueur_km"] if s["longueur_km"] > 0 else None
        score = fuites_j * (1.0 + part_nuit / 100.0)
        fuyard = (part_nuit >= seuil_part_nuit_pct) or (ilp is not None and ilp >= SEUIL_ILP_RECHERCHE_ACTIVE)
        if ilp is not None and ilp >= SEUIL_ILP_RECHERCHE_ACTIVE or part_nuit >= seuil_part_nuit_pct:
            action = "recherche_active"
        elif ilp is not None and ilp >= SEUILS_ILP_M3_J_KM[0][0]:
            action = "surveillance"
        else:
            action = "pas_action"
        ligne: Dict[str, Any] = {
            "nom": s["nom"],
            "volume_entree_m3_j": s["volume_entree_m3_j"],
            "debit_nuit_mini_m3_h": cnm,
            "conso_nuit_legitime_m3_h": round(q_leg, 6),
            "conso_nuit_legitime_mode": mode,
            "fuites_m3_h": round(fuites_h, 6),
            "fuites_m3_j": round(fuites_j, 4),
            "part_nuit_fuites_pct": round(part_nuit, 4),
            "longueur_km": s["longueur_km"],
            "score_priorite": round(score, 4),
            "secteur_fuyard": fuyard,
            "action": action,
        }
        if ilp is not None:
            ligne["pertes_m3_j_km"] = round(ilp, 6)
            ligne["classe_ilp"] = classe_ilp(ilp)
        lignes.append(ligne)

    if not lignes:
        raise EauxReseauBilanError("aucun secteur avec debit_nuit_mini_m3_h fourni (CNM requis)")

    lignes.sort(key=lambda l: -l["score_priorite"])
    for rang, l in enumerate(lignes, start=1):
        l["rang"] = rang

    total_fuites = sum(l["fuites_m3_j"] for l in lignes)
    return {
        "nb_secteurs_analyses": len(lignes),
        "type_reseau": t,
        "periode_jours": periode_jours,
        "conso_nuit_legitime_pct": conso_nuit_legitime_pct,
        "seuil_part_nuit_fuyard_pct": seuil_part_nuit_pct,
        "total_fuites_estimees_m3_j": round(total_fuites, 4),
        "classement": lignes,
        "secteurs_fuyards": [l["nom"] for l in lignes if l["secteur_fuyard"]],
        "warnings": [
            "Estimation par consommation nocturne minimale (CNM) : corrélation empirique NON calée "
            "sur site (niveau 3) — à valider par campagnes de mesure de nuit et recherche acoustique."
        ],
        "unites": {"debits": "m3/h (nuit) et m3/j", "pertes": "m3/j et m3/j/km", "parts": "%"},
        "sources": [SOURCE_CNM, SOURCE_SEUILS],
    }
