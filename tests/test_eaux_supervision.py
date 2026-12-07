"""Tests déterministes du chantier C30 « supervision / télégestion 100 % local » (lot 9x).

100 % local, stdlib uniquement : ingestion de télérelèves CSV/JSON (compteurs,
sondes), indicateurs temps réel, seuils d'alarmes, tableau de bord de site,
chaînage avec `eaux_consignes_automate` (importé, non modifié), et skills.
"""

import json

import pytest

from hermes_local.espaces.eaux_supervision import (
    ALIAS_PARAMETRES,
    COMPTEURS,
    SupervisionError,
    alarmes,
    consignes_depuis_seuils,
    indicateurs_supervision,
    ingerer_telemesure,
    normaliser_horodatage,
    tableau_bord_site,
)
from hermes_local.espaces.eaux_supervision_skills import (
    SKILLS_SUPERVISION,
    SKILLS_SUPERVISION_PAR_NOM,
    skills_supervision_dicts,
)


# ---------------------------------------------------------------------------
# Fixtures fichiers de télérelève
# ---------------------------------------------------------------------------

CSV_TELE = """horodatage;point;parametre;valeur;unite;qualite
2024-05-01T06:00:00Z;compteur_aep;compteur;1000.0;m3;B
2024-05-01T07:00:00Z;compteur_aep;compteur;1002.5;m3;B
2024-05-01T08:00:00Z;compteur_aep;compteur;1005.0;m3;B
2024-05-01T08:00:00Z;compteur_aep;compteur;1006.0;m3;B
2024-05-01T06:00:00Z;sonde_rejet;pH;7.2;;B
2024-05-01T07:00:00Z;sonde_rejet;pH;7.4;;B
2024-05-01T08:00:00Z;sonde_rejet;pH;8.9;;B
2024-05-01T08:00:00Z;sonde_rejet;conductivite;1450;µS/cm;B
01/05/2024 08:00;sonde_rejet;Chlore;0.4;mg/L;B
2024-05-01T08:00:00Z;sonde_rejet;turbidite;abc;NTU;M
2024-05-01T09:00:00Z;sonde_bassin;niveau;2.5;m;B
"""

JSON_TELE = {
    "mesures": [
        {"horodatage": "2024-05-01T06:00:00+02:00", "point": "compteur_aep",
         "parametre": "compteur", "valeur": 2000.0, "unite": "m3"},
        {"horodatage": "2024-05-01T07:00:00+02:00", "point": "compteur_aep",
         "parametre": "compteur", "valeur": 2001.0, "unite": "m3"},
        {"horodatage": "2024-05-01T08:00:00+02:00", "point": "compteur_aep",
         "parametre": "compteur", "valeur": 500.0, "unite": "m3"},  # reset compteur
        {"horodatage": "2024-05-01T08:00:00+02:00", "point": "sonde_rejet",
         "parametre": "ph", "valeur": 6.8},
    ]
}

SEUILS = [
    {"point": "sonde_rejet", "parametre": "ph", "seuil_haut": 8.5, "seuil_bas": 6.5,
     "hysteresis": 0.2, "gravite_haut": "critique", "gravite_bas": "alerte",
     "commentaire": "pH rejet hors plage"},
    {"point": "compteur_aep", "parametre": "debit_m3_h", "seuil_haut": 5.0},
]


@pytest.fixture()
def csv_file(tmp_path):
    p = tmp_path / "telemesures_2024-05-01.csv"
    p.write_text(CSV_TELE, encoding="utf-8")
    return str(p)


@pytest.fixture()
def json_file(tmp_path):
    p = tmp_path / "telemesures.json"
    p.write_text(json.dumps(JSON_TELE, ensure_ascii=False), encoding="utf-8")
    return str(p)


@pytest.fixture()
def seuils_json():
    return json.dumps(SEUILS, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Normalisation des horodatages et paramètres
# ---------------------------------------------------------------------------

def test_normaliser_horodatage_formats():
    assert normaliser_horodatage("2024-05-01T08:30:00Z") == "2024-05-01T08:30:00Z"
    assert normaliser_horodatage("2024-05-01 08:30:00") == "2024-05-01T08:30:00Z"  # sans fuseau = UTC
    assert normaliser_horodatage("01/05/2024 08:30") == "2024-05-01T08:30:00Z"
    assert normaliser_horodatage("01/05/2024 08h30") == "2024-05-01T08:30:00Z"
    assert normaliser_horodatage("2024-05-01T10:30:00+02:00") == "2024-05-01T08:30:00Z"
    assert normaliser_horodatage(1714554000) == "2024-05-01T09:00:00Z"
    with pytest.raises(SupervisionError):
        normaliser_horodatage("pas une date")


def test_alias_parametres_coherents():
    assert COMPTEURS == {"compteur_m3", "volume_m3"}
    for alias, (param, unite) in ALIAS_PARAMETRES.items():
        assert param and unite
    assert ALIAS_PARAMETRES["debit"][0] == "debit_m3_h"
    assert ALIAS_PARAMETRES["niveau"][0] == "niveau_m"
    assert ALIAS_PARAMETRES["ph"][0] == "ph"


# ---------------------------------------------------------------------------
# Ingestion de télérelèves
# ---------------------------------------------------------------------------

def test_ingerer_csv(csv_file):
    r = ingerer_telemesure(csv_file, id_site="STEP_demo")
    assert r["id_site"] == "STEP_demo"
    assert r["format_detecte"] == "csv"
    assert r["nb_lignes_lues"] == 11
    assert r["nb_mesures"] == 9            # 11 lues - 1 doublon - 1 rejetée (valeur "abc")
    assert r["nb_doublons"] == 1
    assert r["nb_rejetees"] == 1
    assert len(r["empreinte_sha256"]) == 64
    assert set(r["points"]) == {"compteur_aep", "sonde_bassin", "sonde_rejet"}
    assert "compteur_m3" in r["parametres"] and "ph" in r["parametres"]
    assert r["unites"]["compteur_m3"] == "m3"
    assert r["plage_horaire"]["debut"] == "2024-05-01T06:00:00Z"
    assert r["plage_horaire"]["fin"] == "2024-05-01T09:00:00Z"
    assert r["sources"] == [csv_file]
    assert r["confiance"] == 1
    json.dumps(r, ensure_ascii=False)  # JSON-sérialisable
    # tri chronologique + dernier doublon conservé (1006.0 et non 1005.0)
    vals = [m["valeur"] for m in r["mesures"] if m["point"] == "compteur_aep"]
    assert vals == [1000.0, 1002.5, 1006.0]
    # alias FR normalisés : Chlore -> chlore_mg_l, pH -> ph, conductivite -> conductivite_us_cm
    prms = {(m["point"], m["parametre"]) for m in r["mesures"]}
    assert ("sonde_rejet", "chlore_mg_l") in prms
    assert ("sonde_rejet", "ph") in prms
    assert ("sonde_rejet", "conductivite_us_cm") in prms


def test_ingerer_csv_empreinte_stable(csv_file):
    """Idempotence : deux ingestions du même fichier donnent la même empreinte."""
    a = ingerer_telemesure(csv_file)
    b = ingerer_telemesure(csv_file)
    assert a["empreinte_sha256"] == b["empreinte_sha256"]


def test_ingerer_json(json_file):
    r = ingerer_telemesure(json_file, id_site="STEP_demo")
    assert r["format_detecte"] == "json"
    assert r["nb_mesures"] == 4
    # offset +02:00 converti en UTC
    assert r["plage_horaire"]["debut"] == "2024-05-01T04:00:00Z"
    assert r["plage_horaire"]["fin"] == "2024-05-01T06:00:00Z"
    json.dumps(r, ensure_ascii=False)


def test_ingerer_json_liste_brute(tmp_path):
    p = tmp_path / "liste.json"
    p.write_text(json.dumps(JSON_TELE["mesures"]), encoding="utf-8")
    r = ingerer_telemesure(str(p))
    assert r["nb_mesures"] == 4


def test_ingerer_json_dict_par_point(tmp_path):
    p = tmp_path / "par_point.json"
    p.write_text(json.dumps({
        "sonde_rejet": [
            {"horodatage": "2024-05-01T08:00:00Z", "parametre": "ph", "valeur": 7.0},
            {"horodatage": "2024-05-01T09:00:00Z", "parametre": "ph", "valeur": 7.1},
        ]
    }), encoding="utf-8")
    r = ingerer_telemesure(str(p))
    assert r["nb_mesures"] == 2
    assert all(m["point"] == "sonde_rejet" for m in r["mesures"])


def test_ingerer_erreurs(tmp_path):
    with pytest.raises(SupervisionError):
        ingerer_telemesure(str(tmp_path / "inexistant.csv"))
    p = tmp_path / "vide.csv"
    p.write_text("horodatage;point;parametre;valeur\n", encoding="utf-8")
    with pytest.raises(SupervisionError):
        ingerer_telemesure(str(p))
    p2 = tmp_path / "bad.json"
    p2.write_text("{pas du json", encoding="utf-8")
    with pytest.raises(SupervisionError):
        ingerer_telemesure(str(p2), format="json")
    p3 = tmp_path / "x.xml"
    p3.write_text("<xml/>", encoding="utf-8")
    with pytest.raises(SupervisionError):
        ingerer_telemesure(str(p3), format="xml")


# ---------------------------------------------------------------------------
# Indicateurs temps réel
# ---------------------------------------------------------------------------

def test_indicateurs_compteur_volume_debit(csv_file):
    ing = ingerer_telemesure(csv_file, id_site="STEP_demo")
    ind = indicateurs_supervision(json.dumps(ing), fenetre_h=24.0)
    assert ind["confiance"] == 1
    assert ind["nb_series"] == 5
    serie = next(s for s in ind["series"]
                 if s["point"] == "compteur_aep" and s["parametre"] == "compteur_m3")
    # volume = (1002.5-1000) + (1006-1002.5) = 6.0 m3 sur 2 h -> 3.0 m3/h
    assert serie["volume_m3"] == pytest.approx(6.0)
    assert serie["debit_m3_h"] == pytest.approx(3.0)
    assert serie["debit_m3_j"] == pytest.approx(72.0)
    assert serie["nb_resets_compteur"] == 0
    assert serie["dernier"] == 1006.0
    assert serie["min"] == 1000.0 and serie["max"] == 1006.0
    assert serie["moyenne"] == pytest.approx((1000.0 + 1002.5 + 1006.0) / 3)
    json.dumps(ind, ensure_ascii=False)


def test_indicateurs_compteur_avec_reset(json_file):
    ing = ingerer_telemesure(json_file)
    ind = indicateurs_supervision(json.dumps(ing), fenetre_h=24.0)
    serie = next(s for s in ind["series"] if s["parametre"] == "compteur_m3")
    # deltas : +1.0 puis reset (500 < 2001) -> on ajoute 500 => volume = 501.0 m3 sur 2 h
    assert serie["nb_resets_compteur"] == 1
    assert serie["volume_m3"] == pytest.approx(501.0)
    assert serie["debit_m3_h"] == pytest.approx(250.5)


def test_indicateurs_fenetre_et_filtre(csv_file):
    ing = ingerer_telemesure(csv_file)
    ind = indicateurs_supervision(json.dumps(ing), fenetre_h=1.5)
    # fenêtre 1,5 h avant 09:00 -> seules les mesures >= 07:30
    for s in ind["series"]:
        assert s["plage"]["debut"] >= "2024-05-01T07:30:00Z"
    ind2 = indicateurs_supervision(json.dumps(ing), parametres="sonde_rejet|ph")
    assert ind2["nb_series"] == 1
    assert ind2["series"][0]["parametre"] == "ph"
    assert ind2["series"][0]["max"] == 8.9
    with pytest.raises(SupervisionError):
        indicateurs_supervision(json.dumps(ing), fenetre_h=0)
    with pytest.raises(SupervisionError):
        indicateurs_supervision(json.dumps(ing), parametres="inconnu|rien")
    with pytest.raises(SupervisionError):
        indicateurs_supervision("pas du json")


def test_indicateurs_tendance_ph(csv_file):
    ing = ingerer_telemesure(csv_file)
    ind = indicateurs_supervision(json.dumps(ing), parametres="sonde_rejet|ph", fenetre_h=24.0)
    s = ind["series"][0]
    # pH : 7.2, 7.4, 8.9 sur 2 h -> pente > 0 (remontée)
    assert s["tendance_par_h"] > 0
    assert s["nb"] == 3


# ---------------------------------------------------------------------------
# Alarmes
# ---------------------------------------------------------------------------

def _indicateurs_csv(csv_file):
    ing = ingerer_telemesure(csv_file, id_site="STEP_demo")
    return indicateurs_supervision(json.dumps(ing), fenetre_h=24.0)


def test_alarmes_seuil_haut_critique(csv_file, seuils_json):
    ind = _indicateurs_csv(csv_file)
    alm = alarmes(json.dumps(ind), seuils_json=seuils_json)
    assert alm["confiance"] == 1
    assert alm["nb_alarmes_actives"] >= 1
    ph = next(a for a in alm["alarmes_actives"]
              if a["point"] == "sonde_rejet" and a["parametre"] == "ph")
    assert ph["etat"] == "seuil_haut"       # 8.9 > 8.5
    assert ph["gravite"] == "critique"
    assert ph["depassement"] == pytest.approx(0.4)
    assert ph["depassement_pct"] == pytest.approx(100.0 * 0.4 / 8.5, abs=1e-3)
    assert ph["commentaire"] == "pH rejet hors plage"
    json.dumps(alm, ensure_ascii=False)


def test_alarmes_hysteresis_proche_seuil(csv_file):
    ing = ingerer_telemesure(csv_file)
    seuils = json.dumps([{"point": "sonde_rejet", "parametre": "ph",
                          "seuil_haut": 9.0, "hysteresis": 0.5}])  # 8.9 > 9.0-0.5 -> proche_haut
    ind = indicateurs_supervision(json.dumps(ing), parametres="sonde_rejet|ph")
    alm = alarmes(json.dumps(ind), seuils_json=seuils)
    a = alm["alarmes_actives"][0]
    assert a["etat"] == "proche_haut"
    assert a["gravite"] == "info"


def test_alarmes_seuil_bas_et_acquittement(csv_file, seuils_json):
    ind = _indicateurs_csv(csv_file)
    # seuil bas pH très haut -> toutes les valeurs sous le seuil
    seuils = json.dumps([{"point": "sonde_rejet", "parametre": "ph", "seuil_bas": 9.5,
                          "gravite_bas": "alerte"}])
    alm = alarmes(json.dumps(ind), seuils_json=seuils, acquitter="sonde_rejet|ph")
    assert alm["nb_alarmes_actives"] == 0
    assert len(alm["alarmes_acquittees"]) == 1
    assert alm["alarmes_acquittees"][0]["etat"] == "seuil_bas"
    assert alm["alarmes_acquittees"][0]["acquitte_le"] == alm["evalue_le"]


def test_alarmes_absence_donnees(csv_file, seuils_json):
    ind = _indicateurs_csv(csv_file)
    # sonde_bassin n'a qu'une mesure à 09:00 ; référence = 09:00 -> silence 0 h, pas d'alarme
    alm = alarmes(json.dumps(ind), seuils_json=seuils_json, delai_alerte_absence_h=0.5)
    # toutes les séries ont leur dernière mesure à 09:00 sauf compteur/ph à 08:00 -> silence 1 h > 0.5
    absentes = [a for a in alm["alarmes_actives"] if a["etat"] == "absence_donnees"]
    assert absentes, "attendu : alarmes absence_donnees sur les voies silencieuses depuis 1 h"
    assert all(a["gravite"] == "alerte" for a in absentes)
    # avec maintenant explicite bien plus tard
    alm2 = alarmes(json.dumps(ind), seuils_json=seuils_json,
                   delai_alerte_absence_h=2.0, maintenant="2024-05-02T09:00:00Z")
    assert alm2["evalue_le"] == "2024-05-02T09:00:00Z"
    assert all(a["etat"] == "absence_donnees" for a in alm2["alarmes_actives"])


def test_alarmes_seuils_dict_et_erreurs(csv_file):
    ind = _indicateurs_csv(csv_file)
    seuils_dict = json.dumps({"sonde_rejet|ph": {"seuil_haut": 8.5}})
    alm = alarmes(json.dumps(ind), seuils_json=seuils_dict)
    assert any(a["etat"] == "seuil_haut" for a in alm["alarmes_actives"])
    with pytest.raises(SupervisionError):
        alarmes(json.dumps(ind), seuils_json="[]")
    with pytest.raises(SupervisionError):
        alarmes("pas du json", seuils_json="[]")
    with pytest.raises(SupervisionError):
        alarmes(json.dumps({"series": []}), seuils_json="[]")


# ---------------------------------------------------------------------------
# Chaînage eaux_consignes_automate (importé, non modifié)
# ---------------------------------------------------------------------------

def test_consignes_depuis_seuils(seuils_json):
    r = consignes_depuis_seuils(seuils_json)
    assert r["confiance"] == 1
    assert r["format_export"] == ["csv", "json"]
    assert r["nb_consignes"] == 3  # ph haut + ph bas + debit haut
    cles = {c["cle"] for c in r["consignes"]}
    assert "sonde_rejet|ph|seuil_haut" in cles
    assert "sonde_rejet|ph|seuil_bas" in cles
    assert "compteur_aep|debit_m3_h|seuil_haut" in cles
    ph_haut = next(c for c in r["consignes"] if c["cle"] == "sonde_rejet|ph|seuil_haut")
    assert ph_haut["valeur"] == 8.5
    assert ph_haut["type"] == "seuil_haut"
    assert ph_haut["point"] == "sonde_rejet"
    json.dumps(r, ensure_ascii=False)


def test_consignes_depuis_seuils_erreur():
    with pytest.raises(SupervisionError):
        consignes_depuis_seuils(json.dumps([{"point": "x", "parametre": "ph"}]))


# ---------------------------------------------------------------------------
# Tableau de bord de site
# ---------------------------------------------------------------------------

def test_tableau_bord_etat_critique(csv_file, seuils_json):
    ing = ingerer_telemesure(csv_file, id_site="STEP_demo")
    tb = tableau_bord_site(id_site="STEP_demo", telemesures_json=json.dumps(ing),
                           seuils_json=seuils_json, fenetre_h=24.0)
    assert tb["id_site"] == "STEP_demo"
    assert tb["etat_global"] == "critique"   # pH 8.9 > 8.5 en gravite critique
    assert tb["resume"]["nb_points"] == 3
    assert tb["resume"]["nb_series"] == 5
    assert tb["resume"]["par_gravite"]["critique"] >= 1
    assert tb["resume"]["nb_consignes"] == 3
    assert len(tb["consignes"]) == 3
    assert {p["point"] for p in tb["points"]} == {"compteur_aep", "sonde_bassin", "sonde_rejet"}
    json.dumps(tb, ensure_ascii=False)


def test_tableau_bord_etat_ok_sans_seuil(csv_file):
    ing = ingerer_telemesure(csv_file)
    tb = tableau_bord_site(telemesures_json=json.dumps(ing), fenetre_h=24.0,
                           delai_alerte_absence_h=1000.0)
    assert tb["etat_global"] == "ok"
    assert tb["alarmes_actives"] == []
    assert tb["consignes"] == []


def test_tableau_bord_erreur():
    with pytest.raises(SupervisionError):
        tableau_bord_site(telemesures_json="")


# ---------------------------------------------------------------------------
# Skills (format registre, confiance 1, handlers appelables)
# ---------------------------------------------------------------------------

def test_skills_structure():
    assert len(SKILLS_SUPERVISION) == 4
    ids = {s.nom for s in SKILLS_SUPERVISION}
    assert ids == {
        "eaux_ingerer_telemesure",
        "eaux_indicateurs_supervision",
        "eaux_alarmes",
        "eaux_tableau_bord_site",
    }
    assert set(SKILLS_SUPERVISION_PAR_NOM) == ids
    for s in SKILLS_SUPERVISION:
        assert s.write is False
        assert s.confiance == 1              # calculs déterministes (niveau 1)
        assert callable(s.handler)
        assert s.params                      # schéma de paramètres non vide
    dicts = skills_supervision_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_handlers_pipeline_complet(csv_file, seuils_json):
    h_ing = SKILLS_SUPERVISION_PAR_NOM["eaux_ingerer_telemesure"].handler
    h_ind = SKILLS_SUPERVISION_PAR_NOM["eaux_indicateurs_supervision"].handler
    h_alm = SKILLS_SUPERVISION_PAR_NOM["eaux_alarmes"].handler
    h_tb = SKILLS_SUPERVISION_PAR_NOM["eaux_tableau_bord_site"].handler

    ing = h_ing(chemin_fichier=csv_file, id_site="STEP_demo")
    assert ing["nb_mesures"] == 9
    ind = h_ind(telemesures_json=json.dumps(ing), fenetre_h=24.0)
    assert ind["nb_series"] == 5
    alm = h_alm(indicateurs_json=json.dumps(ind), seuils_json=seuils_json)
    assert alm["nb_alarmes_actives"] >= 1
    tb = h_tb(id_site="STEP_demo", telemesures_json=json.dumps(ing),
              seuils_json=seuils_json)
    assert tb["etat_global"] == "critique"
    json.dumps(tb, ensure_ascii=False)


def test_skills_handlers_erreurs():
    h_ing = SKILLS_SUPERVISION_PAR_NOM["eaux_ingerer_telemesure"].handler
    with pytest.raises(SupervisionError):
        h_ing(chemin_fichier="/chemin/inexistant.csv")
