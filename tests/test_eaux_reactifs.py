"""Tests déterministes du domaine réactifs & stocks des eaux (lot 9x, C32).

100 % local, stdlib uniquement : référentiel FDS embarqué, prévision de conso
depuis les bilans amont, seuils de réappro / stock mini, coûts EUR/m3 et
EUR/kg polluant éliminé, skills (SKILLS_REACTIFS).
"""

import json

import pytest

from hermes_local.espaces import eaux
from hermes_local.espaces.eaux_reactifs import (
    ALIAS_REACTIFS,
    REACTIFS,
    ReactifsError,
    cout_reactifs,
    fiche_fds,
    liste_reactifs,
    normaliser_reactif,
    parse_paires,
    prevision_conso,
    reactif_info,
    seuil_reappro,
)
from hermes_local.espaces.eaux_reactifs_skills import (
    SKILLS_REACTIFS,
    SKILLS_REACTIFS_PAR_NOM,
    skills_reactifs_dicts,
)


# ---------------------------------------------------------------------------
# Référentiel embarqué (FDS produits)
# ---------------------------------------------------------------------------

def test_referentiel_complet():
    assert set(REACTIFS) == {"FeCl3", "NaOCl", "Ca(OH)2", "Polymere", "CAP"}
    for code, r in REACTIFS.items():
        assert r["nom"] and r["fonction"] and r["stockage"]
        assert 0 < r["teneur_pct"] <= 100.0
        assert r["masse_molaire_g_mol"] > 0
        assert r["prix_eur_kg"] > 0
        assert r["conditionnements_kg"] and all(c > 0 for c in r["conditionnements_kg"])
        if r["forme"] == "liquide":
            assert r["densite_kg_l"] and r["densite_kg_l"] > 0
        fds = r["fds"]
        assert fds["cas"] and fds["mentions_danger"] and fds["conseils_prudence"]
        assert fds["epi"] and fds["incompatibilites"]
        assert "1272/2008" in r["source"]


def test_alias_reactifs():
    assert normaliser_reactif("chlorure ferrique") == "FeCl3"
    assert normaliser_reactif("Javel") == "NaOCl"
    assert normaliser_reactif("chaux hydratée") == "Ca(OH)2"
    assert normaliser_reactif("Ca(OH)2") == "Ca(OH)2"
    assert normaliser_reactif("floculant") == "Polymere"
    assert normaliser_reactif("charbon actif en poudre") == "CAP"
    assert set(ALIAS_REACTIFS.values()) <= set(REACTIFS)
    with pytest.raises(ReactifsError):
        normaliser_reactif("produit_inconnu")


def test_liste_reactifs_et_info():
    liste = liste_reactifs()
    assert set(liste["reactifs"]) == set(REACTIFS)
    info = reactif_info("fecl3")
    assert info["code"] == "FeCl3"
    assert info["fds"]["cas"] == "7705-08-0"
    assert any("GHS05" in p for p in info["fds"]["pictogrammes"])
    assert any(h.startswith("H314") for h in info["fds"]["mentions_danger"])
    json.dumps(info)  # JSON-sérialisable


def test_parse_paires():
    assert parse_paires("FeCl3=30, NaOCl=5") == {"FeCl3": 30.0, "NaOCl": 5.0}
    assert parse_paires("javel=2.5") == {"NaOCl": 2.5}
    assert parse_paires("") == {}
    with pytest.raises(ReactifsError):
        parse_paires("FeCl3")
    with pytest.raises(ReactifsError):
        parse_paires("FeCl3=abc")
    with pytest.raises(ReactifsError):
        parse_paires("inconnu=1")


# ---------------------------------------------------------------------------
# 1. Prévision de consommation
# ---------------------------------------------------------------------------

def test_prevision_conso_bilan_massique():
    res = prevision_conso(1000.0, {"FeCl3": 30.0, "NaOCl": 5.0}, horizon_j=30.0)
    fecl3 = res["previsions"]["FeCl3"]
    # 1000 m3/j x 30 mg/L = 30 kg/j de produit commercial
    assert fecl3["conso_produit_kg_j"] == pytest.approx(30.0)
    # matière active = 40 % teneur
    assert fecl3["conso_matiere_active_kg_j"] == pytest.approx(12.0)
    assert fecl3["conso_produit_kg_horizon"] == pytest.approx(900.0)
    assert res["conso_totale_produit_kg_j"] == pytest.approx(35.0)
    assert res["unites"]["conso"].startswith("kg/j")
    json.dumps(res)


def test_prevision_conso_avec_stock_et_autonomie():
    res = prevision_conso(1000.0, {"FeCl3": 30.0}, horizon_j=30.0,
                          stock_actuel_kg={"FeCl3": 450.0})
    fecl3 = res["previsions"]["FeCl3"]
    assert fecl3["autonomie_j"] == pytest.approx(15.0)  # 450 kg / 30 kg/j
    assert fecl3["rupture_avant_horizon"] is True
    assert fecl3["stock_projete_kg_horizon"] == pytest.approx(450.0 - 900.0)
    res2 = prevision_conso(1000.0, {"FeCl3": 30.0}, horizon_j=10.0,
                           stock_actuel_kg={"FeCl3": 450.0})
    assert res2["previsions"]["FeCl3"]["rupture_avant_horizon"] is False


def test_prevision_conso_chainee_avec_eaux_coagulation():
    """Chaînage amont : la conso de eaux_coagulation est reprise telle quelle."""
    pytest.importorskip("chempy")  # eaux.dose_coagulant vérifie la masse molaire via ChemPy
    amont = eaux.dose_coagulant(2000.0, 25.0, reactif="FeCl3")
    assert amont["conso_kg_j"] == pytest.approx(50.0)
    res = prevision_conso(2000.0, {"FeCl3": 25.0}, horizon_j=7.0)
    assert res["previsions"]["FeCl3"]["conso_produit_kg_j"] == pytest.approx(amont["conso_kg_j"])
    assert res["previsions"]["FeCl3"]["conso_produit_kg_horizon"] == pytest.approx(350.0)


def test_prevision_conso_erreurs():
    with pytest.raises(ReactifsError):
        prevision_conso(0.0, {"FeCl3": 30.0})
    with pytest.raises(ReactifsError):
        prevision_conso(1000.0, {})
    with pytest.raises(ReactifsError):
        prevision_conso(1000.0, {"FeCl3": -1.0})
    with pytest.raises(ReactifsError):
        prevision_conso(1000.0, {"FeCl3": 30.0}, horizon_j=0.0)
    with pytest.raises(ReactifsError):
        prevision_conso(1000.0, {"inconnu": 1.0})


# ---------------------------------------------------------------------------
# 2. Seuils de réapprovisionnement et stock mini
# ---------------------------------------------------------------------------

def test_seuil_reappro_math():
    res = seuil_reappro({"FeCl3": 30.0}, delai_livraison_j=7.0, securite_j=7.0,
                        couverture_j=90.0, stock_actuel_kg={"FeCl3": 200.0})
    d = res["detail"]["FeCl3"]
    assert d["stock_mini_kg"] == pytest.approx(30.0 * 7.0)          # 210 kg
    assert d["seuil_reappro_kg"] == pytest.approx(30.0 * 14.0)       # 420 kg
    assert d["commande_a_declencher"] is True                        # 200 <= 420
    # qte = 30 x (7+90) - 200 = 2710 kg -> arrondi au bigbag 1420 kg -> 2840 kg (2 x 1420)
    assert d["qte_conseillee_kg"] == pytest.approx(2710.0)
    assert d["qte_arrondie_conditionnement_kg"] == pytest.approx(2840.0)
    assert d["nb_conditionnements_max"] == 2
    assert res["achat_groupe_suggere"] is False
    json.dumps(res)


def test_seuil_reappro_stock_suffisant_et_achat_groupe():
    res = seuil_reappro({"FeCl3": 30.0, "NaOCl": 5.0, "Ca(OH)2": 10.0},
                        delai_livraison_j=7.0, securite_j=7.0,
                        stock_actuel_kg={"FeCl3": 5000.0, "NaOCl": 10.0, "Ca(OH)2": 50.0})
    assert res["detail"]["FeCl3"]["commande_a_declencher"] is False
    assert res["detail"]["NaOCl"]["commande_a_declencher"] is True
    assert res["detail"]["Ca(OH)2"]["commande_a_declencher"] is True
    assert res["nb_reactifs_a_reapprovisionner"] == 2
    assert res["achat_groupe_suggere"] is True


def test_seuil_reappro_erreurs():
    with pytest.raises(ReactifsError):
        seuil_reappro({})
    with pytest.raises(ReactifsError):
        seuil_reappro({"FeCl3": -1.0})
    with pytest.raises(ReactifsError):
        seuil_reappro({"FeCl3": 1.0}, securite_j=-1.0)
    with pytest.raises(ReactifsError):
        seuil_reappro({"FeCl3": 1.0}, couverture_j=0.0)


# ---------------------------------------------------------------------------
# 3. Coût des réactifs
# ---------------------------------------------------------------------------

def test_cout_reactifs_unites():
    res = cout_reactifs(1000.0, {"FeCl3": 30.0, "NaOCl": 5.0},
                        polluant="DCO", c_in_mg_l=450.0, c_out_mg_l=50.0)
    # FeCl3 : 30 kg/j x 0.30 EUR/kg = 9 EUR/j ; NaOCl : 5 kg/j x 0.20 = 1 EUR/j
    assert res["cout_total_eur_j"] == pytest.approx(10.0)
    assert res["detail_par_reactif"]["FeCl3"]["cout_eur_j"] == pytest.approx(9.0)
    assert res["detail_par_reactif"]["FeCl3"]["part_pct"] == pytest.approx(90.0)
    assert res["cout_eur_m3"] == pytest.approx(0.01)                 # 10 EUR/j / 1000 m3/j
    # charge DCO éliminée = 1000 x (450-50)/1000 = 400 kg/j
    assert res["charge_eliminee_kg_j"] == pytest.approx(400.0)
    assert res["cout_eur_kg_polluant_elimine"] == pytest.approx(10.0 / 400.0)
    assert res["warnings"] == []
    json.dumps(res)


def test_cout_reactifs_prix_surcharge_et_sans_elimination():
    res = cout_reactifs(500.0, {"Polymere": 2.0}, polluant="MES",
                        c_in_mg_l=100.0, c_out_mg_l=100.0,
                        prix_eur_kg={"Polymere": 4.0})
    # 500 x 2/1000 = 1 kg/j x 4 EUR/kg = 4 EUR/j ; aucune élimination -> EUR/kg None
    assert res["cout_total_eur_j"] == pytest.approx(4.0)
    assert res["detail_par_reactif"]["Polymere"]["prix_source"] == "paramètre"
    assert res["cout_eur_kg_polluant_elimine"] is None
    assert res["warnings"]
    assert res["cout_eur_m3"] == pytest.approx(4.0 / 500.0)


def test_cout_reactifs_erreurs():
    with pytest.raises(ReactifsError):
        cout_reactifs(0.0, {"FeCl3": 30.0})
    with pytest.raises(ReactifsError):
        cout_reactifs(1000.0, {})
    with pytest.raises(ReactifsError):
        cout_reactifs(1000.0, {"FeCl3": 30.0}, c_in_mg_l=-1.0)
    with pytest.raises(ReactifsError):
        cout_reactifs(1000.0, {"FeCl3": 30.0}, prix_eur_kg={"FeCl3": -1.0})


def test_cout_reactifs_chaine_avec_eaux_bilan():
    """Chaînage amont : la charge éliminée rejoint le bilan eaux_bilan."""
    bilan = eaux.bilan_charges(1000.0, {"DCO": 450.0})
    assert bilan["charges_kg_j"]["DCO"] == pytest.approx(450.0)
    res = cout_reactifs(1000.0, {"FeCl3": 30.0}, polluant="DCO",
                        c_in_mg_l=450.0, c_out_mg_l=50.0)
    charge = bilan["charges_kg_j"]["DCO"] - 1000.0 * 50.0 / 1000.0
    assert res["charge_eliminee_kg_j"] == pytest.approx(charge)


# ---------------------------------------------------------------------------
# 4. FDS
# ---------------------------------------------------------------------------

def test_fiche_fds_produit_et_tous():
    f = fiche_fds("chaux")
    assert f["code"] == "Ca(OH)2"
    assert f["fds"]["cas"] == "1305-62-0"
    assert any("H318" in h for h in f["fds"]["mentions_danger"])
    assert "fournisseur" in f["rappel"]
    tous = fiche_fds("")
    assert set(tous["produits"]) == set(REACTIFS)
    for code, p in tous["produits"].items():
        assert p["fds"]["cas"] and p["fds"]["epi"]
    json.dumps(tous)
    with pytest.raises(ReactifsError):
        fiche_fds("kryptonite")


# ---------------------------------------------------------------------------
# Skills (format SKILLS_REACTIFS, handlers JSON-sérialisables)
# ---------------------------------------------------------------------------

def test_skills_reactifs_definition():
    noms = [s.nom for s in SKILLS_REACTIFS]
    assert noms == ["eaux_stock_prevision", "eaux_seuil_reappro",
                    "eaux_cout_reactifs", "eaux_fds"]
    assert set(SKILLS_REACTIFS_PAR_NOM) == set(noms)
    for s in SKILLS_REACTIFS:
        assert s.write is False
        assert 1 <= s.confiance <= 3
        assert s.handler is not None and s.params
        d = s.to_dict()
        assert set(d) >= {"nom", "description", "params", "write", "confiance"}
    dicts = skills_reactifs_dicts()
    assert len(dicts) == 4 and all(d["fonction"] for d in dicts)
    json.dumps(dicts)


def test_skills_reactifs_handlers():
    pre = SKILLS_REACTIFS_PAR_NOM["eaux_stock_prevision"].handler(
        debit_m3_j=1000.0, doses_mg_l="FeCl3=30", horizon_j=30.0,
        stock_actuel_kg="FeCl3=450")
    assert pre["previsions"]["FeCl3"]["autonomie_j"] == pytest.approx(15.0)
    json.dumps(pre)

    seuil = SKILLS_REACTIFS_PAR_NOM["eaux_seuil_reappro"].handler(
        consos_kg_j="FeCl3=30,NaOCl=5", delai_livraison_j=7.0, securite_j=7.0,
        couverture_j=90.0, stock_actuel_kg="FeCl3=200,NaOCl=10")
    assert seuil["achat_groupe_suggere"] is True
    json.dumps(seuil)

    cout = SKILLS_REACTIFS_PAR_NOM["eaux_cout_reactifs"].handler(
        debit_m3_j=1000.0, doses_mg_l="FeCl3=30", polluant="DCO",
        c_in_mg_l=450.0, c_out_mg_l=50.0, prix_eur_kg="")
    assert cout["cout_eur_m3"] == pytest.approx(9.0 / 1000.0)
    json.dumps(cout)

    fds = SKILLS_REACTIFS_PAR_NOM["eaux_fds"].handler(produit="javel")
    assert fds["code"] == "NaOCl"
    json.dumps(fds)


def test_skills_reactifs_handlers_erreurs():
    with pytest.raises(ReactifsError):
        SKILLS_REACTIFS_PAR_NOM["eaux_stock_prevision"].handler(
            debit_m3_j=-1.0, doses_mg_l="FeCl3=30")
    with pytest.raises(ReactifsError):
        SKILLS_REACTIFS_PAR_NOM["eaux_fds"].handler(produit="inconnu")


def test_parse_paires_rejette_nan_inf_et_cle_vide():
    with pytest.raises(ReactifsError):
        parse_paires("FeCl3=nan")
    with pytest.raises(ReactifsError):
        parse_paires("FeCl3=inf")
    with pytest.raises(ReactifsError):
        parse_paires("=30")
