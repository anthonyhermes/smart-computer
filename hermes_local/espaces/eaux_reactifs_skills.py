"""Skills du domaine « réactifs & stocks des eaux » (chantier C32, lot 9x).

Définitions de skills au format inspiré de espaces/skills.py (BUILTIN_SKILLS) :
elles seront enregistrées dans le registre global à l'intégration (le câblage
final cli.py + registre est fait par le parent).

Niveaux de confiance (voir core.fiche.NIVEAUX_CONFIANCE) :
- 1 : table embarquée (référentiel FDS produits)
- 2 : règle de gestion / bilan déterministe basée sur des paramètres amont
      (doses issues du jar-test, prix indicatifs fournisseurs) à valider

Toutes les données sont indicatives — valider avec les fournisseurs et les FDS
officielles (règlement CLP).

Compatibilité : Python 3.12+
"""

from typing import Any, Dict, List

from hermes_local.espaces.skill_base import Skill
from hermes_local.espaces import eaux_reactifs as _reactifs


def _skill_eaux_stock_prevision(debit_m3_j: float = 1000.0, doses_mg_l: str = "FeCl3=30,NaOCl=5",
                                 horizon_j: float = 30.0, stock_actuel_kg: str = "") -> Dict[str, Any]:
    """Prévision de conso (kg/j, kg/horizon) depuis débit + doses, autonomie du stock."""
    stocks = _reactifs.parse_paires(stock_actuel_kg) if stock_actuel_kg else None
    return _reactifs.prevision_conso(debit_m3_j, _reactifs.parse_paires(doses_mg_l),
                                     horizon_j=horizon_j, stock_actuel_kg=stocks)


def _skill_eaux_seuil_reappro(consos_kg_j: str = "FeCl3=30", delai_livraison_j: float = 7.0,
                               securite_j: float = 7.0, couverture_j: float = 90.0,
                               stock_actuel_kg: str = "") -> Dict[str, Any]:
    """Seuils de réappro, stock mini, commande à déclencher, quantité à commander."""
    stocks = _reactifs.parse_paires(stock_actuel_kg) if stock_actuel_kg else None
    return _reactifs.seuil_reappro(_reactifs.parse_paires(consos_kg_j),
                                   delai_livraison_j=delai_livraison_j, securite_j=securite_j,
                                   couverture_j=couverture_j, stock_actuel_kg=stocks)


def _skill_eaux_cout_reactifs(debit_m3_j: float = 1000.0, doses_mg_l: str = "FeCl3=30,NaOCl=5",
                              polluant: str = "DCO", c_in_mg_l: float = 450.0, c_out_mg_l: float = 50.0,
                              prix_eur_kg: str = "") -> Dict[str, Any]:
    """Coût réactifs en EUR/j, EUR/m3 traité et EUR/kg de polluant éliminé."""
    prix = _reactifs.parse_paires(prix_eur_kg) if prix_eur_kg else None
    return _reactifs.cout_reactifs(debit_m3_j, _reactifs.parse_paires(doses_mg_l),
                                   polluant=polluant, c_in_mg_l=c_in_mg_l, c_out_mg_l=c_out_mg_l,
                                   prix_eur_kg=prix)


def _skill_eaux_fds(produit: str = "") -> Dict[str, Any]:
    """Fiche de sécurité embarquée d'un réactif (produit vide = tout le référentiel)."""
    return _reactifs.fiche_fds(produit)


SKILLS_REACTIFS: List[Skill] = [
    Skill(
        nom="eaux_stock_prevision",
        description="Prévision de consommation de réactifs (kg/j et kg/horizon, matière active incluse) "
                    "depuis un débit (m3/j) et des doses (mg/L, ex 'FeCl3=30,NaOCl=5'), avec autonomie "
                    "du stock actuel (kg) et alerte de rupture avant l'horizon",
        params={"debit_m3_j": "float", "doses_mg_l": "str", "horizon_j": "float", "stock_actuel_kg": "str"},
        write=False,
        handler=_skill_eaux_stock_prevision,
        confiance=2,  # bilan massique exact depuis des doses amont (jar-test) à valider
    ),
    Skill(
        nom="eaux_seuil_reappro",
        description="Seuils de réapprovisionnement et stock mini (kg) par réactif à partir des "
                    "consommations (kg/j, ex 'FeCl3=30'), du délai fournisseur et d'une marge de "
                    "sécurité ; commande à déclencher, quantité à commander arrondie au conditionnement, "
                    "suggestion d'achat groupé si plusieurs réactifs sont sous le seuil",
        params={"consos_kg_j": "str", "delai_livraison_j": "float", "securite_j": "float",
                "couverture_j": "float", "stock_actuel_kg": "str"},
        write=False,
        handler=_skill_eaux_seuil_reappro,
        confiance=2,  # règle de gestion déterministe, paramètres logistiques à caler sur le contrat fournisseur
    ),
    Skill(
        nom="eaux_cout_reactifs",
        description="Coût des réactifs en EUR/j, EUR/m3 traité et EUR/kg de polluant éliminé "
                    "(charge éliminée kg/j depuis concentrations entrée/sortie en mg/L), détail par "
                    "réactif avec part en % ; prix embarqués indicatifs, surchargeables (ex 'FeCl3=0.35')",
        params={"debit_m3_j": "float", "doses_mg_l": "str", "polluant": "str",
                "c_in_mg_l": "float", "c_out_mg_l": "float", "prix_eur_kg": "str"},
        write=False,
        handler=_skill_eaux_cout_reactifs,
        confiance=2,  # conso x prix ; prix indicatifs marchés publics à valider fournisseurs
    ),
    Skill(
        nom="eaux_fds",
        description="Fiche de sécurité (FDS) embarquée d'un réactif de traitement des eaux "
                    "(FeCl3, NaOCl/javel, chaux Ca(OH)2, polymère, charbon actif CAP) : CAS, pictogrammes, "
                    "mentions de danger H, conseils de prudence P, EPI, stockage, incompatibilités ; "
                    "produit vide = tout le référentiel. FDS indicatives CLP — la FDS fournisseur fait foi",
        params={"produit": "str"},
        write=False,
        handler=_skill_eaux_fds,
        confiance=1,  # table embarquée (référentiel FDS type CLP)
    ),
]

SKILLS_REACTIFS_PAR_NOM: Dict[str, Skill] = {s.nom: s for s in SKILLS_REACTIFS}


def skills_reactifs_dicts() -> List[Dict[str, Any]]:
    """Export des définitions (id, description, params, write, confiance, fonction cible)."""
    return [
        {**s.to_dict(), "fonction": s.handler.__name__ if s.handler else None}
        for s in SKILLS_REACTIFS
    ]
