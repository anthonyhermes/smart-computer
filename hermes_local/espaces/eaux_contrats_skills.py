"""Skills du domaine « eaux_contrats » (chantier C40, lot 9x — GMAO & contrats).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS),
identique à hermes_local/espaces/materiaux_skills.py : elles seront enregistrées
dans le registre global à l'intégration (le câblage final cli.py + registre est
fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 1 : bilan fermé / tables / formules exactes sur données déclaratives complètes
  (inventaire, suivi d'OT, RPQS : ILP, rendement, taux de renouvellement) ;
- 2 : décision sur seuils contractuels déclarés (SLA : conformité + pénalités).

Les paramètres liste/objet sont passés en chaînes JSON (ex. ``ots_json``).
Toutes les données sont déclaratives (saisies GMAO, clauses du contrat signé,
bilan annuel du délégataire) — à valider contre les documents signés.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List, Optional

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_contrats as _contrats


def _skill_eaux_equipement_inventaire(equipements_json: str = "",
                                       date_reference: str = "") -> Dict[str, Any]:
    """Inventaire GMAO (liste JSON d'équipements) + stats et alertes de renouvellement."""
    return _contrats.inventaire_equipements_json(equipements_json,
                                                 date_reference=date_reference)


def _skill_eaux_ot_suivi(ots_json: str = "",
                         date_reference: str = "",
                         periode_h: float = 8760.0,
                         delai_intervention_max_h: Optional[float] = None,
                         delai_resolution_max_h: Optional[float] = None,
                         age_max_ot_ouvert_j: float = 30.0,
                         plan_json: str = "") -> Dict[str, Any]:
    """Suivi des ordres de travail (JSON) : stats, MTBF/MTTR, retards, échéancier préventif."""
    return _contrats.ot_suivi_json(ots_json,
                                   date_reference=date_reference,
                                   periode_h=periode_h,
                                   delai_intervention_max_h=delai_intervention_max_h,
                                   delai_resolution_max_h=delai_resolution_max_h,
                                   age_max_ot_ouvert_j=age_max_ot_ouvert_j,
                                   plan_json=plan_json)


def _skill_eaux_sla_indicateurs(contrat_json: str = "",
                                mesures_json: str = "") -> Dict[str, Any]:
    """SLA : conformité par indicateur (disponibilité, délais) et pénalités (EUR)."""
    return _contrats.sla_indicateurs_json(contrat_json, mesures_json)


def _skill_eaux_rpqs(donnees_json: str = "", annee: int = 2024) -> Dict[str, Any]:
    """RPQS annuel : ILP (m³/j/km), ILV, rendement, taux de renouvellement du réseau."""
    return _contrats.rpqs_json(donnees_json, annee=annee)


SKILLS_CONTRATS: List[Skill] = [
    Skill(
        nom="eaux_equipement_inventaire",
        description="Inventaire GMAO des équipements d'un site (liste JSON d'objets : id, type, "
                    "criticite A/B/C, en_service, date_mise_en_service...) avec statistiques par type "
                    "et criticité, âge moyen et alertes de renouvellement",
        params={"equipements_json": "str", "date_reference": "str"},
        write=False,
        handler=_skill_eaux_equipement_inventaire,
        confiance=1,  # bilan fermé sur données déclaratives complètes
    ),
    Skill(
        nom="eaux_ot_suivi",
        description="Suivi des ordres de travail (liste JSON conforme au schéma GMAO maintenance) : "
                    "statistiques par statut/type, taux de clôture, MTBF/MTTR/disponibilité des "
                    "correctifs (réutilise maintenance.mtbf_mttr), respect des délais, OT en retard "
                    "ou expirés, échéancier préventif (maintenance.plan_preventif)",
        params={"ots_json": "str", "date_reference": "str", "periode_h": "float",
                "delai_intervention_max_h": "float", "delai_resolution_max_h": "float",
                "age_max_ot_ouvert_j": "float", "plan_json": "str"},
        write=False,
        handler=_skill_eaux_ot_suivi,
        confiance=1,  # formules exactes sur OT déclarés
    ),
    Skill(
        nom="eaux_sla_indicateurs",
        description="SLA d'un contrat d'exploitation : conformité par indicateur (disponibilité %, "
                    "délais moyen d'intervention/résolution h, retards) et pénalités contractuelles "
                    "en EUR (par point de disponibilité sous la garantie, par retard, avec plafond)",
        params={"contrat_json": "str", "mesures_json": "str"},
        write=False,
        handler=_skill_eaux_sla_indicateurs,
        confiance=2,  # décision sur seuils contractuels déclarés (contrat signé requis)
    ),
    Skill(
        nom="eaux_rpqs",
        description="Indicateurs RPQS annuels d'un réseau d'eau potable (données JSON : volumes m³, "
                    "longueur km, linéaire renouvelé m) : ILP (m³/j/km), pertes (m³/j), ILV (%), "
                    "rendement (%), taux de renouvellement (%/an) et classes indicatives",
        params={"donnees_json": "str", "annee": "int"},
        write=False,
        handler=_skill_eaux_rpqs,
        confiance=1,  # bilan de conservation exact (volumes annuels déclarés)
    ),
]

SKILLS_CONTRATS_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_CONTRATS}


def skills_contrats_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_CONTRATS
    ]
