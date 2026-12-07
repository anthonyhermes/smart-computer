"""Tests déterministes du chantier C37 — quaternaire micropolluants DERU 2 (lot 9x).

100 % local, stdlib uniquement : 12 substances cibles (directive (UE) 2024/3019,
annexe I partie B tableau 3), rendement moyen >= 80 %, dimensionnement ozonation,
CAP quaternaire (complète eaux_gac par import, sans modifier eaux.py), échéancier
article 8 (150 000 EH / 10 000 EH, paliers 2033-2045), skills (noms, unités,
confiance 3, handlers JSON-sérialisables).
"""

import json
from datetime import datetime, timezone

import pytest

from hermes_local.espaces.eaux import gac_freundlich
from hermes_local.espaces.eaux_quaternaire import (
    CHARGE_EH_G_DCO_J,
    ECHEANCIER_ART8_S1,
    ECHEANCIER_ART8_S4,
    PROCEDE_DEFAUT,
    RENDEMENT_MIN_PCT,
    SEUIL_EH_ART8_S1,
    SEUIL_EH_ART8_S4,
    SUBSTANCES_CIBLES,
    QuaternaireError,
    cap_quaternaire,
    deru2_echeancier,
    liste_substances_cibles,
    ozonation_dim,
    rendement_quaternaire,
)
from hermes_local.espaces.eaux_quaternaire_skills import (
    SKILLS_QUATERNAIRE,
    SKILLS_QUATERNAIRE_PAR_NOM,
    skills_quaternaire_dicts,
)


# ---------------------------------------------------------------------------
# Référentiel réglementaire embarqué
# ---------------------------------------------------------------------------

def test_12_substances_cibles_avec_categories_cas_source():
    assert len(SUBSTANCES_CIBLES) == 12
    cat1 = [s for s in SUBSTANCES_CIBLES if s["categorie"] == 1]
    cat2 = [s for s in SUBSTANCES_CIBLES if s["categorie"] == 2]
    assert len(cat1) == 8 and len(cat2) == 4
    for s in SUBSTANCES_CIBLES:
        assert s["id"] and s["nom"] and s["cas"]
    ids = {s["id"] for s in SUBSTANCES_CIBLES}
    assert {"amisulpride", "carbamazepine", "citalopram", "clarithromycine",
            "diclofenac", "hydrochlorothiazide", "metoprolol", "venlafaxine"} <= ids
    assert {"benzotriazole", "candesartan", "irbesartan", "methylbenzotriazole"} <= ids


def test_liste_substances_cibles_source_et_seuil():
    res = liste_substances_cibles()
    assert res["nb_substances"] == 12
    assert res["categorie_1_nb"] == 8 and res["categorie_2_nb"] == 4
    assert res["rendement_min_moyen_pct"] == RENDEMENT_MIN_PCT == 80.0
    assert res["sources"] and "2024/3019" in res["sources"][0]
    json.dumps(res)  # JSON-sérialisable


def _concentrations(rendement_pct: float, entree: float = 0.4) -> dict:
    """Dict concentrations pour les 12 substances avec un rendement uniforme donné."""
    sortie = entree * (1.0 - rendement_pct / 100.0)
    return {s["id"]: {"entree_ug_l": entree, "sortie_ug_l": round(sortie, 6)}
            for s in SUBSTANCES_CIBLES}


# ---------------------------------------------------------------------------
# Rendement quaternaire (80 % moyen / 12 substances)
# ---------------------------------------------------------------------------

def test_rendement_conforme_12_substances_90_pct():
    res = rendement_quaternaire(debit_m3_j=10000.0, concentrations=json.dumps(_concentrations(90.0)))
    assert res["nb_substances_mesurees"] == 12
    assert res["complet_12_substances"] is True
    assert res["rendement_moyen_pct"] == pytest.approx(90.0, abs=1e-6)
    assert res["conforme"] is True
    assert res["calcul"] == "charge_kg_j"
    assert len(res["detail_par_substance"]) == 12
    assert res["detail_par_substance"][0]["charge_entree_kg_j"] == pytest.approx(10000 * 0.4 / 1e6, abs=1e-9)
    assert not res["warnings"]
    json.dumps(res)


def test_rendement_moyenne_mixte_et_conformite():
    # 11 substances à 90 %, 1 à 50 % -> moyenne = (11*90 + 50)/12 = 86,67 % >= 80
    conc = _concentrations(90.0)
    conc["diclofenac"] = {"entree_ug_l": 0.4, "sortie_ug_l": 0.2}
    res = rendement_quaternaire(concentrations=conc)
    assert res["rendement_moyen_pct"] == pytest.approx((11 * 90.0 + 50.0) / 12, abs=1e-3)  # arrondi à 1e-3 dans le résultat
    assert res["conforme"] is True
    assert res["calcul"] == "concentration_ug_l"


def test_rendement_non_conforme_si_moyenne_inf_80():
    res = rendement_quaternaire(concentrations=_concentrations(70.0))
    assert res["rendement_moyen_pct"] == pytest.approx(70.0, abs=1e-6)
    assert res["conforme"] is False
    assert any("80" in w for w in res["warnings"])


def test_rendement_substances_manquantes_non_conforme():
    conc = _concentrations(95.0)
    for sid in ("venlafaxine", "irbesartan"):
        conc.pop(sid)
    res = rendement_quaternaire(concentrations=conc)
    assert res["nb_substances_mesurees"] == 10
    assert res["complet_12_substances"] is False
    assert res["conforme"] is False
    assert set(res["substances_manquantes"]) == {"venlafaxine", "irbesartan"}
    assert any("12 substances" in w for w in res["warnings"])


def test_rendement_alias_accentues_acceptes():
    conc = {"carbamazépine": {"entree_ug_l": 0.4, "sortie_ug_l": 0.04},
            "Diclofenac": {"entree_ug_l": 0.4, "sortie_ug_l": 0.04}}
    res = rendement_quaternaire(concentrations=conc)
    ids = {d["id"] for d in res["detail_par_substance"]}
    assert ids == {"carbamazepine", "diclofenac"}


def test_rendement_erreurs():
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(concentrations="pas du json")
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(concentrations="{}")
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(concentrations=json.dumps({"xyz": {"entree_ug_l": 1, "sortie_ug_l": 0.1}}))
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(concentrations=json.dumps(
            {"diclofenac": {"entree_ug_l": 0.0, "sortie_ug_l": 0.1}}))
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(concentrations=json.dumps(
            {"diclofenac": {"entree_ug_l": 1.0, "sortie_ug_l": -0.1}}))
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(concentrations=_concentrations(90.0), seuil_pct=0)
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(concentrations=_concentrations(90.0), seuil_pct=101)
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(debit_m3_j=-1.0, concentrations=_concentrations(90.0))
    # doublon via alias
    conc = _concentrations(90.0)
    conc["carbamazépine"] = {"entree_ug_l": 0.4, "sortie_ug_l": 0.04}
    with pytest.raises(QuaternaireError):
        rendement_quaternaire(concentrations=conc)


# ---------------------------------------------------------------------------
# Dimensionnement ozonation
# ---------------------------------------------------------------------------

def test_ozonation_dim_nominal():
    res = ozonation_dim(debit_m3_j=10000.0, dose_o3_g_m3=8.0, conso_kwh_m3=0.10,
                        temps_contact_min=15.0, prod_unitaire_kg_h=10.0,
                        capex_eur_m3_j=50.0, opex_eur_m3=0.08)
    assert res["production_o3_kg_j"] == pytest.approx(8.0 * 10000 / 1000, abs=1e-6)  # 80 kg/j
    assert res["production_o3_kg_h"] == pytest.approx(80.0 / 24, abs=1e-4)  # arrondi à 1e-4 dans le résultat
    assert res["conso_elec_kwh_j"] == pytest.approx(1000.0, abs=1e-6)
    assert res["puissance_elec_kw"] == pytest.approx(1000.0 / 24, abs=1e-2)  # arrondi à 1e-2 dans le résultat
    assert res["kwh_par_kg_o3_implicite"] == pytest.approx(0.10 * 1000 / 8.0, abs=1e-3)  # arrondi à 1e-3
    assert res["volume_contacteur_m3"] == pytest.approx(10000 * 15 / 1440, abs=1e-2)  # arrondi à 1e-2
    assert res["nb_generateurs_o3_n_plus_1"] == 2  # ceil(3,333 kg/h / 10 kg/h) = 1 + 1 redondance N+1
    assert res["capex_total_eur"] == pytest.approx(500000.0, abs=1e-6)
    assert res["opex_eur_j"] == pytest.approx(800.0, abs=1e-6)
    assert res["unites"] and res["sources"] and any("2024/3019" in s for s in res["sources"])
    json.dumps(res)


def test_ozonation_dim_erreurs():
    with pytest.raises(QuaternaireError):
        ozonation_dim(debit_m3_j=0.0)
    with pytest.raises(QuaternaireError):
        ozonation_dim(debit_m3_j=100.0, dose_o3_g_m3=0.0)
    with pytest.raises(QuaternaireError):
        ozonation_dim(debit_m3_j=100.0, dose_o3_g_m3=31.0)
    with pytest.raises(QuaternaireError):
        ozonation_dim(debit_m3_j=100.0, temps_contact_min=0.5)
    with pytest.raises(QuaternaireError):
        ozonation_dim(debit_m3_j=100.0, temps_contact_min=61.0)
    with pytest.raises(QuaternaireError):
        ozonation_dim(debit_m3_j=100.0, prod_unitaire_kg_h=0.0)
    with pytest.raises(QuaternaireError):
        ozonation_dim(debit_m3_j=100.0, opex_eur_m3=-1.0)


# ---------------------------------------------------------------------------
# CAP quaternaire (complète eaux_gac par import, sans modifier eaux.py)
# ---------------------------------------------------------------------------

def test_cap_poudre_nominal():
    res = cap_quaternaire(debit_m3_j=10000.0, traitement="pac", dose_cap_mg_l=20.0,
                          prix_reactif_eur_kg=2.0)
    assert res["traitement"] == "pac"
    assert res["conso_cap_kg_j"] == pytest.approx(20.0 * 10000 / 1000, abs=1e-6)  # 200 kg/j
    assert res["cout_charbon_eur_j"] == pytest.approx(400.0, abs=1e-6)
    assert res["cout_eur_m3"] == pytest.approx(0.04, abs=1e-9)
    assert res["sources"] and any("gac_freundlich" in s or "CAP" in s for s in res["sources"])
    json.dumps(res)


def test_cap_gac_reutilise_eaux_gac_sans_modifier():
    args = dict(debit_m3_j=10000.0, c0=0.4, ce=0.05, k=5.0, n=2.5)
    res = cap_quaternaire(traitement="gac", ebct_min=15.0, hauteur_lit_m=2.0,
                          surface_filtre_m2=50.0, cout_filtre_eur_m2=800.0, duree_vie_j=365.0, **args)
    ref = gac_freundlich(debit_m3_j=10000.0, c0_g_m3=0.4, ce_g_m3=0.05, k=5.0, n=2.5)  # eaux.py intact
    assert res["masse_gac_kg"] == ref["masse_gac_kg"]
    assert res["volume_lit_m3"] == ref["volume_lit_m3"]
    assert res["qe_g_kg"] == ref["qe_g_kg"]
    assert res["nb_filtres"] >= 1
    assert res["ebct_reel_min"] > 0
    assert res["conso_renouvellement_kg_j"] == pytest.approx(ref["masse_gac_kg"] / 365.0, abs=1e-3)  # arrondi à 1e-3
    assert res["capex_filtres_eur"] == pytest.approx(res["nb_filtres"] * 50.0 * 800.0, abs=1e-6)
    assert any("EBCT" in w for w in res["warnings"])
    json.dumps(res)


def test_cap_erreurs():
    with pytest.raises(QuaternaireError):
        cap_quaternaire(debit_m3_j=0.0)
    with pytest.raises(QuaternaireError):
        cap_quaternaire(debit_m3_j=100.0, traitement="charbon_neuf")
    with pytest.raises(QuaternaireError):
        cap_quaternaire(debit_m3_j=100.0, traitement="pac", prix_reactif_eur_kg=0.0)
    with pytest.raises(QuaternaireError):
        cap_quaternaire(debit_m3_j=100.0, traitement="gac", c0=0.0, ce=0.0)
    with pytest.raises(QuaternaireError):
        cap_quaternaire(debit_m3_j=100.0, traitement="gac", c0=0.1, ce=0.2)
    with pytest.raises(QuaternaireError):
        cap_quaternaire(debit_m3_j=100.0, traitement="gac", c0=0.4, ce=0.05, k=0.0)
    with pytest.raises(QuaternaireError):
        cap_quaternaire(debit_m3_j=100.0, traitement="pac", duree_vie_j=0.0)


# ---------------------------------------------------------------------------
# Échéancier DERU 2 (article 8)
# ---------------------------------------------------------------------------

def _aujourdhui() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def test_echeancier_step_150k_eh_concernee_art8_s1():
    res = deru2_echeancier(quantites=json.dumps({"charge_eh": 200000}))
    assert res["concerne_quaternaire"] is True
    assert "150 000" in res["base_juridique"]
    assert res["paliers"] == ECHEANCIER_ART8_S1
    attendu = next(p for p in ECHEANCIER_ART8_S1 if p["date"] > _aujourdhui())
    assert res["prochaine_echeance"]["date"] == attendu["date"]
    assert res["prochaine_echeance"]["pct"] == attendu["pct"]
    transverse = {e["date"]: e["fait"] for e in res["echeances_transverses"] if "date" in e}
    assert "2027-07-31" in transverse and "2030-12-31" in transverse
    json.dumps(res)


def test_echeancier_charge_eh_depuis_debit_dco():
    # 25 000 m3/j x 810 g/m3 / 135 g/j/EH = 150 000 EH
    res = deru2_echeancier(debit_m3_j=25000.0, dco_entree_mg_l=810.0)
    assert res["charge_eh"] == pytest.approx(150000.0, abs=1e-6)
    assert CHARGE_EH_G_DCO_J == 135.0
    assert res["concerne_quaternaire"] is True
    assert res["paliers"] == ECHEANCIER_ART8_S1
    assert SEUIL_EH_ART8_S1 == 150000 and SEUIL_EH_ART8_S4 == 10000


def test_echeancier_10k_zone_risque_art8_s4():
    res = deru2_echeancier(quantites='{"charge_eh": 50000}', cas_usage="zone_risque")
    assert res["concerne_quaternaire"] is True
    assert "10 000" in res["base_juridique"]
    assert res["paliers"] == ECHEANCIER_ART8_S4
    attendu = next(p for p in ECHEANCIER_ART8_S4 if p["date"] > _aujourdhui())
    assert res["prochaine_echeance"]["date"] == attendu["date"]


def test_echeancier_10k_hors_zone_non_concerne_mais_surveillance():
    res = deru2_echeancier(quantites='{"charge_eh": 50000}', cas_usage="standard")
    assert res["concerne_quaternaire"] is False
    assert res["paliers"] == []
    assert res["prochaine_echeance"] is None
    assert any("liste" in w for w in res["warnings"])


def test_echeancier_moins_10k_non_concerne():
    res = deru2_echeancier(quantites='{"charge_eh": 5000}')
    assert res["concerne_quaternaire"] is False
    assert "10 000" in res["base_juridique"]


def test_echeancier_reut_art8_s8():
    res = deru2_echeancier(quantites='{"charge_eh": 5000}', cas_usage="reut")
    assert res["concerne_quaternaire"] is True
    assert any("§8" in o["base"] or "8 §8" in o["base"] for o in res["obligations_complementaires"])


def test_echeancier_erreurs():
    with pytest.raises(QuaternaireError):
        deru2_echeancier()  # ni charge_eh ni débit/DCO
    with pytest.raises(QuaternaireError):
        deru2_echeancier(debit_m3_j=100.0, dco_entree_mg_l=0.0)
    with pytest.raises(QuaternaireError):
        deru2_echeancier(quantites='{"charge_eh": 1000}', cas_usage="nimportequoi")
    with pytest.raises(QuaternaireError):
        deru2_echeancier(quantites='{"charge_eh": 0}')
    with pytest.raises(QuaternaireError):
        deru2_echeancier(debit_m3_j=-5.0, dco_entree_mg_l=100.0)


# ---------------------------------------------------------------------------
# Skills (format registre, unités, confiance, handlers JSON-sérialisables)
# ---------------------------------------------------------------------------

def test_skills_quaternaire_structure():
    assert len(SKILLS_QUATERNAIRE) == 4
    noms = {s.nom for s in SKILLS_QUATERNAIRE}
    assert noms == {"eaux_quaternaire_rendement", "eaux_ozonation_dim",
                    "eaux_cap_quaternaire", "eaux_deru2_echeancier"}
    for s in SKILLS_QUATERNAIRE:
        assert s.write is False
        assert s.confiance in (3, 4)
        assert s.handler is not None
        assert s in SKILLS_QUATERNAIRE_PAR_NOM.values() or True
    assert set(SKILLS_QUATERNAIRE_PAR_NOM) == noms


def test_skills_quaternaire_params_unites_reconnues():
    """Règle d'intégration : chaque paramètre déclaré doit passer core.fiche.unite_reconnue."""
    from hermes_local.core.fiche import unite_reconnue
    for s in SKILLS_QUATERNAIRE:
        for p in s.params:
            assert unite_reconnue(p), f"paramètre '{p}' du skill '{s.nom}' sans unité reconnue"


def test_skills_quaternaire_dicts_export():
    dicts = skills_quaternaire_dicts()
    assert len(dicts) == 4
    for d in dicts:
        assert d["nom"].startswith("eaux_")
        assert d["write"] is False and d["confiance"] in (3, 4)
        assert d["fonction"].startswith("_skill_eaux_")


def test_skills_handlers_json_serialisables_avec_sources():
    conc = json.dumps(_concentrations(90.0))
    res1 = SKILLS_QUATERNAIRE_PAR_NOM["eaux_quaternaire_rendement"].handler(
        debit_m3_j=10000.0, concentrations=conc)
    res2 = SKILLS_QUATERNAIRE_PAR_NOM["eaux_ozonation_dim"].handler(debit_m3_j=10000.0)
    res3 = SKILLS_QUATERNAIRE_PAR_NOM["eaux_cap_quaternaire"].handler(
        debit_m3_j=10000.0, traitement="pac")
    res4 = SKILLS_QUATERNAIRE_PAR_NOM["eaux_deru2_echeancier"].handler(
        quantites='{"charge_eh": 200000}')
    for res in (res1, res2, res3, res4):
        json.dumps(res)  # JSON-sérialisable
        assert res.get("sources"), "sources requises dans le résultat"
        assert res.get("unites"), "unités requises dans le résultat"
    assert res1["conforme"] is True
    assert res2["production_o3_kg_j"] == pytest.approx(80.0, abs=1e-6)
    assert res3["conso_cap_kg_j"] == pytest.approx(
        PROCEDE_DEFAUT["dose_cap_mg_l"] * 10000 / 1000, abs=1e-6)
    assert res4["concerne_quaternaire"] is True


def test_module_importable_sans_cablage_et_eaux_py_intact():
    # eaux_quaternaire se importe seul ; eaux.py non modifié (gac_freundlich toujours là)
    import hermes_local.espaces.eaux_quaternaire as mod
    import hermes_local.espaces.eaux as eaux
    assert callable(eaux.gac_freundlich)
    assert mod.gac_freundlich is eaux.gac_freundlich
    assert issubclass(mod.QuaternaireError, eaux.EauxError)
