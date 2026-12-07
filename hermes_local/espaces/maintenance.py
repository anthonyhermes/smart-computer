"""
Maintenance industrielle (C25, GMAO) : calculs déterministes 100 % local, stdlib uniquement.

Fiabilité (MTBF/MTTR/disponibilité, loi de Weibull à 2 paramètres), remplacement
préventif optimal par âge (modèle de renouvellement), diagnostic vibratoire
selon les zones de l'ISO 10816-1, relubrification des roulements, plan préventif
et structure d'un ordre de travail (OT) de GMAO.

Aucun appel LLM dans les calculs métier ; toutes les unités sont explicites
dans les signatures et les docstrings. Compatibilité : Python 3.12+.
"""

import logging
import math
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class MaintenanceError(Exception):
    """Erreur de calcul de maintenance (paramètres invalides...)."""


# ---------------------------------------------------------------------------
# 1. Fiabilité : MTBF / MTTR / disponibilité intrinsèque
# ---------------------------------------------------------------------------

def mtbf_mttr(temps_fonctionnement_h: float, nb_pannes: int,
              temps_reparation_total_h: float) -> Dict[str, Any]:
    """
    MTBF, MTTR et disponibilité à partir d'un historique.

    - temps_fonctionnement_h : temps de fonctionnement cumulé (h)
    - nb_pannes : nombre de pannes sur la période (entier > 0)
    - temps_reparation_total_h : somme des temps de réparation (h)

    MTBF = temps_fonctionnement_h / nb_pannes   (h)
    MTTR = temps_reparation_total_h / nb_pannes  (h)
    Disponibilité (%) = MTBF / (MTBF + MTTR) x 100
    """
    if nb_pannes is None or int(nb_pannes) <= 0:
        raise MaintenanceError("nb_pannes doit être un entier > 0")
    if temps_fonctionnement_h < 0 or temps_reparation_total_h < 0:
        raise MaintenanceError("temps de fonctionnement et de réparation >= 0 requis")
    nb = int(nb_pannes)
    mtbf = temps_fonctionnement_h / nb
    mttr = temps_reparation_total_h / nb
    denom = mtbf + mttr
    dispo = (mtbf / denom * 100.0) if denom > 0 else 100.0
    return {
        "mtbf": round(mtbf, 6),               # h
        "mttr": round(mttr, 6),               # h
        "disponibilite_pct": round(dispo, 4), # %
        "nb_pannes": nb,
        "unites": {"mtbf": "h", "mttr": "h", "disponibilite_pct": "%"},
    }


# ---------------------------------------------------------------------------
# 2. Loi de Weibull à 2 paramètres (beta : forme, eta_h : échelle en heures)
# ---------------------------------------------------------------------------

def weibull(beta: float, eta_h: float, t_h: float) -> Dict[str, Any]:
    """
    Loi de Weibull simplifiée à 2 paramètres.

    - beta : paramètre de forme (sans unité) ; beta > 1 = usure, beta = 1 = pannes
      aléatoires (taux constant), beta < 1 = défauts de jeunesse
    - eta_h : paramètre d'échelle (h) = vie caractéristique (R(eta) = e^-1 ≈ 0.368)
    - t_h : instant d'évaluation (h, >= 0)

    f(t) = (beta/eta) (t/eta)^(beta-1) exp(-(t/eta)^beta)   densité (1/h)
    F(t) = 1 - exp(-(t/eta)^beta)                           probabilité de panne avant t
    R(t) = exp(-(t/eta)^beta)                               probabilité de survie jusqu'à t
    MTTF = eta x Gamma(1 + 1/beta)                          durée de vie moyenne (h)
    """
    if beta <= 0:
        raise MaintenanceError("beta > 0 requis")
    if eta_h <= 0:
        raise MaintenanceError("eta_h > 0 requis")
    if t_h < 0:
        raise MaintenanceError("t_h >= 0 requis")
    if t_h == 0 and beta < 1:
        raise MaintenanceError("densité infinie en t=0 pour beta < 1")
    x = t_h / eta_h
    r = math.exp(-(x ** beta))
    f_t = (beta / eta_h) * (x ** (beta - 1)) * r
    return {
        "beta": beta,
        "eta_h": eta_h,
        "t_h": t_h,
        "f_t": round(f_t, 9),        # densité de probabilité (1/h)
        "F_t": round(1.0 - r, 9),    # probabilité de panne avant t (0-1)
        "R_t": round(r, 9),          # probabilité de survie R(t) = 1 - F(t)
        "mttf_h": round(eta_h * math.gamma(1.0 + 1.0 / beta), 6),  # h
        "unites": {"f_t": "1/h", "F_t": "sans unité", "R_t": "sans unité", "mttf_h": "h"},
    }


# ---------------------------------------------------------------------------
# 3. Remplacement préventif optimal par âge (modèle de renouvellement)
# ---------------------------------------------------------------------------

def _integrale_survie(beta: float, eta_h: float, a: float, b: float, n: int = 10) -> float:
    """Intégrale de R(t) = exp(-(t/eta)^beta) sur [a, b] par la règle de Simpson (n pair, déterministe)."""
    if b <= a:
        return 0.0
    h = (b - a) / n
    s = math.exp(-((a / eta_h) ** beta)) + math.exp(-((b / eta_h) ** beta))
    for i in range(1, n):
        t = a + i * h
        s += (4.0 if i % 2 else 2.0) * math.exp(-((t / eta_h) ** beta))
    return s * h / 3.0


def _cout_moyen_cycle(t_h: float, cout_panne: float, cout_preventif: float,
                      beta: float, eta_h: float, m_cycle_h: float) -> float:
    """Coût moyen par heure sur un cycle de renouvellement de durée t_h (EUR/h)."""
    if m_cycle_h <= 0:
        return float("inf")
    r = math.exp(-((t_h / eta_h) ** beta))
    return (cout_preventif * r + cout_panne * (1.0 - r)) / m_cycle_h


def remplacement_preventif_optimal(cout_panne_eur: float, cout_preventif_eur: float,
                                   beta: float, eta_h: float, horizon_h: float) -> Dict[str, Any]:
    """
    Âge optimal de remplacement préventif par minimisation du coût moyen (EUR/h).

    Modèle de renouvellement : à chaque cycle, on remplace préventivement à l'âge T
    si l'équipement a survécu jusque-là (probabilité R(T)), sinon on subit une panne
    (coût correctif, probabilité F(T) = 1 - R(T)). Le coût moyen par heure vaut :

        C(T) = [cout_preventif x R(T) + cout_panne x F(T)] / M(T)
        avec M(T) = intégrale de 0 à T de R(t) dt  (durée moyenne d'un cycle)

    Recherche déterministe : grille de 4000 points sur (0, horizon_h] (intégrale
    cumulée par Simpson), puis raffinement local de 400 points autour du minimum.

    - cout_panne_eur : coût d'une panne (remplacement correctif), EUR
    - cout_preventif_eur : coût d'un remplacement préventif planifié, EUR
    - beta, eta_h : paramètres de la loi de Weibull de la durée de vie (eta_h en h)
    - horizon_h : horizon d'étude (h) ; l'âge optimal est plafonné à horizon_h

    Retourne {"age_optimal_h", "cout_moyen" (EUR/h), ...}. Si cout_preventif >=
    cout_panne (ou beta = 1, taux de panne constant), l'optimum vaut horizon_h :
    le remplacement préventif n'apporte alors aucun gain.
    """
    if cout_panne_eur <= 0:
        raise MaintenanceError("cout_panne_eur > 0 requis")
    if cout_preventif_eur < 0:
        raise MaintenanceError("cout_preventif_eur >= 0 requis")
    if beta <= 0 or eta_h <= 0 or horizon_h <= 0:
        raise MaintenanceError("beta > 0, eta_h > 0 et horizon_h > 0 requis")
    cp, cc = float(cout_panne_eur), float(cout_preventif_eur)
    n = 4000
    ts = [horizon_h * i / n for i in range(1, n + 1)]
    ms: List[float] = []
    m = 0.0
    t_prev = 0.0
    for t in ts:
        m += _integrale_survie(beta, eta_h, t_prev, t)
        ms.append(m)
        t_prev = t
    cs = [_cout_moyen_cycle(t, cp, cc, beta, eta_h, mm) for t, mm in zip(ts, ms)]
    i0 = min(range(n), key=lambda i: cs[i])
    best_t, best_c = ts[i0], cs[i0]
    lo = ts[i0 - 1] if i0 > 0 else 0.0
    hi = ts[i0 + 1] if i0 < n - 1 else horizon_h
    m_lo = ms[i0 - 1] if i0 > 0 else 0.0
    r = 400
    for j in range(r + 1):
        t = lo + (hi - lo) * j / r
        if t <= 0:
            continue
        m = m_lo + _integrale_survie(beta, eta_h, lo, t)
        c = _cout_moyen_cycle(t, cp, cc, beta, eta_h, m)
        if c < best_c - 1e-15 or (abs(c - best_c) <= 1e-15 and t < best_t):
            best_c, best_t = c, t
    return {
        "age_optimal_h": round(best_t, 4),   # h
        "cout_moyen": round(best_c, 6),      # EUR/h
        "cout_moyen_unite": "EUR/h",
        "cout_panne_eur": cp,
        "cout_preventif_eur": cc,
        "beta": beta,
        "eta_h": eta_h,
        "horizon_h": horizon_h,
        "modele": "remplacement préventif par âge (renouvellement), coût moyen EUR/h",
    }


# ---------------------------------------------------------------------------
# 4. Diagnostic vibratoire : zones ISO 10816-1 (classes I à IV)
# ---------------------------------------------------------------------------

# Seuils de vitesse vibratoire efficace (mm/s RMS) par classe de machine — ISO 10816-1.
_SEUILS_ISO10816: Dict[str, Dict[str, float]] = {
    "I":   {"A/B": 0.71, "B/C": 1.8,  "C/D": 4.5},    # petites machines <= 15 kW
    "II":  {"A/B": 1.12, "B/C": 2.8,  "C/D": 7.1},    # machines 15-75 kW (fondations spéciales jusqu'à 300 kW)
    "III": {"A/B": 1.8,  "B/C": 4.5,  "C/D": 11.2},   # grosses machines, fondations rigides
    "IV":  {"A/B": 2.8,  "B/C": 7.1,  "C/D": 18.0},   # grosses machines, fondations souples
}

_CONDUITE_ZONE: Dict[str, str] = {
    "A": "Zone A — bon état (machine neuve ou révisée) : aucune action, surveillance périodique normale.",
    "B": "Zone B — acceptable pour un fonctionnement de longue durée : maintenir la surveillance vibratoire périodique.",
    "C": "Zone C — non satisfaisant pour un fonctionnement continu de longue durée : planifier à court terme un diagnostic et une intervention (alignement, équilibrage, serrage, lubrification).",
    "D": "Zone D — niveau vibratoire dangereux, risque de dommages graves : arrêter la machine immédiatement, diagnostiquer avant tout redémarrage.",
}


def vibration(classe_machine: str, vitesse_mm_s_rms: float) -> Dict[str, Any]:
    """
    Zone vibratoire (A/B/C/D) d'une machine selon l'ISO 10816-1.

    - classe_machine : "I", "II", "III" ou "IV" (les chiffres "1" à "4" sont acceptés)
    - vitesse_mm_s_rms : vitesse vibratoire efficace mesurée (mm/s RMS, >= 0)

    Zone A : v < A/B ; B : A/B <= v < B/C ; C : B/C <= v < C/D ; D : v >= C/D.
    Retourne la zone et la conduite à tenir. Seuils indicatifs (ISO 10816-1).
    """
    cle = str(classe_machine).strip().upper()
    cle = {"1": "I", "2": "II", "3": "III", "4": "IV"}.get(cle, cle)
    if cle not in _SEUILS_ISO10816:
        raise MaintenanceError("classe_machine attendue : I, II, III ou IV (ISO 10816-1)")
    if vitesse_mm_s_rms < 0:
        raise MaintenanceError("vitesse_mm_s_rms >= 0 requise")
    seuils = _SEUILS_ISO10816[cle]
    v = float(vitesse_mm_s_rms)
    if v < seuils["A/B"]:
        zone = "A"
    elif v < seuils["B/C"]:
        zone = "B"
    elif v < seuils["C/D"]:
        zone = "C"
    else:
        zone = "D"
    return {
        "classe": cle,
        "vitesse_mm_s_rms": v,
        "zone": zone,
        "seuils_mm_s": dict(seuils),
        "conduite_a_tenir": _CONDUITE_ZONE[zone],
        "norme": "ISO 10816-1 (seuils indicatifs)",
    }


# ---------------------------------------------------------------------------
# 5. Relubrification d'un roulement à billes
# ---------------------------------------------------------------------------

def _intervalle_relubrification_h(vitesse_tr_min: float) -> int:
    """Intervalle indicatif de relubrification (h) selon la vitesse de rotation (tr/min)."""
    if vitesse_tr_min < 500:
        return 16000
    if vitesse_tr_min < 1000:
        return 12000
    if vitesse_tr_min < 1500:
        return 10000
    if vitesse_tr_min < 2000:
        return 8000
    if vitesse_tr_min < 3000:
        return 6000
    if vitesse_tr_min < 4000:
        return 4000
    if vitesse_tr_min < 5000:
        return 3000
    return 2000


def lubrification_roulement(diametre_alésage_mm: float, largeur_mm: float,
                            vitesse_tr_min: float, graisse: str = "lgmt2") -> Dict[str, Any]:
    """
    Quantité de graisse de relubrification et intervalle entre deux relubrifications.

    - diametre_alésage_mm : diamètre du roulement D (mm) — pour la formule standard
      Q = D x B x 0.005, D est le diamètre extérieur (ex. roulement 6208 : D = 80 mm)
    - largeur_mm : largeur du roulement B (mm) (6208 : B = 18 mm)
    - vitesse_tr_min : vitesse de rotation (tr/min, >= 0)
    - graisse : désignation de la graisse (défaut "lgmt2", graisse au lithium standard)

    Quantité de relubrification : Q (g) = D (mm) x B (mm) x 0.005
    (6208 : 80 x 18 x 0.005 = 7.2 g). Intervalle indicatif selon la vitesse.
    """
    if diametre_alésage_mm <= 0 or largeur_mm <= 0:
        raise MaintenanceError("diametre (mm) et largeur (mm) > 0 requis")
    if vitesse_tr_min < 0:
        raise MaintenanceError("vitesse_tr_min >= 0 requise")
    if not graisse or not str(graisse).strip():
        raise MaintenanceError("graisse non vide requise")
    d = float(diametre_alésage_mm)
    b = float(largeur_mm)
    q = d * b * 0.005
    return {
        "diametre_mm": d,
        "largeur_mm": b,
        "vitesse_tr_min": float(vitesse_tr_min),
        "graisse": str(graisse).strip(),
        "quantite_g": round(q, 4),   # g
        "intervalle_h": _intervalle_relubrification_h(float(vitesse_tr_min)),  # h
        "formule": "Q (g) = D (mm) x B (mm) x 0.005",
    }


# ---------------------------------------------------------------------------
# 6. Plan préventif : échéances triées d'un équipement
# ---------------------------------------------------------------------------

def plan_preventif(equipement: str,
                   composants: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Échéances de maintenance préventive d'un équipement, triées par âge croissant.

    - equipement : identifiant/nom de l'équipement (str non vide)
    - composants : liste de dicts {"nom" (optionnel), "duree_vie_h", "intervalle_h", "action"}
      Pour chaque composant, une échéance est générée à chaque multiple k x intervalle_h
      tant que k x intervalle_h <= duree_vie_h.

    Retourne {"equipement", "echeances" (triées), "prochaine_echeance", "nb_echeances"}.
    """
    if not equipement or not str(equipement).strip():
        raise MaintenanceError("equipement non vide requis")
    if not isinstance(composants, list):
        raise MaintenanceError("composants doit être une liste de dicts")
    echeances: List[Dict[str, Any]] = []
    for i, c in enumerate(composants):
        if not isinstance(c, dict):
            raise MaintenanceError(f"composant #{i + 1} : dict attendu")
        duree = float(c.get("duree_vie_h", 0))
        intervalle = float(c.get("intervalle_h", 0))
        action = str(c.get("action", ""))
        nom = str(c.get("nom") or c.get("composant") or f"composant_{i + 1}")
        if intervalle <= 0:
            raise MaintenanceError(f"composant '{nom}' : intervalle_h > 0 requis")
        if duree < 0:
            raise MaintenanceError(f"composant '{nom}' : duree_vie_h >= 0 requis")
        k = 1
        while k * intervalle <= duree + 1e-9:
            echeances.append({
                "composant": nom,
                "action": action,
                "echeance_h": round(k * intervalle, 6),
                "occurrence": k,
            })
            k += 1
    echeances.sort(key=lambda e: (e["echeance_h"], e["composant"]))
    return {
        "equipement": str(equipement).strip(),
        "echeances": echeances,
        "prochaine_echeance": echeances[0] if echeances else None,
        "nb_echeances": len(echeances),
    }


# ---------------------------------------------------------------------------
# 7. Structure GMAO : champs d'un ordre de travail (OT)
# ---------------------------------------------------------------------------

def structure_gmao(equipement_id: str) -> Dict[str, Any]:
    """
    Structure des champs d'un ordre de travail (OT) de GMAO pour un équipement.

    - equipement_id : identifiant de l'équipement (str non vide)

    Champs : équipement, type (préventif/correctif), symptômes, causes, remèdes,
    pièces, temps, coût — plus numero_ot, dates et statut pour la traçabilité.
    """
    if not equipement_id or not str(equipement_id).strip():
        raise MaintenanceError("equipement_id non vide requis")
    return {
        "equipement_id": str(equipement_id).strip(),
        "type_objet": "ordre_de_travail",
        "champs": [
            {"nom": "numero_ot", "type": "str", "requis": True,
             "description": "Identifiant unique de l'ordre de travail"},
            {"nom": "equipement", "type": "str", "requis": True,
             "description": "Équipement concerné (identifiant GMAO)"},
            {"nom": "type", "type": "enum", "valeurs": ["préventif", "correctif"], "requis": True,
             "description": "Nature de l'intervention : préventif (planifié) ou correctif (panne)"},
            {"nom": "date_ouverture", "type": "str", "requis": True,
             "description": "Date d'ouverture de l'OT (AAAA-MM-JJ)"},
            {"nom": "symptomes", "type": "list[str]", "requis": True,
             "description": "Signes observés : vibrations, bruit, température anormale, fuite, baisse de débit..."},
            {"nom": "causes", "type": "list[str]", "requis": False,
             "description": "Causes identifiées : usure, défaut d'alignement, lubrification insuffisante, cavitation..."},
            {"nom": "remèdes", "type": "list[str]", "requis": False,
             "description": "Actions réalisées : remplacement, réglage, réalignement, relubrification..."},
            {"nom": "pieces", "type": "list[dict]", "requis": False,
             "description": "Pièces de rechange consommées : [{\"reference\", \"designation\", \"quantite\", \"cout_eur\"}]"},
            {"nom": "temps_h", "type": "float", "requis": True,
             "description": "Temps de main-d'œuvre total (h)"},
            {"nom": "cout_eur", "type": "float", "requis": True,
             "description": "Coût total de l'OT (pièces + main-d'œuvre), EUR"},
            {"nom": "statut", "type": "enum", "valeurs": ["ouvert", "en_cours", "cloturé"], "requis": True,
             "description": "État d'avancement de l'OT"},
        ],
    }
