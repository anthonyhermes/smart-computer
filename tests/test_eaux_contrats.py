"""Tests déterministes du chantier C40 (lot 9x) : GMAO & contrats d'exploitation.

100 % local, stdlib uniquement : inventaire équipements, suivi des ordres de
travail (réutilise le domaine maintenance lot 9 : structure_gmao, mtbf_mttr,
plan_preventif), SLA/pénalités, RPQS (ILP, taux de renouvellement) et skills.
"""

import json

import pytest

from hermes_local.espaces import maintenance as _maint
from hermes_local.espaces.eaux_contrats import (
    CLASSES_ILP,
    CLASSES_RENOUVELLEMENT,
    CRITICITES,
    STATUTS_OT,
    TYPES_EQUIPEMENT,
    TYPES_OT,
    ContratsError,
    inventaire_equipements,
    inventaire_equipements_json,
    ot_suivi,
    ot_suivi_json,
    rpqs,
    rpqs_json,
    sla_indicateurs,
    sla_indicateurs_json,
)
from hermes_local.espaces.eaux_contrats_skills import (
    SKILLS_CONTRATS,
    SKILLS_CONTRATS_PAR_NOM,
    skills_contrats_dicts,
)


# ---------------------------------------------------------------------------
# Fixtures déclaratives
# ---------------------------------------------------------------------------

EQUIPEMENTS = [
    {"id": "POMPE-01", "designation": "Pompe doseuse coagulant", "type": "Pompe",
     "atelier": "STEP", "criticite": "a", "date_mise_en_service": "2010-06-15",
     "duree_vie_prevue_ans": 10, "fournisseur": "Grundfos"},
    {"id": "SONDE-01", "type": "sonde", "criticite": "B", "en_service": True},
    {"id": "VANNE-02", "type": "vanne", "criticite": "C", "en_service": False},
]

OTS = [
    {"numero_ot": "OT-001", "equipement": "POMPE-01", "type": "correctif",
     "date_ouverture": "2024-01-10", "date_cloture": "2024-01-11", "statut": "cloturé",
     "symptomes": ["vibrations"], "temps_h": 4.0, "cout_eur": 800.0,
     "delai_intervention_h": 2.0, "delai_resolution_h": 6.0},
    {"numero_ot": "OT-002", "equipement": "POMPE-01", "type": "Curatif",
     "date_ouverture": "2024-03-01", "statut": "cloture",
     "symptomes": ["fuite"], "temps_h": 2.0, "cout_eur": 300.0,
     "delai_intervention_h": 6.0, "delai_resolution_h": 30.0},
    {"numero_ot": "OT-003", "equipement": "SONDE-01", "type": "préventif",
     "date_ouverture": "2024-12-20", "statut": "ouvert",
     "symptomes": ["étalonnage annuel"], "temps_h": 0.0, "cout_eur": 0.0},
    {"numero_ot": "OT-004", "equipement": "VANNE-02", "type": "correctif",
     "date_ouverture": "2024-01-05", "statut": "en cours",
     "symptomes": ["bloquée"], "temps_h": 1.0, "cout_eur": 150.0},
]

PLAN = {"equipement": "POMPE-01", "duree_h": 8760,
        "composants": [{"nom": "roulement", "action": "graissage", "intervalle_h": 2000}]}

CONTRAT = {
    "objet": "Exploitation STEP Ville-X", "prestataire": "Sogedo",
    "disponibilite_garantie_pct": 99.5,
    "delai_intervention_max_h": 4.0, "delai_resolution_max_h": 24.0,
    "penalite_disponibilite_eur_par_pct": 1000.0,
    "penalite_retard_intervention_eur": 200.0,
    "penalite_retard_resolution_eur": 500.0,
    "plafond_penalites_eur": 20000.0,
}

MESURES_INTERVENTIONS = {
    "disponibilite_mesuree_pct": 99.0,
    "interventions": [
        {"delai_intervention_h": 2.0, "delai_resolution_h": 10.0},
        {"delai_intervention_h": 5.0, "delai_resolution_h": 30.0},
        {"delai_intervention_h": 1.0, "delai_resolution_h": 8.0},
    ],
}

DONNEES_RPQS = {
    "volume_mis_en_distribution_m3": 1_000_000.0,
    "volume_consomme_autorise_m3": 800_000.0,
    "volume_exporte_m3": 50_000.0,
    "volume_service_m3": 20_000.0,
    "longueur_reseau_km": 100.0,
    "lineaire_renouvele_m": 1500.0,
    "nb_fuites_reparees": 120,
}


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_tables_embarquees_coherentes():
    assert set(CRITICITES) == {"A", "B", "C"}
    assert set(STATUTS_OT) == {"ouvert", "en_cours", "cloturé"}
    assert set(TYPES_OT) == {"préventif", "correctif"}
    assert "pompe" in TYPES_EQUIPEMENT and "autre" in TYPES_EQUIPEMENT
    assert CLASSES_ILP[-1][1] == "mauvais"
    assert CLASSES_RENOUVELLEMENT[-1][1] == "satisfaisant"


# ---------------------------------------------------------------------------
# 1. Inventaire équipements
# ---------------------------------------------------------------------------

def test_inventaire_normalisation_et_stats():
    res = inventaire_equipements(EQUIPEMENTS, date_reference="2024-12-31")
    assert res["nb_equipements"] == 3
    assert res["date_reference"] == "2024-12-31"
    by_id = {e["id"]: e for e in res["equipements"]}
    # normalisation : casse, défauts
    assert by_id["POMPE-01"]["type"] == "pompe"
    assert by_id["POMPE-01"]["criticite"] == "A"
    assert by_id["SONDE-01"]["criticite"] == "B"
    assert by_id["SONDE-01"]["en_service"] is True
    assert by_id["VANNE-02"]["en_service"] is False
    assert by_id["SONDE-01"]["designation"] == "SONDE-01"  # défaut = id
    # âge : 2010-06-15 -> 2024-12-31 = 5313 j / 365.25 ≈ 14.55 ans >= 10 -> alerte
    assert by_id["POMPE-01"]["age_ans"] == pytest.approx(5313 / 365.25, abs=0.01)
    assert by_id["POMPE-01"]["alerte_renouvellement"] is True
    assert by_id["SONDE-01"]["age_ans"] is None
    assert by_id["SONDE-01"]["alerte_renouvellement"] is False
    stats = res["stats"]
    assert stats["nb_en_service"] == 2 and stats["nb_hors_service"] == 1
    assert stats["par_type"]["pompe"] == 1 and stats["par_type"]["sonde"] == 1
    assert stats["par_type"]["vanne"] == 1 and stats["par_type"]["automate"] == 0
    assert stats["par_criticite"] == {"A": 1, "B": 1, "C": 1}
    assert stats["age_moyen_ans"] == pytest.approx(by_id["POMPE-01"]["age_ans"], abs=0.01)
    assert stats["ids_a_renouveler"] == ["POMPE-01"]
    assert "unites" in res and "sources" in res
    json.dumps(res, ensure_ascii=False)


def test_inventaire_erreurs():
    with pytest.raises(ContratsError):
        inventaire_equipements([], date_reference="2024-12-31")
    with pytest.raises(ContratsError):  # id manquant
        inventaire_equipements([{"type": "pompe"}])
    with pytest.raises(ContratsError):  # id en double
        inventaire_equipements([{"id": "X"}, {"id": "X"}])
    with pytest.raises(ContratsError):  # type invalide
        inventaire_equipements([{"id": "X", "type": "truc"}])
    with pytest.raises(ContratsError):  # criticité invalide
        inventaire_equipements([{"id": "X", "criticite": "Z"}])
    with pytest.raises(ContratsError):  # date invalide
        inventaire_equipements([{"id": "X", "date_mise_en_service": "15/06/2010"}])


def test_inventaire_json_wrapper():
    res = inventaire_equipements_json(json.dumps(EQUIPEMENTS), date_reference="2024-12-31")
    assert res["nb_equipements"] == 3
    with pytest.raises(ContratsError):
        inventaire_equipements_json("pas du json")
    with pytest.raises(ContratsError):
        inventaire_equipements_json("{}")
    with pytest.raises(ContratsError):
        inventaire_equipements_json("")


# ---------------------------------------------------------------------------
# 2. Suivi des OT
# ---------------------------------------------------------------------------

def test_ot_suivi_stats_et_normalisation():
    res = ot_suivi(OTS, date_reference="2024-12-31", periode_h=8760.0,
                   delai_intervention_max_h=4.0, delai_resolution_max_h=24.0,
                   age_max_ot_ouvert_j=30.0)
    assert res["nb_ots"] == 4
    stats = res["stats"]
    assert stats["par_statut"] == {"ouvert": 1, "en_cours": 1, "cloturé": 2}
    assert stats["par_type"] == {"préventif": 1, "correctif": 3}
    assert stats["backlog_ots_ouverts"] == 2
    assert stats["taux_cloture_pct"] == 50.0
    assert stats["temps_total_h"] == 7.0
    assert stats["cout_total_eur"] == 1250.0
    # alias normalisés : "Curatif" -> correctif, "cloture" -> cloturé, "en cours" -> en_cours
    by_num = {o["numero_ot"]: o for o in res["ots"]}
    assert by_num["OT-002"]["type"] == "correctif"
    assert by_num["OT-002"]["statut"] == "cloturé"
    assert by_num["OT-004"]["statut"] == "en_cours"
    # retards : OT-002 hors délais (6 > 4 h et 30 > 24 h)
    assert by_num["OT-002"]["en_retard_intervention"] is True
    assert by_num["OT-002"]["en_retard_resolution"] is True
    assert by_num["OT-001"]["en_retard_intervention"] is False
    assert res["ots_en_retard"] == [{"numero_ot": "OT-002",
                                     "motifs": ["delai_intervention", "delai_resolution"]}]
    assert stats["taux_respect_delai_intervention_pct"] == 50.0
    assert stats["taux_respect_delai_resolution_pct"] == 50.0
    assert stats["delai_intervention_moyen_h"] == pytest.approx(4.0)
    assert stats["delai_resolution_moyen_h"] == pytest.approx(18.0)
    # OT-004 ouvert depuis 361 j > 30 -> expiré ; OT-003 : 11 j -> non
    assert res["ots_expires"] == ["OT-004"]
    assert by_num["OT-004"]["age_ouvert_j"] == 361
    assert by_num["OT-003"]["age_ouvert_j"] == 11
    assert "unites" in res and "sources" in res
    json.dumps(res, ensure_ascii=False)


def test_ot_suivi_reutilise_maintenance_mtbf_mttr():
    res = ot_suivi(OTS, date_reference="2024-12-31", periode_h=8760.0)
    attendu = _maint.mtbf_mttr(temps_fonctionnement_h=8760.0, nb_pannes=3,
                               temps_reparation_total_h=7.0)
    fiab = res["stats"]["fiabilite_correctifs"]
    assert fiab == attendu
    assert fiab["mtbf"] == pytest.approx(2920.0)
    assert fiab["mttr"] == pytest.approx(7.0 / 3.0)
    assert fiab["disponibilite_pct"] == pytest.approx(2920.0 / (2920.0 + 7.0 / 3.0) * 100.0, abs=1e-3)


def test_ot_suivi_reutilise_maintenance_plan_preventif():
    res = ot_suivi(OTS, date_reference="2024-12-31", plan=PLAN)
    attendu = _maint.plan_preventif(
        equipement="POMPE-01",
        composants=[{"nom": "roulement", "action": "graissage",
                     "intervalle_h": 2000, "duree_vie_h": 8760}],
    )
    assert res["echeancier_preventif"] == attendu
    assert res["echeancier_preventif"]["nb_echeances"] == 4  # 2000, 4000, 6000, 8000
    assert res["echeancier_preventif"]["prochaine_echeance"]["echeance_h"] == 2000


def test_ot_suivi_validation_schema_gmao_maintenance():
    # Le schéma requis vient de maintenance.structure_gmao (lot 9, C25)
    requis = [c["nom"] for c in _maint.structure_gmao("X")["champs"] if c["requis"]]
    assert "numero_ot" in requis and "statut" in requis
    ot_incomplet = dict(OTS[0])
    del ot_incomplet["cout_eur"]
    with pytest.raises(ContratsError, match="cout_eur"):
        ot_suivi([ot_incomplet])
    with pytest.raises(ContratsError, match="statut"):
        ot_suivi([{**OTS[0], "statut": "bidon"}])
    with pytest.raises(ContratsError, match="type"):
        ot_suivi([{**OTS[0], "type": "bidon"}])
    with pytest.raises(ContratsError):  # numero_ot en double
        ot_suivi([OTS[0], OTS[0]])
    with pytest.raises(ContratsError):  # date invalide
        ot_suivi([{**OTS[0], "date_ouverture": "10/01/2024"}])
    with pytest.raises(ContratsError):  # temps négatif
        ot_suivi([{**OTS[0], "temps_h": -1.0}])
    with pytest.raises(ContratsError):
        ot_suivi([], date_reference="2024-12-31")
    with pytest.raises(ContratsError):  # plan invalide
        ot_suivi(OTS, plan={"equipement": "X"})


def test_ot_suivi_json_wrapper():
    res = ot_suivi_json(json.dumps(OTS), date_reference="2024-12-31",
                        periode_h=8760.0, delai_intervention_max_h=4.0,
                        delai_resolution_max_h=24.0, plan_json=json.dumps(PLAN))
    assert res["nb_ots"] == 4
    assert res["echeancier_preventif"]["nb_echeances"] == 4
    with pytest.raises(ContratsError):
        ot_suivi_json("[]")
    with pytest.raises(ContratsError):
        ot_suivi_json("[1, 2]")


# ---------------------------------------------------------------------------
# 3. SLA : indicateurs et pénalités
# ---------------------------------------------------------------------------

def test_sla_conformites_et_penalites_avec_interventions():
    res = sla_indicateurs(CONTRAT, MESURES_INTERVENTIONS)
    assert res["conforme"] is False
    by_ind = {c["indicateur"]: c for c in res["conformites"]}
    # disponibilité 99.0 < 99.5 -> écart 0.5 point, non conforme
    assert by_ind["disponibilite"]["conforme"] is False
    assert by_ind["disponibilite"]["ecart_pct"] == pytest.approx(0.5)
    # délais moyens conformes (8/3 <= 4 h ; 48/3 = 16 <= 24 h)
    assert by_ind["delai_moyen_intervention"]["conforme"] is True
    assert by_ind["delai_moyen_intervention"]["mesure_h"] == pytest.approx(8.0 / 3.0, abs=1e-3)
    assert by_ind["delai_moyen_resolution"]["mesure_h"] == pytest.approx(16.0)
    # 1 retard d'intervention (5 > 4 h) et 1 retard de résolution (30 > 24 h)
    assert by_ind["nb_retards_intervention"]["mesure"] == 1
    assert by_ind["nb_retards_resolution"]["mesure"] == 1
    assert res["mesures"]["nb_interventions"] == 3
    pen = res["penalites"]
    assert pen["penalite_disponibilite_eur"] == pytest.approx(0.5 * 1000.0)  # 500
    assert pen["penalite_retards_eur"] == pytest.approx(200.0 + 500.0)       # 700
    assert pen["total_brut_eur"] == pytest.approx(1200.0)
    assert pen["plafond_applique"] is False
    assert pen["total_eur"] == pytest.approx(1200.0)
    assert len(res["alertes"]) == 3
    assert "unites" in res and "sources" in res
    json.dumps(res, ensure_ascii=False)


def test_sla_conforme_sans_penalite_avec_compteurs():
    mesures = {"disponibilite_mesuree_pct": 99.9, "nb_interventions": 10,
               "nb_retards_intervention": 0, "nb_retards_resolution": 0,
               "delai_moyen_intervention_h": 3.0, "delai_moyen_resolution_h": 12.0}
    res = sla_indicateurs(CONTRAT, mesures)
    assert res["conforme"] is True
    assert res["penalites"]["total_eur"] == 0.0
    assert res["alertes"] == []
    assert res["mesures"]["nb_interventions"] == 10


def test_sla_plafond_penalites_applique():
    contrat = dict(CONTRAT, plafond_penalites_eur=1000.0)
    mesures = {"disponibilite_mesuree_pct": 98.0, "nb_interventions": 7,
               "nb_retards_intervention": 5, "nb_retards_resolution": 2}
    res = sla_indicateurs(contrat, mesures)
    pen = res["penalites"]
    assert pen["penalite_disponibilite_eur"] == pytest.approx(1.5 * 1000.0)   # 1500
    assert pen["penalite_retards_eur"] == pytest.approx(5 * 200.0 + 2 * 500.0)  # 2000
    assert pen["total_brut_eur"] == pytest.approx(3500.0)
    assert pen["plafond_applique"] is True
    assert pen["total_eur"] == pytest.approx(1000.0)


def test_sla_erreurs():
    with pytest.raises(ContratsError, match="objet"):
        sla_indicateurs({"prestataire": "X"}, {"disponibilite_mesuree_pct": 99.0})
    with pytest.raises(ContratsError, match="disponibilite_garantie_pct"):
        sla_indicateurs({**CONTRAT, "disponibilite_garantie_pct": 101.0}, MESURES_INTERVENTIONS)
    with pytest.raises(ContratsError, match="delai_intervention_max_h"):
        sla_indicateurs({**CONTRAT, "delai_intervention_max_h": 0.0}, MESURES_INTERVENTIONS)
    with pytest.raises(ContratsError, match="disponibilite_mesuree_pct"):
        sla_indicateurs(CONTRAT, {"disponibilite_mesuree_pct": 101.0})
    with pytest.raises(ContratsError, match="nb_retards"):
        sla_indicateurs(CONTRAT, {"disponibilite_mesuree_pct": 99.0, "nb_interventions": 1,
                                  "nb_retards_intervention": 2})
    with pytest.raises(ContratsError):
        sla_indicateurs({}, MESURES_INTERVENTIONS)
    with pytest.raises(ContratsError):
        sla_indicateurs(CONTRAT, {})


def test_sla_json_wrapper():
    res = sla_indicateurs_json(json.dumps(CONTRAT), json.dumps(MESURES_INTERVENTIONS))
    assert res["penalites"]["total_eur"] == pytest.approx(1200.0)
    with pytest.raises(ContratsError):
        sla_indicateurs_json("xxx", "{}")
    with pytest.raises(ContratsError):
        sla_indicateurs_json("{}", "{}")


# ---------------------------------------------------------------------------
# 4. RPQS : ILP, ILV, rendement, taux de renouvellement
# ---------------------------------------------------------------------------

def test_rpqs_valeurs_reference_annee_bissextile():
    res = rpqs(DONNEES_RPQS, annee=2024)
    assert res["annee"] == 2024 and res["jours_annee"] == 366
    assert res["volumes"]["pertes_m3"] == 130_000.0
    ind = res["indicateurs"]
    assert ind["pertes_m3_j"] == pytest.approx(130_000.0 / 366, abs=1e-4)
    assert ind["ilp_m3_j_km"] == pytest.approx(130_000.0 / (100.0 * 366), abs=1e-4)
    assert ind["ilv_pct"] == pytest.approx(13.0)
    assert ind["rendement_pct"] == pytest.approx(87.0)
    assert ind["taux_renouvellement_pct"] == pytest.approx(1.5)
    assert ind["duree_renouvellement_ans"] == pytest.approx(100.0 / 1.5, abs=0.01)
    assert ind["fuites_par_100km"] == pytest.approx(120.0)
    assert res["classes"]["ilp"] == "moyen"           # 3 <= 3.55 < 7
    assert res["classes"]["renouvellement"] == "satisfaisant"  # >= 1 %/an
    assert "unites" in res and "sources" in res
    json.dumps(res, ensure_ascii=False)


def test_rpqs_annee_non_bissextile_et_classes_ilp():
    res = rpqs(DONNEES_RPQS, annee=2023)
    assert res["jours_annee"] == 365
    assert res["indicateurs"]["ilp_m3_j_km"] == pytest.approx(130_000.0 / (100.0 * 365), abs=1e-4)
    # ILP < 1.5 -> excellent
    faible = dict(DONNEES_RPQS, volume_consomme_autorise_m3=978_000.0,
                  volume_exporte_m3=0.0, volume_service_m3=0.0)  # pertes = 22 000
    res2 = rpqs(faible, annee=2024)
    assert res2["indicateurs"]["ilp_m3_j_km"] == pytest.approx(22_000.0 / 36_600, abs=1e-4)
    assert res2["classes"]["ilp"] == "excellent"
    # taux de renouvellement < 0.5 %/an -> faible ; 0 -> durée infinie (None)
    nul = dict(DONNEES_RPQS, lineaire_renouvele_m=0.0)
    res3 = rpqs(nul, annee=2024)
    assert res3["classes"]["renouvellement"] == "faible"
    assert res3["indicateurs"]["duree_renouvellement_ans"] is None


def test_rpqs_erreurs():
    with pytest.raises(ContratsError, match="pertes négatives"):
        rpqs({**DONNEES_RPQS, "volume_consomme_autorise_m3": 2_000_000.0})
    with pytest.raises(ContratsError, match="longueur_reseau_km"):
        rpqs({**DONNEES_RPQS, "longueur_reseau_km": 0.0})
    with pytest.raises(ContratsError, match="volume_mis_en_distribution_m3"):
        rpqs({**DONNEES_RPQS, "volume_mis_en_distribution_m3": 0.0})
    with pytest.raises(ContratsError, match="annee"):
        rpqs(DONNEES_RPQS, annee="abc")
    with pytest.raises(ContratsError):
        rpqs({})


def test_rpqs_json_wrapper():
    res = rpqs_json(json.dumps(DONNEES_RPQS), annee=2024)
    assert res["indicateurs"]["rendement_pct"] == pytest.approx(87.0)
    with pytest.raises(ContratsError):
        rpqs_json("[1, 2]")


# ---------------------------------------------------------------------------
# Skills (définitions enregistrées à l'intégration)
# ---------------------------------------------------------------------------

def test_skills_contrats_structure():
    assert len(SKILLS_CONTRATS) == 4
    ids = {s.nom for s in SKILLS_CONTRATS}
    assert ids == {
        "eaux_equipement_inventaire",
        "eaux_ot_suivi",
        "eaux_sla_indicateurs",
        "eaux_rpqs",
    }
    assert set(SKILLS_CONTRATS_PAR_NOM) == ids
    for s in SKILLS_CONTRATS:
        assert s.nom.startswith("eaux_")
        assert s.write is False
        assert 1 <= s.confiance <= 2          # chantier C40 : confiance 1-2
        assert callable(s.handler)
        assert s.params                      # schéma de paramètres non vide
    dicts = skills_contrats_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_contrats_niveaux_confiance():
    assert SKILLS_CONTRATS_PAR_NOM["eaux_equipement_inventaire"].confiance == 1
    assert SKILLS_CONTRATS_PAR_NOM["eaux_ot_suivi"].confiance == 1
    assert SKILLS_CONTRATS_PAR_NOM["eaux_sla_indicateurs"].confiance == 2
    assert SKILLS_CONTRATS_PAR_NOM["eaux_rpqs"].confiance == 1


def test_skills_contrats_handlers_appelables():
    r = SKILLS_CONTRATS_PAR_NOM["eaux_equipement_inventaire"].handler(
        equipements_json=json.dumps(EQUIPEMENTS), date_reference="2024-12-31")
    assert r["nb_equipements"] == 3
    assert r["stats"]["ids_a_renouveler"] == ["POMPE-01"]
    r = SKILLS_CONTRATS_PAR_NOM["eaux_ot_suivi"].handler(
        ots_json=json.dumps(OTS), date_reference="2024-12-31", periode_h=8760.0,
        delai_intervention_max_h=4.0, delai_resolution_max_h=24.0,
        plan_json=json.dumps(PLAN))
    assert r["nb_ots"] == 4
    assert r["stats"]["fiabilite_correctifs"]["mtbf"] == pytest.approx(2920.0)
    assert r["echeancier_preventif"]["nb_echeances"] == 4
    r = SKILLS_CONTRATS_PAR_NOM["eaux_sla_indicateurs"].handler(
        contrat_json=json.dumps(CONTRAT), mesures_json=json.dumps(MESURES_INTERVENTIONS))
    assert r["conforme"] is False
    assert r["penalites"]["total_eur"] == pytest.approx(1200.0)
    r = SKILLS_CONTRATS_PAR_NOM["eaux_rpqs"].handler(
        donnees_json=json.dumps(DONNEES_RPQS), annee=2024)
    assert r["indicateurs"]["ilp_m3_j_km"] == pytest.approx(130_000.0 / 36_600, abs=1e-4)
    assert r["classes"]["ilp"] == "moyen"
    # handlers -> dicts JSON-sérialisables avec unités et sources
    for r in (SKILLS_CONTRATS_PAR_NOM["eaux_equipement_inventaire"].handler(
                  equipements_json=json.dumps(EQUIPEMENTS)),
              SKILLS_CONTRATS_PAR_NOM["eaux_rpqs"].handler(
                  donnees_json=json.dumps(DONNEES_RPQS), annee=2024)):
        assert r["unites"] and r["sources"]
        json.dumps(r, ensure_ascii=False)


def test_module_importable_sans_cablage():
    # Le câblage cli.py + registre est fait par le parent : le module s'importe seul
    import importlib
    mod = importlib.import_module("hermes_local.espaces.eaux_contrats")
    mod_sk = importlib.import_module("hermes_local.espaces.eaux_contrats_skills")
    assert hasattr(mod, "ContratsError") and hasattr(mod_sk, "SKILLS_CONTRATS")
