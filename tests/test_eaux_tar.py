"""Tests déterministes du domaine tours de refroidissement & légionellose (lot 9x, C33).

100 % local, stdlib uniquement : classement ICPE 2921, seuils Legionella
(arrêtés du 14/12/2013), ARM simplifiée, stratégie biocide/anti-tartre (bilan eau
réutilisant `eaux.tour_refroidissement`), carnet sanitaire, et skills.
"""

import json

import pytest

from hermes_local.core.fiche import unite_reconnue
from hermes_local.espaces.eaux import tour_refroidissement
from hermes_local.espaces.eaux_tar import (
    BIOCIDES_NON_OXYDANTS,
    BIOCIDES_OXYDANTS,
    DELAI_INJECTION_PRELEVEMENT_J,
    FACTEURS_RISQUE_ARM,
    INHIBITEURS_CORROSION,
    INHIBITEURS_TARTRE,
    SEUIL_CONFORME_UFC_L,
    SEUIL_CRITIQUE_UFC_L,
    SEUIL_ENREGISTREMENT_KW,
    SOURCES_REGLEMENTAIRES,
    TarError,
    analyse_risque_tar,
    carnet_sanitaire,
    classement_icpe_2921,
    seuils_legionella,
    strategie_biocide,
)
from hermes_local.espaces.eaux_tar_skills import (
    SKILLS_TAR,
    SKILLS_TAR_PAR_NOM,
    skills_tar_dicts,
)


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_tables_reglementaires_completetes():
    assert SEUIL_CONFORME_UFC_L == 1000
    assert SEUIL_CRITIQUE_UFC_L == 100000
    assert SEUIL_ENREGISTREMENT_KW == 3000.0
    assert DELAI_INJECTION_PRELEVEMENT_J == 2.0  # 48 h
    assert SOURCES_REGLEMENTAIRES
    assert any("14/12/2013" in s for s in SOURCES_REGLEMENTAIRES)
    assert any("528/2012" in s for s in SOURCES_REGLEMENTAIRES)  # BPR TP 11
    for famille, table in (("oxydants", BIOCIDES_OXYDANTS), ("non-oxydants", BIOCIDES_NON_OXYDANTS)):
        assert table, famille
        for cle, prod in table.items():
            assert prod["libelle"] and prod["ph_efficace"]
            assert prod["dose_choc_mg_l"][0] < prod["dose_choc_mg_l"][1]
    for famille, table in (("anti-tartre", INHIBITEURS_TARTRE), ("anti-corrosion", INHIBITEURS_CORROSION)):
        assert table, famille
        for cle, prod in table.items():
            assert prod["libelle"] and prod["role"] and prod["dose_continu_mg_l"][0] < prod["dose_continu_mg_l"][1]
    for cle, f in FACTEURS_RISQUE_ARM.items():
        assert f["poids"] > 0 and f["danger"]


# ---------------------------------------------------------------------------
# Classement ICPE 2921
# ---------------------------------------------------------------------------

def test_classement_icpe_seuil_enregistrement():
    res = classement_icpe_2921(3000.0)
    assert res["regime"] == "E"
    assert res["delai_max_prelevement_j"] == 30.0       # analyse mensuelle
    assert res["frequence_analyse_legionella"] == "mensuelle"
    assert "DEVP1305353A" in res["arrete_applicable"]
    res = classement_icpe_2921(15000.0)
    assert res["regime"] == "E"


def test_classement_icpe_declaration_controle():
    res = classement_icpe_2921(2999.9)
    assert res["regime"] == "DC"
    assert res["delai_max_prelevement_j"] == 60.0       # analyse bimestrielle
    assert res["frequence_analyse_legionella"] == "bimestrielle"


def test_classement_icpe_erreurs():
    with pytest.raises(TarError):
        classement_icpe_2921(0.0)
    with pytest.raises(TarError):
        classement_icpe_2921(-100.0)
    json.dumps(classement_icpe_2921(3000.0), ensure_ascii=False)


# ---------------------------------------------------------------------------
# Seuils Legionella (arrêté du 14/12/2013)
# ---------------------------------------------------------------------------

def test_seuils_conforme():
    res = seuils_legionella(999.0)
    assert res["bande"] == "conforme"
    assert res["conforme"] is True
    assert res["seuils_ufc_l"] == {"conforme_max": 1000, "critique_min": 100000}
    assert len(res["actions"]) == 1
    assert res["norme_analyse"].startswith("NF T90-431")


def test_seuils_alerte_1000():
    res = seuils_legionella(1000.0)
    assert res["bande"] == "alerte"
    assert res["conforme"] is False
    texte = json.dumps(res["actions"], ensure_ascii=False)
    assert "choc biocide" in texte
    assert "2 à 7 jours" in texte          # re-analyse 48 h – 1 semaine
    assert "3e dérive consécutive" in texte


def test_seuils_alerte_borne_99999():
    assert seuils_legionella(99999.0)["bande"] == "alerte"


def test_seuils_critique_100000():
    res = seuils_legionella(100000.0)
    assert res["bande"] == "critique"
    assert res["conforme"] is False
    texte = json.dumps(res["actions"], ensure_ascii=False)
    assert "Arrêt immédiat de la dispersion" in texte
    assert "URGENT &amp; IMPORTANT".replace("&amp;", "&") in texte or "URGENT & IMPORTANT" in texte
    assert "sous 24 h" in texte            # information du préfet
    assert "6 mois" in texte               # vérification par organisme indépendant
    assert "1 000 UFC/L" in texte          # redémarrage après résultat < 1 000 UFC/L


def test_seuils_espece_spp_warning():
    res = seuils_legionella(5000.0, espece="Legionella spp")
    assert res["espece"] == "legionella_spp"
    assert res["warnings"] and "pneumophila" in res["warnings"][0]


def test_seuils_erreurs_et_json():
    with pytest.raises(TarError):
        seuils_legionella(-1.0)
    with pytest.raises(TarError):
        seuils_legionella(100.0, espece="e_coli")
    with pytest.raises(TarError):
        seuils_legionella(100.0, puissance_kw=0.0)
    json.dumps(seuils_legionella(12000.0, id_site="site1", point_mesure="bac_tour_1"),
               ensure_ascii=False)


# ---------------------------------------------------------------------------
# Analyse de risque (ARM) simplifiée
# ---------------------------------------------------------------------------

def test_arm_defaut_faible():
    res = analyse_risque_tar()
    assert res["score"] == 3                # seule la température (30 °C) est dans 20–45 °C
    assert res["niveau_risque"] == "faible"
    assert set(res["facteurs_actifs"]) == {"temperature_20_45_c"}


def test_arm_tres_eleve():
    res = analyse_risque_tar(temperature_c=35.0, bras_morts=True, entartrage_biofilm=True,
                             traitement_biocide=False)
    assert res["score"] == 12               # 3+3+3+3
    assert res["niveau_risque"] == "tres_eleve"
    assert len(res["actions_prioritaires"]) == 4
    # triées par poids décroissant
    poids = [a["poids"] for a in res["actions_prioritaires"]]
    assert poids == sorted(poids, reverse=True)
    assert "révisée" in res["revision_arm"]


def test_arm_eleve():
    res = analyse_risque_tar(temperature_c=25.0, purge_automatisee=False, analyse_a_jour=False)
    assert res["score"] == 7                # 3+2+2
    assert res["niveau_risque"] == "eleve"


def test_arm_hors_zone_temperature():
    res = analyse_risque_tar(temperature_c=10.0)
    assert res["score"] == 0
    assert res["niveau_risque"] == "faible"
    res = analyse_risque_tar(temperature_c=55.0)
    assert "temperature_20_45_c" not in res["facteurs_actifs"]


def test_arm_erreurs_et_json():
    with pytest.raises(TarError):
        analyse_risque_tar(temperature_c=0.0)
    with pytest.raises(TarError):
        analyse_risque_tar(temperature_c=150.0)
    with pytest.raises(TarError):
        analyse_risque_tar(puissance_kw=0.0)
    json.dumps(analyse_risque_tar(bras_morts=True), ensure_ascii=False)


# ---------------------------------------------------------------------------
# Stratégie biocide / anti-tartre (réutilise eaux_tour)
# ---------------------------------------------------------------------------

def test_biocide_bilan_eau_reutilise_eaux_tour():
    res = strategie_biocide(ph=7.0, cycles=5.0, debit_circulation_m3_h=500.0, delta_t=10.0,
                            pertes_evap_pct=1.0)
    attendu = tour_refroidissement(500.0, 10.0, pertes_evap_pct=1.0, cycles=5.0)
    assert res["bilan_eau"] == attendu
    assert res["bilan_eau"]["appoint_m3_h"] == pytest.approx(6.25)   # evap 5 + purge 1.25
    assert res["appoint_m3_j"] == pytest.approx(150.0)


def test_biocide_choix_oxydant_selon_ph():
    assert strategie_biocide(ph=7.0)["oxydant_recommande"]["famille"] == "naocl"
    assert strategie_biocide(ph=8.5)["oxydant_recommande"]["famille"] == "brome"
    res = strategie_biocide(ph=9.2)
    assert res["oxydant_recommande"]["famille"] == "h2o2"
    assert any("8,8" in a for a in res["alertes"])
    # pH 7 : HOCl majoritaire
    res = strategie_biocide(ph=7.0)
    assert res["fractions_actives"]["hocl_pct"] == pytest.approx(77.62, abs=0.01)
    # pH 8,5 : alerte chlore si naocl forcé, HOBr calculé
    res = strategie_biocide(ph=8.5, reactif="naocl")
    assert res["oxydant_recommande"]["famille"] == "naocl"
    assert any("efficacité du chlore" in a for a in res["alertes"])
    assert res["fractions_actives"]["hobr_pct"] == pytest.approx(58.55, abs=0.01)


def test_biocide_conso_kg_j_depuis_bilan_eau():
    # cycles 5, appoint 150 m3/j : conso = dose_circuit/5 * 150/1000
    res = strategie_biocide(ph=7.0, cycles=5.0, debit_circulation_m3_h=500.0, delta_t=10.0,
                            pertes_evap_pct=1.0, durete_th_mmol=3.0)
    ox = res["oxydant_recommande"]
    assert ox["dose_circuit_mg_l"] == (0.5, 1.0)                 # continu naocl
    assert ox["dose_appoint_g_m3"] == pytest.approx(0.75 / 5.0)
    assert ox["conso_kg_j"] == pytest.approx(0.75 / 5.0 * 150.0 / 1000.0)
    assert res["non_oxydant_alternance"]["famille"] == "isothiazolinones"
    assert res["anti_tartre"] is None                            # dureté 3 <= 4 et cycles 5 <= 5
    assert res["anti_corrosion"]["famille"] == "azoles"
    attendu = (ox["conso_kg_j"] + res["non_oxydant_alternance"]["conso_kg_j"]
               + res["anti_corrosion"]["conso_kg_j"])
    assert res["conso_totale_produits_kg_j"] == pytest.approx(attendu)
    assert any("48 h" in a for a in res["alertes"])
    assert any("TP 11" in a for a in res["alertes"])


def test_biocide_choc_et_anti_tartre():
    res = strategie_biocide(ph=7.0, cycles=6.5, durete_th_mmol=5.0, traitement="choc")
    assert res["oxydant_recommande"]["dose_circuit_mg_l"] == (5.0, 10.0)   # choc naocl
    assert res["non_oxydant_alternance"]["famille"] == "dbnpa"
    assert res["anti_tartre"]["famille"] == "phosphonates"
    assert any("Cycles" in a or "cycles" in a for a in res["alertes"])
    assert any("1 semaine" in a for a in res["alertes"])                  # re-analyse après choc


def test_biocide_erreurs_et_json():
    with pytest.raises(TarError):
        strategie_biocide(ph=0.0)
    with pytest.raises(TarError):
        strategie_biocide(ph=14.0)
    with pytest.raises(TarError):
        strategie_biocide(cycles=1.0)
    with pytest.raises(TarError):
        strategie_biocide(conductivite_us_cm=0.0)
    with pytest.raises(TarError):
        strategie_biocide(durete_th_mmol=-1.0)
    with pytest.raises(TarError):
        strategie_biocide(traitement="inconnu")
    json.dumps(strategie_biocide(), ensure_ascii=False)


# ---------------------------------------------------------------------------
# Carnet sanitaire
# ---------------------------------------------------------------------------

def test_carnet_entrees_et_conforme():
    res = carnet_sanitaire("800,900", puissance_kw=3000.0, delai_prelevement_j=10.0,
                           dernier_choc_j=10.0, id_site="site1", point_mesure="bac_tour_1")
    assert res["regime_icpe"] == "E"
    assert len(res["entrees_analyses"]) == 2
    assert all(e["conforme"] for e in res["entrees_analyses"])
    assert res["tableau_suivi_derives"]["n_derives_alerte"] == 0
    assert res["conforme"] is True
    assert res["echeance_prelevement"]["delai_max_j"] == 30.0
    assert res["echeance_prelevement"]["jours_restants"] == pytest.approx(20.0)
    assert res["echeance_prelevement"]["en_retard"] is False
    assert res["prelevement_valide_48h"] is True


def test_carnet_derive_alerte():
    res = carnet_sanitaire("800,1500,900", delai_prelevement_j=10.0)
    d = res["tableau_suivi_derives"]
    assert d["n_derives_alerte"] == 1
    assert d["derives_consecutives_fin_chronique"] == 0   # dernière analyse conforme
    assert res["conforme"] is False
    texte = json.dumps(res["actions_en_cours"], ensure_ascii=False)
    assert "choc biocide" in texte


def test_carnet_trois_derives_consecutives_info_inspection():
    res = carnet_sanitaire("1000,2000,3000", delai_prelevement_j=5.0)
    assert res["tableau_suivi_derives"]["derives_consecutives_fin_chronique"] == 3
    texte = json.dumps(res["actions_en_cours"], ensure_ascii=False)
    assert "3 analyses consécutives" in texte
    assert "inspection des installations classées" in texte


def test_carnet_critique():
    res = carnet_sanitaire("150000", delai_prelevement_j=5.0)
    assert res["tableau_suivi_derives"]["n_critiques"] == 1
    texte = json.dumps(res["actions_en_cours"], ensure_ascii=False)
    assert "Arrêt immédiat de la dispersion" in texte
    assert "sous 24 h" in texte


def test_carnet_regime_dc_bimestriel():
    res = carnet_sanitaire("800", puissance_kw=1000.0, delai_prelevement_j=45.0)
    assert res["regime_icpe"] == "DC"
    assert res["echeance_prelevement"]["delai_max_j"] == 60.0
    assert res["echeance_prelevement"]["en_retard"] is False
    assert res["conforme"] is True


def test_carnet_echeance_depassee():
    res = carnet_sanitaire("800", puissance_kw=3000.0, delai_prelevement_j=40.0)
    assert res["echeance_prelevement"]["en_retard"] is True
    assert res["conforme"] is False
    assert any("fréquence" in w for w in res["warnings"])


def test_carnet_regle_48h_apres_choc():
    res = carnet_sanitaire("800", dernier_choc_j=1.0)
    assert res["prelevement_valide_48h"] is False
    assert res["conforme"] is False
    assert any("48 h" in w for w in res["warnings"])


def test_carnet_taux_non_conformite():
    res = carnet_sanitaire("800", n_echantillons=10, n_non_conformes=2)
    assert res["taux_non_conformite_pct"] == pytest.approx(20.0)
    assert res["conforme"] is False


def test_carnet_erreurs_et_json():
    with pytest.raises(TarError):
        carnet_sanitaire("abc")
    with pytest.raises(TarError):
        carnet_sanitaire("-5")
    with pytest.raises(TarError):
        carnet_sanitaire("800", delai_prelevement_j=-1.0)
    with pytest.raises(TarError):
        carnet_sanitaire("800", n_echantillons=2, n_non_conformes=5)
    with pytest.raises(TarError):
        carnet_sanitaire("800", puissance_kw=0.0)
    json.dumps(carnet_sanitaire("800,1500,150000", id_site="s", point_mesure="bac"),
               ensure_ascii=False)


# ---------------------------------------------------------------------------
# Skills (définitions enregistrées à l'intégration)
# ---------------------------------------------------------------------------

def test_skills_tar_structure():
    assert len(SKILLS_TAR) == 3
    ids = {s.nom for s in SKILLS_TAR}
    assert ids == {"eaux_tar_legionelle", "eaux_tar_biocide", "eaux_tar_carnet_sanitaire"}
    assert set(SKILLS_TAR_PAR_NOM) == ids
    for s in SKILLS_TAR:
        assert s.write is False
        assert 2 <= s.confiance <= 3
        assert callable(s.handler)
        assert s.params
        # contrat d'unités : chaque paramètre doit porter un suffixe d'unité reconnu
        for p in s.params:
            assert unite_reconnue(p), f"paramètre sans unité reconnue : {s.nom}.{p}"
    dicts = skills_tar_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_tar_niveaux_confiance():
    assert SKILLS_TAR_PAR_NOM["eaux_tar_legionelle"].confiance == 2
    assert SKILLS_TAR_PAR_NOM["eaux_tar_biocide"].confiance == 3
    assert SKILLS_TAR_PAR_NOM["eaux_tar_carnet_sanitaire"].confiance == 2


def test_skills_tar_handlers_appelables():
    r = SKILLS_TAR_PAR_NOM["eaux_tar_legionelle"].handler(
        legionelles_ufc_l=100000.0, espece="legionella_pneumophila",
        puissance_kw=5000.0, id_site="site1", point_mesure="retour_tour")
    assert r["bande"] == "critique" and r["conforme"] is False
    assert r["regime_icpe"] == "E"

    r = SKILLS_TAR_PAR_NOM["eaux_tar_biocide"].handler(
        ph=8.5, temperature_c=32.0, cycles=5.0, debit_circulation_m3_h=500.0, delta_t=10.0,
        pertes_evap_pct=1.0, conductivite_us_cm=1500.0, durete_th=3.0, traitement="continu")
    assert r["oxydant_recommande"]["famille"] == "brome"
    assert r["bilan_eau"]["appoint_m3_h"] == pytest.approx(6.25)

    r = SKILLS_TAR_PAR_NOM["eaux_tar_carnet_sanitaire"].handler(
        resultats_ufc_l="800,900", puissance_kw=3000.0, delai_prelevement_j=10.0,
        dernier_choc_j=10.0, n_echantillons=2, n_non_conformes=0,
        id_site="site1", point_mesure="bac_tour_1")
    assert r["conforme"] is True
    assert r["frequence_analyse"] == "mensuelle"
    json.dumps(r, ensure_ascii=False)
