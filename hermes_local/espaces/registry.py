"""Génération unique du registre des skills (anti-dérive avec skills_registry.json).

Le code Python (BUILTIN_SKILLS + CONFIANCE_PAR_SKILL) est la source de vérité ;
skills_registry.json est généré et vérifié en CI (test de cohérence fail-fast).
"""
import json
from typing import Any, Dict

DOMAINES: Dict[str, list] = {
    "chimie": ["chimie_masse", "chimie_equilibrer", "chimie_limitant", "chimie_smiles"],
    "bilans": ["eaux_depassement", "eaux_bilan", "eaux_dose", "eaux_comparer"],
    "thermo": ["eaux_phreeqc", "eaux_equilibres", "eaux_boues", "eaux_speciation",
               "eaux_precipitation", "eaux_neutralisation"],
    "dimensionnement": ["eaux_decanteur", "eaux_daf", "eaux_floculation", "eaux_pompage",
                        "eaux_membrane_uf", "eaux_desinfection", "eaux_oxygene_opex", "eaux_zld",
                        "eaux_bio_avance", "eaux_gac", "eaux_coagulation", "eaux_tour",
                        "eaux_chaudiere", "eaux_dtg", "eaux_fractionnement", "eaux_reseau_simple"],
    "procede_watertap": ["eaux_osmose", "eaux_nanofiltration", "eaux_echange_ions",
                         "eaux_aeration", "eaux_aeration_asm2d", "eaux_digestion", "eaux_clarification"],
    "orchestration": ["eaux_filiere"],
    "metrologie": ["eaux_coherence_analyse", "eaux_conforme", "eaux_nutriments",
                   "eaux_debitmetrie", "eaux_reconciliation"],
    "exploitation": ["eaux_nitrification", "eaux_denitrification", "eaux_sulfures",
                     "eaux_stripping", "eaux_jar_test", "eaux_sensibilite", "eaux_consignes_automate",
                     "eaux_calage"],
    "restitution": ["eaux_note_calcul", "eaux_report"],
    "dynamique": ["eaux_dynamique", "eaux_colmatage"],
    "incertitude": ["eaux_incertitude"],
    "reuse": ["eaux_pinch"],
    "acv": ["eaux_acv"],
    "donnees": ["eaux_archiver", "eaux_rejouer"],
    "conception": ["eaux_concevoir"],
    "validation_croisee": ["eaux_crosscheck"],
    "routage": ["eaux_selectionner_domaine"],
    "ingestion": ["eaux_ingerer_labo"],
    # lot9 — domaines industriels
    "materiaux": ["materiaux_compatibilite_chimique", "materiaux_limites_materiau",
                  "materiaux_poids_materiaux", "materiaux_epaisseur_tuyauterie",
                  "materiaux_choix_materiau_filiere"],
    "electricite": ["electricite_section", "electricite_chute", "electricite_disjoncteur",
                    "electricite_moteur", "electricite_icc", "electricite_neutre",
                    "electricite_ip", "electricite_batterie"],
    "automatisme": ["automatisme_capteur_4_20ma", "automatisme_modbus_crc16",
                    "automatisme_modbus_convertir", "automatisme_modbus_registres",
                    "automatisme_variateur", "automatisme_grafcet", "automatisme_schema",
                    "automatisme_pid_ziegler_nichols", "automatisme_pid_simuler"],
    "maintenance": ["maintenance_mtbf", "maintenance_weibull", "maintenance_preventif_optimal",
                    "maintenance_vibration", "maintenance_lubrification",
                    "maintenance_plan_preventif", "maintenance_structure_gmao"],
    "electromecanique": ["electromec_pompe_puissance", "electromec_npsh",
                         "electromec_point_fonctionnement", "electromec_similitude",
                         "electromec_reducteur", "electromec_moteur",
                         "electromec_ventilateur", "electromec_accouplement"],
    # lot9x — 18 modules eaux_* (chantiers C27-C43)
    "reglementaire": ["eaux_bilan_24h", "eaux_rsde", "eaux_calendrier_autosurveillance",
                      "eaux_rapport_annuel", "eaux_conformite_deru"],
    "reseaux": ["eaux_epanet_modele", "eaux_schema_directeur",
                "eaux_bilan_reseau", "eaux_ilp_ilv", "eaux_sectorisation_dma"],
    "assainissement": ["eaux_pyswmm_modele"],
    "fuites": ["eaux_fuites_priorisation"],
    "supervision": ["eaux_ingerer_telemesure", "eaux_indicateurs_supervision",
                    "eaux_alarmes", "eaux_tableau_bord_site"],
    "energie": ["eaux_bilan_energetique", "eaux_kpi_energie",
                "eaux_iso50001_suivi", "eaux_neutralite_deru2"],
    "reactifs": ["eaux_stock_prevision", "eaux_seuil_reappro",
                 "eaux_cout_reactifs", "eaux_fds"],
    "tar": ["eaux_tar_legionelle", "eaux_tar_biocide", "eaux_tar_carnet_sanitaire"],
    "pretraitement": ["eaux_caracteriser_effluent", "eaux_convention_rejet",
                      "eaux_bac_a_graisse", "eaux_deshuilage", "eaux_tamisage"],
    "anc": ["eaux_anc_dimensionner", "eaux_anc_filiere", "eaux_spanc_controle"],
    "boues": ["eaux_boues_siccite", "eaux_filiere_boues",
              "eaux_epandage_conforme", "eaux_boues_pfas"],
    "quaternaire": ["eaux_quaternaire_rendement", "eaux_ozonation_dim",
                    "eaux_cap_quaternaire", "eaux_deru2_echeancier"],
    "hse": ["eaux_atex_zonage", "eaux_icpe_rubriques",
            "eaux_stockage_dangereux", "eaux_fds_resume"],
    "reut": ["eaux_reut_classe_qualite", "eaux_reut_bilan", "eaux_reut_barrieres"],
    "contrats": ["eaux_equipement_inventaire", "eaux_ot_suivi",
                 "eaux_sla_indicateurs", "eaux_rpqs"],
    "esg": ["eaux_prelevements_bilan", "eaux_intensite_eau", "eaux_esg_indicateurs"],
    "membranes": ["eaux_membrane_normalisation", "eaux_cip_protocole",
                  "eaux_fouling_diagnostic"],
    "ultrapure": ["eaux_edi", "eaux_chaine_ultrapure", "eaux_resistivite"],
}

# Skills exposés en priorité au routage LLM (méta-outils)
META_OUTILS = {"eaux_filiere", "eaux_concevoir", "eaux_selectionner_domaine"}

# Cas d'usage pour le filtrage dynamique (audit/exploitation de sites existants)
CAS_USAGE_AUDIT = {"eaux_ingerer_labo", "eaux_coherence_analyse", "eaux_conforme", "eaux_reconciliation",
                   "eaux_debitmetrie", "eaux_nutriments", "eaux_nitrification",
                   "eaux_denitrification", "eaux_sulfures", "eaux_jar_test",
                   "eaux_sensibilite", "eaux_incertitude", "eaux_consignes_automate",
                   "eaux_calage", "eaux_bilan", "eaux_depassement", "eaux_dose", "eaux_boues"}

DOMAINES_FUTURS: Dict[str, str] = {
    # lot9x C28 : "reseau_avance" (WNTR/EPANET) et "assainissement" (PySWMM)
    # sont activés -> domaines "reseaux" / "assainissement" de DOMAINES ci-dessus.
    "procede_industriel": "DWSIM — bilans matière/énergie, ZLD",
    "incertitude_globale": "SALib (Sobol/Morris) + pint — analyse multi-variables",
    "acv_complete": "Brightway2 — ACV complète",
    "validation_croisee_ext": "Bio2Py / bsm2-python — oracles benchmarks BSM1/BSM2",
    "moteur_thermo_moderne": "pyEQL / IPhreeqcPy — alternative à phreeqpython",
    "distribution": "cibuildwheel / fspack — wheels multi-OS et installateurs natifs",
    "cli_moderne": "Typer + Rich — refonte CLI (sous-commandes typées, autocomplétion)",
    "ui_web": "Streamlit/Dash — interface web locale",
}

NIVEAUX_CONFIANCE_TEXTE = {
    "1": "stœchiométrie / bilans fermés exacts / audit déterministe",
    "2": "thermodynamique / équilibres aqueux",
    "3": "dimensionnement préliminaire déterministe (abaques, corrélations, régime permanent)",
    "4": "modèles physiques/cinétiques/heuristiques non calés sur site",
}


def exporter_registre() -> Dict[str, Any]:
    """Construit le registre complet depuis le code (source de vérité unique)."""
    from hermes_local.espaces.skills import BUILTIN_SKILLS, CONFIANCE_PAR_SKILL
    dom_of = {i: d for d, ids in DOMAINES.items() for i in ids}
    skills = []
    for nom, s in sorted(BUILTIN_SKILLS.items()):
        if nom not in CONFIANCE_PAR_SKILL:
            if nom in META_OUTILS:  # méta-outils sans fiche (confiance 0) quand même exposés
                conf = 0
            else:
                continue
        else:
            conf = CONFIANCE_PAR_SKILL[nom]
        skills.append({
            "id": nom,
            "domaine": dom_of.get(nom, "traitement"),
            "description": s.description,
            "confiance": conf,
            "confiance_dynamique": s.confiance_fn is not None,
            "meta_outil": nom in META_OUTILS,
            "cas_usage": (["audit", "exploitation"] if nom in CAS_USAGE_AUDIT else []),
            "params": s.params,
            "write": s.write,
        })
    return {
        "version": 5,
        "description": "Registre des skills de calcul — généré depuis le code (registry.exporter_registre), vérifié en CI",
        "niveaux_confiance": NIVEAUX_CONFIANCE_TEXTE,
        "domaines_futurs": DOMAINES_FUTURS,
        "skills": skills,
    }


def exporter_registre_json() -> str:
    return json.dumps(exporter_registre(), ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    import sys
    if "--sync-registry" in sys.argv:
        from pathlib import Path
        with open(Path(__file__).with_name("skills_registry.json"), "w",
                  encoding="utf-8", newline="\n") as f:
            f.write(exporter_registre_json())
        print("skills_registry.json régénéré")
    else:
        sys.stdout.write(exporter_registre_json())


# ---------------------------------------------------------------
# Routage LLM en deux temps : pré-filtrage déterministe (0 token)
# ---------------------------------------------------------------
import re

_REGLES_REQUETE = [
    (re.compile(r"autosurveillance|<\s*lq|bilan|rejet|step-|conformit|lq|campagne", re.I), "audit"),
    (re.compile(r"nitrif|sulfure|jar.?test|automate|d[ée]rive|consigne|exploitation|nutriment|calage|calib|ajust", re.I), "exploitation"),
    (re.compile(r"phreeqc|pr[ée]cipitat|chaux|pH|sp[ée]ciation|thermo|lsi", re.I), "thermo"),
    (re.compile(r"osmose|membrane|asm|adsm|ad1|watertap|digesteur|a[ée]ration", re.I), "procede_watertap"),
    (re.compile(r"dimension|d[ée]canteur|daf|uf|uv|zld|pompage|filtre", re.I), "dimensionnement"),
    (re.compile(r"fili[èe]re|concevoir|choisir|comparer|sc[ée]nario", re.I), "conception"),
    (re.compile(r"balayage|sensibilit|incertitude|rejeu|archiv", re.I), "donnees"),
]

# Jeu minimal exposé au premier tour (<= 6 tools)
PILIERS_TERRAIN = ["eaux_bilan", "eaux_coherence_analyse", "eaux_reconciliation"]


def selectionner_skills(requete: str = "", confiance_min: int = 4) -> Dict[str, Any]:
    """Sélectionne les skills à exposer au LLM selon la requête (0 token consommé).

    - mots-clés métier -> cas_usage/domaine ciblé (via le registre)
    - requête ambiguë -> jeu minimal : méta-outils + piliers terrain + eaux_selectionner_domaine
    - filtre confiance : spec.confiance <= confiance_min (mode strict: niveaux 3-4 invisibles)
    """
    import unicodedata
    reg = exporter_registre()
    specs = {s["id"]: s for s in reg["skills"]}
    # pliage ASCII + casse : "conformite", "Speciation", "<LQ" matchent aussi
    requete = unicodedata.normalize("NFKD", (requete or "")).encode("ascii", "ignore").decode().lower()
    tags = set()
    if requete:
        for pattern, tag in _REGLES_REQUETE:
            if pattern.search(requete):
                tags.add(tag)
    if tags:
        selectionnes = [s for s in reg["skills"]
                        if s["confiance"] <= confiance_min
                        and (set(s.get("cas_usage", [])) & tags or s["domaine"] in tags)]
        # porte de sortie tour 2 : le méta-outil de découverte reste toujours exposé
        if not any(s["id"] == "eaux_selectionner_domaine" for s in selectionnes):
            selectionnes.append(next(s for s in reg["skills"] if s["id"] == "eaux_selectionner_domaine"))
        mode = f"filtré ({', '.join(sorted(tags))}) + découverte"
    else:
        selectionnes = [s for s in reg["skills"]
                        if s["confiance"] <= confiance_min
                        and (s.get("meta_outil") or s["id"] in PILIERS_TERRAIN
                             or s["id"] == "eaux_selectionner_domaine")]
        mode = "minimal (méta-outils + piliers + découverte)"
    if not selectionnes:
        selectionnes = [s for s in reg["skills"] if s["id"] == "eaux_selectionner_domaine"]
    return {"mode": mode, "n": len(selectionnes), "confiance_max": confiance_min,
            "skills": [{"id": s["id"], "domaine": s["domaine"], "confiance": s["confiance"],
                        "description": s["description"], "params": s["params"]}
                       for s in selectionnes]}


def domaine_disponible(domaine: str = "", cas_usage: str = "", confiance_max: int = 4) -> Dict[str, Any]:
    """Méta-outil de découverte : signatures des skills d'un domaine/cas d'usage (tour suivant)."""
    reg = exporter_registre()
    out = []
    for s in reg["skills"]:
        if s["confiance"] > confiance_max:
            continue
        if domaine and s["domaine"] != domaine:
            continue
        if cas_usage and cas_usage not in s.get("cas_usage", []):
            continue
        out.append({"id": s["id"], "domaine": s["domaine"], "confiance": s["confiance"],
                    "description": s["description"], "params": s["params"]})
    return {"domaine": domaine or "tous", "cas_usage": cas_usage or "tous",
            "confiance_max": confiance_max, "n": len(out), "skills": out}
