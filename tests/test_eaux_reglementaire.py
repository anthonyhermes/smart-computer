"""Tests déterministes du chantier C27 — autosurveillance réglementaire STEP & SANDRE/DERU (lot 9x).

100 % local, stdlib uniquement : bilan 24 h, RSDE, calendrier d'autosurveillance,
rapport annuel, conformité DERU, parsing CSV Sandre (fixtures factices écrites en
tmp_path) et structure des skills (enregistrement à l'intégration par le parent).

Réutilisation testée : ``eaux_ingestion.parser_export_labo`` (brique eaux_ingerer_labo)
et ``eaux_metier.conformite_rejet`` (brique eaux_conforme).
"""

import json

import pytest

from hermes_local.core.fiche import unite_reconnue
from hermes_local.espaces import eaux_ingestion, eaux_metier
from hermes_local.espaces import eaux_reglementaire as er
from hermes_local.espaces.eaux_reglementaire import (
    CLASSES_CAPACITE,
    DERU2_OBLIGATIONS,
    LIMITES_DERU_ANNEXE_I,
    ReglementaireError,
    SUBSTANCES_QUATERNAIRE_DERU2,
    SUBSTANCES_RSDE,
    bilan_24h,
    calendrier_autosurveillance,
    conformite_deru,
    parser_mesures_csv,
    rapport_annuel,
    rsde,
)
from hermes_local.espaces.eaux_reglementaire_skills import (
    SKILLS_REGLEMENTAIRE,
    SKILLS_REGLEMENTAIRE_PAR_NOM,
    skills_reglementaire_dicts,
)


# ---------------------------------------------------------------------------
# Fixtures SANDRE factices (écrites en tmp_path)
# ---------------------------------------------------------------------------

CSV_HORAIRE = (
    "Date;Heure;Point de prelevement;Code parametre;Resultat;Unite;Code remarque\r\n"
    + "".join(
        f"2026-03-15;{h:02d}:00;Sortie;1552;80,0;m3/h;\r\n"
        f"2026-03-15;{h:02d}:00;Sortie;1314;{30 + h};mg/L;\r\n"
        for h in range(24)
    )
    # une valeur censurée en DBO5 à 12 h
    + "2026-03-15;12:00;Sortie;1313;< 3;mg/L;10\r\n"
)

CSV_RSDE = (
    "Date;Point de prelevement;Code parametre;Resultat;Unite;Code remarque\r\n"
    "2026-03-15;Sortie;1387;0,05;µg/L;\r\n"
    "2026-03-15;Sortie;1490;< 0,1;µg/L;10\r\n"
    "2026-03-15;Sortie;1191;0,8;µg/L;\r\n"
)

CSV_LABO_SANS_HEURE = (
    "Code parametre;Resultat;Unite;Code remarque;Point de prelevement;Date prelevement\r\n"
    "1552;82,5;m3/h;;Sortie;2026-03-15\r\n"
    "1314;< 30;mg/L;10;Sortie;2026-03-15\r\n"
    "1305;4,5;mg/L;;Sortie;2026-03-15\r\n"
)


@pytest.fixture
def csv_horaire(tmp_path):
    p = tmp_path / "telemesures_24h.csv"
    p.write_text(CSV_HORAIRE, encoding="utf-8")
    return str(p)


@pytest.fixture
def csv_rsde(tmp_path):
    p = tmp_path / "rsde_rejet.csv"
    p.write_text(CSV_RSDE, encoding="utf-8")
    return str(p)


@pytest.fixture
def csv_labo(tmp_path):
    p = tmp_path / "labo_sandre.csv"
    p.write_text(CSV_LABO_SANS_HEURE, encoding="utf-8")
    return str(p)


def mesures_24h(dco_base=30.0, debit=80.0, n=24):
    return json.dumps([{"heure": h, "debit_m3_h": debit, "dco_mg_l": dco_base + h,
                        "mes_mg_l": 5.0} for h in range(n)])


# ---------------------------------------------------------------------------
# Réutilisation des briques amont (import, pas de modification)
# ---------------------------------------------------------------------------

def test_reutilisation_briques_amont():
    assert er.conformite_rejet is eaux_metier.conformite_rejet
    assert er.parser_export_labo is eaux_ingestion.parser_export_labo


# ---------------------------------------------------------------------------
# Tables embarquées
# ---------------------------------------------------------------------------

def test_tables_embarquees_coherentes():
    assert len(SUBSTANCES_QUATERNAIRE_DERU2) == 12
    cats = {s["categorie"] for s in SUBSTANCES_QUATERNAIRE_DERU2}
    assert cats == {1, 2}
    assert len(SUBSTANCES_RSDE) >= 10
    for code, s in SUBSTANCES_RSDE.items():
        assert code.isdigit() and s["nom"] and s["famille"]
    assert LIMITES_DERU_ANNEXE_I["dco"]["concentration_mg_l"] == 125.0
    assert DERU2_OBLIGATIONS["quaternaire"]["rendement_min_pct"] == 80.0
    # classes de capacité : bornes croissantes, bilan 24 h au-delà de 600 kg/j
    bornes = [c["charge_min_kg_j"] for c in CLASSES_CAPACITE]
    assert bornes == sorted(bornes)
    assert all(c["type_prelevement"] == "bilan_24h" for c in CLASSES_CAPACITE if c["charge_min_kg_j"] >= 600.0)
    assert all(c["type_prelevement"] == "mesure_ponctuelle" for c in CLASSES_CAPACITE if c["charge_max_kg_j"] and c["charge_max_kg_j"] <= 600.0)


# ---------------------------------------------------------------------------
# Bilan 24 h
# ---------------------------------------------------------------------------

def test_bilan_24h_json_complet():
    r = bilan_24h(valeurs=mesures_24h(), debut="2026-03-15", id_site="STEP-TEST-01",
                 limite_dco_mg_l=90.0, dco_in_mg_l=450.0)
    assert r["n_heures_mesurees"] == 24
    assert r["heures_manquantes"] == []
    assert r["volume_m3"] == pytest.approx(24 * 80.0)          # 1920 m3
    assert r["debit_moyen_m3_j"] == pytest.approx(1920.0)
    assert r["debit_moyen_m3_h"] == pytest.approx(80.0)
    # concentration moyenne pondérée au débit = moyenne arithmétique ici (débit constant)
    assert r["polluants"]["dco"]["concentration_moyenne_mg_l"] == pytest.approx(41.5)
    assert r["polluants"]["dco"]["flux_kg_j"] == pytest.approx(1920.0 * 41.5 / 1000.0)
    assert r["polluants"]["dco"]["moyennage"] == "pondérée au débit"
    # conformité déléguée à eaux_conforme
    assert r["conformite"]["source_skill"] == "eaux_conforme"
    assert r["conformite"]["conforme"] is True
    assert r["conformite"]["rendements_pct"]["dco"] == pytest.approx(100.0 * (450 - 41.5) / 450, abs=0.01)
    json.dumps(r, ensure_ascii=False)


def test_bilan_24h_ponderation_debit():
    # débits inégaux : la pondération doit suivre le débit
    vals = json.dumps([
        {"heure": 0, "debit_m3_h": 100.0, "dco_mg_l": 10.0},
        {"heure": 1, "debit_m3_h": 300.0, "dco_mg_l": 50.0},
    ])
    r = bilan_24h(valeurs=vals)
    c_attendue = (100.0 * 10.0 + 300.0 * 50.0) / 400.0  # 40.0
    assert r["polluants"]["dco"]["concentration_moyenne_mg_l"] == pytest.approx(c_attendue)
    assert r["volume_m3"] == pytest.approx(400.0 * 24.0 / 2)  # extrapolé (2 h présentes)
    assert r["heures_manquantes"] == [h for h in range(24) if h > 1]
    assert any("incomplet" in w for w in r["warnings"])


def test_bilan_24h_depuis_csv_horaire(csv_horaire):
    r = bilan_24h(chemin_fichier=csv_horaire, id_site="STEP-TEST-01", limite_dco_mg_l=90.0)
    assert r["date"] == "2026-03-15"
    assert r["n_heures_mesurees"] == 24
    assert r["debit_moyen_m3_j"] == pytest.approx(1920.0)
    assert r["polluants"]["dco"]["concentration_moyenne_mg_l"] == pytest.approx(41.5)
    # DBO5 : seule la valeur censurée de 12 h est lue -> convention LQ/2 = 1.5 mg/L
    assert r["polluants"]["dbo5"]["concentration_moyenne_mg_l"] == pytest.approx(1.5)
    assert r["conformite"]["depassements"]["dco"] is False
    json.dumps(r, ensure_ascii=False)


def test_bilan_24h_depuis_export_labo_sandre(csv_labo):
    # pas de colonne heure -> délégation au parser d'eaux_ingerer_labo (une mesure ponctuelle)
    r = bilan_24h(chemin_fichier=csv_labo)
    assert r["n_heures_mesurees"] == 1
    assert r["debit_moyen_m3_h"] == pytest.approx(82.5)
    assert r["polluants"]["dco"]["concentration_moyenne_mg_l"] == pytest.approx(15.0)  # < 30 -> LQ/2
    assert r["polluants"]["mes"]["concentration_moyenne_mg_l"] == pytest.approx(4.5)


def test_bilan_24h_erreurs():
    with pytest.raises(ReglementaireError):
        bilan_24h()  # ni valeurs ni chemin
    with pytest.raises(ReglementaireError):
        bilan_24h(valeurs="pas du json{")
    with pytest.raises(ReglementaireError):
        bilan_24h(valeurs="[]")
    with pytest.raises(ReglementaireError):
        bilan_24h(valeurs=json.dumps([{"debit_m3_h": 80.0}]))  # pas de clé heure
    with pytest.raises(ReglementaireError):
        bilan_24h(chemin_fichier="/inexistant.csv")  # fichier illisible


# ---------------------------------------------------------------------------
# RSDE
# ---------------------------------------------------------------------------

def test_rsde_json_quantifie_et_censure():
    r = rsde(valeurs=json.dumps([
        {"code_sandre": "1387", "valeur": 0.05, "unite": "µg/L", "lq": 0.01},   # Hg quantifié
        {"code_sandre": "1490", "valeur": "< 0.1", "unite": "µg/L"},            # Diuron < LQ
        {"nom": "Fluoranthène", "valeur": 0.8, "unite": "µg/L", "lq": 0.1},    # par nom
    ]), debit_m3_j=4200.0)
    assert r["n_substances_recherchees"] == 3
    hg, diuron, flt = r["substances"]
    assert hg["nom"] == "Mercure (Hg)" and hg["quantifiee"] is True
    # flux Hg : 4200 m3/j * 0.05 µg/L -> 0.21 g/j -> 0.07665 kg/an
    assert hg["flux_g_j"] == pytest.approx(0.21, abs=1e-6)
    assert hg["flux_kg_an"] == pytest.approx(0.07665, abs=1e-4)
    assert hg["depasse_seuil_declaration"] is False   # seuil Hg = 1 kg/an
    assert diuron["quantifiee"] is False and diuron["censored"] is True
    assert diuron["flux_g_j"] == pytest.approx(4200 * 1000 * 0.05 / 1e6, abs=1e-6)  # LQ/2
    assert flt["nom"] == "Fluoranthène" and flt["quantifiee"] is True
    # 5 x NQE-CMA fluoranthène = 5 x 0.12 = 0.6 ; 0.8 > 0.6 -> diagnostic complémentaire
    assert flt["diagnostic_complementaire_5x_nqe"] is True
    assert set(r["substances_retenues_surveillance_perenne"]) == {"Mercure (Hg)", "Fluoranthène"}
    json.dumps(r, ensure_ascii=False)


def test_rsde_seuil_declaration_et_diagnostic():
    r = rsde(valeurs=json.dumps([
        {"code_sandre": "1387", "valeur": 10.0, "unite": "µg/L", "lq": 0.01},  # Hg 10 µg/L
    ]), debit_m3_j=4200.0)
    s = r["substances"][0]
    # 4200*1000*10/1e6 = 42 g/j -> 15.33 kg/an > seuil 1 kg/an
    assert s["flux_kg_an"] == pytest.approx(15.33, abs=0.01)
    assert s["depasse_seuil_declaration"] is True
    assert s["diagnostic_complementaire_5x_nqe"] is True  # 10 > 5 x 0.07


def test_rsde_unite_mg_l_convertie():
    r = rsde(valeurs=json.dumps([
        {"code_sandre": "1382", "valeur": 0.002, "unite": "mg/L", "lq": 0.0001},  # Pb en mg/L
    ]), debit_m3_j=1000.0)
    assert r["substances"][0]["valeur_ug_l"] == pytest.approx(2.0)  # 0.002 mg/L = 2 µg/L


def test_rsde_depuis_csv(csv_rsde):
    r = rsde(chemin_fichier=csv_rsde, debit_m3_j=4200.0)
    codes = {s["code_sandre"] for s in r["substances"]}
    assert codes == {"1387", "1490", "1191"}
    diuron = next(s for s in r["substances"] if s["code_sandre"] == "1490")
    assert diuron["censored"] is True and diuron["quantifiee"] is False
    json.dumps(r, ensure_ascii=False)


def test_rsde_erreurs():
    with pytest.raises(ReglementaireError):
        rsde(valeurs="[]", debit_m3_j=100.0)
    with pytest.raises(ReglementaireError):
        rsde(valeurs=json.dumps([{"code_sandre": "1387", "valeur": 0.1}]), debit_m3_j=0.0)
    with pytest.raises(ReglementaireError):
        rsde(debit_m3_j=100.0)


def test_parser_mesures_csv_inconnu(tmp_path):
    p = tmp_path / "inconnu.csv"
    p.write_text("Code parametre;Resultat;Unite\r\n9999;1;mg/L\r\n", encoding="utf-8")
    with pytest.raises(ReglementaireError):
        parser_mesures_csv(str(p))
    p2 = tmp_path / "vide.csv"
    p2.write_text("", encoding="utf-8")
    with pytest.raises(ReglementaireError):
        parser_mesures_csv(str(p2))


# ---------------------------------------------------------------------------
# Calendrier d'autosurveillance
# ---------------------------------------------------------------------------

def test_calendrier_grosse_step():
    c = calendrier_autosurveillance(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0,
                                    valeurs=json.dumps({"annee": 2026}), id_site="STEP-TEST-01")
    assert c["classe_capacite"] == "C4"
    assert c["capacite_eh_estimee"] == pytest.approx(50000.0)
    assert c["type_prelevement"] == "bilan_24h"
    assert c["debit_continu_requis"] is True
    assert c["frequences_par_an"]["dco"]["nb_par_an"] == 12
    assert c["frequences_par_an"]["ntk"]["nb_par_an"] == 4
    assert len(c["dates_suggerees"]["dco"]) == 12
    assert c["dates_suggerees"]["dco"][0] == "2026-01-15"
    assert c["rsde"]["applicable"] is True and len(c["rsde"]["dates_suggerees"]) == 6
    json.dumps(c, ensure_ascii=False)


def test_calendrier_petite_step():
    c = calendrier_autosurveillance(charge_dbo5_kg_j=50.0, debit_m3_j=300.0,
                                    valeurs=json.dumps({"annee": 2026, "polluants": "dco,mes"}))
    assert c["classe_capacite"] == "C2"
    assert c["type_prelevement"] == "mesure_ponctuelle"
    assert c["frequences_par_an"]["dco"]["nb_par_an"] == 1
    assert "ntk" not in c["frequences_par_an"]  # seuls dco,mes demandés
    assert c["rsde"] is None  # < 10 000 EH
    assert set(c["frequences_par_an"]) == {"dco", "mes"}


def test_calendrier_frontieres_classes():
    assert calendrier_autosurveillance(charge_dbo5_kg_j=599.9, valeurs='{"annee": 2026}')["classe_capacite"] == "C3"
    assert calendrier_autosurveillance(charge_dbo5_kg_j=600.0, valeurs='{"annee": 2026}')["classe_capacite"] == "C4"
    assert calendrier_autosurveillance(charge_dbo5_kg_j=6000.0, valeurs='{"annee": 2026}')["classe_capacite"] == "C5"
    c5 = calendrier_autosurveillance(charge_dbo5_kg_j=6000.0, valeurs='{"annee": 2026}')
    assert c5["frequences_par_an"]["dco"]["nb_par_an"] == 24


def test_calendrier_erreurs():
    with pytest.raises(ReglementaireError):
        calendrier_autosurveillance(charge_dbo5_kg_j=100.0, valeurs='{"polluants": "dco"}')  # pas d'annee
    with pytest.raises(ReglementaireError):
        calendrier_autosurveillance(charge_dbo5_kg_j=100.0, valeurs='{"annee": 2026, "polluants": "plomb"}')
    with pytest.raises(ReglementaireError):
        calendrier_autosurveillance(charge_dbo5_kg_j=-5.0, valeurs='{"annee": 2026}')
    with pytest.raises(ReglementaireError):
        calendrier_autosurveillance(charge_dbo5_kg_j=100.0, valeurs='{"annee": 1800}')


# ---------------------------------------------------------------------------
# Rapport annuel
# ---------------------------------------------------------------------------

def _rad_payload():
    return json.dumps({
        "annee": 2026, "nom_exploitant": "Exploitant Test", "maitre_ouvrage": "Collectivité Test",
        "capacite_eh": 50000, "charge_dbo5_kg_j": 3000.0, "volume_traite_m3": 1500000.0,
        "bilans": [
            {"date": "2026-01-15", "debit_m3_j": 4200.0, "dco_in_mg_l": 450.0, "dco_out_mg_l": 30.0,
             "dbo5_in_mg_l": 200.0, "dbo5_out_mg_l": 5.0, "mes_in_mg_l": 300.0, "mes_out_mg_l": 8.0},
            {"date": "2026-07-15", "debit_m3_j": 4300.0, "dco_in_mg_l": 460.0, "dco_out_mg_l": 95.0,
             "dbo5_in_mg_l": 210.0, "dbo5_out_mg_l": 6.0, "mes_in_mg_l": 310.0, "mes_out_mg_l": 9.0},
        ],
        "limites": {"dco": 90.0, "dbo5": 25.0, "mes": 30.0}, "rendement_min_pct": 80.0,
        "rsde_substances_retenues": ["Mercure (Hg)"], "boues_t_ms": 120.0,
        "incidents": ["2026-03-02 : déversement DO < 120 kg"], "travaux": ["réfection clarificateur"],
    })


def test_rapport_annuel_complet():
    r = rapport_annuel(valeurs=_rad_payload(), id_site="STEP-TEST-01")
    assert r["annee"] == 2026
    auto = r["sections"]["autosurveillance"]
    assert auto["bilans_requis_an"] == 12          # classe C4
    assert auto["bilans_realises"] == 2
    assert auto["taux_realisation_pct"] == pytest.approx(100.0 * 2 / 12, abs=0.1)
    assert auto["rsde_applicable"] is True
    conf = r["sections"]["conformite_rejets"]
    assert conf["n_conformes"] == 1                # le 2e bilan dépasse la limite DCO (95 > 90)
    assert r["indicateurs"]["taux_conformite_pct"] == 50.0
    assert r["indicateurs"]["conforme_global"] is False
    assert r["sections"]["rendements_moyens_pct"]["dco"] == pytest.approx((93.33 + 79.35) / 2, abs=0.1)
    rej = r["sections"]["rejets_annuels"]
    assert rej["volume_traite_m3"] == 1500000.0
    assert rej["flux_moyens_kg_j"]["dco"] == pytest.approx((4200 * 30 + 4300 * 95) / 2 / 1000.0, abs=0.01)
    assert rej["flux_moyens_kg_an"]["dco"] == pytest.approx(rej["flux_moyens_kg_j"]["dco"] * 365, abs=0.1)
    assert r["sections"]["boues"]["tonnes_ms_an"] == 120.0
    assert r["sections"]["incidents"]
    json.dumps(r, ensure_ascii=False)


def test_rapport_annuel_erreurs():
    with pytest.raises(ReglementaireError):
        rapport_annuel(valeurs='{"annee": 2026}')  # pas de bilans
    with pytest.raises(ReglementaireError):
        rapport_annuel(valeurs='{"bilans": []}')   # pas d'annee + bilans vides
    with pytest.raises(ReglementaireError):
        rapport_annuel(valeurs=json.dumps({"annee": 2026, "bilans": [{"date": "x"}]}))


# ---------------------------------------------------------------------------
# Conformité DERU
# ---------------------------------------------------------------------------

def _deru_payload(**extra):
    p = {"annee": 2026, "dco_in_mg_l": 450.0, "dco_out_mg_l": 30.0,
         "dbo5_in_mg_l": 200.0, "dbo5_out_mg_l": 5.0,
         "mes_in_mg_l": 300.0, "mes_out_mg_l": 8.0}
    p.update(extra)
    return json.dumps(p)


def test_conformite_deru_conforme():
    d = conformite_deru(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0, valeurs=_deru_payload())
    assert d["capacite_eh_estimee"] == pytest.approx(50000.0)
    assert d["annexe_I_secondaire"]["source_skill"] == "eaux_conforme"
    assert d["annexe_I_secondaire"]["conforme_concentrations"] is True
    assert d["conforme_global"] is True
    # pas de zone sensible -> quaternaire non requis (< 150 000 EH)
    assert d["deru2"]["quaternaire"]["requis"] is False
    assert d["deru2"]["neutralite_energetique"]["concernee"] is True  # >= 10 000 EH
    json.dumps(d, ensure_ascii=False)


def test_conformite_deru_non_conforme_et_petite_step():
    # DCO rejet 200 mg/L > 125 mg/L (annexe I) -> non conforme
    d = conformite_deru(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0,
                        valeurs=_deru_payload(dco_out_mg_l=200.0))
    assert d["annexe_I_secondaire"]["conforme_concentrations"] is False
    assert d["conforme_global"] is False
    # petite STEP (< 10 000 EH) : limite MES = 60 mg/L, pas de neutralité énergétique
    d2 = conformite_deru(charge_dbo5_kg_j=300.0, debit_m3_j=900.0,
                         valeurs=_deru_payload(mes_out_mg_l=50.0))
    assert d2["capacite_eh_estimee"] == pytest.approx(5000.0)
    assert d2["deru2"]["neutralite_energetique"] is None
    assert d2["annexe_I_secondaire"]["conforme_concentrations"] is True  # 50 <= 60


def test_conformite_deru_zone_sensible_et_quaternaire():
    subs = [
        {"nom": "carbamazépine", "entree_ug_l": 1.2, "sortie_ug_l": 0.1},
        {"nom": "diclofénac", "entree_ug_l": 2.0, "sortie_ug_l": 0.2},
        {"nom": "venlafaxine", "entree_ug_l": 0.8, "sortie_ug_l": 0.1},
        {"nom": "amisulpride", "entree_ug_l": 0.5, "sortie_ug_l": 0.05},
        {"nom": "citalopram", "entree_ug_l": 0.4, "sortie_ug_l": 0.05},
        {"nom": "clarithromycine", "entree_ug_l": 0.6, "sortie_ug_l": 0.08},
        {"nom": "benzotriazole", "entree_ug_l": 20.0, "sortie_ug_l": 4.0},
    ]
    d = conformite_deru(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0,
                        valeurs=_deru_payload(zone_sensible=True, ntot_out_mg_l=12.0,
                                              ptot_out_mg_l=1.5,
                                              energie_renouvelable_produite_pct=30.0,
                                              substances_quaternaire=subs))
    assert d["nutriments_zone_sensible"]["parametres"]["ntot"]["conforme"] is True   # 12 <= 15
    assert d["nutriments_zone_sensible"]["parametres"]["ptot"]["conforme"] is True   # 1.5 <= 2
    q = d["deru2"]["quaternaire"]
    assert q["requis"] is True   # >= 10 000 EH en zone sensible
    assert q["rendement"]["nb_substances_mesurees"] == 7
    assert q["rendement"]["categories_couvertes"] == [1, 2]
    assert q["rendement"]["rendement_moyen_pct"] > 80.0
    assert q["rendement"]["conforme"] is True
    assert d["deru2"]["neutralite_energetique"]["atteint"] is False  # 30 % < 100 %
    # trop peu de substances (< 6) -> non conforme quaternaire
    d2 = conformite_deru(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0,
                         valeurs=_deru_payload(substances_quaternaire=subs[:3]))
    assert d2["deru2"]["quaternaire"]["rendement"]["conforme"] is False


def test_conformite_deru_erreurs():
    with pytest.raises(ReglementaireError):
        conformite_deru(charge_dbo5_kg_j=100.0, debit_m3_j=10.0, valeurs="[]")
    with pytest.raises(ReglementaireError):
        conformite_deru(charge_dbo5_kg_j="abc", debit_m3_j=10.0, valeurs="{}")


# ---------------------------------------------------------------------------
# Skills (définitions enregistrées à l'intégration par le parent)
# ---------------------------------------------------------------------------

def test_skills_reglementaire_structure():
    assert len(SKILLS_REGLEMENTAIRE) == 5
    ids = {s.nom for s in SKILLS_REGLEMENTAIRE}
    assert ids == {
        "eaux_bilan_24h", "eaux_rsde", "eaux_calendrier_autosurveillance",
        "eaux_rapport_annuel", "eaux_conformite_deru",
    }
    assert set(SKILLS_REGLEMENTAIRE_PAR_NOM) == ids
    for s in SKILLS_REGLEMENTAIRE:
        assert s.write is False
        assert 1 <= s.confiance <= 2          # périmètre C27 : confiance 1-2
        assert callable(s.handler)
        assert s.params                      # schéma de paramètres non vide
        # chaque paramètre déclaré doit porter une unité reconnue (règle run_skill)
        for pname in s.params:
            assert unite_reconnue(pname), f"paramètre sans unité reconnue : {s.nom}.{pname}"
    dicts = skills_reglementaire_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_reglementaire_niveaux_confiance():
    assert SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_bilan_24h"].confiance == 1
    assert SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_conformite_deru"].confiance == 1
    assert SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_rsde"].confiance == 2
    assert SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_calendrier_autosurveillance"].confiance == 2
    assert SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_rapport_annuel"].confiance == 2


def test_skills_reglementaire_handlers_appelables(csv_horaire, csv_rsde):
    h = SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_bilan_24h"].handler
    r = h(valeurs=mesures_24h(), debut="2026-03-15", limite_dco_mg_l=90.0, dco_in_mg_l=450.0)
    assert r["debit_moyen_m3_j"] == pytest.approx(1920.0)
    assert r["conformite"]["conforme"] is True
    r = h(chemin_fichier=csv_horaire)
    assert r["n_heures_mesurees"] == 24

    h = SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_rsde"].handler
    r = h(valeurs=json.dumps([{"code_sandre": "1387", "valeur": 0.05, "unite": "µg/L", "lq": 0.01}]),
          debit_m3_j=4200.0)
    assert r["substances"][0]["quantifiee"] is True
    r = h(chemin_fichier=csv_rsde, debit_m3_j=4200.0)
    assert r["n_substances_recherchees"] == 3

    h = SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_calendrier_autosurveillance"].handler
    r = h(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0, valeurs='{"annee": 2026}')
    assert r["classe_capacite"] == "C4"

    h = SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_rapport_annuel"].handler
    r = h(valeurs=_rad_payload())
    assert r["indicateurs"]["taux_conformite_pct"] == 50.0

    h = SKILLS_REGLEMENTAIRE_PAR_NOM["eaux_conformite_deru"].handler
    r = h(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0, valeurs=_deru_payload())
    assert r["conforme_global"] is True
