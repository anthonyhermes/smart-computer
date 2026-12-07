"""Tests déterministes du domaine ANC / SPANC ≤ 20 EH (lot 9x, chantier C35).

100 % local, stdlib uniquement : dimensionnement des filières (fosse toutes eaux,
épandage, filtre à sable, tertre, micro-station, filtres plantés), choix de
filière selon le site, contrôles SPANC (périodicité ≤ 10 ans, diagnostic vente,
vidange 50 %), et skills (structure + handlers appelables + JSON-sérialisable).

Exécution : pytest tests/test_eaux_anc.py -q
"""

import json

import pytest

from hermes_local.espaces.eaux_anc import (
    CHARGES_EPANDAGE_L_M2_J,
    CONTROLE_PERIODICITE_MAX_ANS,
    DEBIT_EH_L_J,
    DIAGNOSTIC_VENTE_VALIDITE_ANS,
    EH_MAX,
    FILIERE_FOSSE_EPANDAGE,
    FILIERE_FOSSE_FILTRE_SABLE_DRAINE,
    FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE,
    FILIERE_FOSSE_TERTRE,
    FILIERE_FILTRE_PLANTE_VERTICAL,
    FILIERE_MICRO_STATION,
    FILIERS,
    SOURCES,
    VIDANGE_SEUIL_PCT,
    AncError,
    charge_epandage,
    choisir_filiere,
    controle_spanc,
    dimensionner_anc,
    dimensionner_epandage,
    dimensionner_filtre_plante,
    dimensionner_filtre_sable,
    dimensionner_fosse,
    dimensionner_micro_station,
    dimensionner_tertre,
    dimensionner_traitement,
    normaliser_filiere,
    prochaine_echeance_controle,
    vidange_fosse,
)
from hermes_local.espaces.eaux_anc_skills import (
    SKILLS_ANC,
    SKILLS_ANC_PAR_NOM,
    skills_anc_dicts,
)


# ---------------------------------------------------------------------------
# Tables embarquées et normalisation
# ---------------------------------------------------------------------------

def test_tables_embarquees_coherentes():
    assert EH_MAX == 20
    assert len(SOURCES) >= 3
    for f, infos in FILIERS.items():
        assert infos["libelle"] and infos["pre_traitement"]
        assert isinstance(infos["agrement_requis"], bool)
    # micro-stations et filtres plantés soumis à agrément
    assert FILIERS[FILIERE_MICRO_STATION]["agrement_requis"] is True
    assert FILIERS[FILIERE_FILTRE_PLANTE_VERTICAL]["agrement_requis"] is True
    assert FILIERS[FILIERE_FOSSE_EPANDAGE]["agrement_requis"] is False
    # plages de perméabilité des épandages : 3 plages couvrant 50-500 mm/h
    assert [p["charge_l_m2_j"] for p in CHARGES_EPANDAGE_L_M2_J] == [25.0, 40.0, 50.0]


def test_normaliser_filiere_alias():
    assert normaliser_filiere("Tertre d'infiltration") == FILIERE_FOSSE_TERTRE
    assert normaliser_filiere("micro-station") == FILIERE_MICRO_STATION
    assert normaliser_filiere("phytoépuration") == FILIERE_FILTRE_PLANTE_VERTICAL
    assert normaliser_filiere("tranchees") == FILIERE_FOSSE_EPANDAGE
    with pytest.raises(AncError):
        normaliser_filiere("station_de_100_eh")


def test_eh_hors_plage():
    for mauvais in (0, 21, -3, "abc", None):
        with pytest.raises(AncError):
            dimensionner_fosse(mauvais)


# ---------------------------------------------------------------------------
# Fosse toutes eaux
# ---------------------------------------------------------------------------

def test_fosse_5_eh_3_m3():
    res = dimensionner_fosse(5)
    assert res["volume_utile_m3"] == 3.0
    assert res["debit_m3_j"] == pytest.approx(5 * DEBIT_EH_L_J / 1000.0)
    assert res["temps_sejour_j"] == pytest.approx(3.0 / 0.75, abs=0.01)


def test_fosse_10_eh_8_m3():
    res = dimensionner_fosse(10)
    assert res["volume_utile_m3"] == 8.0  # 3 + (10-5)*1
    assert res["temps_sejour_j"] == pytest.approx(8.0 / 1.5, abs=0.01)


def test_fosse_20_eh_18_m3():
    assert dimensionner_fosse(20)["volume_utile_m3"] == 18.0


# ---------------------------------------------------------------------------
# Épandage
# ---------------------------------------------------------------------------

def test_charge_epandage_selon_k():
    assert charge_epandage(25.0) is None       # K < 50 : pas d'épandage
    assert charge_epandage(75.0) == 25.0
    assert charge_epandage(150.0) == 40.0
    assert charge_epandage(300.0) == 50.0
    assert charge_epandage(500.0) is None      # K >= 500 : déconseillé
    with pytest.raises(AncError):
        charge_epandage(-1.0)


def test_epandage_5_eh_k75():
    res = dimensionner_epandage(5, 75.0)
    assert res["debit_l_j"] == 750.0
    assert res["charge_admise_l_m2_j"] == 25.0
    assert res["surface_fond_m2"] == pytest.approx(30.0)      # 750 / 25
    assert res["longueur_totale_tranchees_m"] == pytest.approx(60.0)  # 30 / 0,5
    assert res["nb_tranchees"] == 2                             # ceil(60/30)
    assert res["longueur_moyenne_tranchee_m"] == pytest.approx(30.0)


def test_epandage_5_eh_k150():
    res = dimensionner_epandage(5, 150.0)
    assert res["surface_fond_m2"] == pytest.approx(18.75)      # 750 / 40
    assert res["nb_tranchees"] == 2                             # ceil(37,5/30)


def test_epandage_20_eh_k300():
    res = dimensionner_epandage(20, 300.0)
    assert res["surface_fond_m2"] == pytest.approx(60.0)       # 3000 / 50
    assert res["nb_tranchees"] == 4                             # ceil(120/30)


def test_epandage_hors_plage_k():
    with pytest.raises(AncError):
        dimensionner_epandage(5, 40.0)     # K < 50
    with pytest.raises(AncError):
        dimensionner_epandage(5, 500.0)    # K >= 500
    with pytest.raises(AncError):
        dimensionner_epandage(5, 100.0, debit_eh_l_j=0.0)


# ---------------------------------------------------------------------------
# Filtre à sable, tertre, micro-station, filtre planté
# ---------------------------------------------------------------------------

def test_filtre_sable_5_eh():
    res = dimensionner_filtre_sable(5, draine=True)
    assert res["surface_m2"] == 25.0            # max(20, 5*5)
    assert res["volume_sable_m3"] == pytest.approx(17.5)
    assert res["draine"] is True
    assert dimensionner_filtre_sable(3)["surface_m2"] == 20.0  # minimum 20 m2


def test_tertre_5_eh():
    res = dimensionner_tertre(5)
    assert res["surface_sommet_m2"] == 25.0
    assert res["cote_sommet_m"] == pytest.approx(5.0)
    assert res["surface_base_m2"] == pytest.approx(49.0)  # (5 + 2*1*1)^2


def test_micro_station():
    r5 = dimensionner_micro_station(5)
    assert r5["volume_indicatif_m3"] == 3.0
    assert r5["agrement_ministeriel_requis"] is True
    assert dimensionner_micro_station(20)["volume_indicatif_m3"] == pytest.approx(12.0)  # 3 + 15*0,6


def test_filtre_plante():
    assert dimensionner_filtre_plante(5, "filtre_plante_vertical")["surface_m2"] == pytest.approx(12.5)
    assert dimensionner_filtre_plante(4, "filtre_plante_horizontal")["surface_m2"] == 20.0
    assert dimensionner_filtre_plante(2, "filtre_plante_vertical")["surface_m2"] == 10.0  # min 10 m2
    with pytest.raises(AncError):
        dimensionner_filtre_plante(5, "fosse_epandage")


# ---------------------------------------------------------------------------
# Dimensionnement complet d'une filière
# ---------------------------------------------------------------------------

def test_dimensionner_anc_fosse_epandage():
    res = dimensionner_anc(5, "fosse_epandage", k_mm_h=100.0)
    assert res["filiere"] == FILIERE_FOSSE_EPANDAGE
    assert res["fosse_toutes_eaux"]["volume_utile_m3"] == 3.0
    assert res["traitement"]["surface_fond_m2"] == pytest.approx(18.75)  # 750 / 40
    assert res["agrement_ministeriel_requis"] is False
    assert res["avertissements"] and res["unites"] and res["sources"]
    json.dumps(res)  # JSON-sérialisable


def test_dimensionner_anc_micro_station_pas_de_fosse():
    res = dimensionner_anc(6, "micro_station")
    assert "fosse_toutes_eaux" not in res
    assert res["micro_station"]["volume_indicatif_m3"] == pytest.approx(3.6)
    assert res["agrement_ministeriel_requis"] is True
    assert any("agrément" in a for a in res["avertissements"])
    json.dumps(res)


def test_dimensionner_anc_epandage_sans_k_erreur():
    with pytest.raises(AncError):
        dimensionner_anc(5, "fosse_epandage")


def test_dimensionner_traitement_dispatch():
    assert dimensionner_traitement("tertre", 5)["ouvrage"].startswith("tertre")
    assert dimensionner_traitement("filtre à sable drainé", 5)["draine"] is True
    with pytest.raises(AncError):
        dimensionner_traitement("inconnu", 5)


# ---------------------------------------------------------------------------
# Choix de filière
# ---------------------------------------------------------------------------

def test_choisir_filiere_k_faible():
    res = choisir_filiere(5, k_mm_h=5.0)
    assert res["filiere_recommandee"] == FILIERE_FOSSE_FILTRE_SABLE_DRAINE
    assert FILIERE_MICRO_STATION in res["alternatives"]


def test_choisir_filiere_k_moyenne():
    assert choisir_filiere(5, k_mm_h=30.0)["filiere_recommandee"] == FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE
    assert choisir_filiere(5, k_mm_h=30.0, nappe_haute=True)["filiere_recommandee"] == FILIERE_FOSSE_TERTRE


def test_choisir_filiere_k_forte():
    assert choisir_filiere(5, k_mm_h=100.0)["filiere_recommandee"] == FILIERE_FOSSE_EPANDAGE
    assert choisir_filiere(5, k_mm_h=300.0)["filiere_recommandee"] == FILIERE_FOSSE_EPANDAGE
    assert choisir_filiere(5, k_mm_h=600.0)["filiere_recommandee"] == FILIERE_MICRO_STATION


def test_choisir_filiere_sans_k_pente():
    res = choisir_filiere(5)
    assert res["filiere_recommandee"] == FILIERE_FOSSE_EPANDAGE  # défaut si sol permis
    res = choisir_filiere(5, k_mm_h=100.0, pente_pct=20.0)
    assert res["filiere_recommandee"] == FILIERE_FOSSE_TERTRE
    assert len(res["alternatives"]) == len(set(res["alternatives"]))  # pas de doublon


def test_choisir_filiere_surface_insuffisante():
    res = choisir_filiere(5, k_mm_h=100.0, surface_disponible_m2=5.0)
    assert res["emprise_indicative_m2"] == pytest.approx(18.75)
    assert res["alternatives"][0] == FILIERE_MICRO_STATION
    assert any("surface disponible" in j for j in res["justifications"])


def test_choisir_filiere_erreurs():
    with pytest.raises(AncError):
        choisir_filiere(5, k_mm_h=-1.0)
    with pytest.raises(AncError):
        choisir_filiere(5, pente_pct=-2.0)
    with pytest.raises(AncError):
        choisir_filiere(25, k_mm_h=100.0)
    res = choisir_filiere(5, k_mm_h=100.0)
    json.dumps(res)


# ---------------------------------------------------------------------------
# SPANC : vidange, échéances, obligations
# ---------------------------------------------------------------------------

def test_vidange_fosse_seuil_50_pct():
    res = vidange_fosse(0.6, 1.2)
    assert res["niveau_boue_pct_volume_utile"] == pytest.approx(50.0)
    assert res["vidange_requise"] is True
    assert vidange_fosse(0.5, 1.2)["vidange_requise"] is False
    assert vidange_fosse(0.5, 1.2)["seuil_vidange_pct"] == VIDANGE_SEUIL_PCT
    with pytest.raises(AncError):
        vidange_fosse(0.5, 0.0)
    with pytest.raises(AncError):
        vidange_fosse(-1.0, 1.2)


def test_prochaine_echeance_10_ans():
    res = prochaine_echeance_controle("2020-01-15")
    assert res["prochaine_echeance"] == "2030-01-15"
    assert res["periodicite_max_ans"] == CONTROLE_PERIODICITE_MAX_ANS == 10
    # 29 février -> année non bissextile
    assert prochaine_echeance_controle("2020-02-29")["prochaine_echeance"] == "2030-02-28"
    with pytest.raises(AncError):
        prochaine_echeance_controle("2020-01-15", periodicite_max_ans=11)
    with pytest.raises(AncError):
        prochaine_echeance_controle("15/01/2020")


def test_controle_spanc_complet():
    res = controle_spanc(5, date_dernier_controle="2022-06-01", age_installation_ans=8,
                         vente_prevue=True, niveau_boue_pct=60.0, travaux_prevus=False)
    controles = [o["controle"] for o in res["obligations"]]
    assert any("périodique" in c for c in controles)
    assert any("vente" in c for c in controles)
    assert any("vidange" in c for c in controles)
    assert any("redevance" in c for c in controles)
    periodique = next(o for o in res["obligations"] if "périodique" in o["controle"])
    assert periodique["prochaine_echeance"] == "2032-06-01"
    diagnostic = next(o for o in res["obligations"] if "vente" in o["controle"])
    assert diagnostic["validite_ans"] == DIAGNOSTIC_VENTE_VALIDITE_ANS == 3
    vidange = next(o for o in res["obligations"] if "vidange" in o["controle"])
    assert vidange["vidange_requise"] is True
    json.dumps(res)


def test_controle_spanc_neuf_et_sans_date():
    res = controle_spanc(4, age_installation_ans=0, travaux_prevus=True)
    controles = [o["controle"] for o in res["obligations"]]
    assert any("conception" in c for c in controles)
    periodique = next(o for o in res["obligations"] if "périodique" in o["controle"])
    assert "prochaine_echeance" not in periodique  # pas de date de dernier contrôle renseignée


def test_controle_spanc_erreurs():
    with pytest.raises(AncError):
        controle_spanc(5, niveau_boue_pct=120.0)
    with pytest.raises(AncError):
        controle_spanc(5, age_installation_ans=-1)
    with pytest.raises(AncError):
        controle_spanc(0)


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------

def test_skills_anc_structure():
    assert len(SKILLS_ANC) == 3
    noms = {s.nom for s in SKILLS_ANC}
    assert noms == {"eaux_anc_dimensionner", "eaux_anc_filiere", "eaux_spanc_controle"}
    assert set(SKILLS_ANC_PAR_NOM) == noms
    for s in SKILLS_ANC:
        assert s.write is False
        assert s.confiance == 3  # dimensionnement préliminaire (chantier C35)
        assert s.handler is not None
        assert s.params
    dicts = skills_anc_dicts()
    assert {d["nom"] for d in dicts} == noms
    assert all(d["fonction"] for d in dicts)


def test_skills_anc_handlers_appelables():
    r = SKILLS_ANC_PAR_NOM["eaux_anc_dimensionner"].handler(eh=5, filiere="fosse_epandage",
                                                             permeabilite_mm_h=100.0)
    assert r["fosse_toutes_eaux"]["volume_utile_m3"] == 3.0
    json.dumps(r)
    r = SKILLS_ANC_PAR_NOM["eaux_anc_filiere"].handler(eh=5, permeabilite_mm_h=30.0)
    assert r["filiere_recommandee"] == FILIERE_FOSSE_FILTRE_SABLE_NON_DRAINE
    json.dumps(r)
    r = SKILLS_ANC_PAR_NOM["eaux_spanc_controle"].handler(eh=5, date_dernier_controle="2022-06-01",
                                                          vente_prevue=True)
    assert r["periodicite_max_ans"] == 10
    json.dumps(r)


def test_skills_anc_handlers_erreurs_propagent():
    with pytest.raises(AncError):
        SKILLS_ANC_PAR_NOM["eaux_anc_dimensionner"].handler(eh=50, filiere="fosse_tertre")
