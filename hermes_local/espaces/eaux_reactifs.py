"""
Gestion des réactifs & stocks de traitement des eaux (chantier C32, lot 9x).

Quatre briques 100 % déterministes, chaînées aux bilans amont (`eaux_bilan`,
`eaux_dose`, `eaux_coagulation`, jar-test) :

- ``prevision_conso``   : consommation de réactifs (kg/j, kg/horizon) depuis un
                          débit (m3/j) et des doses (mg/L), autonomie du stock ;
- ``seuil_reappro``     : seuils de réapprovisionnement et stock mini à partir
                          des consommations, du délai fournisseur et d'une marge
                          de sécurité, quantité à commander (arrondie au
                          conditionnement), suggestion d'achat groupé ;
- ``cout_reactifs``     : coût des réactifs en EUR/j, EUR/m3 traité et
                          EUR/kg de polluant éliminé ;
- ``fiche_fds``         : référentiel FDS embarqué (FeCl3, NaOCl, chaux hydratée,
                          polymères, charbon actif en poudre).

Stdlib uniquement, aucun appel LLM, aucun import lourd (les masses molaires sont
embarquées ; pas de dépendance ChemPy ici).

> ⚠️ Données INDICATIVES : prix d'achat et fiches de sécurité embarquées à
> valider systématiquement avec les fournisseurs et les FDS officielles
> (règlement (CE) n° 1272/2008 « CLP »). Les doses (mg/L) viennent du jar-test /
> des skills amont — ce module fait le bilan massique, pas le dimensionnement.

Compatibilité : Python 3.12+
"""

from __future__ import annotations

import math
import unicodedata
from typing import Any, Dict, List, Optional


class ReactifsError(Exception):
    """Erreur du domaine réactifs (produit inconnu, paramètres invalides...)."""


# ---------------------------------------------------------------------------
# Référentiel produits embarqué (source + révision obligatoires, ADR-0011)
# ---------------------------------------------------------------------------
# Champs par réactif :
#   nom, forme, teneur_pct (matière active du produit commercial, % m/m),
#   densite_kg_l (liquides), masse_molaire_g_mol (matière active),
#   fonction, prix_eur_kg (produit commercial, INDICATIF), conditionnements_kg,
#   stockage, fds {cas, pictogrammes, mentions_danger, conseils_prudence,
#   epi, incompatibilites}, source.

SOURCE_FDS = ("FDS type selon règlement (CE) n° 1272/2008 (CLP) — données indicatives, "
              "remplacer par la FDS officielle du fournisseur avant toute utilisation")
SOURCE_PRIX = ("prix indicatifs constatés sur marchés publics de réactifs de traitement "
               "des eaux (2024) — à valider avec le fournisseur / le marché en cours")

REACTIFS: Dict[str, Dict[str, Any]] = {
    "FeCl3": {
        "nom": "Chlorure ferrique (solution aqueuse)",
        "forme": "liquide",
        "teneur_pct": 40.0,  # solution commerciale ~40 % m/m FeCl3
        "densite_kg_l": 1.42,
        "masse_molaire_g_mol": 162.2,  # FeCl3 anhydre
        "fonction": "coagulant (précipitation des phosphates, sulfures, MES)",
        "prix_eur_kg": 0.30,  # EUR/kg de solution commerciale à 40 %
        "conditionnements_kg": [1420.0, 200.0, 30.0],  # IBC 1000 L, fût 200 L, bidon 30 L (vrac citerne hors liste)
        "stockage": "bac PE/PEHD, polyester ou inox 316L, local ventilé, hors gel, bac de rétention",
        "fds": {
            "cas": "7705-08-0",
            "pictogrammes": ["GHS05 (corrosif)"],
            "mentions_danger": [
                "H290 : peut être corrosif pour les métaux",
                "H302 : nocif en cas d'ingestion",
                "H314 : provoque de graves brûlures de la peau et de graves lésions des yeux",
                "H335 : peut irriter les voies respiratoires",
            ],
            "conseils_prudence": [
                "P280 : porter des gants de protection / des vêtements de protection / un équipement de protection des yeux et du visage",
                "P305+P351+P338 : EN CAS DE CONTACT AVEC LES YEUX, rincer avec précaution à l'eau pendant plusieurs minutes, retirer les lentilles si possible, continuer le rinçage",
                "P310 : appeler immédiatement un CENTRE ANTIPOISON ou un médecin",
                "P501 : éliminer le contenu/récipient conformément à la réglementation locale",
            ],
            "epi": "gants nitrile ou néoprène, lunettes de protection + écran facial, bottes, combinaison de protection",
            "incompatibilites": ["bases fortes (réaction exothermique)", "métaux réactifs (aluminium, zinc)",
                                 "réducteurs forts"],
        },
        "source": SOURCE_FDS + " ; " + SOURCE_PRIX,
    },
    "NaOCl": {
        "nom": "Hypochlorite de sodium (eau de Javel industrielle)",
        "forme": "liquide",
        "teneur_pct": 13.0,  # ~13 % m/m de chlore actif
        "densite_kg_l": 1.16,
        "masse_molaire_g_mol": 74.44,  # NaOCl
        "fonction": "désinfection / oxydation (biocide, casse de la demande en chlore)",
        "prix_eur_kg": 0.20,
        "conditionnements_kg": [1160.0, 200.0, 30.0],  # IBC 1000 L, fût 200 L, bidon
        "stockage": "bac PEHD, local frais (< 25-30 °C), à l'abri de la lumière et de la chaleur, bac de rétention, JAMAIS à proximité d'acides",
        "fds": {
            "cas": "7681-52-9",
            "pictogrammes": ["GHS05 (corrosif)", "GHS07 (irritant)", "GHS09 (danger pour l'environnement)"],
            "mentions_danger": [
                "H290 : peut être corrosif pour les métaux",
                "H302 : nocif en cas d'ingestion",
                "H314 : provoque de graves brûlures de la peau et de graves lésions des yeux",
                "H335 : peut irriter les voies respiratoires",
                "H400/H410 : très toxique pour les organismes aquatiques, entraîne des effets néfastes à long terme",
                "EUH031 : au contact d'un acide, dégage un gaz toxique (chlore Cl2)",
            ],
            "conseils_prudence": [
                "P273 : éviter le rejet dans l'environnement",
                "P280 : porter des gants de protection / un équipement de protection des yeux et du visage",
                "P305+P351+P338 : EN CAS DE CONTACT AVEC LES YEUX, rincer avec précaution à l'eau, retirer les lentilles si possible",
                "P310 : appeler immédiatement un CENTRE ANTIPOISON ou un médecin",
                "P501 : éliminer conformément à la réglementation locale",
            ],
            "epi": "gants nitrile, lunettes + écran facial, bottes, combinaison ; ne jamais mélanger avec un acide",
            "incompatibilites": ["acides (dégagement de dichlore Cl2, gaz toxique)",
                                 "ammoniac et dérivés (chloramines)", "réducteurs"],
        },
        "source": SOURCE_FDS + " ; " + SOURCE_PRIX,
    },
    "Ca(OH)2": {
        "nom": "Chaux hydratée (hydroxyde de calcium)",
        "forme": "poudre",
        "teneur_pct": 92.0,  # chaux hydratée commerciale ~90-95 % Ca(OH)2
        "densite_kg_l": None,
        "masse_molaire_g_mol": 74.09,  # Ca(OH)2
        "fonction": "neutralisation / alcalinisation / précipitation (phosphates, métaux)",
        "prix_eur_kg": 0.20,
        "conditionnements_kg": [1000.0, 500.0, 25.0],  # bigbag 1000/500 kg, sac 25 kg, vrac silo hors liste
        "stockage": "silo ou bigbag au sec, à l'abri de l'humidité (prise en masse), local ventilé avec aspiration des poussières",
        "fds": {
            "cas": "1305-62-0",
            "pictogrammes": ["GHS05 (corrosif)", "GHS07 (irritant)"],
            "mentions_danger": [
                "H315 : provoque une irritation cutanée",
                "H318 : provoque de graves lésions des yeux",
                "H335 : peut irriter les voies respiratoires",
            ],
            "conseils_prudence": [
                "P261 : éviter de respirer les poussières",
                "P280 : porter des gants / un équipement de protection des yeux et du visage",
                "P305+P351+P338 : EN CAS DE CONTACT AVEC LES YEUX, rincer avec précaution à l'eau",
                "P310 : appeler un CENTRE ANTIPOISON ou un médecin en cas de malaise",
                "P501 : éliminer conformément à la réglementation locale",
            ],
            "epi": "gants, lunettes anti-poussière, masque FFP2/FFP3 contre les poussières, combinaison",
            "incompatibilites": ["acides (réaction exothermique)", "sels d'ammonium (dégagement d'ammoniac)"],
        },
        "source": SOURCE_FDS + " ; " + SOURCE_PRIX,
    },
    "Polymere": {
        "nom": "Polymère floculant organique (polyacrylamide)",
        "forme": "poudre ou émulsion",
        "teneur_pct": 100.0,
        "densite_kg_l": None,
        "masse_molaire_g_mol": 71.08,  # monomère acrylamide C3H5NO (indicatif, chaîne polymère)
        "fonction": "floculation (agrégation des flocs en coagulation-floculation)",
        "prix_eur_kg": 3.00,
        "conditionnements_kg": [500.0, 25.0],  # bigbag 500 kg, sac 25 kg
        "stockage": "au sec, à l'abri de l'humidité et du gel (émulsions), local ventilé ; ne pas inhaler les poussières",
        "fds": {
            "cas": "9003-05-8 (polyacrylamide) ; monomère résiduel acrylamide 79-06-1",
            "pictogrammes": ["GHS07 (irritant)", "GHS08 (danger pour la santé, monomère résiduel acrylamide)"],
            "mentions_danger": [
                "H302+H332 : nocif en cas d'ingestion / d'inhalation (monomère résiduel)",
                "H317 : peut provoquer une allergie cutanée (acrylamide résiduel)",
                "H350 : peut provoquer le cancer (acrylamide résiduel)",
                "H360 : peut nuire à la fertilité ou au fœtus (acrylamide résiduel)",
                "H319 : provoque une sévère irritation des yeux",
            ],
            "conseils_prudence": [
                "P261 : éviter de respirer les poussières/fumées",
                "P280 : porter des gants / un équipement de protection des yeux",
                "P308+P313 : EN CAS d'exposition prouvée ou suspectée, consulter un médecin",
                "P501 : éliminer conformément à la réglementation locale",
            ],
            "epi": "gants, lunettes, masque FFP2/FFP3 anti-poussières, combinaison ; se référer impérativement à la FDS du fournisseur (teneur en monomère résiduel)",
            "incompatibilites": ["oxydants forts"],
        },
        "source": SOURCE_FDS + " ; " + SOURCE_PRIX,
    },
    "CAP": {
        "nom": "Charbon actif en poudre (CAP)",
        "forme": "poudre",
        "teneur_pct": 100.0,
        "densite_kg_l": None,
        "masse_molaire_g_mol": 12.01,  # carbone C (indicatif)
        "fonction": "adsorption des micropolluants (traitement quaternaire, affinage)",
        "prix_eur_kg": 2.00,
        "conditionnements_kg": [500.0, 25.0, 20.0],  # bigbag 500 kg, sac 25 kg, sac 20 kg, vrac silo hors liste
        "stockage": "au sec, silo ventilé avec mise à la terre (poussières combustibles), à l'écart des oxydants forts (risque d'auto-inflammation)",
        "fds": {
            "cas": "7440-44-0",
            "pictogrammes": [],  # carbone non classé CLP ; poussières combustibles à surveiller
            "mentions_danger": [
                "aucune mention H harmonisée (substance non classée CLP)",
                "risque spécifique : poussières combustibles — éviter toute dispersion et toute source d'inflammation",
            ],
            "conseils_prudence": [
                "P261 : éviter de respirer les poussières",
                "P280 : porter des gants / un équipement de protection des yeux",
                "P403 : stocker dans un endroit bien ventilé",
                "P501 : éliminer conformément à la réglementation locale (régénération ou filière agréée)",
            ],
            "epi": "masque FFP3 anti-poussières, gants, lunettes de protection, combinaison",
            "incompatibilites": ["oxydants forts (permanganate, peroxyde concentré, ozone en forte dose)"],
        },
        "source": SOURCE_FDS + " ; " + SOURCE_PRIX,
    },
}

ALIAS_REACTIFS: Dict[str, str] = {
    "fecl3": "FeCl3", "chlorure_ferrique": "FeCl3", "ferrique": "FeCl3",
    "chlorure_de_fer": "FeCl3", "fecl_3": "FeCl3",
    "naocl": "NaOCl", "javel": "NaOCl", "hypochlorite": "NaOCl",
    "hypochlorite_de_sodium": "NaOCl", "eau_de_javel": "NaOCl", "javel_industrielle": "NaOCl",
    "ca(oh)2": "Ca(OH)2", "ca_oh_2": "Ca(OH)2", "chaux": "Ca(OH)2",
    "chaux_hydratee": "Ca(OH)2", "hydroxyde_de_calcium": "Ca(OH)2", "chaux_slaked": "Ca(OH)2",
    "polymere": "Polymere", "polyacrylamide": "Polymere", "pam": "Polymere",
    "floculant": "Polymere", "polyelectrolyte": "Polymere",
    "cap": "CAP", "charbon_actif": "CAP", "charbon_actif_en_poudre": "CAP",
    "charbon": "CAP", "poudre_de_charbon_actif": "CAP",
}


def _normaliser(texte: str) -> str:
    """Normalise un nom : minuscules, ASCII, espaces/tirets/slashes -> underscore."""
    t = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode("ascii")
    return t.strip().lower().replace(" ", "_").replace("-", "_").replace("/", "_").replace("(", "").replace(")", "")


def normaliser_reactif(produit: str) -> str:
    """Retourne le code canonique d'un réactif (lève les alias usuels, insensible à la casse)."""
    n = _normaliser(produit)
    for code in REACTIFS:
        if _normaliser(code) == n:
            return code
    for alias, code in ALIAS_REACTIFS.items():
        if _normaliser(alias) == n:
            return code
    raise ReactifsError(f"réactif inconnu : {produit!r} (disponibles : {sorted(REACTIFS)}, "
                        f"alias : {sorted(ALIAS_REACTIFS)})")


def liste_reactifs() -> Dict[str, Any]:
    """Liste le référentiel des réactifs (codes, noms, formes, fonctions, prix indicatifs)."""
    return {
        "reactifs": {
            code: {
                "nom": r["nom"], "forme": r["forme"], "fonction": r["fonction"],
                "teneur_pct": r["teneur_pct"], "prix_eur_kg_indicatif": r["prix_eur_kg"],
                "conditionnements_kg": list(r["conditionnements_kg"]),
            }
            for code, r in REACTIFS.items()
        },
        "source": "référentiel embarqué REACTIFS (" + SOURCE_PRIX + ")",
    }


def reactif_info(produit: str) -> Dict[str, Any]:
    """Fiche produit complète d'un réactif (identité, stockage, conditionnements, FDS)."""
    code = normaliser_reactif(produit)
    r = REACTIFS[code]
    return {
        "code": code,
        "nom": r["nom"],
        "forme": r["forme"],
        "teneur_pct": r["teneur_pct"],
        "densite_kg_l": r["densite_kg_l"],
        "masse_molaire_g_mol": r["masse_molaire_g_mol"],
        "fonction": r["fonction"],
        "prix_eur_kg_indicatif": r["prix_eur_kg"],
        "conditionnements_kg": list(r["conditionnements_kg"]),
        "stockage": r["stockage"],
        "fds": dict(r["fds"]),
        "source": r["source"],
    }


def parse_paires(texte: str) -> Dict[str, float]:
    """Parse 'FeCl3=30,NaOCl=5' -> {'FeCl3': 30.0, 'NaOCl': 5.0} (réactifs normalisés)."""
    sortie: Dict[str, float] = {}
    for bloc in str(texte or "").split(","):
        bloc = bloc.strip()
        if not bloc:
            continue
        if "=" not in bloc:
            raise ReactifsError(f"paire attendue 'reactif=valeur' : {bloc!r}")
        cle, val = bloc.split("=", 1)
        if not cle.strip():
            raise ReactifsError(f"nom de réactif vide : {bloc!r}")
        code = normaliser_reactif(cle.strip())
        try:
            v = float(val.strip())
        except ValueError as e:
            raise ReactifsError(f"valeur non numérique pour {cle!r} : {val!r}") from e
        if not math.isfinite(v):
            raise ReactifsError(f"valeur finie requise pour {cle!r} (reçu : {val!r})")
        sortie[code] = v
    return sortie


# ---------------------------------------------------------------------------
# 1. Prévision de consommation depuis les bilans amont
# ---------------------------------------------------------------------------

def prevision_conso(debit_m3_j: float, doses_mg_l: Dict[str, float],
                    horizon_j: float = 30.0,
                    stock_actuel_kg: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """
    Prévision de consommation de réactifs depuis un débit et des doses (mg/L).

    Bilan massique exact : conso_produit_kg_j = debit_m3_j x dose_mg_l / 1000
    (la dose s'entend en produit commercial) ; matière active = x teneur_pct/100.
    Si ``stock_actuel_kg`` est fourni : autonomie (jours) et stock restant projeté
    à l'horizon, avec indicateur de rupture.
    """
    if debit_m3_j <= 0:
        raise ReactifsError("débit (m3/j) > 0 requis")
    if horizon_j <= 0:
        raise ReactifsError("horizon (jours) > 0 requis")
    if not doses_mg_l:
        raise ReactifsError("au moins une dose (mg/L) requise, ex. {'FeCl3': 30.0}")
    codes = {normaliser_reactif(c): v for c, v in doses_mg_l.items()}
    for code, dose in codes.items():
        if dose < 0:
            raise ReactifsError(f"dose de {code} négative : {dose}")
    stocks = {normaliser_reactif(c): v for c, v in (stock_actuel_kg or {}).items()}
    for code, s in stocks.items():
        if s < 0:
            raise ReactifsError(f"stock de {code} négatif : {s}")

    previsions: Dict[str, Any] = {}
    for code, dose in codes.items():
        r = REACTIFS[code]
        conso_produit_kg_j = debit_m3_j * dose / 1000.0
        conso_active_kg_j = conso_produit_kg_j * r["teneur_pct"] / 100.0
        entree: Dict[str, Any] = {
            "dose_mg_l": dose,
            "teneur_pct": r["teneur_pct"],
            "conso_produit_kg_j": round(conso_produit_kg_j, 4),
            "conso_matiere_active_kg_j": round(conso_active_kg_j, 4),
            "conso_produit_kg_horizon": round(conso_produit_kg_j * horizon_j, 2),
        }
        if code in stocks:
            stock = stocks[code]
            entree["stock_actuel_kg"] = stock
            entree["stock_projete_kg_horizon"] = round(stock - conso_produit_kg_j * horizon_j, 2)
            if conso_produit_kg_j > 0:
                autonomie_j = stock / conso_produit_kg_j
                entree["autonomie_j"] = round(autonomie_j, 2)
                entree["rupture_avant_horizon"] = autonomie_j < horizon_j
            else:
                entree["autonomie_j"] = None
                entree["rupture_avant_horizon"] = False
        previsions[code] = entree

    return {
        "debit_m3_j": debit_m3_j,
        "horizon_j": horizon_j,
        "previsions": previsions,
        "conso_totale_produit_kg_j": round(sum(p["conso_produit_kg_j"] for p in previsions.values()), 4),
        "unites": {"conso": "kg/j (produit commercial) et kg/j (matière active)",
                    "stock": "kg", "autonomie": "jours", "horizon": "jours"},
        "source": "bilan massique exact depuis les doses amont (skills eaux_dose / eaux_coagulation / jar-test) x débit (m3/j)",
    }


# ---------------------------------------------------------------------------
# 2. Seuils de réapprovisionnement et stock mini
# ---------------------------------------------------------------------------

def seuil_reappro(consos_kg_j: Dict[str, float], delai_livraison_j: float = 7.0,
                  securite_j: float = 7.0, couverture_j: float = 90.0,
                  stock_actuel_kg: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """
    Seuils de réapprovisionnement et stock mini par réactif.

    Règle de gestion déterministe :
      stock_mini_kg     = conso_kg_j x securite_j
      seuil_reappro_kg  = conso_kg_j x (delai_livraison_j + securite_j)
    Si le stock actuel <= seuil -> commande à déclencher ; quantité conseillée =
    conso x (delai + couverture) - stock, arrondie au conditionnement supérieur.
    """
    if delai_livraison_j < 0 or securite_j < 0:
        raise ReactifsError("délai de livraison et sécurité (jours) >= 0 requis")
    if couverture_j <= 0:
        raise ReactifsError("couverture (jours) > 0 requis")
    if not consos_kg_j:
        raise ReactifsError("au moins une consommation (kg/j) requise")
    codes = {normaliser_reactif(c): v for c, v in consos_kg_j.items()}
    for code, c in codes.items():
        if c < 0:
            raise ReactifsError(f"consommation de {code} négative : {c}")
    stocks = {normaliser_reactif(c): v for c, v in (stock_actuel_kg or {}).items()}

    detail: Dict[str, Any] = {}
    nb_commandes = 0
    for code, conso in codes.items():
        r = REACTIFS[code]
        stock_mini = conso * securite_j
        seuil = conso * (delai_livraison_j + securite_j)
        entree: Dict[str, Any] = {
            "conso_kg_j": conso,
            "stock_mini_kg": round(stock_mini, 2),
            "seuil_reappro_kg": round(seuil, 2),
            "conditionnements_kg": list(r["conditionnements_kg"]),
        }
        if code in stocks:
            stock = stocks[code]
            commande = stock <= seuil
            qte_brute = max(0.0, conso * (delai_livraison_j + couverture_j) - stock)
            cond = max(r["conditionnements_kg"]) if r["conditionnements_kg"] else 1.0
            qte_arrondie = math.ceil(qte_brute / cond) * cond if qte_brute > 0 else 0.0
            entree["stock_actuel_kg"] = stock
            entree["commande_a_declencher"] = commande
            entree["qte_conseillee_kg"] = round(qte_brute, 2)
            entree["qte_arrondie_conditionnement_kg"] = qte_arrondie
            entree["nb_conditionnements_max"] = int(qte_arrondie // cond) if qte_arrondie > 0 else 0
            if commande:
                nb_commandes += 1
        detail[code] = entree

    return {
        "delai_livraison_j": delai_livraison_j,
        "securite_j": securite_j,
        "couverture_j": couverture_j,
        "detail": detail,
        "nb_reactifs_a_reapprovisionner": nb_commandes,
        "achat_groupe_suggere": nb_commandes >= 2,
        "unites": {"stock_mini": "kg", "seuil_reappro": "kg", "qte": "kg", "delais": "jours"},
        "source": "règle de gestion déterministe : seuil = conso x (délai livraison + sécurité) ; "
                  "arrondi au plus grand conditionnement du référentiel embarqué",
    }


# ---------------------------------------------------------------------------
# 3. Coût des réactifs : EUR/j, EUR/m3, EUR/kg polluant éliminé
# ---------------------------------------------------------------------------

def cout_reactifs(debit_m3_j: float, doses_mg_l: Dict[str, float],
                  polluant: str = "DCO", c_in_mg_l: float = 0.0, c_out_mg_l: float = 0.0,
                  prix_eur_kg: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """
    Coût des réactifs (EUR/j, EUR/m3 traité, EUR/kg de polluant éliminé).

    Charge éliminée (kg/j) = debit x (c_in - c_out) / 1000 (mg/L -> kg/j),
    typiquement issue de ``eaux_bilan`` (charges amont/aval). Les prix (EUR/kg)
    viennent du référentiel embarqué, surchargeables via ``prix_eur_kg``.
    """
    if debit_m3_j <= 0:
        raise ReactifsError("débit (m3/j) > 0 requis")
    if not doses_mg_l:
        raise ReactifsError("au moins une dose (mg/L) requise")
    if c_in_mg_l < 0 or c_out_mg_l < 0:
        raise ReactifsError("concentrations (mg/L) >= 0 requises")
    codes = {normaliser_reactif(c): v for c, v in doses_mg_l.items()}
    prix = {normaliser_reactif(c): v for c, v in (prix_eur_kg or {}).items()}
    for code, p in prix.items():
        if p < 0:
            raise ReactifsError(f"prix de {code} négatif : {p}")

    charge_eliminee_kg_j = debit_m3_j * max(c_in_mg_l - c_out_mg_l, 0.0) / 1000.0

    detail: Dict[str, Any] = {}
    total_eur_j = 0.0
    for code, dose in codes.items():
        r = REACTIFS[code]
        conso_kg_j = debit_m3_j * dose / 1000.0
        px = prix.get(code, r["prix_eur_kg"])
        cout_eur_j = conso_kg_j * px
        total_eur_j += cout_eur_j
        detail[code] = {
            "dose_mg_l": dose,
            "conso_produit_kg_j": round(conso_kg_j, 4),
            "prix_eur_kg": px,
            "prix_source": "paramètre" if code in prix else "référentiel embarqué (indicatif)",
            "cout_eur_j": round(cout_eur_j, 4),
        }
    for code, d in detail.items():
        d["part_pct"] = round(100.0 * d["cout_eur_j"] / total_eur_j, 2) if total_eur_j > 0 else 0.0

    return {
        "debit_m3_j": debit_m3_j,
        "polluant": polluant,
        "c_in_mg_l": c_in_mg_l,
        "c_out_mg_l": c_out_mg_l,
        "charge_eliminee_kg_j": round(charge_eliminee_kg_j, 4),
        "detail_par_reactif": detail,
        "cout_total_eur_j": round(total_eur_j, 4),
        "cout_eur_m3": round(total_eur_j / debit_m3_j, 6),
        "cout_eur_kg_polluant_elimine": (round(total_eur_j / charge_eliminee_kg_j, 4)
                                         if charge_eliminee_kg_j > 0 else None),
        "unites": {"cout": "EUR/j", "cout_eur_m3": "EUR/m3 traité",
                    "cout_eur_kg_polluant_elimine": f"EUR/kg {polluant} éliminé",
                    "charge_eliminee": "kg/j"},
        "warnings": ([] if c_in_mg_l > c_out_mg_l else
                     ["aucun polluant éliminé (c_sortie >= c_entree) : EUR/kg polluant non calculable"]),
        "source": "bilan massique (débit x dose) x prix ; prix embarqués indicatifs (marchés publics 2024) "
                  "sauf surcharge explicite — valider fournisseurs",
    }


# ---------------------------------------------------------------------------
# 4. Référentiel FDS embarqué
# ---------------------------------------------------------------------------

def fiche_fds(produit: str = "") -> Dict[str, Any]:
    """
    Fiche de sécurité (FDS) embarquée d'un produit ('FeCl3', 'javel', 'chaux'...).
    ``produit`` vide -> tout le référentiel. Données indicatives CLP : la FDS
    officielle du fournisseur fait foi.
    """
    if not str(produit or "").strip():
        return {
            "produits": {code: {"nom": r["nom"], "fds": dict(r["fds"])} for code, r in REACTIFS.items()},
            "rappel": "FDS indicatives embarquées — la FDS officielle du fournisseur fait foi "
                      "(règlement (CE) n° 1272/2008 CLP) ; vérifier les pictogrammes, mentions H/P et EPI sur site",
            "source": SOURCE_FDS,
        }
    code = normaliser_reactif(produit)
    r = REACTIFS[code]
    return {
        "code": code,
        "nom": r["nom"],
        "forme": r["forme"],
        "stockage": r["stockage"],
        "fds": dict(r["fds"]),
        "rappel": "FDS indicative embarquée — la FDS officielle du fournisseur fait foi "
                  "(règlement (CE) n° 1272/2008 CLP)",
        "source": r["source"],
    }
