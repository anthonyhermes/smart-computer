"""Skills du chantier C41 (lot 9d) : reporting ESG / CSRD eau (ESRS E3).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 1 : bilan de conservation exact sur données déclarées (prélèvements/rejets)
- 2 : indicateurs transverses / ratios dépendant de la qualité des données
       déclarées (dénominateur production ou CA, trajectoire projetée)

Convention de nommage des paramètres : suffixes d'unités reconnus par
core.fiche.unite_reconnue (_m3, _pct) ou noms sans unité autorisés
(quantites, valeurs, format_sortie) — run_skill les valide à l'exécution.

Toutes les données sont déclarées par l'utilisateur (compteurs site, factures,
CA) — les calculs sont déterministes, 100 % locaux, stdlib uniquement.

Compatibilité : Python 3.12+
"""

import json
from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_esg as _esg
from hermes_local.espaces.eaux_esg import EauxESGError


def _skill_eaux_prelevements_bilan(eau_surface_m3: float = 0.0, eau_souterraine_m3: float = 0.0,
                                   eau_mer_m3: float = 0.0, eau_produite_m3: float = 0.0,
                                   reseau_tiers_m3: float = 0.0,
                                   rejet_eau_surface_m3: float = 0.0,
                                   rejet_eau_souterraine_m3: float = 0.0,
                                   rejet_eau_mer_m3: float = 0.0,
                                   rejet_reseau_tiers_m3: float = 0.0,
                                   recyclage_m3: float = 0.0,
                                   part_zone_stress_pct: float = 0.0) -> Dict[str, Any]:
    """Bilan annuel ESRS E3-5/E3-4 : prélèvements par source + rejets par destination (m3/an)."""
    prel = {"eau_surface": eau_surface_m3, "eau_souterraine": eau_souterraine_m3,
            "eau_mer": eau_mer_m3, "eau_produite": eau_produite_m3,
            "reseau_tiers": reseau_tiers_m3}
    rejets = {"eau_surface": rejet_eau_surface_m3, "eau_souterraine": rejet_eau_souterraine_m3,
              "eau_mer": rejet_eau_mer_m3, "reseau_tiers": rejet_reseau_tiers_m3}
    return _esg.prelevements_bilan(
        json.dumps(prel, ensure_ascii=False),
        rejets_json=json.dumps(rejets, ensure_ascii=False),
        recyclage_m3=recyclage_m3,
        part_zone_stress_pct=part_zone_stress_pct,
    )


def _skill_eaux_intensite_eau(prelevements_m3: float = 0.0, consommation_m3: float = -1.0,
                              quantites: float = 0.0, valeurs: str = "") -> Dict[str, Any]:
    """Intensité eau ESRS E3-4 : m3/unité produite (quantites) et m3/€ CA net.

    `valeurs` : JSON optionnel {"ca_net_eur": ...} pour le dénominateur financier.
    """
    extra: Dict[str, Any] = {}
    if valeurs and str(valeurs).strip():
        try:
            extra = json.loads(valeurs)
        except json.JSONDecodeError as e:
            raise EauxESGError(f"valeurs : JSON invalide ({e})") from e
        if not isinstance(extra, dict):
            raise EauxESGError("valeurs : objet JSON attendu, ex. {\"ca_net_eur\": 5000000}")
    ca = extra.get("ca_net_eur", 0.0)
    return _esg.intensite_eau(prelevements_m3=prelevements_m3,
                             consommation_m3=consommation_m3,
                             production_unites=quantites,
                             ca_net_eur=ca)


def _skill_eaux_esg_indicateurs(valeurs: str = "", format_sortie: str = "json") -> Dict[str, Any]:
    """Indicateurs consolidés ESRS E3 + export état de durabilité.

    `valeurs` : JSON {"prelevements": {source: m3}, "rejets": {destination: m3},
    "recyclage_m3": ..., "part_zone_stress_pct": ..., "production_unites": ...,
    "ca_net_eur": ..., "perimetre": "...", "annee_fiscale": "2024",
    "trajectoire": {"histo": {"2022": m3, ...}, "objectif_reduction_pct": 30,
    "annee_cible": 2030}}.
    `format_sortie` : json | markdown | html | aucun.
    """
    v: Dict[str, Any] = {}
    if valeurs and str(valeurs).strip():
        try:
            v = json.loads(valeurs)
        except json.JSONDecodeError as e:
            raise EauxESGError(f"valeurs : JSON invalide ({e})") from e
        if not isinstance(v, dict):
            raise EauxESGError("valeurs : objet JSON attendu (voir description du skill)")
    traj = v.get("trajectoire") or {}
    if not isinstance(traj, dict):
        raise EauxESGError("valeurs.trajectoire : objet JSON attendu")
    ind = _esg.indicateurs_esg(
        prelevements_json=json.dumps(v.get("prelevements", {}), ensure_ascii=False),
        rejets_json=json.dumps(v.get("rejets", {}), ensure_ascii=False),
        recyclage_m3=v.get("recyclage_m3", 0.0),
        part_zone_stress_pct=v.get("part_zone_stress_pct", 0.0),
        production_unites=v.get("production_unites", 0.0),
        ca_net_eur=v.get("ca_net_eur", 0.0),
        perimetre=str(v.get("perimetre", "")),
        annee_fiscale=str(v.get("annee_fiscale", "")),
        histo_json=json.dumps(traj.get("histo", {}), ensure_ascii=False) if traj else "",
        objectif_reduction_pct=traj.get("objectif_reduction_pct", -1.0) if traj else -1.0,
        annee_cible=traj.get("annee_cible", 2030) if traj else 2030,
    )
    fmt = str(format_sortie or "json").strip().lower()
    if fmt not in ("aucun", "none"):
        ind["export_etat_durabilite"] = _esg.export_etat_durabilite(
            json.dumps(ind, ensure_ascii=False), format_sortie=fmt)
    return ind


SKILLS_ESG: List[Skill] = [
    Skill(
        nom="eaux_prelevements_bilan",
        description="Bilan annuel des prélèvements d'eau par source ESRS E3-5 (eau de surface, "
                    "souterraine, de mer, produite, réseau tiers) et des rejets par destination, avec "
                    "consommation nette (E3-4 = prélèvements − rejets) et part recyclée — volumes en m3/an",
        params={"eau_surface_m3": "float", "eau_souterraine_m3": "float", "eau_mer_m3": "float",
                "eau_produite_m3": "float", "reseau_tiers_m3": "float",
                "rejet_eau_surface_m3": "float", "rejet_eau_souterraine_m3": "float",
                "rejet_eau_mer_m3": "float", "rejet_reseau_tiers_m3": "float",
                "recyclage_m3": "float", "part_zone_stress_pct": "float"},
        write=False,
        handler=_skill_eaux_prelevements_bilan,
        confiance=1,  # bilan de conservation exact sur données déclarées
    ),
    Skill(
        nom="eaux_intensite_eau",
        description="Intensité eau (ESRS E3-4) : m3 prélevés/consommés par unité produite (quantites) "
                    "et par € de chiffre d'affaires net (ca_net_eur, passé via le JSON 'valeurs')",
        params={"prelevements_m3": "float", "consommation_m3": "float",
                "quantites": "float", "valeurs": "str"},
        write=False,
        handler=_skill_eaux_intensite_eau,
        confiance=2,  # ratio exact mais dépend du dénominateur déclaré (production ou CA)
    ),
    Skill(
        nom="eaux_esg_indicateurs",
        description="Indicateurs consolidés ESRS E3 (E3-4 consommation/intensité, E3-5 "
                    "prélèvements/rejets, E3-3 trajectoire) depuis un JSON 'valeurs' {prelevements, "
                    "rejets, recyclage_m3, part_zone_stress_pct, production_unites, ca_net_eur, "
                    "perimetre, annee_fiscale, trajectoire{histo, objectif_reduction_pct, annee_cible}}, "
                    "avec export de l'état de durabilité (format_sortie : json|markdown|html|aucun)",
        params={"valeurs": "str", "format_sortie": "str"},
        write=False,
        handler=_skill_eaux_esg_indicateurs,
        confiance=2,  # agrégation transverse de données déclarées
    ),
]

SKILLS_ESG_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_ESG}


def skills_esg_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_ESG
    ]
