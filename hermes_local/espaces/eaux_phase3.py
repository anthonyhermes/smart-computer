"""Phase 3 — Domaines d'extension : dynamique, incertitude, reuse, ACV, données, conception, réseau.

Pur Python (stdlib uniquement) pour rester 100 % local et sans dépendance lourde.
Les moteurs externes (WNTR, PySWMM, DWSIM, SALib, Brightway2, QSDsan) restent des
domaines futurs : un skill les appelant lève une erreur claire s'il est absent.
"""
import json
import math
import os
import sqlite3
from typing import Any, Dict, List


class EauxPhase3Error(Exception):
    pass


# ------------------------------------------------------------- dynamique
def dynamique(volume_m3: float, debit_m3_j: float, s_in_mg_l: float, k_j: float,
              s0_mg_l: float = 0.0, horizon_h: float = 24.0, pas_min: float = 30.0) -> Dict[str, Any]:
    """Bassin parfaitement mélangé, cinétique du 1er ordre S' = -k·S (Euler explicite).

    Niveau 3 (régime transitoire simplifié, non calé).
    """
    if min(volume_m3, debit_m3_j, horizon_h, pas_min) <= 0 or k_j < 0:
        raise EauxPhase3Error("volume_m3, debit_m3_j, horizon_h, pas_min > 0 ; k_j >= 0")
    dt_j = pas_min / 60.0 / 24.0
    q_j = debit_m3_j
    s = s0_mg_l
    t_h = 0.0
    courbe = []
    while t_h <= horizon_h + 1e-9:
        courbe.append({"t_h": round(t_h, 2), "s_mg_l": round(s, 3)})
        # bilan : V·dS/dt = Q·(Sin - S) - V·k·S
        ds = (q_j * (s_in_mg_l - s) - volume_m3 * k_j * s) / volume_m3 * dt_j
        s += ds
        t_h += pas_min / 60.0
    s_permanent = q_j * s_in_mg_l / (q_j + volume_m3 * k_j)
    return {"modele": "CSTR 1er ordre, Euler explicite", "pas_min": pas_min,
            "horizon_h": horizon_h, "points": len(courbe),
            "s_final_mg_l": round(s, 3), "s_permanent_theorique_mg_l": round(s_permanent, 3),
            "courbe": courbe[:: max(1, len(courbe) // 25)]}


# ------------------------------------------------------- colmatage (Hermia)
def colmatage(temps_min: str, flux_lmh: str, modele: str = "gateau") -> Dict[str, Any]:
    """Lois de Hermia : blocage complet, standard, intermédiaire, gâteau (niveau 3).

    t (min) et J (LMH) séparés par virgules. Ajuste J²=f(t) ou t/J² selon le modèle
    par régression linéaire simple (pur Python).
    """
    try:
        t = [float(x) for x in temps_min.split(",") if x.strip()]
        j = [float(x) for x in flux_lmh.split(",") if x.strip()]
    except ValueError as e:
        raise EauxPhase3Error("temps_min / flux_lmh : nombres séparés par virgules") from e
    if len(t) != len(j) or len(t) < 2:
        raise EauxPhase3Error("deux points minimum, listes de même longueur")
    m = modele.strip().lower()
    # forme linéaire de Hermia : pour 'gateau' et 'standard' : t/J^2 = a + b·t ; complet: ln J = ln J0 - k t
    xs, ys = [], []
    for ti, ji in zip(t, j):
        if ji <= 0:
            raise EauxPhase3Error("flux_lmh > 0 requis")
        if m in ("gateau", "standard", "intermediaire"):
            n = {"gateau": 2.0, "standard": 1.5, "intermediaire": 1.0}[m]
            xs.append(ti)
            ys.append(ti / ji ** n)
        elif m == "complet":
            xs.append(ti)
            ys.append(math.log(ji))
        else:
            raise EauxPhase3Error("modele : complet|standard|intermediaire|gateau")
    n = len(xs)
    sx, sy = sum(xs), sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys))
    denom = n * sxx - sx * sx
    if denom == 0:
        raise EauxPhase3Error("points confondus")
    b = (n * sxy - sx * sy) / denom
    a = (sy - b * sx) / n
    y_moy = sy / n
    ss_tot = sum((y - y_moy) ** 2 for y in ys)
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else None
    return {"modele_hermia": m, "pente_b": round(b, 6), "ordonnee_a": round(a, 6),
            "r2": round(r2, 4) if r2 is not None else None,
            "diagnostic": ("gâteau dominant" if m == "gateau" and (r2 or 0) > 0.9 else
                           "ajuster le modèle (R² faible)" if (r2 or 1) < 0.9 else "modèle acceptable")}


# ------------------------------------------------------------ incertitude
def incertitude(skill_id: str, param: str, valeur: float, delta_pct: float = 15.0) -> Dict[str, Any]:
    """Enveloppe d'incertitude ±delta_pct sur un paramètre : min/max du 1er résultat numérique (niveau 3).

    Wrapper déterministe autour de eaux_sensibilite ; SALib (Sobol) reste un domaine futur
    pour l'analyse globale multi-variables.
    """
    from hermes_local.espaces.eaux_exploitation import sensibilite
    res = sensibilite(skill_id, param, valeur, delta_pct)
    eh, eb = res["ecart_haut_pct"], res["ecart_bas_pct"]
    return {"skill": skill_id, "param": param, "valeur_nominale": valeur,
            "delta_pct": delta_pct,
            "enveloppe_pct": {"haut": eh, "bas": eb},
            "note": "incertitude locale (1 variable) ; SALib prévu pour l'analyse globale"}


# ------------------------------------------------------------------ pinch
def pinch(demandes_m3_j: str, concentrations_mg_l: str, limite_reuse_mg_l: float) -> Dict[str, Any]:
    """Water pinch simplifié : cascades de réutilisation entre procédés (niveau 3).

    demandes_m3_j et concentrations_mg_l : listes séparées par virgules (même longueur).
    Réutilise un flux amont si sa concentration <= limite_reuse_mg_l.
    """
    try:
        q = [float(x) for x in demandes_m3_j.split(",") if x.strip()]
        c = [float(x) for x in concentrations_mg_l.split(",") if x.strip()]
    except ValueError as e:
        raise EauxPhase3Error("listes numériques séparées par virgules") from e
    if len(q) != len(c) or not q:
        raise EauxPhase3Error("listes de même longueur > 0 requis")
    if limite_reuse_mg_l < 0:
        raise EauxPhase3Error("limite_reuse_mg_l >= 0 requis")
    besoin_neuf = 0.0
    reuti = 0.0
    dispo = 0.0  # eau disponible en cascade (provenant des procédés amont)
    detail = []
    for i, (qi, ci) in enumerate(zip(q, c)):
        dispo_i = min(dispo, qi)
        neuf = qi - dispo_i
        besoin_neuf += neuf
        reuti += dispo_i
        # le procédé i rejette son débit avec sa concentration propre
        dispo = qi if ci <= limite_reuse_mg_l else 0.0
        detail.append({"procédé": i + 1, "demande_m3_j": qi, "reutilise_m3_j": round(dispo_i, 2),
                       "eau_neuve_m3_j": round(neuf, 2)})
    total = sum(q)
    return {"demande_totale_m3_j": round(total, 2), "eau_neuve_m3_j": round(besoin_neuf, 2),
            "reutilisee_m3_j": round(reuti, 2),
            "taux_reuse_pct": round(100.0 * reuti / total, 2) if total else 0.0,
            "detail": detail}


# -------------------------------------------------------------------- ACV
# Facteurs d'impact simplifiés (ordres de grandeur, base interne) — ACV screening
_FACTEURS_ACV = {"electricite_kwh": 0.4, "reactif_kg": 1.5, "transport_m3": 0.05}  # kg CO2e / unité


def acv(fiche_json: str) -> Dict[str, Any]:
    """ACV screening d'une filière depuis une fiche eaux_filiere (niveau 3, facteurs internes simplifiés).

    Brightway2 reste un domaine futur pour une ACV complète.
    """
    try:
        fiche = json.loads(fiche_json)
    except json.JSONDecodeError as e:
        raise EauxPhase3Error("fiche_json invalide") from e
    res = fiche.get("resultat", {})
    if not isinstance(res, dict):
        raise EauxPhase3Error("fiche sans résultat exploitable")
    conso = {}
    for cle, val in res.items():
        cl = cle.lower()
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            if "kwh" in cl or "energie" in cl:
                conso["electricite_kwh"] = conso.get("electricite_kwh", 0.0) + val
            elif "eur" in cl or "cout" in cl or "opex" in cl:
                conso["cout_eur"] = conso.get("cout_eur", 0.0) + val
            elif "kg" in cl or "reactif" in cl or "dose" in cl:
                conso["reactif_kg"] = conso.get("reactif_kg", 0.0) + val
    impact = {k: round(v * _FACTEURS_ACV.get(k, 0.0), 3)
              for k, v in conso.items() if k in _FACTEURS_ACV}
    total = round(sum(impact.values()), 3)
    return {"source": fiche.get("modele", "?"), "confiance": fiche.get("confiance"),
            "consommations_extraites": {k: round(v, 3) for k, v in conso.items()},
            "impact_kg_co2e": impact, "total_kg_co2e": total,
            "note": "ACV screening (facteurs internes) ; Brightway2 prévu pour ACV complète"}


# ------------------------------------------------------- données (SQLite)
_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        ".hermes", "fiches_calcul.db")


def _db() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(_DB_PATH), exist_ok=True)
    con = sqlite3.connect(_DB_PATH, timeout=15)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("""CREATE TABLE IF NOT EXISTS fiches (
        id_fiche TEXT PRIMARY KEY, horodatage TEXT, modele TEXT, confiance INTEGER,
        id_site TEXT, skill_nom TEXT, point_mesure TEXT, fiche_json TEXT NOT NULL)""")
    # migration : colonnes ajoutées si base ancienne
    cols = {r[1] for r in con.execute("PRAGMA table_info(fiches)").fetchall()}
    for col, typ in (("id_site", "TEXT"), ("skill_nom", "TEXT"), ("point_mesure", "TEXT")):
        if col not in cols:
            con.execute(f"ALTER TABLE fiches ADD COLUMN {col} {typ}")
    con.execute("CREATE INDEX IF NOT EXISTS idx_site ON fiches(id_site)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_skill ON fiches(skill_nom)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_horodatage ON fiches(horodatage)")
    return con


def archiver_fiche(fiche_json: str) -> Dict[str, Any]:
    """Archive une fiche_calcul dans la base SQLite locale (.hermes/fiches_calcul.db)."""
    try:
        fiche = json.loads(fiche_json)
    except json.JSONDecodeError as e:
        raise EauxPhase3Error("fiche_json invalide") from e
    idf = fiche.get("id_fiche")
    if not idf:
        raise EauxPhase3Error("fiche sans id_fiche")
    ent = fiche.get("entrees", {}) if isinstance(fiche.get("entrees"), dict) else {}
    res = fiche.get("resultat", {}) if isinstance(fiche.get("resultat"), dict) else {}
    hyp = fiche.get("hypotheses", {}) if isinstance(fiche.get("hypotheses"), dict) else {}
    id_site = ent.get("id_site") or res.get("id_site") or hyp.get("id_site")
    point = ent.get("point_mesure") or res.get("point_mesure") or hyp.get("point_mesure")
    skill_nom = fiche.get("modele", "")[:120]
    con = _db()
    con.execute("""INSERT OR REPLACE INTO fiches
        (id_fiche, horodatage, modele, confiance, fiche_json, id_site, skill_nom, point_mesure)
        VALUES (?,?,?,?,?,?,?,?)""",
                (idf, fiche.get("horodatage"), fiche.get("modele"),
                 fiche.get("confiance"), fiche_json, id_site, skill_nom, point))
    con.commit()
    n = con.execute("SELECT COUNT(*) FROM fiches").fetchone()[0]
    con.close()
    return {"id_fiche": idf, "archivee": True, "total_fiches_en_base": n,
            "id_site": id_site, "point_mesure": point}


def rejouer_fiche(id_fiche: str) -> Dict[str, Any]:
    """Relit une fiche archivée par son id (rejeu/audit depuis la base locale)."""
    con = _db()
    row = con.execute("SELECT fiche_json FROM fiches WHERE id_fiche=?", (id_fiche,)).fetchone()
    con.close()
    if not row:
        raise EauxPhase3Error(f"id_fiche inconnu en base locale : {id_fiche}")
    return json.loads(row[0])


# ------------------------------------------------------------- concevoir
def concevoir(dco_entree_mg_l: float, dco_limite_mg_l: float, debit_m3_j: float,
              filieres: str = "biologique, physico-chimique, membranaire") -> Dict[str, Any]:
    """Énumération simplifiée de filières + ranking (inspiré watertrain, niveau 3-4).

    Classement heuristique par aptitude à abattre la DCO et coût relatif.
    """
    if not (0 < dco_limite_mg_l < dco_entree_mg_l) or debit_m3_j <= 0:
        raise EauxPhase3Error("0 < dco_limite < dco_entree et debit_m3_j > 0 requis")
    abattement_requis = 100.0 * (dco_entree_mg_l - dco_limite_mg_l) / dco_entree_mg_l
    catalogue = {
        "biologique": {"abattement_dco_pct_max": 95.0, "cout_relatif": 1.0,
                       "contrainte": "DBO5/DCO > 0.3 requis"},
        "physico-chimique": {"abattement_dco_pct_max": 80.0, "cout_relatif": 1.5,
                              "contrainte": "coagulation + décantation"},
        "membranaire": {"abattement_dco_pct_max": 98.0, "cout_relatif": 2.5,
                        "contrainte": "UF/RO, colmatage à gérer"},
    }
    dispo = [f.strip() for f in filieres.split(",") if f.strip()]
    propositions = []
    for f in dispo:
        if f not in catalogue:
            continue
        c = catalogue[f]
        ok = c["abattement_dco_pct_max"] >= abattement_requis
        propositions.append({"filiere": f, "faisable": ok,
                             "abattement_max_pct": c["abattement_dco_pct_max"],
                             "cout_relatif": c["cout_relatif"], "contrainte": c["contrainte"]})
    propositions.sort(key=lambda p: (not p["faisable"], p["cout_relatif"]))
    return {"abattement_requis_pct": round(abattement_requis, 2),
            "propositions_classees": propositions,
            "recommandation": propositions[0]["filiere"] if propositions else None,
            "note": "énumération heuristique ; watertrain (énumération exhaustive + TAC) reste un domaine futur"}


# ------------------------------------------------------- réseau (simplifié)
def reseau_simple(longueur_m: float, diametre_m: float, debit_m3_h: float,
                  rugosite: float = 0.0001, nb_coudes: float = 0.0) -> Dict[str, Any]:
    """Perte de charge linéaire (Darcy-Weisbach) + pertes singulières sur une conduite (niveau 3).

    WNTR/EPANET restent des domaines futurs pour les réseaux ramifiés complets.
    """
    if min(longueur_m, diametre_m, debit_m3_h) <= 0:
        raise EauxPhase3Error("longueur_m, diametre_m, debit_m3_h > 0 requis")
    nu = 1.0e-6  # m²/s, eau ~20 °C
    v = (debit_m3_h / 3600.0) / (math.pi * (diametre_m / 2.0) ** 2)
    re = v * diametre_m / nu
    if re < 2300:
        f = 64.0 / re
    else:
        f = 0.316 / re ** 0.25  # Blasius
    h_lineaire = f * (longueur_m / diametre_m) * v * v / (2 * 9.81)
    h_sing = nb_coudes * 0.5 * v * v / (2 * 9.81)
    return {"vitesse_m_s": round(v, 3), "reynolds": round(re, 0), "regime": "laminaire" if re < 2300 else "turbulent",
            "perte_charge_lineaire_m": round(h_lineaire, 3),
            "perte_charge_singuliere_m": round(h_sing, 3),
            "perte_charge_totale_m": round(h_lineaire + h_sing, 3),
            "note": "conduite simple ; WNTR/EPANET prévus pour les réseaux ramifiés"}


def lister_fiches_site(id_site: str, skill_nom: str = "", point_mesure: str = "",
                       limit: int = 500) -> Dict[str, Any]:
    """Rejeu longitudinal : fiches d'un site, filtres optionnels skill_nom et point_mesure."""
    con = _db()
    where, args = ["id_site=?"], [id_site]
    if skill_nom:
        where.append("skill_nom LIKE ?")
        args.append(f"%{skill_nom}%")
    if point_mesure:
        where.append("point_mesure=?")
        args.append(point_mesure)
    args.append(limit)
    rows = con.execute(
        "SELECT id_fiche, horodatage, modele, confiance, point_mesure FROM fiches "
        f"WHERE {' AND '.join(where)} ORDER BY horodatage DESC LIMIT ?", args).fetchall()
    con.close()
    return {"id_site": id_site, "point_mesure": point_mesure or None, "total": len(rows),
            "fiches": [{"id_fiche": r[0], "horodatage": r[1], "modele": r[2],
                        "confiance": r[3], "point_mesure": r[4]} for r in rows]}


def balayage(skill_id: str, param: str, valeurs: str, id_site: str = "",
             archiver: str = "true") -> Dict[str, Any]:
    """Balayage paramétrique 1D d'un skill : une fiche par valeur, tableau plat en sortie.

    Orchestrateur de niveau 1 ; la confiance de la fiche parente hérite du skill cible.
    Chaque fiche enfant est archivée dans SQLite avec id_site si archiver=true.
    """
    from hermes_local.espaces.skills import run_skill, BUILTIN_SKILLS, CONFIANCE_PAR_SKILL, SkillsError
    if skill_id not in BUILTIN_SKILLS:
        raise EauxPhase3Error(f"skill inconnu : {skill_id}")
    if param not in BUILTIN_SKILLS[skill_id].params:
        raise EauxPhase3Error(f"paramètre inconnu pour {skill_id} : {param}")
    ptype = BUILTIN_SKILLS[skill_id].params.get(param, "float")
    if ptype == "str":
        vals = [x.strip() for x in valeurs.split(",") if x.strip()]  # catégoriel (ex: 0,lq_2,lq)
    else:
        try:
            vals = [float(x) for x in valeurs.split(",") if x.strip()]
        except ValueError as e:
            raise EauxPhase3Error("valeurs : nombres séparés par virgules") from e
    if not vals:
        raise EauxPhase3Error("au moins une valeur requise")
    arch = str(archiver).strip().lower() in ("1", "true", "oui", "yes")
    lignes, ids_enfants = [], []
    accepte_site = "id_site" in BUILTIN_SKILLS[skill_id].params
    for v in vals:
        params_run = {param: v}
        if id_site and accepte_site:
            params_run["id_site"] = id_site
        out = run_skill(skill_id, params_run)
        fiche = out["result"]
        if id_site and isinstance(fiche, dict) and not accepte_site:
            fiche.setdefault("hypotheses", {})["id_site"] = id_site
        brut = fiche.get("resultat", fiche) if isinstance(fiche, dict) else fiche
        premiere = None
        if isinstance(brut, dict):
            for vv in brut.values():
                if isinstance(vv, (int, float)) and not isinstance(vv, bool):
                    premiere = float(vv)
                    break
        ligne = {"var_balayee": param, "valeur": v, "metrique_cible": premiere,
                 "confiance": fiche.get("confiance") if isinstance(fiche, dict) else None,
                 "id_fiche_enfant": fiche.get("id_fiche") if isinstance(fiche, dict) else None}
        lignes.append(ligne)
        if arch and isinstance(fiche, dict) and fiche.get("id_fiche"):
            try:
                archiver_fiche(json.dumps(fiche))
                ids_enfants.append(fiche["id_fiche"])
            except Exception:
                pass
    metriques = [l["metrique_cible"] for l in lignes if l["metrique_cible"] is not None]
    bornes = None
    if metriques:
        bornes = {"min": min(metriques), "mediane": sorted(metriques)[len(metriques) // 2],
                  "max": max(metriques)}
    return {"mode": "grille_1d", "skill": skill_id, "param": param,
            "id_site": id_site or None, "n_points": len(lignes),
            "tableau": lignes, "bornes": bornes,
            "id_fiche_enfants": ids_enfants,
            "tracabilite_amont_note": "fiche parente ; enfants listés dans id_fiche_enfants"}
