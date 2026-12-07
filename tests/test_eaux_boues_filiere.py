"""Tests déterministes du chantier C36 — boues : filières & réglementation (lot 9x).

100 % local, stdlib uniquement : siccité/tonnage (bilan masse), bilan filière
masse + coût, conformité épandage (arrêté du 8/01/1998 modifié), screening PFAS,
et skills (format SKILLS_EAUX_BOUES_FILIERE). Aucun appel réseau ni LLM.
"""

import json

import pytest

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_boues_filiere import (
    DISTANCES_ISOLEMENT_M,
    DOSE_MAX_T_MS_HA_3ANS,
    FILIERES_COUTS_EUR_T_MB,
    N_MAX_KG_HA_AN_ZONE_VULNERABLE,
    PENTE_MAX_PCT,
    PFAS_LISTE_22,
    PFAS_SOMME_4,
    PH_MIN_SOL,
    SEUILS_PFAS_REFERENCE_UG_KG,
    SOURCES,
    TENEURS_LIMITES_BOUUES_MG_KG,
    TENEURS_LIMITES_SOLS_MG_KG,
    BouesFiliereError,
    epandage_conforme,
    filiere_boues,
    masse_volumique_boues,
    pfas_screening,
    siccite_tonnage,
)
from hermes_local.espaces.eaux_boues_filiere_skills import (
    SKILLS_EAUX_BOUES_FILIERE,
    SKILLS_EAUX_BOUES_FILIERE_PAR_NOM,
    skills_eaux_boues_filiere_dicts,
)


def _assert_jsonisable(obj):
    json.dumps(obj, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_tables_reglementaires_completes():
    # arrêté du 8/01/1998 modifié, annexe I tableau 1b (mg/kg MS)
    assert TENEURS_LIMITES_BOUUES_MG_KG["cd"] == 10.0
    assert TENEURS_LIMITES_BOUUES_MG_KG["zn"] == 3000.0
    assert TENEURS_LIMITES_BOUUES_MG_KG["somme_cr_cu_ni_zn"] == 4000.0
    assert TENEURS_LIMITES_BOUUES_MG_KG["pcb_somme_7_congeneres"] == 0.8
    # annexe I tableau 2 (mg/kg sol sec)
    assert TENEURS_LIMITES_SOLS_MG_KG["cd"] == 2.0
    assert TENEURS_LIMITES_SOLS_MG_KG["zn"] == 300.0
    # annexe II (m)
    assert DISTANCES_ISOLEMENT_M["points_eau_puits_forages_sources"] == 100.0
    assert DISTANCES_ISOLEMENT_M["cours_eau_plans_eau_berges"] == 35.0
    assert DISTANCES_ISOLEMENT_M["habitations_erp_zones_loisirs"] == 100.0
    assert PENTE_MAX_PCT == 7.0 and PH_MIN_SOL == 6.0
    assert DOSE_MAX_T_MS_HA_3ANS == 30.0
    assert N_MAX_KG_HA_AN_ZONE_VULNERABLE == 170.0
    assert all(v for v in SOURCES.values())


def test_pfas_liste_22_et_seuils():
    assert len(PFAS_LISTE_22) == 22 and len(set(PFAS_LISTE_22)) == 22
    assert {"pfoa", "pfos", "pfna", "pfhxs"} == set(PFAS_SOMME_4)
    assert set(PFAS_SOMME_4) <= set(PFAS_LISTE_22)
    assert SEUILS_PFAS_REFERENCE_UG_KG["danemark"]["somme_22_pfas"] == 400.0
    assert SEUILS_PFAS_REFERENCE_UG_KG["canada"]["pfos"] == 50.0


def test_filieres_couts_complets():
    attendues = {"epandage_liquide", "epandage_solide", "compostage", "methanisation",
                "sechage", "stockage", "incineration", "co_incineration", "pyrolyse"}
    assert set(FILIERES_COUTS_EUR_T_MB) == attendues
    for f, c in FILIERES_COUTS_EUR_T_MB.items():
        assert 0 < c["min"] <= c["max"] and c["description"]


def test_masse_volumique_boues():
    assert masse_volumique_boues(5.0) == 1.00
    assert masse_volumique_boues(15.0) == 1.02
    assert masse_volumique_boues(25.0) == 1.05
    with pytest.raises(BouesFiliereError):
        masse_volumique_boues(0.0)
    with pytest.raises(BouesFiliereError):
        masse_volumique_boues(101.0)


# ---------------------------------------------------------------------------
# 1. Siccité & tonnage
# ---------------------------------------------------------------------------

def test_siccite_tonnage_valeurs_reference():
    res = siccite_tonnage(debit_m3_j=1000.0, mes_in_g_m3=300.0, mes_out_g_m3=20.0,
                         dco_in_g_m3=450.0, dco_out_g_m3=50.0, rendement_y=0.45,
                         siccite_init_pct=4.0, siccite_cible_pct=20.0)
    # MES retenues = (300-20)*1000/1000 = 280 kg/j ; DCO éliminée = 400 kg/j
    # boues MS = 280 + 0,45*400 = 460 kg MS/j
    assert res["boues_ms_kg_j"] == pytest.approx(460.0)
    assert res["boues_ms_t_an"] == pytest.approx(460.0 * 365 / 1000.0)  # 167,9 t MS/an
    assert res["masse_boues_liquides_kg_j"] == pytest.approx(460.0 / 0.04)  # 11 500 kg/j
    assert res["masse_gateau_kg_j"] == pytest.approx(460.0 / 0.20)  # 2 300 kg/j
    assert res["masse_gateau_t_an"] == pytest.approx(2.3 * 365)  # 839,5 t MB/an
    assert res["eau_a_retirer_kg_j"] == pytest.approx(11500.0 - 2300.0)  # 9 200 kg/j
    assert res["masse_volumique_gateau_t_m3"] == 1.05
    assert res["volume_gateau_m3_an"] == pytest.approx(839.5 / 1.05, abs=0.01)
    assert res["sources"] and res["unites"]
    _assert_jsonisable(res)


def test_siccite_tonnage_erreurs():
    with pytest.raises(EauxError):  # remonte de eaux.production_boues
        siccite_tonnage(debit_m3_j=0.0)
    with pytest.raises(BouesFiliereError):
        siccite_tonnage(siccite_init_pct=25.0, siccite_cible_pct=20.0)
    with pytest.raises(BouesFiliereError):
        siccite_tonnage(siccite_init_pct=0.0)
    with pytest.raises(BouesFiliereError):
        siccite_tonnage(jours_an=0)


# ---------------------------------------------------------------------------
# 2. Bilan filière masse + coût
# ---------------------------------------------------------------------------

def test_filiere_boues_epandage_compostage():
    res = filiere_boues(boues_ms_t_an=1000.0, siccite_gateau_pct=20.0,
                        filieres="epandage_solide,compostage", repartition="0.7,0.3")
    assert res["entree"]["masse_mb_t_an"] == pytest.approx(5000.0)  # 1000 / 0,20
    assert res["entree"]["volume_m3_an"] == pytest.approx(5000.0 / 1.05, abs=0.01)
    ep, co = res["filieres"]
    assert ep["filiere"] == "epandage_solide" and ep["fraction"] == pytest.approx(0.7)
    assert ep["t_ms_an"] == pytest.approx(700.0)
    assert ep["t_mb_an"] == pytest.approx(3500.0)
    assert ep["cout_eur_an_min"] == pytest.approx(3500.0 * 25.0)
    assert ep["cout_eur_an_max"] == pytest.approx(3500.0 * 40.0)
    assert co["filiere"] == "compostage" and co["t_ms_an"] == pytest.approx(300.0)
    tot = res["totaux"]
    assert tot["cout_eur_an_min"] == pytest.approx(3500.0 * 25.0 + 1500.0 * 60.0)
    assert tot["cout_eur_an_max"] == pytest.approx(3500.0 * 40.0 + 1500.0 * 100.0)
    assert tot["cout_eur_t_ms_moyen"] == pytest.approx(tot["cout_eur_an_moyen"] / 1000.0)
    assert res["methanisation"] is None
    assert res["warnings"] and res["sources"]
    _assert_jsonisable(res)


def test_filiere_boues_repartition_egale_par_defaut():
    res = filiere_boues(boues_ms_t_an=900.0, siccite_gateau_pct=25.0,
                        filieres="epandage_solide,pyrolyse")
    assert [f["fraction"] for f in res["filieres"]] == [pytest.approx(0.5), pytest.approx(0.5)]
    assert res["entree"]["masse_mb_t_an"] == pytest.approx(900.0 / 0.25)


def test_filiere_boues_methanisation_bilan_biogaz():
    res = filiere_boues(boues_ms_t_an=1000.0, siccite_gateau_pct=20.0,
                        filieres="methanisation")
    m = res["methanisation"]
    assert m is not None
    # DCO boues = 1000 t MS * 1000 * 1,3 = 1,3e6 kg/an ; dégradée à 45 % ; 0,35 Nm3 CH4/kg DCO
    assert m["dco_boues_kg_an"] == pytest.approx(1.3e6)
    assert m["ch4_nm3_an"] == pytest.approx(1.3e6 * 0.45 * 0.35)  # 204 750 Nm3/an
    assert m["biogaz_nm3_an"] == pytest.approx(204750.0 / 0.62, abs=0.1)
    assert m["energie_elec_cogen_kwh_an"] == pytest.approx(204750.0 * 9.94 * 0.38, rel=1e-3)
    assert m["recette_cogen_eur_an"] == pytest.approx(204750.0 * 9.94 * 0.38 * 0.15, rel=1e-3)
    tot = res["totaux"]
    assert tot["recette_methanisation_eur_an"] == pytest.approx(m["recette_cogen_eur_an"])
    assert tot["cout_net_moyen_eur_an"] == pytest.approx(
        tot["cout_eur_an_moyen"] - m["recette_cogen_eur_an"])
    assert any("PFAS" in w for w in res["warnings"])
    _assert_jsonisable(res)


def test_filiere_boues_lien_adm1_repli_si_watertap_absent():
    """avec_adm1=true : ADM1 (WaterTAP) si installé, sinon repli explicite documenté."""
    res = filiere_boues(boues_ms_t_an=500.0, filieres="methanisation", avec_adm1=True)
    lien = res["methanisation"]["lien_adm1"]
    assert lien is not None
    assert lien["module"] == "hermes_local.espaces.eaux_watertap.digestion_anaerobie"
    if lien.get("disponible") is False:
        assert "repli" in lien  # repli explicite sur l'estimation simplifiée
        assert res["methanisation"]["ch4_nm3_an"] > 0
    else:
        assert lien["biogaz_ch4_m3_an_adm1"] > 0
    _assert_jsonisable(res)


def test_filiere_boues_erreurs():
    with pytest.raises(BouesFiliereError):
        filiere_boues(boues_ms_t_an=0.0)
    with pytest.raises(BouesFiliereError):
        filiere_boues(filieres="filiere_inconnue")
    with pytest.raises(BouesFiliereError):
        filiere_boues(filieres="epandage_solide,compostage", repartition="0.5,0.3,0.2")
    with pytest.raises(BouesFiliereError):
        filiere_boues(siccite_gateau_pct=0.0)
    with pytest.raises(BouesFiliereError):
        filiere_boues(filieres="")  # liste vide


# ---------------------------------------------------------------------------
# 3. Conformité épandage
# ---------------------------------------------------------------------------

_PAR_CONFORME = ("surface_ha=20;dist_pt_eau_m=150;dist_cours_eau_m=40;"
                 "dist_habitation_m=120;pente_pct=3;ph_sol=6.5")
_ANA_B_CONFORME = ("cd=5;cr=500;cu=400;hg=5;ni=100;pb=300;zn=1200;"
                   "pcb_somme_7_congeneres=0.2;fluoranthene=1")


def test_epandage_conforme_cas_nominal():
    res = epandage_conforme(
        analyses_boues=_ANA_B_CONFORME, analyses_sol="cd=1;zn=200",
        parcelle=_PAR_CONFORME, periode="sol_gele=0;zone_vulnerable=0",
        dose_t_ms_ha_3ans=20.0, apport_n_kg_ha_an=100.0, plan_epandage=True)
    assert res["conforme"] is True
    assert res["non_conformites"] == []
    assert res["distances_minimales_m"]["points_eau_puits_forages_sources"] == 100.0
    assert res["distances_minimales_m"]["cours_eau_berges"] == 35.0
    assert res["distances_minimales_m"]["habitations_erp_zones_loisirs"] == 100.0
    assert res["plafonds"]["dose_max_t_ms_ha_3ans"] == 30.0
    _assert_jsonisable(res)


def test_epandage_non_conforme_teneurs_boues():
    res = epandage_conforme(analyses_boues="zn=4000", parcelle=_PAR_CONFORME,
                            plan_epandage=True)
    assert res["conforme"] is False
    assert any("zn" in n and "3000" in n for n in res["non_conformites"])
    # somme Cr+Cu+Ni+Zn > 4000
    res2 = epandage_conforme(analyses_boues="cr=3000;cu=400;ni=100;zn=1200",
                             parcelle=_PAR_CONFORME, plan_epandage=True)
    assert any("somme Cr+Cu+Ni+Zn" in n for n in res2["non_conformites"])


def test_epandage_non_conforme_sol_ph_distances():
    res = epandage_conforme(analyses_sol="zn=400", parcelle=_PAR_CONFORME, plan_epandage=True)
    assert any("teneur sol zn" in n for n in res["non_conformites"])
    res = epandage_conforme(parcelle=_PAR_CONFORME.replace("ph_sol=6.5", "ph_sol=5.5"),
                            plan_epandage=True)
    assert any("pH" in n for n in res["non_conformites"])
    res = epandage_conforme(parcelle=_PAR_CONFORME.replace("dist_pt_eau_m=150", "dist_pt_eau_m=50"),
                            plan_epandage=True)
    assert any("point d'eau" in n for n in res["non_conformites"])
    res = epandage_conforme(parcelle=_PAR_CONFORME.replace("dist_habitation_m=120", "dist_habitation_m=80"),
                            plan_epandage=True)
    assert any("habitation" in n for n in res["non_conformites"])


def test_epandage_pente_superieure_7pct_distance_berges_200m():
    res = epandage_conforme(parcelle=_PAR_CONFORME.replace("pente_pct=3", "pente_pct=10")
                            .replace("dist_cours_eau_m=40", "dist_cours_eau_m=150"),
                            plan_epandage=True)
    assert res["conforme"] is False
    assert any("pente" in n for n in res["non_conformites"])
    assert res["distances_minimales_m"]["cours_eau_berges"] == 200.0
    assert any("cours d'eau" in n for n in res["non_conformites"])


def test_epandage_dose_azote_periode_plan_pfas():
    res = epandage_conforme(parcelle=_PAR_CONFORME, periode="zone_vulnerable=1",
                            dose_t_ms_ha_3ans=35.0, apport_n_kg_ha_an=200.0,
                            plan_epandage=True)
    assert any("dose" in n for n in res["non_conformites"])
    assert any("170" in n for n in res["non_conformites"])
    res = epandage_conforme(parcelle=_PAR_CONFORME, periode="sol_gele=1", plan_epandage=True)
    assert any("gelé" in n for n in res["non_conformites"])
    res = epandage_conforme(parcelle=_PAR_CONFORME, plan_epandage=False)
    assert any("R.211-33" in n for n in res["non_conformites"])
    res = epandage_conforme(parcelle=_PAR_CONFORME, plan_epandage=True, pfas_conforme=False)
    assert any("PFAS" in n for n in res["non_conformites"])


def test_epandage_erreurs_parsing():
    with pytest.raises(BouesFiliereError):
        epandage_conforme(analyses_boues="parametre_inconnu=1")
    with pytest.raises(BouesFiliereError):
        epandage_conforme(analyses_boues="cd=abc")
    with pytest.raises(BouesFiliereError):
        epandage_conforme(analyses_boues="cd5")  # pas de '='
    with pytest.raises(BouesFiliereError):
        epandage_conforme(dose_t_ms_ha_3ans=-1.0)


# ---------------------------------------------------------------------------
# 4. Screening PFAS
# ---------------------------------------------------------------------------

def test_pfas_screening_danemark_depassement_somme_4():
    res = pfas_screening(analyses_pfas_ug_kg="pfos=8;pfoa=6;pfna=1;pfhxs=0.5",
                         seuil_ref="danemark", step_eh=50000)
    assert res["somme_pfoa_pfos_pfna_pfhxs_ug_kg_ms"] == pytest.approx(15.5)
    assert res["somme_22_pfas_ug_kg_ms"] == pytest.approx(15.5)
    assert res["pfos_ug_kg_ms"] == pytest.approx(8.0)
    assert res["conforme"] is False
    assert any("somme_pfoa_pfos_pfna_pfhxs" in d for d in res["depassements"])
    assert res["surveillance_obligatoire"] is True  # STEP >= 10 000 EH
    assert "suspendre l'épandage" in res["recommandation"]
    assert len(res["substances_non_mesurees"]) == 22 - 4
    _assert_jsonisable(res)


def test_pfas_screening_canada_et_conforme():
    res = pfas_screening(analyses_pfas_ug_kg="pfos=60", seuil_ref="canada", step_eh=5000)
    assert res["conforme"] is False and res["surveillance_obligatoire"] is False
    res = pfas_screening(analyses_pfas_ug_kg="pfos=10;pfoa=5", seuil_ref="canada", step_eh=0)
    assert res["conforme"] is True and res["depassements"] == []


def test_pfas_screening_sans_seuil():
    res = pfas_screening(analyses_pfas_ug_kg="pfos=300;pfoa=100", seuil_ref="aucun", step_eh=20000)
    assert res["conforme"] is None
    assert res["seuils_reference_ug_kg_ms"] == {}
    assert res["surveillance_obligatoire"] is True
    assert "surveillance" in res["recommandation"].lower()


def test_pfas_erreurs():
    with pytest.raises(BouesFiliereError):
        pfas_screening(analyses_pfas_ug_kg="pfas_inconnu=1")
    with pytest.raises(BouesFiliereError):
        pfas_screening(analyses_pfas_ug_kg="pfos=-1")
    with pytest.raises(BouesFiliereError):
        pfas_screening(seuil_ref="pays_inconnu")
    with pytest.raises(BouesFiliereError):
        pfas_screening(step_eh=-5)


# ---------------------------------------------------------------------------
# Skills (format SKILLS_EAUX_BOUES_FILIERE)
# ---------------------------------------------------------------------------

def test_skills_structure():
    assert len(SKILLS_EAUX_BOUES_FILIERE) == 4
    noms = {s.nom for s in SKILLS_EAUX_BOUES_FILIERE}
    assert noms == {"eaux_boues_siccite", "eaux_filiere_boues",
                    "eaux_epandage_conforme", "eaux_boues_pfas"}
    for s in SKILLS_EAUX_BOUES_FILIERE:
        assert s.write is False
        assert s.confiance in (2, 3)  # jamais de niveau 4 (chantier C36 : 2-3)
        assert s.handler is not None and s.params
    assert set(SKILLS_EAUX_BOUES_FILIERE_PAR_NOM) == noms
    dicts = skills_eaux_boues_filiere_dicts()
    assert len(dicts) == 4
    for d in dicts:
        assert d["fonction"].startswith("_skill_eaux_")
        assert d["write"] is False and d["confiance"] in (2, 3)
        _assert_jsonisable(d)


def test_skills_handlers_appelables_et_json():
    r1 = SKILLS_EAUX_BOUES_FILIERE_PAR_NOM["eaux_boues_siccite"].handler()
    assert r1["boues_ms_kg_j"] == pytest.approx(460.0)
    _assert_jsonisable(r1)

    r2 = SKILLS_EAUX_BOUES_FILIERE_PAR_NOM["eaux_filiere_boues"].handler(
        boues_ms_t_an=1000.0, filieres="epandage_solide", avec_adm1="false")
    assert r2["totaux"]["t_mb_an"] == pytest.approx(5000.0)
    _assert_jsonisable(r2)

    r3 = SKILLS_EAUX_BOUES_FILIERE_PAR_NOM["eaux_epandage_conforme"].handler(
        analyses_boues=_ANA_B_CONFORME, analyses_sol="cd=1;zn=200",
        parcelle=_PAR_CONFORME, periode="zone_vulnerable=0",
        dose_t_ms_ha_3ans=20.0, apport_n_kg_ha_an=100.0, plan_epandage="true")
    assert r3["conforme"] is True
    _assert_jsonisable(r3)

    r4 = SKILLS_EAUX_BOUES_FILIERE_PAR_NOM["eaux_boues_pfas"].handler(
        analyses_pfas_ug_kg="pfos=1;pfoa=1", seuil_ref="danemark", step_eh=2000)
    assert r4["conforme"] is True and r4["surveillance_obligatoire"] is False
    _assert_jsonisable(r4)


def test_module_importable_sans_dependance_lourde():
    """Le module s'importe sans WaterTAP/Pyomo (stdlib uniquement)."""
    import importlib
    mod = importlib.import_module("hermes_local.espaces.eaux_boues_filiere")
    assert hasattr(mod, "filiere_boues")
    import hermes_local.espaces.eaux_boues_filiere_skills as sk
    assert len(sk.SKILLS_EAUX_BOUES_FILIERE) == 4
