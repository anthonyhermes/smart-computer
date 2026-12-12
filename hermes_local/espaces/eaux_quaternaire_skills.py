"""Skills du chantier C37 — micropolluants & traitement quaternaire DERU 2 (lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent — ce fichier ne touche à rien
d'autre).

Skills :
- eaux_quaternaire_rendement : rendement moyen sur les 12 substances cibles
  DERU 2 (annexe I, partie B, tableau 3) et conformité au seuil de 80 % ;
- eaux_ozonation_dim       : pré-dimensionnement d'une ozonation quaternaire
  (production O3, énergie, contacteur, générateurs N+1, CAPEX/OPEX) ;
- eaux_cap_quaternaire    : charbon actif quaternaire (CAP poudre ou filtres
  GAC) — complète `eaux_gac` en important `eaux.gac_freundlich` sans modifier
  eaux.py ;
- eaux_deru2_echeancier    : échéancier réglementaire directive (UE) 2024/3019
  art. 8 (STEP >= 150 000 EH : 2033/2039/2045 ; >= 10 000 EH en zone listée :
  2033/2036/2039/2045 ; REUT art. 8 §8 ; liste des zones 31/12/2030).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) : 3 partout —
dimensionnement préliminaire déterministe / abaques réglementaires embarqués,
non calé sur site (essais pilotes et suivi analytique requis).

Les handlers renvoient des dicts JSON-sérialisables avec unités et sources.
Les noms de paramètres respectent la règle des suffixes d'unités
(core.fiche.unite_reconnue) pour être acceptés par run_skill à l'intégration.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_quaternaire as _q


def _skill_eaux_quaternaire_rendement(debit_m3_j: float = 0.0, concentrations: str = "",
                                      seuil_pct: float = 80.0) -> Dict[str, Any]:
    """Rendement quaternaire DERU 2 : moyenne des taux des 12 substances cibles (µg/L ou kg/j)."""
    return _q.rendement_quaternaire(debit_m3_j=debit_m3_j, concentrations=concentrations,
                                     seuil_pct=seuil_pct)


def _skill_eaux_ozonation_dim(debit_m3_j: float = 10000.0, dose_o3_g_m3: float = 8.0,
                              conso_kwh_m3: float = 0.10, temps_contact_min: float = 15.0,
                              prod_unitaire_kg_h: float = 10.0, capex_eur_m3_j: float = 50.0,
                              opex_eur_m3: float = 0.08) -> Dict[str, Any]:
    """Pré-dimensionnement ozonation quaternaire : production O3 (kg/j), kWh, volume contacteur, CAPEX/OPEX."""
    return _q.ozonation_dim(debit_m3_j=debit_m3_j, dose_o3_g_m3=dose_o3_g_m3,
                            conso_kwh_m3=conso_kwh_m3, temps_contact_min=temps_contact_min,
                            prod_unitaire_kg_h=prod_unitaire_kg_h, capex_eur_m3_j=capex_eur_m3_j,
                            opex_eur_m3=opex_eur_m3)


def _skill_eaux_cap_quaternaire(debit_m3_j: float = 10000.0, traitement: str = "pac",
                                dose_cap_mg_l: float = 20.0, prix_reactif_eur_kg: float = 2.0,
                                c0: float = 0.4, ce: float = 0.05, k: float = 5.0, n: float = 2.5,
                                ebct_min: float = 15.0, hauteur_lit_m: float = 2.0,
                                surface_filtre_m2: float = 50.0, cout_filtre_eur_m2: float = 800.0,
                                duree_vie_j: float = 365.0) -> Dict[str, Any]:
    """Charbon actif quaternaire : CAP poudre (dose mg/L, conso kg/j, coût) ou filtres GAC (via eaux_gac)."""
    return _q.cap_quaternaire(debit_m3_j=debit_m3_j, traitement=traitement,
                              dose_cap_mg_l=dose_cap_mg_l, prix_reactif_eur_kg=prix_reactif_eur_kg,
                              c0=c0, ce=ce, k=k, n=n, ebct_min=ebct_min, hauteur_lit_m=hauteur_lit_m,
                              surface_filtre_m2=surface_filtre_m2, cout_filtre_eur_m2=cout_filtre_eur_m2,
                              duree_vie_j=duree_vie_j)


def _skill_eaux_deru2_echeancier(debit_m3_j: float = 0.0, dco_entree_mg_l: float = 0.0,
                                 cas_usage: str = "standard", quantites: str = "") -> Dict[str, Any]:
    """Échéancier DERU 2 art. 8 pour une STEP/agglomération (charge EH, zone à risque, REUT)."""
    return _q.deru2_echeancier(debit_m3_j=debit_m3_j, dco_entree_mg_l=dco_entree_mg_l,
                               cas_usage=cas_usage, quantites=quantites)


SKILLS_QUATERNAIRE: List[Skill] = [
    Skill(
        nom="eaux_quaternaire_rendement",
        description="Rendement d'un traitement quaternaire selon la DERU 2 (directive (UE) 2024/3019, "
                    "annexe I partie B tableau 3) : taux de réduction par substance et moyenne sur les "
                    "12 substances cibles (µg/L ou kg/j), conformité au seuil réglementaire de 80 %",
        params={"debit_m3_j": "float", "concentrations": "str", "seuil_pct": "float"},
        write=False,
        handler=_skill_eaux_quaternaire_rendement,
        confiance=3,  # calcul déterministe réglementaire, non calé sur site (données analytiques à fournir)
    ),
    Skill(
        nom="eaux_ozonation_dim",
        description="Pré-dimensionnement d'une ozonation quaternaire (DERU 2) : production d'ozone "
                    "(kg/j), consommation électrique (kWh/j, kWh/m3), volume du contacteur, nombre de "
                    "générateurs (redondance N+1), CAPEX (EUR) et OPEX (EUR/m3) indicatifs",
        params={"debit_m3_j": "float", "dose_o3_g_m3": "float", "conso_kwh_m3": "float",
                "temps_contact_min": "float", "prod_unitaire_kg_h": "float",
                "capex_eur_m3_j": "float", "opex_eur_m3": "float"},
        write=False,
        handler=_skill_eaux_ozonation_dim,
        confiance=3,  # dimensionnement préliminaire (abaques/corrélations, non calé sur site)
    ),
    Skill(
        nom="eaux_cap_quaternaire",
        description="Charbon actif en quaternaire (DERU 2) : CAP en poudre (dose mg/L, conso kg/j, "
                    "coût EUR/m3) ou filtres GAC (masse/volume charbon via l'isotherme de Freundlich "
                    "d'eaux_gac, EBCT, nombre de filtres, renouvellement, CAPEX) — complète eaux_gac",
        params={"debit_m3_j": "float", "traitement": "str", "dose_cap_mg_l": "float",
                "prix_reactif_eur_kg": "float", "c0": "float", "ce": "float", "k": "float",
                "n": "float", "ebct_min": "float", "hauteur_lit_m": "float",
                "surface_filtre_m2": "float", "cout_filtre_eur_m2": "float", "duree_vie_j": "float"},
        write=False,
        handler=_skill_eaux_cap_quaternaire,
        confiance=3,  # dimensionnement préliminaire (isotherme + abaques, non calé sur site)
    ),
    Skill(
        nom="eaux_deru2_echeancier",
        description="Échéancier réglementaire DERU 2 (directive (UE) 2024/3019, art. 8) pour une "
                    "STEP/agglomération : STEP >= 150 000 EH (paliers 20 % 2033, 60 % 2039, 100 % 2045), "
                    ">= 10 000 EH en zone à risque listée (10 % 2033, 30 % 2036, 60 % 2039, 100 % 2045), "
                    "REUT (art. 8 §8), prochaine échéance à la date du jour",
        params={"debit_m3_j": "float", "dco_entree_mg_l": "float", "cas_usage": "str", "quantites": "str"},
        write=False,
        handler=_skill_eaux_deru2_echeancier,
        confiance=3,  # table réglementaire embarquée + interprétation (liste des zones, arrondis)
    ),
]

SKILLS_QUATERNAIRE_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_QUATERNAIRE}


def skills_quaternaire_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_QUATERNAIRE
    ]
