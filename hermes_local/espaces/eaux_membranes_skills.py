"""Skills « maintenance avancée des membranes » (chantier C42, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS),
identique à hermes_local/espaces/materiaux_skills.py : elles seront enregistrées
dans le registre global à l'intégration (le câblage final cli.py + registre est
fait par le parent).

Les calculs réutilisent par import les skills existants `eaux_colmatage`
(eaux_phase3.colmatage, lois de Hermia) et `eaux_membrane_uf`/`permeabilite`/
`lsi_rsi` (eaux_dim) — aucun fichier existant n'est modifié.

Niveau de confiance 3 (cf. core.fiche.NIVEAUX_CONFIANCE) pour les trois skills :
dimensionnement préliminaire / corrélations empiriques usuelles (TCF FilmTec,
ASTM D4195, guides CIP constructeurs), non calé sur site — à valider avec la
fiche constructeur de la membrane.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_membranes as _mem


def _skill_eaux_membrane_normalisation(debit_permeat_m3_h: float = 100.0,
                                       temperature_c: float = 20.0,
                                       flux_lmh: float = 25.0,
                                       ptm_bar: float = 12.0,
                                       dp_bar: float = 1.5,
                                       c_feed_mg_l: float = 1000.0,
                                       c_permeat_mg_l: float = 15.0,
                                       debit_ref_m3_h: float = 100.0,
                                       pi_osm_bar: float = 1.0) -> Dict[str, Any]:
    """Normalisation à 25 °C (TCF) : débit/flux normalisés, NDP, passage de sels, Lp normalisée."""
    return _mem.normalisation(debit_permeat_m3_h, temperature_c, flux_lmh, ptm_bar, dp_bar,
                              c_feed_mg_l, c_permeat_mg_l,
                              debit_ref_m3_h=debit_ref_m3_h, pi_osm_bar=pi_osm_bar)


def _skill_eaux_fouling_diagnostic(temps_min: str = "0,30,60,90,120",
                                   flux_lmh: str = "30,28.5,27.1,25.8,24.6",
                                   dp_bar: str = "") -> Dict[str, Any]:
    """Type de colmatage dominant : meilleur modèle de Hermia (R² max) + tendance de ΔP."""
    return _mem.diagnostic_colmatage(temps_min, flux_lmh, dp_bar=dp_bar)


def _skill_eaux_cip_protocole(type_colmatage: str = "organique",
                              type_membrane: str = "ro",
                              volume_circuit_m3: float = 10.0,
                              debit_circulation_m3_h: float = 50.0,
                              ph_alim: float = 7.5,
                              temperature_alim_c: float = 20.0,
                              calcium_mg_l: float = 100.0,
                              tac_mg_l_caco3: float = 200.0,
                              tds_mg_l: float = 400.0,
                              sulfate_mg_l: float = 50.0,
                              barium_mg_l: float = 0.0,
                              strontium_mg_l: float = 0.0,
                              silice_mg_l: float = 10.0) -> Dict[str, Any]:
    """Protocole CIP (étapes, produits, durées) + prévention entartrage (antiscalant)."""
    return _mem.protocole_cip(type_colmatage, type_membrane,
                              volume_circuit_m3=volume_circuit_m3,
                              debit_circulation_m3_h=debit_circulation_m3_h,
                              ph_alim=ph_alim, temperature_alim_c=temperature_alim_c,
                              calcium_mg_l=calcium_mg_l, tac_mg_l_caco3=tac_mg_l_caco3,
                              tds_mg_l=tds_mg_l, sulfate_mg_l=sulfate_mg_l,
                              barium_mg_l=barium_mg_l, strontium_mg_l=strontium_mg_l,
                              silice_mg_l=silice_mg_l)


SKILLS_MEMBRANES: List[Skill] = [
    Skill(
        nom="eaux_membrane_normalisation",
        description="Normalisation des performances membrane à 25 °C (ASTM D4195) : débit/flux "
                    "normalisés via TCF (exp(K(1/T−1/298,15)), K=2640), ΔP normalisée (NDP, "
                    "correction viscosité + débit), passage de sels normalisé (%), Lp normalisée "
                    "(LMH/bar) et seuils de lavage 10-15 %",
        params={"debit_permeat_m3_h": "float", "temperature_c": "float", "flux_lmh": "float",
                "ptm_bar": "float", "dp_bar": "float", "c_feed_mg_l": "float",
                "c_permeat_mg_l": "float", "debit_ref_m3_h": "float", "pi_osm_bar": "float"},
        write=False,
        handler=_skill_eaux_membrane_normalisation,
        confiance=3,  # corrélations empiriques usuelles, non calées sur site
    ),
    Skill(
        nom="eaux_cip_protocole",
        description="Protocole de nettoyage en place (CIP) adapté au type de colmatage et au type "
                    "de membrane (RO/NF/UF/MF) : étapes ordonnées (rinçages, lavage alcalin NaOH/"
                    "EDTA/SDS, lavage acide citrique), produits et quantités, durées, consignes "
                    "sécurité, critère d'acceptation, et prévention entartrage (antiscalant, dose "
                    "mg/L) à partir de la qualité d'alimentation",
        params={"type_colmatage": "str", "type_membrane": "str", "volume_circuit_m3": "float",
                "debit_circulation_m3_h": "float", "ph_alim": "float", "temperature_alim_c": "float",
                "calcium_mg_l": "float", "tac_mg_l_caco3": "float", "tds_mg_l": "float",
                "sulfate_mg_l": "float", "barium_mg_l": "float", "strontium_mg_l": "float",
                "silice_mg_l": "float"},
        write=False,
        handler=_skill_eaux_cip_protocole,
        confiance=3,  # guides constructeurs indicatifs, à valider selon la fiche membrane
    ),
    Skill(
        nom="eaux_fouling_diagnostic",
        description="Diagnostic du type de colmatage : meilleur modèle de Hermia (complet/standard/"
                    "intermédiaire/gâteau) par R² max, réutilisant eaux_colmatage (eaux_phase3), "
                    "avec mécanisme, réversibilité, type de CIP suggéré et tendance de ΔP",
        params={"temps_min": "str", "flux_lmh": "str", "dp_bar": "str"},
        write=False,
        handler=_skill_eaux_fouling_diagnostic,
        confiance=3,  # ajustement linéaire de lois empiriques, non calé sur site
    ),
]

SKILLS_MEMBRANES_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_MEMBRANES}


def skills_membranes_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_MEMBRANES
    ]
