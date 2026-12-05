"""Skills métier transverses : métrologie, conformité, nutriments, restitution.

Niveau 1 (déterministe, pur Python) sauf mention contraire. 100 % local.
"""
import json
from typing import Any, Dict, List


class EauxMetierError(Exception):
    pass


# Masses équivalentes (g/meq) pour la balance ionique
_EQ = {"ca": 20.04, "mg": 12.155, "na": 22.99, "k": 39.10,
       "hco3": 61.02, "so4": 48.03, "cl": 35.45, "no3": 62.00}



_CONVENTIONS_LQ = ("0", "lq_2", "lq")

# alias canoniques LQ : clé courte Sandre -> nom complet de paramètre skill
_ALIAS_LQ = {
    "dco": "dco_mg_l", "dbo5": "dbo5_mg_l", "mes": "mes_mg_l",
    "ngl": "ntk_mg_l", "nh4": "n_nh4_mg_l", "no3": "no3_mg_l",
    "pt": "ptot_mg_l", "po4": "po4_mg_l", "ptot": "ptot_mg_l", "ntk": "ntk_mg_l",
}


def _appliquer_lq(valeur: float, lq_mg_l: float, convention_lq: str, explicite: bool = False) -> tuple:
    """Applique la convention de censure < LQ. Retourne (valeur, trace).

    explicite=True (LQ fournie pour ce paramètre, ex. export labo '< 30') :
    une valeur égale à la LQ est aussi censurée (c'est un '< LQ' rapporté).
    """
    if lq_mg_l > 0 and (valeur < lq_mg_l or (explicite and valeur == lq_mg_l)):
        conv = convention_lq.strip().lower() or "lq_2"
        if conv not in _CONVENTIONS_LQ:
            raise EauxMetierError(f"convention_lq : {_CONVENTIONS_LQ}")
        corrigee = {"0": 0.0, "lq_2": lq_mg_l / 2.0, "lq": lq_mg_l}[conv]
        return corrigee, f"<{lq_mg_l} mg/L -> {corrigee} (convention {conv})"
    return valeur, None

def coherence_analyse(ca_mg_l: float = 0.0, mg_mg_l: float = 0.0, na_mg_l: float = 0.0,
                      k_mg_l: float = 0.0, hco3_mg_l: float = 0.0, so4_mg_l: float = 0.0,
                      cl_mg_l: float = 0.0, no3_mg_l: float = 0.0,
                      dco_mg_l: float = 0.0, dbo5_mg_l: float = 0.0,
                      ntk_mg_l: float = 0.0, n_nh4_mg_l: float = 0.0,
                      ptot_mg_l: float = 0.0, po4_mg_l: float = 0.0, mes_mg_l: float = 0.0,
                      conduc_mes_us_cm: float = 0.0,
                      lq_mg_l: float = 0.0, convention_lq: str = "lq_2",
                      lqs_par_parametre: str = "", id_site: str = "",
                      point_mesure: str = "", debit_m3_j: float = 0.0) -> Dict[str, Any]:
    """Audit physico-chimique d'un bulletin d'analyse avant tout calcul (niveau 1).

    - Balance ionique : delta = (cations - anions) / (cations + anions), alerte > 5 %.
    - Ratios structurels : DCO >= DBO5, NTK >= N-NH4, Ptot >= P-PO4.
    - Conductivité mesurée vs théorique (~100 µS/cm par meq/L d'ions majeurs).
    """
    cations = sum(v / _EQ[k] for k, v in (("ca", ca_mg_l), ("mg", mg_mg_l),
                                          ("na", na_mg_l), ("k", k_mg_l)))  # meq/L
    anions = sum(v / _EQ[k] for k, v in (("hco3", hco3_mg_l), ("so4", so4_mg_l),
                                         ("cl", cl_mg_l), ("no3", no3_mg_l)))
    total = cations + anions
    balance = (cations - anions) / total if total > 0 else 0.0
    # convention < LQ tracée (première source d'écart sur les bilans de rejet)
    # lqs_par_parametre (ex: "dco=30,ptot=0.05") prioritaire sur le scalaire lq_mg_l
    lqs = {}
    if lqs_par_parametre.strip():
        for _p in lqs_par_parametre.split(","):
            if "=" in _p:
                _k, _v = _p.split("=", 1)
                _k = _k.strip()
                # accepte clé courte (dco) ou nom complet (dco_mg_l) indifféremment
                _k = _ALIAS_LQ.get(_k, _k)
                if not _k.endswith("_mg_l"):
                    _k = _k + "_mg_l"
                lqs[_k] = float(_v.strip())
    traces_lq = []
    for _nom, _val in (("dco_mg_l", dco_mg_l), ("dbo5_mg_l", dbo5_mg_l),
                       ("ntk_mg_l", ntk_mg_l), ("ptot_mg_l", ptot_mg_l)):
        _lq = lqs.get(_nom, lq_mg_l)  # clés déjà normalisées en _mg_l
        _c, _t = _appliquer_lq(_val, _lq, convention_lq, explicite=_nom in lqs)
        if _t:
            traces_lq.append(f"{_nom}: {_t}")
        if _nom == "dco_mg_l": dco_mg_l = _c
        elif _nom == "dbo5_mg_l": dbo5_mg_l = _c
        elif _nom == "ntk_mg_l": ntk_mg_l = _c
        elif _nom == "ptot_mg_l": ptot_mg_l = _c
    checks = {
        "dco_ge_dbo5": dco_mg_l >= dbo5_mg_l,
        "ntk_ge_n_nh4": ntk_mg_l >= n_nh4_mg_l,
        "ptot_ge_po4": ptot_mg_l >= po4_mg_l,
        "balance_ionique_5pct": abs(balance) <= 0.05,
    }
    conduc_theo = 100.0 * total  # µS/cm, approximation standard
    ecart_cond = None
    if conduc_mes_us_cm > 0 and conduc_theo > 0:
        ecart_cond = abs(conduc_mes_us_cm - conduc_theo) / conduc_theo
        checks["conductivite_coherente_20pct"] = ecart_cond <= 0.20
    alertes: List[str] = []
    if abs(balance) > 0.05:
        alertes.append(f"balance ionique {balance:.1%} > 5 % : analyse à vérifier")
    for nom, ok in checks.items():
        if not ok:
            alertes.append(f"ratio structurel non vérifié : {nom}")
    if ecart_cond is not None and ecart_cond > 0.20:
        alertes.append(f"conductivité mesurée vs théorique : écart {ecart_cond:.0%} > 20 %")
    return {
        "id_site": id_site or None,
        "point_mesure": point_mesure or None,
        "debit_m3_j": debit_m3_j or None,
        "lqs_par_parametre": lqs or None,
        "convention_lq": (convention_lq if traces_lq else None),
        "traces_lq": traces_lq,
        "balance_ionique_pct": round(balance * 100, 2),
        "cations_meq_l": round(cations, 4), "anions_meq_l": round(anions, 4),
        "conductivite_theorique_us_cm": round(conduc_theo, 1),
        "ecart_conductivite_pct": round(ecart_cond * 100, 1) if ecart_cond is not None else None,
        "checks": checks, "alertes": alertes, "coherent": not alertes,
    }


def conformite_rejet(debit_m3_j: float, dco_in_mg_l: float, dco_out_mg_l: float,
                     dbo5_in_mg_l: float, dbo5_out_mg_l: float,
                     mes_in_mg_l: float, mes_out_mg_l: float,
                     limite_dco_mg_l: float, limite_dbo5_mg_l: float, limite_mes_mg_l: float,
                     rendement_min_pct: float = 0.0) -> Dict[str, Any]:
    """Évaluation réglementaire d'un rejet (niveau 1) : concentrations vs limites + rendements.

    Attention : les limites réellement applicables dépendent des prescriptions du site
    (arrêté préfectoral) ; ce skill applique les seuils fournis en entrée.
    """
    if debit_m3_j <= 0:
        raise EauxMetierError("debit_m3_j > 0 requis")
    rend = {}
    for nom, cin, cout in (("dco", dco_in_mg_l, dco_out_mg_l),
                           ("dbo5", dbo5_in_mg_l, dbo5_out_mg_l),
                           ("mes", mes_in_mg_l, mes_out_mg_l)):
        rend[nom] = round(100.0 * (cin - cout) / cin, 2) if cin > 0 else None
    depassements = {
        "dco": dco_out_mg_l > limite_dco_mg_l,
        "dbo5": dbo5_out_mg_l > limite_dbo5_mg_l,
        "mes": mes_out_mg_l > limite_mes_mg_l,
    }
    flux_kg_j = {k: round(debit_m3_j * v / 1000.0, 3) for k, v in
                 (("dco", dco_out_mg_l), ("dbo5", dbo5_out_mg_l), ("mes", mes_out_mg_l))}
    rend_ok = all(r is None or r >= rendement_min_pct for r in rend.values())
    return {
        "rendements_pct": rend, "rendement_min_exige_pct": rendement_min_pct,
        "depassements": depassements, "flux_rejetes_kg_j": flux_kg_j,
        "conforme": (not any(depassements.values())) and rend_ok,
    }


def nutriments(debit_m3_j: float, dbo5_kg_j: float, ntk_in_mg_l: float, ptot_in_mg_l: float,
               ratio_cible: str = "100:5:1") -> Dict[str, Any]:
    """Besoins en nutriments C/N/P selon un ratio cible (ex. 100:5:1 aérobie) — niveau 1.

    Retourne les besoins en kg/j, les disponibilités et les déficits à supplémenter.
    """
    try:
        c, n, p = (float(x) for x in ratio_cible.split(":"))
    except ValueError as e:
        raise EauxMetierError("ratio_cible au format '100:5:1'") from e
    if c <= 0 or n < 0 or p < 0:
        raise EauxMetierError("ratio_cible : valeurs positives requise (C > 0)")
    besoin_n = dbo5_kg_j * n / c
    besoin_p = dbo5_kg_j * p / c
    dispo_n = debit_m3_j * ntk_in_mg_l / 1000.0
    dispo_p = debit_m3_j * ptot_in_mg_l / 1000.0
    return {
        "ratio_cible": ratio_cible,
        "besoin_n_kg_j": round(besoin_n, 3), "besoin_p_kg_j": round(besoin_p, 3),
        "disponible_n_kg_j": round(dispo_n, 3), "disponible_p_kg_j": round(dispo_p, 3),
        "deficit_n_kg_j": round(max(0.0, besoin_n - dispo_n), 3),
        "deficit_p_kg_j": round(max(0.0, besoin_p - dispo_p), 3),
    }


def note_calcul(fiche_json: str) -> Dict[str, Any]:
    """Génère une note de calcul Markdown à partir d'une fiche_calcul JSON (restitution).

    Parcourt tracabilite_amont si présent. Ne modifie jamais la fiche d'origine.
    """
    try:
        fiche = json.loads(fiche_json)
    except json.JSONDecodeError as e:
        raise EauxMetierError("fiche_json invalide") from e
    if "resultat" not in fiche or "confiance" not in fiche:
        raise EauxMetierError("fiche_json ne ressemble pas à une fiche_calcul")
    lignes = [
        f"# Note de calcul — {fiche.get('modele', 'skill')}",
        "",
        f"- id_fiche : `{fiche.get('id_fiche', '')}`",
        f"- horodatage : {fiche.get('horodatage', '')}",
        f"- version_code : `{fiche.get('version_code', '')}`",
        f"- confiance : **{fiche.get('confiance')}** — {fiche.get('confiance_definition', '')}",
        "",
        "## Entrées",
        "```json", json.dumps(fiche.get("entrees", {}), ensure_ascii=False, indent=2), "```",
        "",
        "## Résultat",
        "```json", json.dumps(fiche.get("resultat", {}), ensure_ascii=False, indent=2), "```",
    ]
    if fiche.get("hypotheses"):
        lignes += ["", "## Hypothèses",
                   "```json", json.dumps(fiche["hypotheses"], ensure_ascii=False, indent=2), "```"]
    if fiche.get("marges"):
        lignes += ["", "## Marges",
                   "```json", json.dumps(fiche["marges"], ensure_ascii=False, indent=2), "```"]
    if fiche.get("tracabilite_amont"):
        lignes += ["", "## Traçabilité amont", *[f"- `{i}`" for i in fiche["tracabilite_amont"]]]
    if fiche.get("warnings"):
        lignes += ["", "## Avertissements", *[f"- {w}" for w in fiche["warnings"]]]
    if fiche.get("verifications"):
        lignes += ["", "## Vérifications",
                   "```json", json.dumps(fiche["verifications"], ensure_ascii=False, indent=2), "```"]
    md = "\n".join(lignes) + "\n"
    return {"format": "markdown", "note": md, "taille_octets": len(md.encode("utf-8"))}
