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
                     "eaux_stripping", "eaux_jar_test", "eaux_sensibilite", "eaux_consignes_automate"],
    "restitution": ["eaux_note_calcul", "eaux_report"],
    "dynamique": ["eaux_dynamique", "eaux_colmatage"],
    "incertitude": ["eaux_incertitude"],
    "reuse": ["eaux_pinch"],
    "acv": ["eaux_acv"],
    "donnees": ["eaux_archiver", "eaux_rejouer"],
    "conception": ["eaux_concevoir"],
    "validation_croisee": ["eaux_crosscheck"],
}

# Skills exposés en priorité au routage LLM (méta-outils)
META_OUTILS = {"eaux_filiere", "eaux_concevoir"}

# Cas d'usage pour le filtrage dynamique (audit/exploitation de sites existants)
CAS_USAGE_AUDIT = {"eaux_coherence_analyse", "eaux_conforme", "eaux_reconciliation",
                   "eaux_debitmetrie", "eaux_nutriments", "eaux_nitrification",
                   "eaux_denitrification", "eaux_sulfures", "eaux_jar_test",
                   "eaux_sensibilite", "eaux_incertitude", "eaux_consignes_automate",
                   "eaux_bilan", "eaux_depassement", "eaux_dose", "eaux_boues"}

DOMAINES_FUTURS: Dict[str, str] = {
    "reseau_avance": "WNTR/EPANET/EPyT — réseaux ramifiés complets",
    "assainissement": "PySWMM — collecte, ruissellement, débordements",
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
            continue
        skills.append({
            "id": nom,
            "domaine": dom_of.get(nom, "traitement"),
            "description": s.description,
            "confiance": CONFIANCE_PAR_SKILL[nom],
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
