"""Électromécanique (C26, lot 9) : pompes, ventilateurs, réducteurs, moteurs, accouplements.

Calculs 100 % déterministes, bibliothèque standard uniquement, aucun appel LLM.
Python 3.12+. Toutes les unités sont explicites dans les signatures :
  - débits en m3/h (pompe/ventilateur) ou m3/s selon la fonction,
  - hauteurs / NPSH en m (mCE),
  - pressions en Pa (ventilateur) ou mCE (pompe),
  - puissances en kW,
  - couples en N.m,
  - vitesses de rotation en tr/min,
  - courants en A, tensions en V,
  - sections de câble en mm2.

Hypothèses : pompes et ventilateurs centrifuges, courbes simplifiées (linéaire
par morceaux pour la pompe, quadratique pour le réseau), rendements constants.
"""

import math
from typing import Any, Dict, List, Sequence, Tuple

G = 9.81  # accélération de la pesanteur (m/s2)

# Gamme normalisée IEC des puissances moteur (kW)
GAMME_MOTEURS_KW: Tuple[float, ...] = (
    0.75, 1.1, 1.5, 2.2, 3.0, 4.0, 5.5, 7.5, 11.0, 15.0, 18.5, 22.0, 30.0,
    37.0, 45.0, 55.0, 75.0, 90.0, 110.0, 132.0, 160.0, 200.0, 250.0, 315.0,
)

# Sections normalisées de câbles cuivre (mm2)
GAMME_SECTIONS_MM2: Tuple[float, ...] = (
    1.5, 2.5, 4.0, 6.0, 10.0, 16.0, 25.0, 35.0, 50.0, 70.0, 95.0,
    120.0, 150.0, 185.0, 240.0, 300.0,
)

# Facteurs de démarrage direct usuels : I_dem ≈ k * I_n avec k dans [5, 7]
K_DEMARRAGE_MIN = 5.0
K_DEMARRAGE_MAX = 7.0
K_DEMARRAGE_MOYEN = 6.0

# Résistivité du cuivre à 70 °C (Ohm.mm2/m) pour le calcul de chute de tension
RESISTIVITE_CUIVRE_OHM_MM2_M = 0.0225


class ElectromecaniqueError(Exception):
    """Erreur de calcul électromécanique (paramètres invalides, pas d'intersection...)."""


def _verifier_positif(nom: str, valeur: float, strictement: bool = True) -> float:
    if strictement and not valeur > 0:
        raise ElectromecaniqueError(f"{nom} doit être > 0 (reçu : {valeur})")
    if not strictement and not valeur >= 0:
        raise ElectromecaniqueError(f"{nom} doit être >= 0 (reçu : {valeur})")
    return float(valeur)


# ---------------------------------------------------------------------------
# Pompe centrifuge
# ---------------------------------------------------------------------------

def puissance_hydraulique(debit_m3_h: float, hmt_m: float, rho_kg_m3: float = 1000.0) -> float:
    """Puissance hydraulique (kW) : P = rho * g * Q * H / 3600 / 1000.

    debit_m3_h : débit volumique (m3/h) ; hmt_m : hauteur manométrique totale (m) ;
    rho_kg_m3 : masse volumique du fluide (kg/m3, 1000 pour l'eau).
    """
    q = _verifier_positif("debit_m3_h", debit_m3_h)
    h = _verifier_positif("hmt_m", hmt_m)
    rho = _verifier_positif("rho_kg_m3", rho_kg_m3)
    return rho * G * q * h / 3600.0 / 1000.0


def puissance_arbre(debit_m3_h: float, hmt_m: float, rendement_pompe: float,
                    rho_kg_m3: float = 1000.0) -> float:
    """Puissance à l'arbre de la pompe (kW) : P_hyd / rendement_pompe.

    rendement_pompe : rendement hydraulique de la pompe (0 < eta <= 1).
    """
    eta = _verifier_positif("rendement_pompe", rendement_pompe)
    if eta > 1.0:
        raise ElectromecaniqueError(f"rendement_pompe doit être <= 1 (reçu : {eta})")
    return puissance_hydraulique(debit_m3_h, hmt_m, rho_kg_m3) / eta


def _gamme_au_dessus(valeur: float, gamme: Sequence[float]) -> float:
    """Plus petite valeur de la gamme >= valeur (lève une erreur si hors gamme)."""
    for g in gamme:
        if g >= valeur - 1e-12:
            return float(g)
    raise ElectromecaniqueError(
        f"valeur {valeur} au-dessus de la gamme normalisée (max {gamme[-1]})")


def puissance_moteur(debit_m3_h: float, hmt_m: float, rendement_pompe: float,
                     marge_pct: float = 15.0, rho_kg_m3: float = 1000.0) -> Dict[str, Any]:
    """Puissance du moteur d'entraînement (kW) choisie dans la gamme normalisée IEC.

    La puissance minimale à couvrir est max(P_arbre, P_hyd * (1 + marge_pct/100)) :
    la marge de sécurité demandée s'applique au moins sur la puissance hydraulique,
    et la puissance à l'arbre domine quand le rendement est faible. Le moteur retenu
    est la plus petite valeur de la gamme normalisée au-dessus de ce minimum.

    Retourne un dict : puissance_hydraulique_kw, puissance_arbre_kw,
    puissance_min_kw, moteur_kw, marge_disponible_pct (marge du moteur retenu
    sur la puissance arbre, en %), gamme_moteurs_kw.
    """
    p_hyd = puissance_hydraulique(debit_m3_h, hmt_m, rho_kg_m3)
    p_arbre = p_hyd / _verifier_positif("rendement_pompe", rendement_pompe)
    if not 0 < rendement_pompe <= 1:
        raise ElectromecaniqueError(f"rendement_pompe doit être dans ]0, 1] (reçu : {rendement_pompe})")
    marge = _verifier_positif("marge_pct", marge_pct, strictement=False)
    p_min = max(p_arbre, p_hyd * (1.0 + marge / 100.0))
    moteur = _gamme_au_dessus(p_min, GAMME_MOTEURS_KW)
    return {
        "puissance_hydraulique_kw": p_hyd,
        "puissance_arbre_kw": p_arbre,
        "puissance_min_kw": p_min,
        "marge_pct_demandee": marge,
        "moteur_kw": moteur,
        "marge_disponible_pct": (moteur / p_arbre - 1.0) * 100.0 if p_arbre > 0 else 0.0,
        "gamme_moteurs_kw": list(GAMME_MOTEURS_KW),
    }


def npsh_disponible(patm_m: float, hauteur_aspiration_m: float,
                     pertes_charge_aspiration_m: float, pvapeur_m: float) -> float:
    """NPSH disponible (mCE) en aspiration : patm - z_aspiration - pertes - pvapeur.

    patm_m : pression atmosphérique exprimée en mCE (~10.33 m pour 1 atm) ;
    hauteur_aspiration_m : hauteur géométrique d'aspiration (m, > 0 si aspiration
    au-dessus du niveau de la pompe) ; pertes_charge_aspiration_m : pertes de charge
    de la conduite d'aspiration (m) ; pvapeur_m : pression de vapeur saturante du
    liquide à la température de service (mCE).
    """
    return (float(patm_m) - float(hauteur_aspiration_m)
            - float(pertes_charge_aspiration_m) - float(pvapeur_m))


def npsh_evaluation(npsh_dispo_m: float, npsh_requis_m: float,
                    marge_securite_m: float = 0.5) -> Dict[str, Any]:
    """Compare le NPSH disponible au NPSH requis (mCE).

    marge_m = NPSH_dispo - NPSH_requis ; marge_ok si la marge atteint la marge de
    sécurité (0.5 m par défaut, pratique usuelle anti-cavitation).
    """
    marge = float(npsh_dispo_m) - float(npsh_requis_m)
    return {
        "npsh_disponible_m": float(npsh_dispo_m),
        "npsh_requis_m": float(npsh_requis_m),
        "marge_m": marge,
        "marge_securite_m": float(marge_securite_m),
        "marge_ok": marge >= float(marge_securite_m),
    }


def _interp_courbe(courbe: Sequence[Tuple[float, float]], q: float) -> float:
    """Interpolation linéaire de H(Q) sur une courbe (Q, H) triée par Q croissant."""
    if q < courbe[0][0] - 1e-12 or q > courbe[-1][0] + 1e-12:
        raise ElectromecaniqueError(f"Q={q} hors de la plage de la courbe pompe [{courbe[0][0]} ; {courbe[-1][0]}]")
    for (q0, h0), (q1, h1) in zip(courbe, courbe[1:]):
        if q0 - 1e-12 <= q <= q1 + 1e-12:
            if q1 == q0:
                return h0
            return h0 + (h1 - h0) * (q - q0) / (q1 - q0)
    return courbe[-1][1]


def point_fonctionnement(courbe_pompe: Sequence[Tuple[float, float]],
                         h0_m: float, k_reseau: float) -> Dict[str, Any]:
    """Point de fonctionnement : intersection courbe pompe H_p(Q) et courbe réseau.

    courbe_pompe : liste de points (Q_m3_h, H_m) triés par Q croissant (au moins 2).
    Le réseau a une courbe quadratique H_r(Q) = h0_m + k_reseau * Q^2 (h0_m en m,
    k_reseau en m/(m3/h)^2). L'intersection est cherchée par balayage du signe de
    f(Q) = H_p(Q) - H_r(Q) puis affinée par dichotomie (100 % déterministe).

    Retourne {"debit_m3_h", "hmt_m"} ou lève ElectromecaniqueError s'il n'y a pas
    d'intersection dans la plage de la courbe pompe.
    """
    courbe = [(float(q), float(h)) for q, h in courbe_pompe]
    if len(courbe) < 2:
        raise ElectromecaniqueError("courbe_pompe : au moins 2 points requis")
    courbe.sort(key=lambda p: p[0])
    if courbe[0][0] < 0:
        raise ElectromecaniqueError("les débits de courbe_pompe doivent être >= 0")
    h0 = float(h0_m)
    k = _verifier_positif("k_reseau", k_reseau, strictement=False)

    def f(q: float) -> float:
        return _interp_courbe(courbe, q) - (h0 + k * q * q)

    q_min, q_max = courbe[0][0], courbe[-1][0]
    f_min, f_max = f(q_min), f(q_max)
    # Recherche d'un changement de signe (ou tangence exacte) par balayage fin
    n_pas = 1000
    precedent_q, precedent_f = q_min, f_min
    croisement: Tuple[float, float] | None = None
    for i in range(1, n_pas + 1):
        q = q_min + (q_max - q_min) * i / n_pas
        fq = f(q)
        if fq == 0.0:
            croisement = (q, q)
            break
        if precedent_f * fq < 0:
            croisement = (precedent_q, q)
            break
        precedent_q, precedent_f = q, fq
    if croisement is None:
        raise ElectromecaniqueError(
            "pas d'intersection pompe/réseau dans la plage de la courbe pompe "
            f"(f({q_min})={f_min:.4f}, f({q_max})={f_max:.4f})")
    qa, qb = croisement
    # Dichotomie (50 itérations : précision bien meilleure que le millième)
    fa = f(qa)
    for _ in range(50):
        qm = 0.5 * (qa + qb)
        fm = f(qm)
        if fa * fm <= 0:
            qb = qm
        else:
            qa, fa = qm, fm
    q_star = 0.5 * (qa + qb)
    h_star = h0 + k * q_star * q_star
    return {"debit_m3_h": q_star, "hmt_m": h_star}


# ---------------------------------------------------------------------------
# Lois de similitude (pompe / ventilateur centrifuges)
# ---------------------------------------------------------------------------

def similitude_vitesse(q1_m3_h: float, h1_m: float, p1_kw: float,
                      n1_tr_min: float, n2_tr_min: float) -> Dict[str, float]:
    """Lois de similitude à diamètre de roue constant, entre vitesses N1 et N2 :
    Q2 = Q1 * N2/N1 ; H2 = H1 * (N2/N1)^2 ; P2 = P1 * (N2/N1)^3.

    q1_m3_h : débit au point 1 (m3/h) ; h1_m : hauteur au point 1 (m) ;
    p1_kw : puissance au point 1 (kW) ; n1/n2_tr_min : vitesses de rotation (tr/min).
    """
    r = _verifier_positif("n2_tr_min", n2_tr_min) / _verifier_positif("n1_tr_min", n1_tr_min)
    return {
        "q2_m3_h": q1_m3_h * r,
        "h2_m": h1_m * r * r,
        "p2_kw": p1_kw * r ** 3,
        "rapport_vitesse": r,
    }


def similitude_diametre(q1_m3_h: float, h1_m: float, p1_kw: float,
                        d1_mm: float, d2_mm: float) -> Dict[str, float]:
    """Lois de similitude à vitesse constante, entre diamètres de roue D1 et D2 :
    Q2 = Q1 * D2/D1 ; H2 = H1 * (D2/D1)^2 ; P2 = P1 * (D2/D1)^3 (approximations usuelles).

    d1_mm, d2_mm : diamètres de roue (mm).
    """
    r = _verifier_positif("d2_mm", d2_mm) / _verifier_positif("d1_mm", d1_mm)
    return {
        "q2_m3_h": q1_m3_h * r,
        "h2_m": h1_m * r * r,
        "p2_kw": p1_kw * r ** 3,
        "rapport_diametre": r,
    }


# ---------------------------------------------------------------------------
# Ventilateur centrifuge
# ---------------------------------------------------------------------------

def puissance_ventilateur(debit_m3_h: float, pression_totale_pa: float,
                          rendement_ventilateur: float,
                          rho_kg_m3: float = 1.2) -> float:
    """Puissance à l'arbre d'un ventilateur (kW) : P = Q * dP / eta / 3.6e6.

    debit_m3_h : débit (m3/h) ; pression_totale_pa : pression totale (Pa) ;
    rendement_ventilateur : rendement global (0 < eta <= 1) ;
    rho_kg_m3 : masse volumique de l'air (kg/m3, ~1.2 à 20 °C) — informatif,
    la pression totale intègre déjà la masse volumique.
    """
    q = _verifier_positif("debit_m3_h", debit_m3_h)
    dp = _verifier_positif("pression_totale_pa", pression_totale_pa)
    eta = _verifier_positif("rendement_ventilateur", rendement_ventilateur)
    if eta > 1.0:
        raise ElectromecaniqueError(f"rendement_ventilateur doit être <= 1 (reçu : {eta})")
    return q * dp / 3_600_000.0 / eta


def rendement_ventilateur(puissance_arbre_kw: float, debit_m3_h: float,
                          pression_totale_pa: float) -> float:
    """Rendement d'un ventilateur : eta = Q * dP / (3.6e6 * P_arbre)."""
    p = _verifier_positif("puissance_arbre_kw", puissance_arbre_kw)
    return debit_m3_h * pression_totale_pa / 3_600_000.0 / p


# ---------------------------------------------------------------------------
# Réducteur
# ---------------------------------------------------------------------------

def rapport_reducteur(vitesse_entree_tr_min: float, vitesse_sortie_tr_min: float) -> float:
    """Rapport de réduction i = N_entree / N_sortie (> 1 pour un réducteur)."""
    n_in = _verifier_positif("vitesse_entree_tr_min", vitesse_entree_tr_min)
    n_out = _verifier_positif("vitesse_sortie_tr_min", vitesse_sortie_tr_min)
    return n_in / n_out


def couple_sortie_reducteur(couple_entree_nm: float, rapport_i: float,
                            rendement_reducteur: float) -> Dict[str, float]:
    """Couple en sortie de réducteur (N.m) : C_sortie = C_entree * i * eta.

    couple_entree_nm : couple appliqué à l'arbre rapide (N.m) ;
    rapport_i : rapport de réduction i = N_in/N_out ;
    rendement_reducteur : rendement du réducteur (0 < eta <= 1).
    """
    c_in = _verifier_positif("couple_entree_nm", couple_entree_nm)
    i = _verifier_positif("rapport_i", rapport_i)
    eta = _verifier_positif("rendement_reducteur", rendement_reducteur)
    if eta > 1.0:
        raise ElectromecaniqueError(f"rendement_reducteur doit être <= 1 (reçu : {eta})")
    c_out = c_in * i * eta
    return {
        "couple_entree_nm": c_in,
        "rapport_i": i,
        "rendement": eta,
        "couple_sortie_nm": c_out,
    }


def dimensionner_reducteur(vitesse_entree_tr_min: float, vitesse_sortie_tr_min: float,
                           couple_entree_nm: float, rendement_reducteur: float) -> Dict[str, Any]:
    """Dimensionne un réducteur depuis les vitesses : rapport i = N_in/N_out puis
    C_sortie = C_in * i * eta. Retourne aussi la puissance en sortie (kW)."""
    i = rapport_reducteur(vitesse_entree_tr_min, vitesse_sortie_tr_min)
    c_in = _verifier_positif("couple_entree_nm", couple_entree_nm)
    eta = _verifier_positif("rendement_reducteur", rendement_reducteur)
    if eta > 1.0:
        raise ElectromecaniqueError(f"rendement_reducteur doit être <= 1 (reçu : {eta})")
    c_out = c_in * i * eta
    n_out = float(vitesse_sortie_tr_min)
    p_out_kw = c_out * (2.0 * math.pi * n_out / 60.0) / 1000.0
    return {
        "rapport_i": i,
        "vitesse_entree_tr_min": float(vitesse_entree_tr_min),
        "vitesse_sortie_tr_min": n_out,
        "couple_entree_nm": c_in,
        "couple_sortie_nm": c_out,
        "rendement": eta,
        "puissance_sortie_kw": p_out_kw,
    }


# ---------------------------------------------------------------------------
# Moteur asynchrone triphasé
# ---------------------------------------------------------------------------

def courant_nominal(puissance_kw: float, tension_v: float, rendement_moteur: float,
                    cos_phi: float) -> float:
    """Courant nominal (A) d'un moteur triphasé : I = P / (sqrt(3) * U * eta * cos_phi).

    puissance_kw : puissance utile à l'arbre (kW) ; tension_v : tension composée (V,
    400 V en triphasé 230/400) ; rendement_moteur et cos_phi : 0 < x <= 1.
    """
    p = _verifier_positif("puissance_kw", puissance_kw) * 1000.0  # W
    u = _verifier_positif("tension_v", tension_v)
    eta = _verifier_positif("rendement_moteur", rendement_moteur)
    cos = _verifier_positif("cos_phi", cos_phi)
    if eta > 1.0:
        raise ElectromecaniqueError(f"rendement_moteur doit être <= 1 (reçu : {eta})")
    if cos > 1.0:
        raise ElectromecaniqueError(f"cos_phi doit être <= 1 (reçu : {cos})")
    return p / (math.sqrt(3.0) * u * eta * cos)


def courant_demarrage_direct(courant_nominal_a: float) -> Dict[str, float]:
    """Courant de démarrage direct (A) : I_d ≈ k * I_n avec k dans [5, 7].

    Retourne les bornes min (k=5), max (k=7) et la valeur moyenne (k=6).
    """
    i_n = _verifier_positif("courant_nominal_a", courant_nominal_a)
    return {
        "courant_nominal_a": i_n,
        "k_min": K_DEMARRAGE_MIN,
        "k_max": K_DEMARRAGE_MAX,
        "demarrage_min_a": K_DEMARRAGE_MIN * i_n,
        "demarrage_max_a": K_DEMARRAGE_MAX * i_n,
        "demarrage_moyen_a": K_DEMARRAGE_MOYEN * i_n,
    }


def demarrage_etoile_triangle(puissance_kw: float, tension_v: float, rendement_moteur: float,
                              cos_phi: float, limite_demarrage_a: float) -> Dict[str, Any]:
    """Choix du mode de démarrage d'un moteur triphasé.

    En couplage étoile, le courant de démarrage est divisé par 3 par rapport au
    démarrage direct en triangle. Règle retenue : démarrage direct si I_dem_max
    (k=7) <= limite_demarrage_a ; sinon étoile-triangle si I_dem_max/3 <= limite ;
    sinon aucun des deux (démarreur progressif nécessaire).

    limite_demarrage_a : courant maximal admissible au démarrage sur le réseau (A).
    """
    i_n = courant_nominal(puissance_kw, tension_v, rendement_moteur, cos_phi)
    dem = courant_demarrage_direct(i_n)
    i_direct_max = dem["demarrage_max_a"]
    i_etoile_max = i_direct_max / 3.0
    lim = _verifier_positif("limite_demarrage_a", limite_demarrage_a)
    direct_ok = i_direct_max <= lim
    etoile_ok = (not direct_ok) and i_etoile_max <= lim
    if direct_ok:
        mode = "direct"
    elif etoile_ok:
        mode = "etoile-triangle"
    else:
        mode = "demarreur_progressif_requis"
    return {
        "puissance_kw": float(puissance_kw),
        "courant_nominal_a": i_n,
        "demarrage_direct_max_a": i_direct_max,
        "demarrage_etoile_max_a": i_etoile_max,
        "limite_demarrage_a": lim,
        "mode_retenu": mode,
        "direct_ok": direct_ok,
        "etoile_triangle_ok": etoile_ok,
    }


def section_cable_triphase(courant_a: float, longueur_m: float,
                           chute_tension_pct: float = 3.0,
                           tension_v: float = 400.0,
                           resistivite_ohm_mm2_m: float = RESISTIVITE_CUIVRE_OHM_MM2_M) -> Dict[str, Any]:
    """Section de câble cuivre triphasé (mm2) par chute de tension admissible.

    En triphasé : dU = sqrt(3) * rho * L * I / S, donc S = sqrt(3) * rho * L * I / dU.
    La section retenue est la plus petite de la gamme normalisée >= S calculee.
    (Calcul local indicatif ; le dimensionnement final relève du domaine électricité :
    intensité admissible, mode de pose, échauffement, protection.)

    courant_a : courant de ligne (A) ; longueur_m : longueur du câble (m) ;
    chute_tension_pct : chute de tension admissible (%) ; tension_v : tension composée (V).
    """
    i = _verifier_positif("courant_a", courant_a)
    long = _verifier_positif("longueur_m", longueur_m)
    pct = _verifier_positif("chute_tension_pct", chute_tension_pct)
    u = _verifier_positif("tension_v", tension_v)
    rho = _verifier_positif("resistivite_ohm_mm2_m", resistivite_ohm_mm2_m)
    du = u * pct / 100.0
    s_calc = math.sqrt(3.0) * rho * long * i / du
    section = _gamme_au_dessus(s_calc, GAMME_SECTIONS_MM2)
    chute_reelle_pct = math.sqrt(3.0) * rho * long * i / section / u * 100.0
    return {
        "courant_a": i,
        "longueur_m": long,
        "section_calculee_mm2": s_calc,
        "section_retenue_mm2": section,
        "chute_tension_reelle_pct": chute_reelle_pct,
        "chute_tension_max_pct": pct,
    }


# ---------------------------------------------------------------------------
# Accouplement moteur / machine
# ---------------------------------------------------------------------------

def couple_transmissible_accouplement(couple_moteur_nm: float,
                                      facteur_service: float = 1.5) -> float:
    """Couple maximal transmissible par l'accouplement (N.m) : C = C_moteur * facteur_service.

    Le facteur de service (1.5 par défaut) couvre les à-coups et le couple de
    démarrage ; à valider selon la fiche constructeur de l'accouplement.
    """
    c = _verifier_positif("couple_moteur_nm", couple_moteur_nm)
    fs = _verifier_positif("facteur_service", facteur_service)
    return c * fs


# Désalignement maximal indicatif selon le diamètre d'arbre (valeurs usuelles
# constructeurs ; à valider selon la taille et le type d'accouplement élastique).
_DESALIGNEMENT_RADIAL_MM = ((35.0, 0.05), (65.0, 0.08), (100.0, 0.10),
                            (160.0, 0.15), (float("inf"), 0.20))
_DESALIGNEMENT_ANGULAIRE_MRAD = ((35.0, 0.5), (65.0, 0.8), (100.0, 1.0),
                                 (160.0, 1.5), (float("inf"), 2.0))


def desalignement_max(diametre_arbre_mm: float, type_desalignement: str = "radial") -> Dict[str, Any]:
    """Désalignement maximal admissible d'un accouplement selon le diamètre d'arbre.

    type_desalignement : "radial" (mm, excentration) ou "angulaire" (mrad).
    """
    d = _verifier_positif("diametre_arbre_mm", diametre_arbre_mm)
    t = type_desalignement.strip().lower()
    if t == "radial":
        table, unite = _DESALIGNEMENT_RADIAL_MM, "mm"
    elif t == "angulaire":
        table, unite = _DESALIGNEMENT_ANGULAIRE_MRAD, "mrad"
    else:
        raise ElectromecaniqueError(f"type_desalignement inconnu : {type_desalignement!r} (radial|angulaire)")
    for seuil, val in table:
        if d <= seuil:
            return {"diametre_arbre_mm": d, "type": t, "desalignement_max": val, "unite": unite}
    raise ElectromecaniqueError("diamètre hors table")
