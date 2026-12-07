"""Skills du domaine électromécanique (C26, lot 9) : définitions enregistrées dans le
registre global de skills à l'intégration (format inspiré de espaces/skills.py
BUILTIN_SKILLS, contrat du registre : id, description, params, write, confiance).

Niveaux de confiance (0..4, voir espaces/skills.py) :
  - 1 : formules hydrauliques/électromécaniques exactes et déterministes ;
  - 3 : choix et dimensionnement (courbe de pompe, marge moteur, mode de démarrage,
        désalignement) à valider par l'utilisateur.

Chaque entrée : {"id", "description", "params", "write", "confiance", "handler"}.
Les handlers appellent hermes_local.espaces.electromecanique (stdlib uniquement,
100 % déterministe, aucun appel LLM). Python 3.12+.
"""

from typing import Any, Dict, List

from hermes_local.espaces import electromecanique as em


def _skill_pompe_puissance(debit_m3_h: float, hmt_m: float, rho_kg_m3: float = 1000.0,
                           rendement_pompe: float = 0.75, marge_pct: float = 15.0) -> Dict[str, Any]:
    """Puissances hydraulique, arbre et moteur normalisé d'une pompe centrifuge."""
    p_hyd = em.puissance_hydraulique(debit_m3_h, hmt_m, rho_kg_m3)
    p_arbre = em.puissance_arbre(debit_m3_h, hmt_m, rendement_pompe, rho_kg_m3)
    moteur = em.puissance_moteur(debit_m3_h, hmt_m, rendement_pompe, marge_pct, rho_kg_m3)
    return {"puissance_hydraulique_kw": p_hyd, "puissance_arbre_kw": p_arbre,
            "moteur": moteur}


def _skill_npsh(patm_m: float, hauteur_aspiration_m: float, pertes_charge_m: float,
                pvapeur_m: float, npsh_requis_m: float, marge_securite_m: float = 0.5) -> Dict[str, Any]:
    """NPSH disponible en aspiration et marge de sécurité vs NPSH requis."""
    dispo = em.npsh_disponible(patm_m, hauteur_aspiration_m, pertes_charge_m, pvapeur_m)
    return em.npsh_evaluation(dispo, npsh_requis_m, marge_securite_m)


def _skill_point_fonctionnement(courbe_pompe: str, h0_m: float, k_reseau: float) -> Dict[str, Any]:
    """Point de fonctionnement pompe/réseau. courbe_pompe : 'Q:H,Q:H,...' (m3/h, m)."""
    pts = []
    for paire in courbe_pompe.split(","):
        q, h = paire.split(":")
        pts.append((float(q.strip()), float(h.strip())))
    return em.point_fonctionnement(pts, h0_m, k_reseau)


def _skill_similitude(q1_m3_h: float, h1_m: float, p1_kw: float,
                      n1_tr_min: float = 0.0, n2_tr_min: float = 0.0,
                      d1_mm: float = 0.0, d2_mm: float = 0.0) -> Dict[str, Any]:
    """Lois de similitude : mode vitesse si n1/n2 fournis, sinon mode diamètre d1/d2."""
    if n1_tr_min > 0 and n2_tr_min > 0:
        res = em.similitude_vitesse(q1_m3_h, h1_m, p1_kw, n1_tr_min, n2_tr_min)
        res["mode"] = "vitesse"
        return res
    if d1_mm > 0 and d2_mm > 0:
        res = em.similitude_diametre(q1_m3_h, h1_m, p1_kw, d1_mm, d2_mm)
        res["mode"] = "diametre"
        return res
    raise em.ElectromecaniqueError("fournir n1/n2 (vitesse) ou d1/d2 (diamètre)")


def _skill_reducteur(vitesse_entree_tr_min: float, vitesse_sortie_tr_min: float,
                     couple_entree_nm: float, rendement: float = 0.95) -> Dict[str, Any]:
    """Réducteur : rapport i = N_in/N_out, couple sortie = C_in * i * eta."""
    return em.dimensionner_reducteur(vitesse_entree_tr_min, vitesse_sortie_tr_min,
                                     couple_entree_nm, rendement)


def _skill_moteur(puissance_kw: float, tension_v: float = 400.0, rendement: float = 0.9,
                  cos_phi: float = 0.85, limite_demarrage_a: float = 0.0) -> Dict[str, Any]:
    """Moteur triphasé : I_n, plage de démarrage direct, et mode de démarrage si limite fournie."""
    i_n = em.courant_nominal(puissance_kw, tension_v, rendement, cos_phi)
    res: Dict[str, Any] = {"courant_nominal_a": i_n,
                           "demarrage_direct": em.courant_demarrage_direct(i_n)}
    if limite_demarrage_a > 0:
        res["demarrage"] = em.demarrage_etoile_triangle(puissance_kw, tension_v, rendement,
                                                        cos_phi, limite_demarrage_a)
    return res


def _skill_ventilateur(debit_m3_h: float, pression_totale_pa: float,
                       rendement_ventilateur: float = 0.7) -> Dict[str, Any]:
    """Puissance à l'arbre d'un ventilateur centrifuge (kW)."""
    p = em.puissance_ventilateur(debit_m3_h, pression_totale_pa, rendement_ventilateur)
    return {"puissance_arbre_kw": p}


def _skill_accouplement(couple_moteur_nm: float, facteur_service: float = 1.5,
                        diametre_arbre_mm: float = 0.0,
                        type_desalignement: str = "radial") -> Dict[str, Any]:
    """Couple transmissible par l'accouplement et désalignement max si diamètre fourni."""
    res: Dict[str, Any] = {
        "couple_transmissible_nm": em.couple_transmissible_accouplement(couple_moteur_nm, facteur_service),
    }
    if diametre_arbre_mm > 0:
        res["desalignement_max"] = em.desalignement_max(diametre_arbre_mm, type_desalignement)
    return res


SKILLS_ELECTROMECANIQUE: List[Dict[str, Any]] = [
    {
        "id": "electromec_pompe_puissance",
        "description": "Puissances hydraulique (kW), à l'arbre et moteur normalisé (gamme IEC) d'une pompe centrifuge",
        "params": {"debit_m3_h": "float", "hmt_m": "float", "rho_kg_m3": "float",
                   "rendement_pompe": "float", "marge_pct": "float"},
        "write": False,
        "confiance": 1,
        "handler": _skill_pompe_puissance,
    },
    {
        "id": "electromec_npsh",
        "description": "NPSH disponible (mCE) en aspiration et marge de sécurité anti-cavitation vs NPSH requis",
        "params": {"patm_m": "float", "hauteur_aspiration_m": "float", "pertes_charge_m": "float",
                   "pvapeur_m": "float", "npsh_requis_m": "float", "marge_securite_m": "float"},
        "write": False,
        "confiance": 1,
        "handler": _skill_npsh,
    },
    {
        "id": "electromec_point_fonctionnement",
        "description": "Point de fonctionnement : intersection courbe pompe 'Q:H,...' et courbe réseau H0 + k Q^2 (choix de courbe à valider)",
        "params": {"courbe_pompe": "str", "h0_m": "float", "k_reseau": "float"},
        "write": False,
        "confiance": 3,
        "handler": _skill_point_fonctionnement,
    },
    {
        "id": "electromec_similitude",
        "description": "Lois de similitude centrifuges : Q∝N, H∝N^2, P∝N^3 (vitesse) ou ∝D, ∝D^2, ∝D^3 (diamètre roue)",
        "params": {"q1_m3_h": "float", "h1_m": "float", "p1_kw": "float",
                   "n1_tr_min": "float", "n2_tr_min": "float", "d1_mm": "float", "d2_mm": "float"},
        "write": False,
        "confiance": 1,
        "handler": _skill_similitude,
    },
    {
        "id": "electromec_reducteur",
        "description": "Réducteur : rapport i = N_in/N_out et couple de sortie C_in * i * eta",
        "params": {"vitesse_entree_tr_min": "float", "vitesse_sortie_tr_min": "float",
                   "couple_entree_nm": "float", "rendement": "float"},
        "write": False,
        "confiance": 1,
        "handler": _skill_reducteur,
    },
    {
        "id": "electromec_moteur",
        "description": "Moteur asynchrone triphasé : courant nominal I_n = P/(√3 U η cosφ), plage de démarrage direct 5-7×I_n, mode direct/étoile-triangle selon limite réseau",
        "params": {"puissance_kw": "float", "tension_v": "float", "rendement": "float",
                   "cos_phi": "float", "limite_demarrage_a": "float"},
        "write": False,
        "confiance": 3,
        "handler": _skill_moteur,
    },
    {
        "id": "electromec_ventilateur",
        "description": "Puissance à l'arbre (kW) d'un ventilateur centrifuge : P = Q·Δp/η/3.6e6",
        "params": {"debit_m3_h": "float", "pression_totale_pa": "float", "rendement_ventilateur": "float"},
        "write": False,
        "confiance": 1,
        "handler": _skill_ventilateur,
    },
    {
        "id": "electromec_accouplement",
        "description": "Accouplement : couple transmissible = C_moteur × facteur de service ; désalignement max (radial/angulaire) selon le diamètre d'arbre",
        "params": {"couple_moteur_nm": "float", "facteur_service": "float",
                   "diametre_arbre_mm": "float", "type_desalignement": "str"},
        "write": False,
        "confiance": 3,
        "handler": _skill_accouplement,
    },
]
