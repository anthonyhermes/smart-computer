"""Tests déterministes du domaine HSE procédés eau (chantier C38, lot 9x).

100 % local, stdlib uniquement : zonage ATEX simplifié (biogaz), rubriques
ICPE, stockage dangereux (SEVESO, rétention) et résumés FDS embarqués.
Les 4 skills eaux_hse_* sont testés (confiance 2, write=False, handlers
JSON-sérialisables).
"""

import json

import pytest

from hermes_local.espaces.eaux_hse import (
    CATEGORIE_MATERIEL,
    DEGRE_ZONE,
    EQUIPEMENTS_ATEX,
    GAZ_ATEX,
    INCOMPATIBILITES_STOCKAGE,
    PRODUITS_FDS,
    RUBRIQUES_ICPE,
    SECTIONS_FDS,
    SEVESO_SEUILS,
    SOURCES,
    HseError,
    atex_zonage,
    fds_resume,
    icpe_rubriques,
    liste_produits_fds,
    normaliser_gaz,
    normaliser_produit,
    stockage_dangereux,
)
from hermes_local.espaces.eaux_hse_skills import (
    SKILLS_HSE,
    SKILLS_HSE_PAR_NOM,
    skills_hse_dicts,
)


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_tables_atex_completes():
    assert set(GAZ_ATEX) >= {"biogaz", "methane", "h2s"}
    for g, props in GAZ_ATEX.items():
        assert 0 < props["lie_pct"] < props["lse_pct"] <= 100
        assert props["tai_c"] > 0
        assert props["groupe"] in ("IIA", "IIB", "IIC")
    assert set(DEGRE_ZONE) == {"continu", "premier_degre", "second_degre"}
    assert DEGRE_ZONE["continu"][0] == "zone_0"
    assert DEGRE_ZONE["premier_degre"][0] == "zone_1"
    assert DEGRE_ZONE["second_degre"][0] == "zone_2"
    for zone, cat in CATEGORIE_MATERIEL.items():
        assert zone in ("zone_0", "zone_1", "zone_2")
        assert "G" in cat
    for eq in EQUIPEMENTS_ATEX.values():
        assert eq["gaz_defaut"] in GAZ_ATEX
        assert eq["degre_defaut"] in DEGRE_ZONE


def test_tables_icpe_seveso_completes():
    for num, rub in RUBRIQUES_ICPE.items():
        assert rub["titre"] and rub["unite"] and rub["seuils"]
        regimes = [s[0] for s in rub["seuils"]]
        assert set(regimes) <= {"A", "DC", "D"}
    assert set(SEVESO_SEUILS) >= {"E1", "E2", "P3a", "O1", "methanol", "chlore"}
    for fam, s in SEVESO_SEUILS.items():
        assert 0 < s["bas_t"] < s["haut_t"]
    assert INCOMPATIBILITES_STOCKAGE  # au moins les couples oxydant/acide/base/javel


def test_table_fds_complete():
    attendus = {"fecl3", "naocl", "naoh", "h2so4", "hcl", "chaux", "methanol",
                "h2o2", "cl2", "polymere", "biogaz"}
    assert attendus <= set(PRODUITS_FDS)
    for p, f in PRODUITS_FDS.items():
        for champ in ("nom", "cas", "pictogrammes", "mentions_h", "phrases_p",
                      "stockage", "epi", "premiers_secours", "incompatibles",
                      "elimination", "famille_danger"):
            assert f.get(champ) is not None, f"{p}: champ {champ} manquant"
        for code in f["mentions_h"]:
            assert code.startswith("H") or code.startswith("EUH")
        for picto in f["pictogrammes"]:
            assert picto.startswith("GHS")


# ---------------------------------------------------------------------------
# ATEX — zonage
# ---------------------------------------------------------------------------

def test_atex_biogaz_digesteur_zone0():
    res = atex_zonage("biogaz", "digesteur", debit_fuite_nm3_h=0.5,
                      volume_local_m3=100.0, debit_ventilation_m3_h=600.0)
    assert res["zone"] == "zone_0"
    assert res["categorie_materiel"].startswith("1G")
    assert res["vz_m3"] > 0
    assert res["extension_estimee_m"] > 0
    assert res["lie_pct_vol"] == 5.0
    assert res["groupe_gaz"] == "IIA"
    assert any("détecteurs" in m for m in res["mesures_drpce"])
    assert res["sources"] == SOURCES["atex"]
    assert "avertissement" in res


def test_atex_second_degre_local_ventile_zone2():
    res = atex_zonage("methane", "local_technique_biogaz",
                      debit_fuite_nm3_h=0.1, volume_local_m3=50.0,
                      debit_ventilation_m3_h=1000.0)
    assert res["degre_degagement"] == "second_degre"
    assert res["zone"] == "zone_2"
    assert res["categorie_materiel"].startswith("3G")
    # plus le local est ventilé, plus Vz est faible
    res2 = atex_zonage("methane", "local_technique_biogaz",
                       debit_fuite_nm3_h=0.1, volume_local_m3=50.0,
                       debit_ventilation_m3_h=4000.0)
    assert res2["vz_m3"] < res["vz_m3"]


def test_atex_h2s_mesure_toxique_ajoutee():
    res = atex_zonage("h2s", "local_stockage_h2s",
                      debit_fuite_nm3_h=0.01, volume_local_m3=30.0,
                      debit_ventilation_m3_h=300.0)
    assert res["zone"] == "zone_1"
    assert any("H2S toxique" in m for m in res["mesures_drpce"])


def test_atex_erreurs():
    with pytest.raises(HseError):
        atex_zonage("gaz_inconnu")
    with pytest.raises(HseError):
        atex_zonage("biogaz", "equipement_inconnu")
    with pytest.raises(HseError):
        atex_zonage("biogaz", "digesteur", degre_degagement="troisieme_degre")
    with pytest.raises(HseError):
        atex_zonage("biogaz", "digesteur", debit_fuite_nm3_h=0.0)
    with pytest.raises(HseError):
        atex_zonage("biogaz", "digesteur", volume_local_m3=-1.0)
    with pytest.raises(HseError):
        atex_zonage("biogaz", "digesteur", debit_ventilation_m3_h=0.0)


def test_atex_alias_et_normalisation():
    assert normaliser_gaz("CH4") == "methane"
    assert normaliser_gaz("Sulfure d'hydrogène") == "h2s"


# ---------------------------------------------------------------------------
# ICPE — rubriques
# ---------------------------------------------------------------------------

def test_icpe_step_150000_eh_autorisation():
    res = icpe_rubriques(capacite_step_eh=150000.0)
    assert res["regime_global_site"] == "A"
    rub = {r["rubrique"]: r for r in res["rubriques"]}
    assert rub["2752"]["regime"] == "A"
    assert rub["2752"]["unite"].startswith("EH")


def test_icpe_methanisation_150_tj_autorisation():
    res = icpe_rubriques(methanisation_t_j=150.0)
    rub = {r["rubrique"]: r for r in res["rubriques"]}
    assert rub["2781"]["regime"] == "A"


def test_icpe_methanisation_50_tj_dc():
    res = icpe_rubriques(methanisation_t_j=50.0)
    rub = {r["rubrique"]: r for r in res["rubriques"]}
    assert rub["2781"]["regime"] == "DC"


def test_icpe_site_complet_plusieurs_rubriques():
    res = icpe_rubriques(capacite_step_eh=50000.0, methanisation_t_j=30.0,
                         combustion_mw=3.0, stockage_h400_t=120.0)
    rub = {r["rubrique"]: r["regime"] for r in res["rubriques"]}
    assert rub == {"2752": "DC", "2781": "DC", "2910": "DC", "4510": "DC"}
    assert res["regime_global_site"] == "DC"
    assert res["regime_global_libelle"].startswith("Déclaration")


def test_icpe_petite_step_hors_nomenclature():
    res = icpe_rubriques(capacite_step_eh=1500.0)
    assert res["rubriques"] == []
    assert res["regime_global_site"] == "NC"


def test_icpe_combustion_seuils():
    assert icpe_rubriques(combustion_mw=25.0)["rubriques"][0]["regime"] == "A"
    assert icpe_rubriques(combustion_mw=5.0)["rubriques"][0]["regime"] == "DC"
    assert icpe_rubriques(combustion_mw=1.0)["rubriques"] == []


# ---------------------------------------------------------------------------
# Stockage dangereux — SEVESO, rétention, incompatibles
# ---------------------------------------------------------------------------

def test_stockage_seveso_non_classe():
    res = stockage_dangereux("naocl=50,fecl3=20")
    assert res["seveso"]["classement"] == "non_seveso"
    assert res["seveso"]["somme_rapports_seuil_bas"] < 1.0


def test_stockage_seveso_seuil_bas_javel():
    # NaOCl = famille E1 (100 t bas / 200 t haut) : 150 t -> seuil bas
    res = stockage_dangereux("naocl=150,fecl3=20")
    assert res["seveso"]["classement"] == "seuil_bas"
    detail = {d["famille"]: d for d in res["seveso"]["details_familles"]}
    assert detail["E1"]["rapport_bas"] == pytest.approx(1.5)
    assert detail["E1"]["rapport_haut"] == pytest.approx(0.75)


def test_stockage_seveso_seuil_haut_methanol_nomme():
    # méthanol : substance nommée 500/5000 t -> 600 t = seuil bas ; 6000 t = haut
    res = stockage_dangereux("methanol=600")
    assert res["seveso"]["classement"] == "seuil_bas"
    res = stockage_dangereux("methanol=6000")
    assert res["seveso"]["classement"] == "seuil_haut"


def test_stockage_retention_conforme():
    # réservoirs 50 m3 + 30 m3 -> rétention = max(50, 0.5*80=40) = 50 m3
    res = stockage_dangereux("fecl3=20,naocl=30",
                             capacites_reservoirs_m3="50,30",
                             retention_existante_m3=60.0)
    ret = res["retention"]
    assert ret["plus_grand_reservoir_m3"] == 50.0
    assert ret["capacite_totale_m3"] == 80.0
    assert ret["retention_requise_m3"] == 50.0
    assert ret["retention_conforme"] is True


def test_stockage_retention_non_conforme():
    res = stockage_dangereux("fecl3=20", capacites_reservoirs_m3="50,30",
                             retention_existante_m3=30.0)
    assert res["retention"]["retention_requise_m3"] == 50.0
    assert res["retention"]["retention_conforme"] is False


def test_stockage_separation_javel_acide():
    res = stockage_dangereux("naocl=10,hcl=5")
    assert any("naocl" in s and "hcl" in s for s in res["separations_incompatibles"])


def test_stockage_erreurs():
    with pytest.raises(HseError):
        stockage_dangereux("produit_inconnu=10")
    with pytest.raises(HseError):
        stockage_dangereux("fecl3")
    with pytest.raises(HseError):
        stockage_dangereux("fecl3=abc")
    with pytest.raises(HseError):
        stockage_dangereux("fecl3=-5")
    with pytest.raises(HseError):
        stockage_dangereux("")


# ---------------------------------------------------------------------------
# FDS — résumé 16 sections
# ---------------------------------------------------------------------------

def test_fds_resume_fecl3():
    res = fds_resume("fecl3")
    assert set(res["sections"]) == set(SECTIONS_FDS)
    dangers = res["sections"]["dangers"]
    assert "GHS05" in dangers["pictogrammes_sgh"]
    assert "GHS07" in dangers["pictogrammes_sgh"]
    assert "H302" in dangers["mentions_h"]
    assert "H318" in dangers["mentions_h"]
    assert res["sections"]["identification"]["cas"] == "7705-08-0"
    assert res["classe_stockage"].startswith("acide")
    assert res["seveso_famille"] is None
    assert "fournisseur" in res["avertissement"]


def test_fds_resume_javel_e1_seveso():
    res = fds_resume("NaOCl")
    assert "GHS09" in res["sections"]["dangers"]["pictogrammes_sgh"]
    assert "H400" in res["sections"]["dangers"]["mentions_h"]
    assert "EUH031" in res["sections"]["dangers"]["mentions_h"]
    assert res["seveso_famille"] == "E1"


def test_fds_resume_biogaz_atex():
    res = fds_resume("biogaz")
    assert "GHS02" in res["sections"]["dangers"]["pictogrammes_sgh"]
    assert "H220" in res["sections"]["dangers"]["mentions_h"]
    assert res["seveso_famille"] == "P3a"


def test_fds_resume_erreur_et_liste():
    with pytest.raises(HseError):
        fds_resume("produit_inconnu")
    assert "fecl3" in liste_produits_fds()
    assert normaliser_produit("Eau de Javel") == "naocl"


# ---------------------------------------------------------------------------
# Skills (enregistrement à l'intégration par le parent)
# ---------------------------------------------------------------------------

def test_skills_hse_structure():
    noms = {s.nom for s in SKILLS_HSE}
    assert noms == {"eaux_atex_zonage", "eaux_icpe_rubriques",
                    "eaux_stockage_dangereux", "eaux_fds_resume"}
    for s in SKILLS_HSE:
        assert s.write is False
        assert s.confiance == 2
        assert s.handler is not None
        assert s.params
    assert set(SKILLS_HSE_PAR_NOM) == noms
    dicts = skills_hse_dicts()
    assert len(dicts) == 4
    for d in dicts:
        assert d["confiance"] == 2 and d["write"] is False and d["fonction"]
        json.dumps(d)  # sérialisable


def test_skills_hse_handlers_json_serialisables():
    for s in SKILLS_HSE:
        res = s.handler()
        json.dumps(res)  # résultat JSON-sérialisable
        assert "avertissement" in res
        assert "sources" in res


def test_skills_hse_handlers_avec_params():
    res = SKILLS_HSE_PAR_NOM["eaux_atex_zonage"].handler(
        gaz="biogaz", equipement="postcombustion",
        debit_fuite_nm3_h=1.0, volume_local_m3=80.0, debit_ventilation_m3_h=500.0)
    assert res["zone"] == "zone_1"
    json.dumps(res)
    res = SKILLS_HSE_PAR_NOM["eaux_icpe_rubriques"].handler(capacite_step_eh=120000.0)
    assert res["regime_global_site"] == "A"
    res = SKILLS_HSE_PAR_NOM["eaux_stockage_dangereux"].handler(
        produits="naocl=150,fecl3=20", capacites_reservoirs_m3="50,30",
        retention_existante_m3=60.0)
    assert res["seveso"]["classement"] == "seuil_bas"
    res = SKILLS_HSE_PAR_NOM["eaux_fds_resume"].handler(produit="methanol")
    assert "GHS02" in res["sections"]["dangers"]["pictogrammes_sgh"]
