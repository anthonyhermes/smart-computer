"""Tests déterministes du reporting ESG/CSRD eau (chantier C41, lot 9d).

100 % local, stdlib uniquement : bilan prélèvements/rejets ESRS E3-5,
consommation nette E3-4, intensité eau, trajectoire, export état de durabilité
et extension de eaux_acv en import. Les skills sont testés hors registre global
(câblage fait par le parent à l'intégration).
"""

import json

import pytest

from hermes_local.core.fiche import unite_reconnue
from hermes_local.espaces.eaux_esg import (
    DESTINATIONS_REJET,
    SOURCES_PRELEVEMENT,
    EauxESGError,
    acv_esg,
    export_etat_durabilite,
    indicateurs_esg,
    intensite_eau,
    prelevements_bilan,
    trajectoire,
)
from hermes_local.espaces.eaux_esg_skills import (
    SKILLS_ESG,
    SKILLS_ESG_PAR_NOM,
    skills_esg_dicts,
)

PREL = json.dumps({"eau_surface": 1200.0, "reseau_tiers": 300.0, "eau_souterraine": 500.0})
REJETS = json.dumps({"eau_surface": 1600.0, "reseau_tiers": 200.0})


# ---------------------------------------------------------------------------
# Constantes et parsing
# ---------------------------------------------------------------------------

def test_constantes_esrs_e3():
    assert "reseau_tiers" in SOURCES_PRELEVEMENT
    assert "eau_produite" in SOURCES_PRELEVEMENT
    assert "eau_produite" not in DESTINATIONS_REJET
    assert len(DESTINATIONS_REJET) == 4


def test_parse_alias_francais_accentues():
    res = prelevements_bilan(json.dumps({"Eau de surface": 100, "Nappe": 50, "achat d'eau": 25}))
    assert res["prelevements_total_m3"] == 175.0
    assert res["prelevements_par_source"]["eau_surface"]["m3"] == 100.0
    assert res["prelevements_par_source"]["eau_souterraine"]["m3"] == 50.0
    assert res["prelevements_par_source"]["reseau_tiers"]["m3"] == 25.0


def test_parse_source_inconnue_rejetee():
    with pytest.raises(EauxESGError, match="inconnue"):
        prelevements_bilan(json.dumps({"eau_de_pluie": 10}))


def test_parse_volume_negatif_rejete():
    with pytest.raises(EauxESGError, match="négatif"):
        prelevements_bilan(json.dumps({"eau_surface": -5}))


def test_parse_json_invalide_rejete():
    with pytest.raises(EauxESGError, match="JSON invalide"):
        prelevements_bilan("{pas du json")
    with pytest.raises(EauxESGError, match="objet JSON"):
        prelevements_bilan("[1, 2]")
    with pytest.raises(EauxESGError, match="au moins une source"):
        prelevements_bilan("{}")


def test_parse_valeur_non_numerique_rejetee():
    with pytest.raises(EauxESGError, match="nombre"):
        prelevements_bilan(json.dumps({"eau_surface": "beaucoup"}))
    with pytest.raises(EauxESGError, match="nombre"):
        prelevements_bilan(json.dumps({"eau_surface": True}))


# ---------------------------------------------------------------------------
# Bilan prélèvements / rejets (ESRS E3-5 / E3-4) — niveau 1
# ---------------------------------------------------------------------------

def test_bilan_prelevements_total_et_parts():
    res = prelevements_bilan(PREL)
    assert res["confiance"] == 1
    assert res["prelevements_total_m3"] == 2000.0
    parts = {s: d["part_pourcent"] for s, d in res["prelevements_par_source"].items()}
    assert parts["eau_surface"] == pytest.approx(60.0)
    assert parts["reseau_tiers"] == pytest.approx(15.0)
    assert parts["eau_mer"] == 0.0
    assert sum(parts.values()) == pytest.approx(100.0)
    # sans rejets déclarés : consommation = prélèvements (avec warning)
    assert res["consommation_nette_m3"] == 2000.0
    assert any("aucun rejet" in w for w in res["warnings"])


def test_bilan_avec_rejets_consommation_nette():
    res = prelevements_bilan(PREL, rejets_json=REJETS)
    assert res["rejets_total_m3"] == 1800.0
    assert res["consommation_nette_m3"] == pytest.approx(200.0)  # 2000 - 1800 (E3-4)
    dest = res["rejets_par_destination"]
    assert dest["eau_surface"]["part_pourcent"] == pytest.approx(1600.0 / 1800.0 * 100.0)


def test_bilan_rejets_superieurs_prelevements_warning():
    res = prelevements_bilan(PREL, rejets_json=json.dumps({"eau_surface": 99999.0}))
    assert res["consommation_nette_m3"] < 0
    assert any("négative" in w for w in res["warnings"])


def test_bilan_recyclage_et_zone_stress():
    res = prelevements_bilan(PREL, recyclage_m3=400.0, part_zone_stress_pct=25.0)
    assert res["part_recyclee_pourcent"] == pytest.approx(20.0)
    assert res["part_prelevements_zone_stress_pourcent"] == 25.0
    res2 = prelevements_bilan(PREL, recyclage_m3=5000.0)  # > total -> warning
    assert any("recyclage" in w for w in res2["warnings"])
    with pytest.raises(EauxESGError, match="part_zone_stress_pct"):
        prelevements_bilan(PREL, part_zone_stress_pct=120.0)
    with pytest.raises(EauxESGError, match="recyclage_m3"):
        prelevements_bilan(PREL, recyclage_m3=-1.0)


def test_bilan_unites_et_sources_presents():
    res = prelevements_bilan(PREL)
    assert res["unites"]["volumes"] == "m3/an"
    assert any("ESRS E3-5" in s for s in res["sources"])
    json.dumps(res, ensure_ascii=False)  # résultat JSON-sérialisable


# ---------------------------------------------------------------------------
# Intensité eau (ESRS E3-4)
# ---------------------------------------------------------------------------

def test_intensite_par_produit_et_ca():
    res = intensite_eau(prelevements_m3=2000.0, consommation_m3=200.0,
                        production_unites=10000.0, ca_net_eur=5000000.0)
    assert res["confiance"] == 2
    assert res["intensite_prelevement_m3_par_unite"] == pytest.approx(0.2)
    assert res["intensite_consommation_m3_par_unite"] == pytest.approx(0.02)
    assert res["intensite_prelevement_m3_par_eur_ca"] == pytest.approx(2000.0 / 5e6)
    assert res["intensite_prelevement_m3_par_kiloeur_ca"] == pytest.approx(0.4)
    json.dumps(res, ensure_ascii=False)


def test_intensite_consommation_par_defaut_sur_prelevements():
    res = intensite_eau(prelevements_m3=1000.0, production_unites=500.0)
    assert res["consommation_m3"] == 1000.0
    assert any("prélèvements" in w for w in res["warnings"])


def test_intensite_erreurs():
    with pytest.raises(EauxESGError, match="prelevements_m3 > 0"):
        intensite_eau(prelevements_m3=0.0, production_unites=10.0)
    with pytest.raises(EauxESGError, match="dénominateur"):
        intensite_eau(prelevements_m3=100.0)  # ni production ni CA
    with pytest.raises(EauxESGError, match=">= 0"):
        intensite_eau(prelevements_m3=100.0, production_unites=-5.0)


# ---------------------------------------------------------------------------
# Trajectoire (ESRS E3-3)
# ---------------------------------------------------------------------------

def test_trajectoire_lineaire():
    res = trajectoire(json.dumps({"2022": 1200.0, "2023": 1100.0, "2024": 1000.0}),
                      objectif_reduction_pct=30.0, annee_cible=2030)
    assert res["annee_reference"] == 2024
    assert res["prelevements_ref_m3"] == 1000.0
    assert res["prelevements_cible_m3"] == pytest.approx(700.0)
    assert res["baisse_annuelle_m3"] == pytest.approx(-50.0)  # (700-1000)/6
    assert res["tcam_pourcent"] == pytest.approx(((0.7) ** (1 / 6) - 1) * 100.0, abs=1e-3)
    assert res["points_annuels"][0] == {"annee": 2024, "prelevements_m3": 1000.0}
    assert res["points_annuels"][-1]["annee"] == 2030
    assert len(res["points_annuels"]) == 7
    json.dumps(res, ensure_ascii=False)


def test_trajectoire_erreurs():
    with pytest.raises(EauxESGError, match="histo_json requis"):
        trajectoire("")
    with pytest.raises(EauxESGError, match="objectif_reduction_pct"):
        trajectoire(json.dumps({"2024": 100.0}), objectif_reduction_pct=150.0)
    with pytest.raises(EauxESGError, match="annee_cible"):
        trajectoire(json.dumps({"2024": 100.0}), objectif_reduction_pct=10.0, annee_cible=2020)
    with pytest.raises(EauxESGError, match="> 0"):
        trajectoire(json.dumps({"2024": 0.0}), objectif_reduction_pct=10.0, annee_cible=2030)
    with pytest.raises(EauxESGError, match="année invalide"):
        trajectoire(json.dumps({"abc": 100.0}), objectif_reduction_pct=10.0, annee_cible=2030)


# ---------------------------------------------------------------------------
# Indicateurs consolidés + export état de durabilité
# ---------------------------------------------------------------------------

def _indicateurs_complets():
    return indicateurs_esg(
        prelevements_json=PREL,
        rejets_json=REJETS,
        recyclage_m3=400.0,
        part_zone_stress_pct=25.0,
        production_unites=10000.0,
        ca_net_eur=5000000.0,
        perimetre="Site de Lyon — STEP + process",
        annee_fiscale="2024",
        histo_json=json.dumps({"2022": 2200.0, "2023": 2100.0, "2024": 2000.0}),
        objectif_reduction_pct=30.0,
        annee_cible=2030,
    )


def test_indicateurs_esg_structure():
    res = _indicateurs_complets()
    assert res["confiance"] == 2
    assert set(res["esrs"]) >= {"E3-4", "E3-5", "E3-3"}
    ids = {(d["id_esrs"], d["libelle"]) for d in res["datapoints_esrs"]}
    assert any(d["id_esrs"] == "E3-5" and "totaux" in d["libelle"] for d in res["datapoints_esrs"])
    assert any(d["id_esrs"] == "E3-4" and "Consommation nette" in d["libelle"] for d in res["datapoints_esrs"])
    assert any(d["id_esrs"] == "E3-4" and "CA net" in d["libelle"] for d in res["datapoints_esrs"])
    assert res["metadonnees"]["perimetre"] == "Site de Lyon — STEP + process"
    assert res["metadonnees"]["annee_fiscale"] == "2024"
    assert "CSRD" in res["metadonnees"]["norme"]
    assert res["trajectoire"]["prelevements_cible_m3"] == pytest.approx(1400.0)
    assert ids  # datapoints non vides
    json.dumps(res, ensure_ascii=False)


def test_indicateurs_sans_denominateur_warning():
    res = indicateurs_esg(prelevements_json=PREL)
    assert res["intensites"] is None
    assert any("dénominateur" in w for w in res["warnings"])
    assert res["trajectoire"] is None


def test_export_json():
    ind = _indicateurs_complets()
    res = export_etat_durabilite(json.dumps(ind), format_sortie="json")
    assert res["format"] == "json"
    assert res["nb_datapoints"] == len(ind["datapoints_esrs"]) > 0
    etat = json.loads(res["export"])
    assert "etat_de_durabilite" in etat
    assert etat["etat_de_durabilite"]["annee_fiscale"] == "2024"
    assert all({"id_esrs", "libelle", "valeur", "unite", "source"} <= set(d)
               for d in etat["etat_de_durabilite"]["datapoints"])
    json.dumps(res, ensure_ascii=False)


def test_export_markdown_et_html():
    ind = _indicateurs_complets()
    md = export_etat_durabilite(json.dumps(ind), format_sortie="markdown")
    assert "| E3-5 |" in md["export"]
    assert "État de durabilité" in md["export"]
    assert "Site de Lyon" in md["export"]
    htm = export_etat_durabilite(json.dumps(ind), format_sortie="html")
    assert "<table" in htm["export"] and "E3-4" in htm["export"]
    json.dumps(md, ensure_ascii=False)
    json.dumps(htm, ensure_ascii=False)


def test_export_depuis_esrs_groupe():
    ind = _indicateurs_complets()
    # export depuis seulement le sous-dict "esrs" groupé (fallback)
    res = export_etat_durabilite(json.dumps({"esrs": ind["esrs"]}), format_sortie="json")
    assert res["nb_datapoints"] == len(ind["datapoints_esrs"])


def test_export_erreurs():
    with pytest.raises(EauxESGError, match="JSON invalide"):
        export_etat_durabilite("{oops")
    with pytest.raises(EauxESGError, match="datapoint"):
        export_etat_durabilite(json.dumps({"rien": 1}))
    with pytest.raises(EauxESGError, match="format_sortie"):
        export_etat_durabilite(json.dumps(_indicateurs_complets()), format_sortie="pdf")
    with pytest.raises(EauxESGError, match="requis"):
        export_etat_durabilite("")


# ---------------------------------------------------------------------------
# Extension de eaux_acv en import (ne modifie pas eaux_phase3)
# ---------------------------------------------------------------------------

def _fiche_acv() -> str:
    return json.dumps({
        "id_fiche": "fiche-test-1",
        "modele": "eaux_filiere",
        "confiance": 3,
        "resultat": {"electricite_kwh": 1000.0, "cout_eur": 50.0, "reactif_kg": 10.0},
    })


def test_acv_esg_extension():
    res = acv_esg(_fiche_acv(), prelevements_m3=2000.0)
    assert res["empreinte_carbone_kg_co2e"] == pytest.approx(1000.0 * 0.4 + 10.0 * 1.5)
    assert res["intensite_carbone_kg_co2e_par_m3"] == pytest.approx(res["empreinte_carbone_kg_co2e"] / 2000.0)
    assert "E1" in res["datapoint_esrs"]
    assert res["acv"]["source"] == "eaux_filiere"
    json.dumps(res, ensure_ascii=False)


def test_acv_esg_sans_prelevements():
    res = acv_esg(_fiche_acv())
    assert "intensite_carbone_kg_co2e_par_m3" not in res
    assert res["empreinte_carbone_kg_co2e"] is not None


def test_acv_esg_fiche_invalide():
    with pytest.raises(EauxESGError, match="illisible"):
        acv_esg("{pas du json")
    with pytest.raises(EauxESGError, match="prelevements_m3"):
        acv_esg(_fiche_acv(), prelevements_m3=-3.0)


# ---------------------------------------------------------------------------
# Skills (hors registre global — câblage parent à l'intégration)
# ---------------------------------------------------------------------------

def test_skills_esg_structure():
    assert len(SKILLS_ESG) == 3
    ids = {s.nom for s in SKILLS_ESG}
    assert ids == {"eaux_esg_indicateurs", "eaux_prelevements_bilan", "eaux_intensite_eau"}
    assert set(SKILLS_ESG_PAR_NOM) == ids
    for s in SKILLS_ESG:
        assert s.write is False
        assert 1 <= s.confiance <= 2          # chantier C41 : confiance 1-2
        assert callable(s.handler)
        assert s.params                      # schéma de paramètres non vide
        for p in s.params:
            assert unite_reconnue(p), f"paramètre '{p}' du skill '{s.nom}' sans unité reconnue"
    dicts = skills_esg_dicts()
    assert all("fonction" in d and "confiance" in d for d in dicts)
    json.dumps(dicts, ensure_ascii=False)


def test_skills_esg_niveaux_confiance():
    assert SKILLS_ESG_PAR_NOM["eaux_prelevements_bilan"].confiance == 1
    assert SKILLS_ESG_PAR_NOM["eaux_intensite_eau"].confiance == 2
    assert SKILLS_ESG_PAR_NOM["eaux_esg_indicateurs"].confiance == 2


def test_skill_prelevements_bilan_handler():
    r = SKILLS_ESG_PAR_NOM["eaux_prelevements_bilan"].handler(
        eau_surface_m3=1200.0, reseau_tiers_m3="300",  # chaîne acceptée (CLI/LLM)
        rejet_eau_surface_m3=1600.0, rejet_reseau_tiers_m3=200.0,
        recyclage_m3=400.0, part_zone_stress_pct=25.0)
    assert r["prelevements_total_m3"] == 1500.0
    assert r["consommation_nette_m3"] == pytest.approx(-300.0)  # 1500 - 1800
    assert r["part_recyclee_pourcent"] == pytest.approx(400.0 / 1500.0 * 100.0, abs=1e-4)  # arrondi à 4 décimales
    json.dumps(r, ensure_ascii=False)


def test_skill_intensite_eau_handler():
    r = SKILLS_ESG_PAR_NOM["eaux_intensite_eau"].handler(
        prelevements_m3=2000.0, consommation_m3=200.0, quantites=10000.0,
        valeurs=json.dumps({"ca_net_eur": 5000000.0}))
    assert r["intensite_prelevement_m3_par_unite"] == pytest.approx(0.2)
    assert r["intensite_prelevement_m3_par_kiloeur_ca"] == pytest.approx(0.4)
    json.dumps(r, ensure_ascii=False)
    with pytest.raises(EauxESGError, match="valeurs"):
        SKILLS_ESG_PAR_NOM["eaux_intensite_eau"].handler(
            prelevements_m3=100.0, quantites=1.0, valeurs="{bad")


def test_skill_esg_indicateurs_handler_avec_export():
    valeurs = json.dumps({
        "prelevements": {"eau_surface": 1200.0, "reseau_tiers": 300.0, "eau_souterraine": 500.0},
        "rejets": {"eau_surface": 1600.0, "reseau_tiers": 200.0},
        "recyclage_m3": 400.0,
        "part_zone_stress_pct": 25.0,
        "production_unites": 10000.0,
        "ca_net_eur": 5000000.0,
        "perimetre": "Site de Lyon",
        "annee_fiscale": "2024",
        "trajectoire": {"histo": {"2022": 2200.0, "2024": 2000.0},
                        "objectif_reduction_pct": 30.0, "annee_cible": 2030},
    })
    r = SKILLS_ESG_PAR_NOM["eaux_esg_indicateurs"].handler(valeurs=valeurs, format_sortie="markdown")
    assert "E3-5" in r["esrs"] and "E3-4" in r["esrs"] and "E3-3" in r["esrs"]
    assert r["export_etat_durabilite"]["format"] == "markdown"
    assert "Site de Lyon" in r["export_etat_durabilite"]["export"]
    json.dumps(r, ensure_ascii=False)
    # format_sortie=aucun -> pas d'export
    r2 = SKILLS_ESG_PAR_NOM["eaux_esg_indicateurs"].handler(valeurs=valeurs, format_sortie="aucun")
    assert "export_etat_durabilite" not in r2
    with pytest.raises(EauxESGError, match="valeurs"):
        SKILLS_ESG_PAR_NOM["eaux_esg_indicateurs"].handler(valeurs="[1,2]")
