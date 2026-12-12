"""Skills du chantier C27 — Autosurveillance réglementaire STEP & télédéclaration SANDRE/DERU (lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent, comme pour les lots 9 précédents).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 1 : bilans de conservation exacts (bilan 24 h pondéré au débit, conformité
  concentrations/rendements vs limites) ;
- 2 : tableaux réglementaires embarqués indicatifs (fréquences d'autosurveillance,
  seuils RSDE, échéances DERU 2) et assemblage déclaratif du rapport annuel.

Réutilise les briques amont sans les modifier : ``eaux_ingerer_labo`` (parsing CSV
Sandre, eaux_ingestion) et ``eaux_conforme`` (évaluation réglementaire, eaux_metier).

> ⚠️ Seuils/fréquences embarqués indicatifs : l'arrêté préfectoral du site et le
> référentiel Sandre prévalent. Les skills produisent des fiches traçables, pas des
> validations réglementaires.

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_reglementaire as _reg


def _skill_eaux_bilan_24h(valeurs: str = "", chemin_fichier: str = "", debut: str = "",
                          id_site: str = "", point_mesure: str = "rejet",
                          limite_dco_mg_l: float = 0.0, limite_dbo5_mg_l: float = 0.0,
                          limite_mes_mg_l: float = 0.0,
                          dco_in_mg_l: float = 0.0, dbo5_in_mg_l: float = 0.0,
                          mes_in_mg_l: float = 0.0, rendement_min_pct: float = 0.0) -> Dict[str, Any]:
    """Bilan 24 h (arrêté 21/07/2015 modifié) : mesures horaires JSON ou CSV Sandre."""
    return _reg.bilan_24h(valeurs=valeurs, chemin_fichier=chemin_fichier, debut=debut,
                          id_site=id_site, point_mesure=point_mesure,
                          limite_dco_mg_l=limite_dco_mg_l, limite_dbo5_mg_l=limite_dbo5_mg_l,
                          limite_mes_mg_l=limite_mes_mg_l,
                          dco_in_mg_l=dco_in_mg_l, dbo5_in_mg_l=dbo5_in_mg_l, mes_in_mg_l=mes_in_mg_l,
                          rendement_min_pct=rendement_min_pct)


def _skill_eaux_rsde(valeurs: str = "", chemin_fichier: str = "", debit_m3_j: float = 0.0,
                     id_site: str = "", point_mesure: str = "rejet") -> Dict[str, Any]:
    """RSDE (arrêté 31/01/2008 révisé) : substances dangereuses du rejet, flux et seuils."""
    return _reg.rsde(valeurs=valeurs, chemin_fichier=chemin_fichier, debit_m3_j=debit_m3_j,
                     id_site=id_site, point_mesure=point_mesure)


def _skill_eaux_calendrier_autosurveillance(charge_dbo5_kg_j: float = 0.0, debit_m3_j: float = 0.0,
                                            valeurs: str = "", id_site: str = "",
                                            point_mesure: str = "rejet") -> Dict[str, Any]:
    """Calendrier d'autosurveillance (arrêté 21/07/2015 modifié, annexe II)."""
    return _reg.calendrier_autosurveillance(charge_dbo5_kg_j=charge_dbo5_kg_j,
                                            debit_m3_j=debit_m3_j, valeurs=valeurs,
                                            id_site=id_site, point_mesure=point_mesure)


def _skill_eaux_rapport_annuel(valeurs: str = "", id_site: str = "",
                               point_mesure: str = "rejet") -> Dict[str, Any]:
    """Rapport annuel du délégataire (RAD assainissement) assemblé localement."""
    return _reg.rapport_annuel(valeurs=valeurs, id_site=id_site, point_mesure=point_mesure)


def _skill_eaux_conformite_deru(charge_dbo5_kg_j: float = 0.0, debit_m3_j: float = 0.0,
                                valeurs: str = "", id_site: str = "",
                                point_mesure: str = "rejet") -> Dict[str, Any]:
    """Conformité DERU (directive 91/271/CEE reprise par (UE) 2024/3019) + obligations DERU 2."""
    return _reg.conformite_deru(charge_dbo5_kg_j=charge_dbo5_kg_j, debit_m3_j=debit_m3_j,
                                valeurs=valeurs, id_site=id_site, point_mesure=point_mesure)


SKILLS_REGLEMENTAIRE: List[Skill] = [
    Skill(
        nom="eaux_bilan_24h",
        description="Bilan 24 h d'une STEP (arrêté 21/07/2015 modifié) à partir de mesures "
                    "horaires + débits (JSON 'valeurs' ou CSV Sandre 'chemin_fichier') : volume, "
                    "débit moyen, concentrations moyennes pondérées au débit, flux kg/j, et conformité "
                    "vs limites/rendements (déléguée au skill eaux_conforme)",
        params={"valeurs": "str", "chemin_fichier": "str", "debut": "str", "id_site": "str",
                "point_mesure": "str", "limite_dco_mg_l": "float", "limite_dbo5_mg_l": "float",
                "limite_mes_mg_l": "float", "dco_in_mg_l": "float", "dbo5_in_mg_l": "float",
                "mes_in_mg_l": "float", "rendement_min_pct": "float"},
        write=False,
        handler=_skill_eaux_bilan_24h,
        confiance=1,  # bilan de conservation exact (pondération au débit)
    ),
    Skill(
        nom="eaux_rsde",
        description="Recherche de substances dangereuses dans le rejet (RSDE, arrêté 31/01/2008 "
                    "révisé + note technique 12/08/2016) : substances quantifiées/non (< LQ), flux "
                    "g/j et kg/an, comparaison aux seuils de déclaration GEREP et 5 x NQE-CMA, liste "
                    "des substances retenues en surveillance pérenne",
        params={"valeurs": "str", "chemin_fichier": "str", "debit_m3_j": "float",
                "id_site": "str", "point_mesure": "str"},
        write=False,
        handler=_skill_eaux_rsde,
        confiance=2,  # flux déterministes mais seuils/NQE embarqués indicatifs
    ),
    Skill(
        nom="eaux_calendrier_autosurveillance",
        description="Calendrier d'autosurveillance réglementaire (arrêté 21/07/2015 modifié, "
                    "annexe II) : classe de capacité (charge DBO5 kg/j), type de prélèvement "
                    "(bilan 24 h vs mesure ponctuelle), fréquences/an par polluant, dates suggérées, "
                    "débit continu requis, RSDE si >= 10 000 EH",
        params={"charge_dbo5_kg_j": "float", "debit_m3_j": "float", "valeurs": "str",
                "id_site": "str", "point_mesure": "str"},
        write=False,
        handler=_skill_eaux_calendrier_autosurveillance,
        confiance=2,  # table réglementaire embarquée indicative
    ),
    Skill(
        nom="eaux_rapport_annuel",
        description="Rapport annuel du délégataire (RAD assainissement) assemblé localement : "
                    "bilans réalisés vs requis, taux de conformité des rejets (via eaux_conforme), "
                    "rendements et flux annuels moyens, RSDE, boues, incidents, travaux",
        params={"valeurs": "str", "id_site": "str", "point_mesure": "str"},
        write=False,
        handler=_skill_eaux_rapport_annuel,
        confiance=2,  # assemblage déterministe de données fournies + calendrier indicatif
    ),
    Skill(
        nom="eaux_conformite_deru",
        description="Conformité DERU (directive 91/271/CEE reprise par directive (UE) 2024/3019) : "
                    "annexe I (concentration OU rendement, via eaux_conforme), nutriments en zone "
                    "sensible, obligations DERU 2 (quaternaire art. 8 : rendement >= 80 % sur >= 6 "
                    "des 12 substances indicatrices ; neutralité énergétique art. 11 d'ici 2045)",
        params={"charge_dbo5_kg_j": "float", "debit_m3_j": "float", "valeurs": "str",
                "id_site": "str", "point_mesure": "str"},
        write=False,
        handler=_skill_eaux_conformite_deru,
        confiance=1,  # conformité = comparaison exacte vs limites ; échéances DERU 2 indicatives tracées
    ),
]

SKILLS_REGLEMENTAIRE_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_REGLEMENTAIRE}


def skills_reglementaire_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (nom, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_REGLEMENTAIRE
    ]
