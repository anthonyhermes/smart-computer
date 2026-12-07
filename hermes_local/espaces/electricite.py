"""
Électricité industrielle (lot 9, chantier C23) : calculs déterministes 100 % local.

Bibliothèque stdlib uniquement (aucun appel LLM, aucun accès réseau) :
- TABLE_SECTIONS : intensités admissibles usuelles (A) des câbles cuivre selon la
  section (mm2) et le mode de pose ("perfore" = chemin de câbles perforé / méthode E,
  "enterre" = câble enterré / méthode D) — valeurs usuelles arrondies inspirées des
  tableaux de la NFC 15-100 (cuivre, isolant PR, 2 conducteurs chargés, 30 °C air /
  20 °C sol, facteurs de correction non appliqués).
- chute_tension : chute de tension en ligne (mono 230 V / triphasé 400 V).
- section_minimale : section de câble standard minimale (chute de tension + ampacité).
- disjoncteur : calibre, courbe et pouvoir de coupure mini d'un disjoncteur.
- moteur : courant nominal et de démarrage direct d'un moteur asynchrone triphasé.
- court_circuit : courant de court-circuit simplifié Icc = U / Z.
- regime_neutre : description des schémas de liaison à la terre (TT, TN-S, TN-C, ...).
- indice_protection : indices IP / IK minimaux selon le type de local.
- batterie : capacité (Ah) d'un banc batteries 12 V (par défaut).

AVERTISSEMENT : il s'agit d'un dimensionnement PRÉLIMINAIRE (niveau de confiance 3,
voir core/fiche.py) : abaques et formules usuelles, facteurs de correction (température,
groupement, harmoniques...) non appliqués. Toute installation réelle doit être validée
par un bureau d'études selon la NFC 15-100 en vigueur et ses guides d'application.

Compatibilité : Python 3.12+. Unités explicites dans les signatures et les résultats.
"""

import math
from typing import Any, Dict

__all__ = [
    "ElectriciteError",
    "TABLE_SECTIONS",
    "CALIBRES_DISJONCTEUR_A",
    "RHO_CUIVRE_OHM_MM2_M",
    "RHO_ALUMINIUM_OHM_MM2_M",
    "REACTANCE_LINIQUE_OHM_M",
    "TENSION_MONO_V",
    "TENSION_TRIPHASE_V",
    "intensite_admissible",
    "chute_tension",
    "section_minimale",
    "disjoncteur",
    "moteur",
    "court_circuit",
    "regime_neutre",
    "indice_protection",
    "batterie",
]


class ElectriciteError(ValueError):
    """Erreur de saisie ou de calcul du domaine électricité."""


# ---------------------------------------------------------------- constantes

# Intensités admissibles usuelles (A), cuivre, isolant PR, 2 conducteurs chargés.
# "perfore" : chemin de câbles perforé (méthode de référence E, 30 °C).
# "enterre" : câble enterré direct (méthode de référence D, sol 20 °C).
# Valeurs usuelles arrondies (NFC 15-100) — indicatives, facteurs de correction
# (température, groupement, nombre de conducteurs chargés...) non appliqués.
TABLE_SECTIONS: Dict[float, Dict[str, float]] = {
    1.5: {"perfore": 22.0, "enterre": 26.0},
    2.5: {"perfore": 30.0, "enterre": 36.0},
    4.0: {"perfore": 40.0, "enterre": 47.0},
    6.0: {"perfore": 51.0, "enterre": 60.0},
    10.0: {"perfore": 70.0, "enterre": 80.0},
    16.0: {"perfore": 94.0, "enterre": 105.0},
    25.0: {"perfore": 119.0, "enterre": 135.0},
    35.0: {"perfore": 148.0, "enterre": 165.0},
    50.0: {"perfore": 180.0, "enterre": 195.0},
    70.0: {"perfore": 232.0, "enterre": 245.0},
    95.0: {"perfore": 282.0, "enterre": 295.0},
    120.0: {"perfore": 328.0, "enterre": 335.0},
    150.0: {"perfore": 379.0, "enterre": 380.0},
    185.0: {"perfore": 434.0, "enterre": 430.0},
    240.0: {"perfore": 514.0, "enterre": 505.0},
}

# Calibres normalisés (A) des disjoncteurs divisionnaires et industriels usuels.
CALIBRES_DISJONCTEUR_A = [6, 10, 16, 20, 25, 32, 40, 50, 63, 80, 100,
                           125, 160, 200, 250, 315, 400, 500, 630]

# Pouvoirs de coupure ultime usuels (kA) proposés en valeur standard.
ICU_STANDARDS_KA = [6.0, 10.0, 15.0, 20.0, 25.0, 36.0, 50.0]

# Résistivités linéiques usuelles à température de service (70 °C), en Ω·mm²/m.
RHO_CUIVRE_OHM_MM2_M = 0.0225
RHO_ALUMINIUM_OHM_MM2_M = 0.036

# Réactance linéique usuelle d'un câble (Ω/m) : ~0,08 mΩ/m.
REACTANCE_LINIQUE_OHM_M = 0.00008

# Tensiones de référence pour le calcul du pourcentage de chute de tension.
TENSION_MONO_V = 230.0       # V, entre phase et neutre
TENSION_TRIPHASE_V = 400.0   # V, entre phases

MODES_POSE = ("perfore", "enterre")


def _rho(cuivre: bool) -> float:
    """Résistivité (Ω·mm²/m à 70 °C) selon le matériau conducteur."""
    return RHO_CUIVRE_OHM_MM2_M if cuivre else RHO_ALUMINIUM_OHM_MM2_M


# ---------------------------------------------------------------- sections

def intensite_admissible(section_mm2: float, mode_pose: str = "perfore") -> float:
    """Intensité admissible usuelle (A) d'un câble cuivre de `section_mm2` (mm2).

    `mode_pose` : "perfore" (chemin de câbles perforé) ou "enterre" (câble enterré).
    Lève ElectriciteError si la section ou le mode est inconnu.
    """
    if mode_pose not in MODES_POSE:
        raise ElectriciteError(f"mode de pose inconnu : {mode_pose!r} (attendu : {MODES_POSE})")
    if section_mm2 not in TABLE_SECTIONS:
        raise ElectriciteError(
            f"section {section_mm2} mm2 hors table (sections standard : {sorted(TABLE_SECTIONS)})")
    return TABLE_SECTIONS[section_mm2][mode_pose]


def chute_tension(section_mm2: float, longueur_m: float, intensite_a: float,
                  cuivre: bool = True, triphase: bool = True,
                  cosphi: float = 1.0) -> Dict[str, Any]:
    """Chute de tension en ligne d'un câble.

    - section_mm2 : section d'un conducteur (mm2), cuivre par défaut (`cuivre=False` -> aluminium).
    - longueur_m : longueur du câble (m, aller simple).
    - intensite_a : courant transporté (A).
    - triphase : True -> ΔU = √3·I·L·(R·cosφ + X·sinφ) entre phases (réf. 400 V) ;
      False -> ΔU = 2·I·L·(R·cosφ + X·sinφ) en monophasé (réf. 230 V).
    - cosphi : facteur de puissance (1.0 = charge purement résistive).

    R = ρ/S (Ω/m) avec ρ à 70 °C ; X = 0,08 mΩ/m (réactance linéique usuelle).
    Retourne {"delta_u_v", "delta_u_pct", ...} ; delta_u_pct est relatif à 400 V (tri)
    ou 230 V (mono).
    """
    if section_mm2 <= 0 or longueur_m < 0 or intensite_a < 0:
        raise ElectriciteError("section > 0, longueur >= 0 et intensité >= 0 requis")
    if not 0.0 < cosphi <= 1.0:
        raise ElectriciteError("cosphi doit être dans ]0, 1]")
    rho = _rho(cuivre)
    r_ohm_m = rho / section_mm2
    x_ohm_m = REACTANCE_LINIQUE_OHM_M
    sinphi = math.sqrt(1.0 - cosphi * cosphi)
    facteur = math.sqrt(3.0) if triphase else 2.0
    delta_u_v = facteur * intensite_a * longueur_m * (r_ohm_m * cosphi + x_ohm_m * sinphi)
    u_ref = TENSION_TRIPHASE_V if triphase else TENSION_MONO_V
    return {
        "delta_u_v": round(delta_u_v, 4),
        "delta_u_pct": round(100.0 * delta_u_v / u_ref, 4),
        "tension_reference_v": u_ref,
        "triphase": triphase,
        "section_mm2": section_mm2,
        "longueur_m": longueur_m,
        "intensite_a": intensite_a,
        "cosphi": cosphi,
        "materiau": "cuivre" if cuivre else "aluminium",
    }


def section_minimale(puissance_w: float, tension_v: float, longueur_m: float,
                     cosphi: float = 1.0, chute_max_pct: float = 5.0,
                     triphase: bool = False, mode_pose: str = "perfore",
                     cuivre: bool = True) -> Dict[str, Any]:
    """Section standard minimale (mm2) d'un câble alimentant une charge.

    - puissance_w : puissance active absorbée (W) ;
    - tension_v : tension d'alimentation (V) : 230 V mono (défaut) ou 400 V tri ;
    - longueur_m : longueur du câble (m) ;
    - cosphi : facteur de puissance de la charge ;
    - chute_max_pct : chute de tension maximale admissible (%% de tension_v) ;
    - triphase : True si alimentation triphasée équilibrée ;
    - mode_pose : "perfore" ou "enterre" (ampacité de référence).

    Le courant d'emploi est I = P/(√3·U·cosφ) en triphasé, P/(U·cosφ) en mono.
    On retient la plus petite section standard de TABLE_SECTIONS dont l'intensité
    admissible >= I ET dont la chute de tension absolue <= chute_max_pct·U.
    Retourne {"section_mm2", "courant_a", ...}.
    """
    if puissance_w <= 0 or tension_v <= 0 or longueur_m < 0:
        raise ElectriciteError("puissance > 0, tension > 0 et longueur >= 0 requis")
    if not 0.0 < cosphi <= 1.0:
        raise ElectriciteError("cosphi doit être dans ]0, 1]")
    if not 0.0 < chute_max_pct < 100.0:
        raise ElectriciteError("chute_max_pct doit être dans ]0, 100[")
    if mode_pose not in MODES_POSE:
        raise ElectriciteError(f"mode de pose inconnu : {mode_pose!r} (attendu : {MODES_POSE})")
    facteur_courant = math.sqrt(3.0) if triphase else 1.0  # I = P/(√3·U·cosφ) tri, P/(U·cosφ) mono
    facteur_chute = math.sqrt(3.0) if triphase else 2.0    # ΔU = √3·I·L·(...) tri, 2·I·L·(...) mono
    courant_a = puissance_w / (facteur_courant * tension_v * cosphi)
    delta_u_max_v = tension_v * chute_max_pct / 100.0
    rho = _rho(cuivre)
    sinphi = math.sqrt(1.0 - cosphi * cosphi)
    # Section théorique minimale déduite de la contrainte de chute de tension :
    # k·I·L·(ρ/S·cosφ + X·sinφ) <= ΔUmax  =>  S >= k·I·L·ρ·cosφ / (ΔUmax - k·I·L·X·sinφ)
    terme_reactif = facteur_chute * courant_a * longueur_m * REACTANCE_LINIQUE_OHM_M * sinphi
    denom = delta_u_max_v - terme_reactif
    if denom <= 0:
        raise ElectriciteError(
            "chute de tension minimale due à la réactance (%.3f V) >= chute max (%.3f V) : "
            "aucune section ne convient" % (terme_reactif, delta_u_max_v))
    s_theorique = facteur_chute * courant_a * longueur_m * rho * cosphi / denom
    for section in sorted(TABLE_SECTIONS):
        if intensite_admissible(section, mode_pose) < courant_a:
            continue
        du = chute_tension(section, longueur_m, courant_a, cuivre=cuivre,
                           triphase=triphase, cosphi=cosphi)["delta_u_v"]
        if du <= delta_u_max_v + 1e-9:
            return {
                "section_mm2": section,
                "courant_a": round(courant_a, 3),
                "section_min_theorique_mm2": round(s_theorique, 3),
                "chute_tension_v": du,
                "chute_tension_pct": round(100.0 * du / tension_v, 4),
                "chute_max_pct": chute_max_pct,
                "intensite_admissible_a": intensite_admissible(section, mode_pose),
                "mode_pose": mode_pose,
                "triphase": triphase,
                "tension_v": tension_v,
                "puissance_w": puissance_w,
                "cosphi": cosphi,
                "materiau": "cuivre" if cuivre else "aluminium",
            }
    raise ElectriciteError(
        f"aucune section standard (<= 240 mm2) ne convient pour I={courant_a:.1f} A "
        f"et chute <= {chute_max_pct} %% sur {longueur_m} m")


# ---------------------------------------------------------------- disjoncteur

_COURBES = {"moteur": "D", "chauffage": "C", "eclairage": "B"}


def disjoncteur(courant_emploi_a: float, type_recepteur: str = "moteur",
                icc_ka: float = 6.0) -> Dict[str, Any]:
    """Calibre, courbe et pouvoir de coupure mini d'un disjoncteur.

    - courant_emploi_a : courant d'emploi (Ib) du récepteur (A) ;
    - type_recepteur : "moteur" (démarrage direct, courbe D), "chauffage"
      (résistif, courbe C) ou "eclairage" (courbe B) ;
    - icc_ka : courant de court-circuit maximal au point d'installation (kA).

    Le calibre In retenu est le plus petit calibre standard >= courant d'emploi ;
    le pouvoir de coupure ultime Icu du disjoncteur doit être >= icc_ka.
    Choix usuels de courbe, à affiner selon le récepteur réel (démarreur progressif,
    transformateur, variateur...) et la NFC 15-100.
    """
    if courant_emploi_a <= 0:
        raise ElectriciteError("courant_emploi_a > 0 requis")
    if icc_ka <= 0:
        raise ElectriciteError("icc_ka > 0 requis")
    if type_recepteur not in _COURBES:
        raise ElectriciteError(
            f"type_recepteur inconnu : {type_recepteur!r} (attendu : {sorted(_COURBES)})")
    calibre = next((c for c in CALIBRES_DISJONCTEUR_A if c >= courant_emploi_a), None)
    if calibre is None:
        raise ElectriciteError(
            f"courant {courant_emploi_a} A hors calibres standard (max {CALIBRES_DISJONCTEUR_A[-1]} A)")
    icu_conseille = next((v for v in ICU_STANDARDS_KA if v >= icc_ka), None)
    return {
        "calibre_In_a": calibre,
        "courbe": _COURBES[type_recepteur],
        "type_recepteur": type_recepteur,
        "Icu_min_ka": round(icc_ka, 3),
        "Icu_standard_conseille_ka": icu_conseille,
        "courant_emploi_a": round(courant_emploi_a, 3),
    }


# ---------------------------------------------------------------- moteur

def moteur(puissance_meca_kw: float, tension_v: float = 400.0, rendement: float = 0.9,
           cosphi: float = 0.85, triphase: bool = True) -> Dict[str, Any]:
    """Courants d'un moteur asynchrone à cage (démarrage direct).

    - puissance_meca_kw : puissance mécanique utile sur l'arbre (kW) ;
    - tension_v : tension d'alimentation (V) — 400 V triphasé par défaut ;
    - rendement : rendement η du moteur (0 < η <= 1) ;
    - cosphi : facteur de puissance (0 < cosφ <= 1) ;
    - triphase : True si alimentation triphasée équilibrée.

    P_absorbée = P_méca / η ; I_n = P_abs / (√3·U·cosφ) en triphasé, P_abs / (U·cosφ) en mono.
    Démarrage direct : I_dém ≈ 5 à 7 × I_n (valeur médiane retenue : 6 × I_n).
    Le démarrage étoile-triangle est possible si le moteur est prévu pour la tension
    du réseau en triangle (ex. moteur 230/400 V sur réseau 400 V triphasé).
    """
    if puissance_meca_kw <= 0 or tension_v <= 0:
        raise ElectriciteError("puissance_meca_kw > 0 et tension_v > 0 requis")
    if not 0.0 < rendement <= 1.0:
        raise ElectriciteError("rendement doit être dans ]0, 1]")
    if not 0.0 < cosphi <= 1.0:
        raise ElectriciteError("cosphi doit être dans ]0, 1]")
    p_abs_w = puissance_meca_kw * 1000.0 / rendement
    facteur = math.sqrt(3.0) if triphase else 1.0
    i_n = p_abs_w / (facteur * tension_v * cosphi)
    return {
        "P_absorbee_w": round(p_abs_w, 2),
        "I_n_a": round(i_n, 3),
        "I_demarrage_direct_a": round(6.0 * i_n, 3),
        "I_demarrage_plage_a": [round(5.0 * i_n, 3), round(7.0 * i_n, 3)],
        "etoile_triangle_possible": bool(triphase and tension_v >= 400.0),
        "puissance_meca_kw": puissance_meca_kw,
        "tension_v": tension_v,
        "rendement": rendement,
        "cosphi": cosphi,
        "triphase": triphase,
    }


# ---------------------------------------------------------------- court-circuit

def court_circuit(tension_v: float, impedance_amont_ohm: float) -> Dict[str, Any]:
    """Courant de court-circuit simplifié : Icc = U / Z.

    - tension_v : tension au point de défaut (V) — ex. 230 V entre phase et neutre ;
    - impedance_amont_ohm : impédance totale de la boucle de défaut (Ω).

    Formule simplifiée (régime triphasé symétrique : prendre U composée / √3
    comme tension de défaut, ou diviser le résultat par √3).
    """
    if tension_v <= 0:
        raise ElectriciteError("tension_v > 0 requis")
    if impedance_amont_ohm <= 0:
        raise ElectriciteError("impedance_amont_ohm > 0 requis")
    icc_a = tension_v / impedance_amont_ohm
    return {
        "icc_a": round(icc_a, 2),
        "icc_ka": round(icc_a / 1000.0, 4),
        "tension_v": tension_v,
        "impedance_amont_ohm": impedance_amont_ohm,
    }


# ---------------------------------------------------------------- régimes de neutre

_REGIMES_NEUTRE: Dict[str, Dict[str, str]] = {
    "TT": {
        "description": ("Neutre relié à la terre côté source, masses reliées à la terre "
                        "côté utilisateur : le défaut phase-masse est limité par les deux "
                        "prises de terre."),
        "protection_differentiel": ("DDR obligatoire en tête d'installation (30 mA type A "
                                    "pour les circuits terminaux usuels) : le courant de "
                                    "défaut ne peut s'écouler que par le conducteur de phase."),
        "utilisation": "Schéma le plus répandu en distribution publique basse tension (France).",
    },
    "TN-S": {
        "description": ("Neutre relié à la terre côté source, masses reliées au neutre par un "
                        "conducteur de protection (PE) séparé du neutre (N) sur toute "
                        "l'installation."),
        "protection_differentiel": ("DDR non obligatoire en général (la protection est assurée "
                                    "par les dispositifs de surintensité) ; DDR 30 mA requis "
                                    "pour les prises de courant <= 32 A."),
        "utilisation": "Grands bâtiments tertiaires/industriels alimentés en HT/LV par poste privé.",
    },
    "TN-C": {
        "description": ("Neutre et conducteur de protection confondus en un seul conducteur "
                        "(PEN) sur toute l'installation."),
        "protection_differentiel": ("DDR interdit sur le conducteur PEN (jamais de coupure du "
                                    "PEN) ; protection par surintensité uniquement."),
        "utilisation": "Admis seulement en amont des installations, rarement en aval (NFC 15-100).",
    },
    "TN-C-S": {
        "description": ("PEN en amont, puis séparation N et PE (TN-S) en aval dans l'installation."),
        "protection_differentiel": ("DDR 30 mA côté TN-S (prises <= 32 A) ; pas de DDR sur le PEN "
                                    "côté TN-C."),
        "utilisation": "Transition PEN -> N + PE dans le tableau général.",
    },
    "IT": {
        "description": ("Neutre isolé de la terre (ou relié à la terre par une forte impédance), "
                        "masses à la terre : le premier défaut phase-masse n'est pas dangereux "
                        "(courant très faible)."),
        "protection_differentiel": ("Contrôleur permanent d'isolement (CPI) obligatoire avec "
                                    "alarme au premier défaut ; le second défaut constitue un "
                                    "court-circuit franc à traiter par surintensité."),
        "utilisation": "Installations où la continuité de service est prioritaire (hôpitaux, "
                       "procédés continus), souvent avec neutre distribué.",
    },
}


def regime_neutre(choix: str) -> Dict[str, Any]:
    """Description d'un schéma de liaison à la terre (régime de neutre).

    `choix` : "TT", "TN-S", "TN-C", "TN-C-S" ou "IT" (insensible à la casse,
    "TNS" accepté pour "TN-S"). Retourne {"regime", "description",
    "protection_differentiel", "utilisation"}.
    """
    cle = (choix or "").strip().upper().replace(" ", "")
    if cle == "TNS":
        cle = "TN-S"
    if cle == "TNC":
        cle = "TN-C"
    if cle == "TNCS":
        cle = "TN-C-S"
    if cle not in _REGIMES_NEUTRE:
        raise ElectriciteError(f"régime de neutre inconnu : {choix!r} (attendu : {sorted(_REGIMES_NEUTRE)})")
    info = _REGIMES_NEUTRE[cle]
    return {
        "regime": cle,
        "description": info["description"],
        "protection_differentiel": info["protection_differentiel"],
        "utilisation": info["utilisation"],
    }


# ---------------------------------------------------------------- indices IP / IK

# Indices minimaux usuels (NFC 15-100, choix des matériels selon les influences externes).
_INDICES_LOCAL: Dict[str, Dict[str, str]] = {
    "sec": {"ip_min": "IP20", "ik_min": "IK07",
            "commentaire": "Local sec ordinary (habitation, bureau) : protection de base contre les corps solides > 12 mm."},
    "humide": {"ip_min": "IP44", "ik_min": "IK07",
               "commentaire": "Local humide / projections d'eau (salle d'eau hors volumes, cave humide, extérieur abrité) : protégé contre les corps solides > 1 mm et les éclaboussures."},
    "exterieur": {"ip_min": "IP65", "ik_min": "IK08",
                  "commentaire": "Extérieur exposé (pluie, poussières) : étanche aux poussières et protégé contre les jets d'eau ; IK08 contre les chocs mécaniques."},
    "poussiereux": {"ip_min": "IP54", "ik_min": "IK08",
                    "commentaire": "Local poussiéreux (atelier, silo, chaufferie) : protégé contre les poussières et les projections d'eau ; IK08 contre les chocs."},
    "atelier": {"ip_min": "IP54", "ik_min": "IK08",
                "commentaire": "Atelier industriel avec risques de choc mécanique : IK08 recommandé (jusqu'à IK10 en zone très exposée)."},
}


def indice_protection(local: str) -> Dict[str, Any]:
    """Indices IP et IK minimaux du matériel selon le type de local.

    `local` : "sec", "humide", "exterieur", "poussiereux" ou "atelier".
    Retourne {"local", "ip_min", "ik_min", "commentaire"}.
    """
    cle = (local or "").strip().lower()
    if cle not in _INDICES_LOCAL:
        raise ElectriciteError(f"local inconnu : {local!r} (attendu : {sorted(_INDICES_LOCAL)})")
    info = _INDICES_LOCAL[cle]
    return {"local": cle, "ip_min": info["ip_min"], "ik_min": info["ik_min"],
            "commentaire": info["commentaire"]}


# ---------------------------------------------------------------- batterie

def batterie(autonomie_h: float, puissance_w: float, rendement: float = 0.9,
             dod: float = 0.8, tension_v: float = 12.0) -> Dict[str, Any]:
    """Capacité (Ah) d'un banc de batteries alimentant une charge secourue.

    - autonomie_h : autonomie souhaitée (h) ;
    - puissance_w : puissance de la charge secourue (W) ;
    - rendement : rendement global de la chaîne (onduleur, câbles...) ;
    - dod : profondeur de décharge admissible (0 < DoD <= 1), 0,8 usuel pour le plomb ;
    - tension_v : tension nominale du banc (V), 12 V par défaut.

    Énergie utile requise = P × t ; capacité C = P × t / (U × η × DoD).
    """
    if autonomie_h <= 0 or puissance_w <= 0 or tension_v <= 0:
        raise ElectriciteError("autonomie_h > 0, puissance_w > 0 et tension_v > 0 requis")
    if not 0.0 < rendement <= 1.0:
        raise ElectriciteError("rendement doit être dans ]0, 1]")
    if not 0.0 < dod <= 1.0:
        raise ElectriciteError("dod (profondeur de décharge) doit être dans ]0, 1]")
    energie_wh = puissance_w * autonomie_h
    capacite_ah = energie_wh / (tension_v * rendement * dod)
    return {
        "capacite_ah": round(capacite_ah, 2),
        "energie_utile_wh": round(energie_wh, 2),
        "tension_v": tension_v,
        "autonomie_h": autonomie_h,
        "puissance_w": puissance_w,
        "rendement": rendement,
        "dod": dod,
    }
