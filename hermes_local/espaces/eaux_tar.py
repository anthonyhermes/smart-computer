"""
Tours de refroidissement (TAR) & risque légionelles — chantier C33 (lot 9x).

Module déterministe 100 % local (stdlib uniquement) couvrant la couche
réglementation/exploitation des TAR (rubrique ICPE 2921) :

- classement ICPE 2921 (décret n° 2013-1205 du 14/12/2013) selon la puissance
  thermique évacuée maximale ;
- seuils de gestion Legionella pneumophila (arrêtés du 14/12/2013 modifiés,
  régimes E et D, norme NF T90-431 avril 2006) : < 1 000 UFC/L conforme,
  [1 000 ; 100 000[ UFC/L actions curatives + information de l'inspection après
  3 dérives consécutives, >= 100 000 UFC/L arrêt immédiat de la dispersion et
  information urgente de l'inspection / du préfet ;
- analyse de risque simplifiée (ARM) de l'installation ;
- stratégie de traitement biocide / anti-tartre / anti-corrosion (TP 11 du
  règlement (UE) n° 528/2012 « BPR », AMM ANSES) avec consommations calculées
  à partir du bilan eau de la tour (réutilise `eaux.tour_refroidissement`) ;
- carnet de suivi sanitaire : entrées d'analyses, tableau des dérives,
  échéances de prélèvement, actions en cours.

Toutes les doses sont INDICATIVES (guides professionnels / fiches fournisseurs)
: à valider par essais sur site. Les seuils réglementaires sont ceux de
l'arrêté du 14/12/2013 modifié (NOR DEVP1305353A, JO du 24/12/2013, modifié par
l'arrêté du 17/12/2020).

Compatibilité : Python 3.12+
"""

import logging
from typing import Any, Dict, List

from hermes_local.espaces.eaux import tour_refroidissement

logger = logging.getLogger(__name__)


class TarError(Exception):
    """Erreur de calcul tours de refroidissement / risque légionelles."""


# ---------------------------------------------------------------------------
# Tables réglementaires embarquées (source + révision)
# ---------------------------------------------------------------------------

SOURCES_REGLEMENTAIRES: List[str] = [
    "Décret n° 2013-1205 du 14/12/2013 modifiant la nomenclature ICPE (rubrique 2921)",
    "Arrêté du 14/12/2013 relatif aux prescriptions générales, rubrique 2921 seuil E "
    "(NOR DEVP1305353A, JO 24/12/2013), modifié par l'arrêté du 17/12/2020",
    "Arrêté du 14/12/2013 relatif aux prescriptions générales, rubrique 2921 seuil D "
    "(JO 24/12/2013), modifié",
    "Norme NF T90-431 (avril 2006) — dénombrement de Legionella spp. et L. pneumophila",
    "Règlement (UE) n° 528/2012 (BPR) — produits biocides de type 11 (liquides de "
    "refroidissement et fluides de procédé), AMM délivrée par l'ANSES",
    "Guide méthodologique « Analyse de risque de prolifération et de dispersion des "
    "Legionella » pour les TAR (ministère chargé de l'environnement / DGS)",
]

# Seuils de gestion (Legionella pneumophila, NF T90-431, UFC/L) — arrêté 14/12/2013
SEUIL_CONFORME_UFC_L = 1000       # objectif de la stratégie de traitement préventif
SEUIL_CRITIQUE_UFC_L = 100000     # arrêt immédiat de la dispersion + information urgente

# Rubrique 2921-1 : TAR par dispersion d'eau dans un flux d'air
SEUIL_ENREGISTREMENT_KW = 3000.0  # puissance thermique évacuée maximale >= 3 000 kW -> E

# Fréquence minimale de prélèvement Legionella pendant la période de fonctionnement
FREQUENCE_ANALYSE_JOURS = {"E": 30.0, "DC": 60.0}  # E : mensuelle ; DC : bimestrielle

# Délai minimal entre une injection de biocide et un prélèvement d'analyse (48 h)
DELAI_INJECTION_PRELEVEMENT_J = 2.0

# Délai de re-prélèvement après action curative (choc biocide) : 48 h à 1 semaine
DELAI_REPRELEVEMENT_APRES_CHOC = {"min_j": 2.0, "max_j": 7.0}

# pKa des acides hypochloreux / hypobromeux (fractions actives selon le pH)
PKA_HOCL = 7.54
PKA_HOBR = 8.65

ESPECES_LEGIONELLA = ("legionella_pneumophila", "legionella_spp")

# Familles de biocides TP 11 (doses indicatives mg/L en matière active / résiduel,
# à valider par essais sur site — guides professionnels et fiches fournisseurs).
BIOCIDES_OXYDANTS: Dict[str, Dict[str, Any]] = {
    "naocl": {
        "libelle": "Hypochlorite de sodium (chlore actif)",
        "dose_continu_mg_l": (0.5, 1.0),      # chlore libre résiduel en circuit
        "dose_choc_mg_l": (5.0, 10.0),
        "ph_efficace": "< 8,0 (HOCl majoritaire)",
        "sous_produits_rejets": "chlorates, composés organochlorés (AOX) — à déclarer dans la fiche de stratégie",
    },
    "clo2": {
        "libelle": "Dioxyde de chlore (ClO2)",
        "dose_continu_mg_l": (0.3, 0.5),
        "dose_choc_mg_l": (1.0, 3.0),
        "ph_efficace": "6 – 10",
        "sous_produits_rejets": "chlorites, chlorates — à déclarer dans la fiche de stratégie",
    },
    "brome": {
        "libelle": "Brome (HOBr : NaBr + NaOCl, ou brome stabilisé)",
        "dose_continu_mg_l": (0.2, 0.5),      # brome résiduel en circuit
        "dose_choc_mg_l": (2.0, 5.0),
        "ph_efficace": "7,5 – 9,0 (meilleur que le chlore en milieu alcalin)",
        "sous_produits_rejets": "bromates, composés organobromés — à déclarer dans la fiche de stratégie",
    },
    "h2o2": {
        "libelle": "Peroxyde d'hydrogène (souvent + argent ou acide peracétique)",
        "dose_continu_mg_l": (5.0, 10.0),
        "dose_choc_mg_l": (50.0, 100.0),
        "ph_efficace": "6 – 9",
        "sous_produits_rejets": "aucun résiduel chimique (eau + O2) — adapté aux rejets contraints",
    },
}

BIOCIDES_NON_OXYDANTS: Dict[str, Dict[str, Any]] = {
    "isothiazolinones": {
        "libelle": "Isothiazolinones (MIT/CMIT)",
        "dose_continu_mg_l": (1.5, 3.0),
        "dose_choc_mg_l": (10.0, 25.0),
        "ph_efficace": "6 – 9",
        "note": "sensibilisant cutané — EPI obligatoires ; alternance recommandée",
    },
    "dbnpa": {
        "libelle": "DBNPA (2,2-dibromo-3-nitrilopropionamide)",
        "dose_continu_mg_l": None,            # hydrolyse rapide : pas de continu
        "dose_choc_mg_l": (20.0, 50.0),       # contact 2 – 4 h
        "ph_efficace": "7 – 9",
        "note": "choc uniquement (hydrolyse)",
    },
    "glutaraldehyde": {
        "libelle": "Glutaraldéhyde",
        "dose_continu_mg_l": (10.0, 30.0),
        "dose_choc_mg_l": (50.0, 100.0),
        "ph_efficace": "7 – 9",
        "note": "réagit avec amines et bisulfite — ne jamais mélanger (compatibilité des molécules)",
    },
    "bronopol": {
        "libelle": "Bronopol (2-bromo-2-nitropropane-1,3-diol)",
        "dose_continu_mg_l": (5.0, 10.0),
        "dose_choc_mg_l": (20.0, 40.0),
        "ph_efficace": "6 – 8",
        "note": "libère du formol — surveiller les rejets",
    },
}

INHIBITEURS_TARTRE: Dict[str, Dict[str, Any]] = {
    "phosphonates": {
        "libelle": "Phosphonates (HEDP / ATMP / DTPMP)",
        "dose_continu_mg_l": (2.0, 5.0),
        "role": "inhibition du tartre (CaCO3, CaSO4)",
    },
    "polyacrylates": {
        "libelle": "Polyacrylates / polymères dispersants",
        "dose_continu_mg_l": (2.0, 10.0),
        "role": "dispersion des dépôts et MES",
    },
}

INHIBITEURS_CORROSION: Dict[str, Dict[str, Any]] = {
    "azoles": {
        "libelle": "Azoles (tolyltriazole)",
        "dose_continu_mg_l": (1.0, 3.0),
        "role": "protection du cuivre et alliages jaunes",
    },
    "molybdate": {
        "libelle": "Molybdate (seul ou avec phosphate/zinc)",
        "dose_continu_mg_l": (5.0, 15.0),
        "role": "inhibiteur de corrosion acier/acier galvanisé",
    },
}

# Facteurs de risque de l'analyse de risque (ARM) simplifiée et leurs poids.
# Source : guide méthodologique ARM TAR (ministère / DGS) + arrêté du 14/12/2013.
FACTEURS_RISQUE_ARM: Dict[str, Dict[str, Any]] = {
    "temperature_20_45_c": {"poids": 3, "danger": "eau du circuit dans la zone 20–45 °C : prolifération optimale de Legionella"},
    "bras_morts": {"poids": 3, "danger": "stagnation (bras morts) : relargage de biofilm et de Legionella"},
    "entartrage_biofilm": {"poids": 3, "danger": "entartrage / biofilm visible : niche de prolifération protégée du biocide"},
    "sans_traitement_biocide": {"poids": 3, "danger": "absence de stratégie de traitement préventif de l'eau"},
    "purge_non_automatisee": {"poids": 2, "danger": "purge manuelle/absente : cycles de concentration non maîtrisés"},
    "appoint_non_conforme": {"poids": 2, "danger": "eau d'appoint non conforme (dureté, MES, nutriments) : ensemencement du circuit"},
    "population_sensible_proximite": {"poids": 2, "danger": "habitations, ERP ou population vulnérable à proximité du panache"},
    "arret_prolonge_recent": {"poids": 2, "danger": "arrêt prolongé récent (> 1 semaine) : dégradation de la qualité d'eau au redémarrage"},
    "analyse_non_a_jour": {"poids": 2, "danger": "prélèvements Legionella non réalisés à la fréquence réglementaire"},
    "saisonnier_ou_intermittent": {"poids": 1, "danger": "fonctionnement saisonnier/intermittent : redémarrages fréquents à risque"},
}

NIVEAUX_RISQUE_ARM = {
    "faible": (0, 3),
    "modere": (4, 6),
    "eleve": (7, 10),
    "tres_eleve": (11, 99),
}

ACTIONS_CORRECTIVES_ARM: Dict[str, str] = {
    "temperature_20_45_c": "Vérifier le delta T et la charge thermique ; surveiller la température en continu",
    "bras_morts": "Supprimer ou purger les bras morts ; programme de purge automatique des zones stagnantes",
    "entartrage_biofilm": "Nettoyage/détartrage du corps d'échange et du bac ; choc biocide + re-analyse",
    "sans_traitement_biocide": "Mettre en place une stratégie de traitement préventif (fiche de stratégie de traitement)",
    "purge_non_automatisee": "Automatiser la purge sur conductivité (cycles de concentration cible)",
    "appoint_non_conforme": "Traiter l'eau d'appoint (adoucissement/filtration) ; analyser l'appoint",
    "population_sensible_proximite": "Réduire les entraînements vésiculaires (dévésiculeur), étudier la réduction du panache",
    "arret_prolonge_recent": "Procédure de redémarrage : vidange partielle, choc biocide, analyse avant remise en dispersion",
    "analyse_non_a_jour": "Rattraper le calendrier de prélèvements Legionella (NF T90-431)",
    "saisonnier_ou_intermittent": "Procédure de remise en service saisonnière avec analyse préalable",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _fraction_acide_hypo(pH: float, pka: float) -> float:
    """Fraction de la forme acide (active) d'un halogène : 1/(1+10^(pH-pKa))."""
    return 1.0 / (1.0 + 10.0 ** (pH - pka))


def _bande_legionella(ufc_l: float) -> str:
    """Bande réglementaire d'une concentration (UFC/L) : conforme / alerte / critique."""
    if ufc_l < SEUIL_CONFORME_UFC_L:
        return "conforme"
    if ufc_l < SEUIL_CRITIQUE_UFC_L:
        return "alerte"
    return "critique"


def _actions_bande(bande: str) -> List[Dict[str, str]]:
    """Actions réglementaires associées à une bande de concentration (arrêté 14/12/2013)."""
    if bande == "conforme":
        return [{"action": "Maintenir la stratégie de traitement préventif et la surveillance périodique",
                 "delai": "permanent"}]
    if bande == "alerte":
        return [
            {"action": "Actions curatives immédiates : choc biocide (désinfection curative) pour repasser sous 1 000 UFC/L",
             "delai": "immédiat"},
            {"action": "Recherche des causes de la dérive et actions correctives (ARM à jour, plan d'entretien)",
             "delai": "immédiat"},
            {"action": "Nouvelle analyse Legionella (NF T90-431) après l'action curative",
             "delai": f"{DELAI_REPRELEVEMENT_APRES_CHOC['min_j']:.0f} à {DELAI_REPRELEVEMENT_APRES_CHOC['max_j']:.0f} jours"},
            {"action": "Information de l'inspection des installations classées (télécopie + courriel) si 3 analyses consécutives dans [1 000 ; 100 000[ UFC/L",
             "delai": "dès la 3e dérive consécutive"},
        ]
    return [
        {"action": "Information IMMÉDIATE de l'inspection des installations classées (télécopie + courriel, mention « URGENT & IMPORTANT - TOUR AÉRORÉFRIGÉRANTE - DÉPASSEMENT DU SEUIL DE 100 000 UFC/L »)",
         "delai": "dès réception du résultat"},
        {"action": "Arrêt immédiat de la dispersion via la/les tours (arrêt ventilateurs / source chaude), dans des conditions compatibles avec la sécurité du site",
         "delai": "immédiat"},
        {"action": "Information du préfet et soumission des mesures compensatoires proposées",
         "delai": "sous 24 h"},
        {"action": "Actions curatives (abattement rapide de Legionella) + recherche des causes + actions correctives avant toute remise en service de la dispersion",
         "delai": "avant redémarrage"},
        {"action": "Nouvelle analyse Legionella : redémarrage de la dispersion uniquement après un résultat < 1 000 UFC/L",
         "delai": f"{DELAI_REPRELEVEMENT_APRES_CHOC['min_j']:.0f} à {DELAI_REPRELEVEMENT_APRES_CHOC['max_j']:.0f} jours après l'action curative"},
        {"action": "Vérification de l'installation par un organisme indépendant et compétent",
         "delai": "dans les 6 mois suivant l'incident"},
        {"action": "Consignation du dépassement dans le tableau de suivi des dérives joint au carnet de suivi",
         "delai": "immédiat"},
    ]


# ---------------------------------------------------------------------------
# Fonctions métier
# ---------------------------------------------------------------------------

def classement_icpe_2921(puissance_kw: float) -> Dict[str, Any]:
    """
    Classement ICPE de la rubrique 2921 (refroidissement évaporatif par dispersion
    d'eau dans un flux d'air) selon la puissance thermique évacuée maximale (kW).

    - >= 3 000 kW : régime E (enregistrement) — arrêté du 14/12/2013 (E)
    - < 3 000 kW  : régime DC (déclaration avec contrôle périodique, art. L. 512-11)
      — arrêté du 14/12/2013 (D)
    """
    if puissance_kw <= 0:
        raise TarError("puissance_kw > 0 requis")
    if puissance_kw >= SEUIL_ENREGISTREMENT_KW:
        regime = "E"
    else:
        regime = "DC"
    return {
        "rubrique": "2921-1",
        "puissance_kw": puissance_kw,
        "regime": regime,
        "regime_libelle": ("enregistrement (E)" if regime == "E"
                           else "déclaration avec contrôle périodique (DC)"),
        "arrete_applicable": ("Arrêté du 14/12/2013 modifié, rubrique 2921 seuil E (NOR DEVP1305353A)"
                              if regime == "E"
                              else "Arrêté du 14/12/2013 modifié, rubrique 2921 seuil D"),
        "frequence_analyse_legionella": ("mensuelle" if regime == "E" else "bimestrielle"),
        "delai_max_prelevement_j": FREQUENCE_ANALYSE_JOURS[regime],
        "norme_analyse": "NF T90-431 (avril 2006)",
        "unites": {"puissance_kw": "kW", "delai_max_prelevement_j": "jours"},
        "sources": SOURCES_REGLEMENTAIRES[:3],
    }


def seuils_legionella(legionelles_ufc_l: float, espece: str = "legionella_pneumophila",
                      puissance_kw: float = SEUIL_ENREGISTREMENT_KW,
                      id_site: str = "", point_mesure: str = "") -> Dict[str, Any]:
    """
    Évalue une concentration en Legionella (UFC/L) par rapport aux seuils de gestion
    de l'arrêté du 14/12/2013 (rubrique 2921) et retourne les actions réglementaires.

    Seuils (Legionella pneumophila, NF T90-431) : < 1 000 UFC/L conforme ;
    [1 000 ; 100 000[ UFC/L alerte (actions curatives + re-analyse 48 h – 1 sem) ;
    >= 100 000 UFC/L critique (arrêt immédiat de la dispersion, information urgente
    de l'inspection et du préfet sous 24 h).
    """
    if legionelles_ufc_l < 0:
        raise TarError("legionelles_ufc_l >= 0 requis")
    espece_norm = (espece or "legionella_pneumophila").strip().lower().replace(" ", "_")
    if espece_norm in ("lp", "l_pneumophila", "legionella_pneumophila"):
        espece_norm = "legionella_pneumophila"
    elif espece_norm in ("spp", "legionella_spp", "legionella_species", "total"):
        espece_norm = "legionella_spp"
    if espece_norm not in ESPECES_LEGIONELLA:
        raise TarError(f"espece inconnue : {espece!r} (attendu : {ESPECES_LEGIONELLA})")
    bande = _bande_legionella(legionelles_ufc_l)
    warnings: List[str] = []
    if espece_norm == "legionella_spp":
        warnings.append("Les seuils de gestion de l'arrêté du 14/12/2013 sont définis pour "
                        "Legionella pneumophila ; pour Legionella spp., les seuils sont appliqués "
                        "par analogie et la présence de L. pneumophila doit être confirmée (sérotype)")
    classement = classement_icpe_2921(puissance_kw)
    return {
        "id_site": id_site,
        "point_mesure": point_mesure,
        "espece": espece_norm,
        "legionelles_ufc_l": legionelles_ufc_l,
        "bande": bande,
        "conforme": bande == "conforme",
        "seuils_ufc_l": {"conforme_max": SEUIL_CONFORME_UFC_L, "critique_min": SEUIL_CRITIQUE_UFC_L},
        "norme_analyse": "NF T90-431 (avril 2006)",
        "regime_icpe": classement["regime"],
        "frequence_analyse": classement["frequence_analyse_legionella"],
        "actions": _actions_bande(bande),
        "rappel_48h": "Tout prélèvement doit être effectué au moins 48 h après une injection de biocide",
        "warnings": warnings,
        "unites": {"legionelles_ufc_l": "UFC/L", "seuils_ufc_l": "UFC/L"},
        "sources": SOURCES_REGLEMENTAIRES,
    }


def analyse_risque_tar(temperature_c: float = 30.0, bras_morts: bool = False,
                       entartrage_biofilm: bool = False, traitement_biocide: bool = True,
                       purge_automatisee: bool = True, appoint_conforme: bool = True,
                       population_sensible_proximite: bool = False,
                       arret_prolonge_recent: bool = False, analyse_a_jour: bool = True,
                       saisonnier_ou_intermittent: bool = False,
                       puissance_kw: float = SEUIL_ENREGISTREMENT_KW) -> Dict[str, Any]:
    """
    Analyse de risque simplifiée (ARM) d'une TAR : score déterministe à partir des
    facteurs de risque (température du circuit, bras morts, biofilm, traitement,
    purge, qualité d'appoint, voisinage, arrêts, saisonnalité, fréquence d'analyse).

    Retourne le score, le niveau de risque (faible / modéré / élevé / très élevé),
    les facteurs actifs avec leurs poids et les actions prioritaires associées.
    """
    if not 0 < temperature_c < 100:
        raise TarError("temperature_c dans ]0, 100[ °C requis")
    if puissance_kw <= 0:
        raise TarError("puissance_kw > 0 requis")

    facteurs: Dict[str, Dict[str, Any]] = {}
    if 20.0 <= temperature_c <= 45.0:
        facteurs["temperature_20_45_c"] = {"temperature_c": temperature_c,
                                           **FACTEURS_RISQUE_ARM["temperature_20_45_c"]}
    elif 45.0 < temperature_c < 50.0:
        facteurs["temperature_45_50_c"] = {"poids": 1, "temperature_c": temperature_c,
                                           "danger": "eau entre 45 et 50 °C : prolifération ralentie mais possible"}
    if bras_morts:
        facteurs["bras_morts"] = dict(FACTEURS_RISQUE_ARM["bras_morts"])
    if entartrage_biofilm:
        facteurs["entartrage_biofilm"] = dict(FACTEURS_RISQUE_ARM["entartrage_biofilm"])
    if not traitement_biocide:
        facteurs["sans_traitement_biocide"] = dict(FACTEURS_RISQUE_ARM["sans_traitement_biocide"])
    if not purge_automatisee:
        facteurs["purge_non_automatisee"] = dict(FACTEURS_RISQUE_ARM["purge_non_automatisee"])
    if not appoint_conforme:
        facteurs["appoint_non_conforme"] = dict(FACTEURS_RISQUE_ARM["appoint_non_conforme"])
    if population_sensible_proximite:
        facteurs["population_sensible_proximite"] = dict(FACTEURS_RISQUE_ARM["population_sensible_proximite"])
    if arret_prolonge_recent:
        facteurs["arret_prolonge_recent"] = dict(FACTEURS_RISQUE_ARM["arret_prolonge_recent"])
    if not analyse_a_jour:
        facteurs["analyse_non_a_jour"] = dict(FACTEURS_RISQUE_ARM["analyse_non_a_jour"])
    if saisonnier_ou_intermittent:
        facteurs["saisonnier_ou_intermittent"] = dict(FACTEURS_RISQUE_ARM["saisonnier_ou_intermittent"])

    score = sum(f["poids"] for f in facteurs.values())
    niveau = next(n for n, (lo, hi) in NIVEAUX_RISQUE_ARM.items() if lo <= score <= hi)
    actions = [{"facteur": k, "action": ACTIONS_CORRECTIVES_ARM.get(k, "Action corrective à définir"),
                "poids": f["poids"]} for k, f in sorted(facteurs.items(), key=lambda kv: -kv[1]["poids"])]
    return {
        "puissance_kw": puissance_kw,
        "regime_icpe": classement_icpe_2921(puissance_kw)["regime"],
        "temperature_c": temperature_c,
        "score": score,
        "score_max": sum(f["poids"] for f in FACTEURS_RISQUE_ARM.values()) + 1,
        "niveau_risque": niveau,
        "facteurs_actifs": facteurs,
        "actions_prioritaires": actions,
        "revision_arm": ("L'ARM doit être révisée périodiquement (recommandation : tous les 2 ans) "
                         "et à chaque modification de l'installation, dérive Legionella ou cas groupés "
                         "de légionellose ; la révision met à jour les plans d'entretien et de surveillance"),
        "unites": {"temperature_c": "°C", "puissance_kw": "kW", "score": "points"},
        "sources": SOURCES_REGLEMENTAIRES,
    }


def strategie_biocide(ph: float = 7.8, temperature_c: float = 30.0, cycles: float = 5.0,
                      debit_circulation_m3_h: float = 500.0, delta_t: float = 10.0,
                      pertes_evap_pct: float = 1.0, conductivite_us_cm: float = 1500.0,
                      durete_th_mmol: float = 3.0, traitement: str = "continu",
                      reactif: str = "") -> Dict[str, Any]:
    """
    Stratégie de traitement de l'eau d'une TAR : choix de l'oxydant adapté au pH,
    alternance avec un non-oxydant (résistances), anti-tartre / anti-corrosion,
    et consommations de produits (kg/j) calculées à partir du bilan eau de la tour
    (appoint = évaporation + purge, via `eaux.tour_refroidissement`).

    En régime permanent, une dose injectée dans l'appoint (g/m3) donne une
    concentration en circuit ≈ dose_appoint × cycles. Consommation (kg/j) =
    dose_appoint (g/m3) × appoint (m3/j) / 1000.

    Toutes les doses sont indicatives (TP 11 BPR, AMM ANSES) : à valider par essais.
    """
    if not 0 < ph < 14:
        raise TarError("ph dans ]0, 14[ requis")
    if cycles <= 1:
        raise TarError("cycles > 1 requis")
    if conductivite_us_cm <= 0:
        raise TarError("conductivite_us_cm > 0 requis")
    if durete_th_mmol < 0:
        raise TarError("durete_th_mmol >= 0 requis")
    traitement_norm = (traitement or "continu").strip().lower()
    if traitement_norm not in ("continu", "choc", "alternance"):
        raise TarError(f"traitement inconnu : {traitement!r} (continu|choc|alternance)")

    # Bilan eau de la tour (réutilise eaux_tour sans le modifier)
    bilan = tour_refroidissement(debit_circulation_m3_h, delta_t,
                                  pertes_evap_pct=pertes_evap_pct, cycles=cycles)
    appoint_m3_j = bilan["appoint_m3_h"] * 24.0

    def conso_kg_j(dose_min_mg_l: float, dose_max_mg_l: float) -> Dict[str, Any]:
        milieu = (dose_min_mg_l + dose_max_mg_l) / 2.0
        dose_appoint_g_m3 = milieu / cycles
        return {
            "dose_circuit_mg_l": (dose_min_mg_l, dose_max_mg_l),
            "dose_circuit_milieu_mg_l": round(milieu, 4),
            "dose_appoint_g_m3": round(dose_appoint_g_m3, 6),
            "conso_kg_j": round(dose_appoint_g_m3 * appoint_m3_j / 1000.0, 6),
        }

    # Choix de l'oxydant selon le pH (fractions HOCl / HOBr)
    frac_hocl = _fraction_acide_hypo(ph, PKA_HOCL)
    frac_hobr = _fraction_acide_hypo(ph, PKA_HOBR)
    alertes: List[str] = []
    if reactif and reactif in BIOCIDES_OXYDANTS:
        oxydant = reactif
    elif ph <= 8.0:
        oxydant = "naocl"
    elif ph <= 8.8:
        oxydant = "brome"
    else:
        oxydant = "h2o2"
        alertes.append(f"pH {ph} > 8,8 : le chlore est majoritairement sous forme OCl- peu active "
                        f"(HOCl = {frac_hocl * 100:.1f} %) ; préférer le brome stabilisé (HOBr = "
                        f"{frac_hobr * 100:.1f} %) ou le peroxyde d'hydrogène")
    if oxydant == "naocl" and ph > 8.0:
        alertes.append(f"pH {ph} > 8,0 : efficacité du chlore fortement réduite (HOCl = {frac_hocl * 100:.1f} %) "
                        "— envisager le brome (HOBr) qui reste actif en alcalin")
    ox = BIOCIDES_OXYDANTS[oxydant]
    dose_ox = ox["dose_choc_mg_l"] if traitement_norm == "choc" else ox["dose_continu_mg_l"]
    oxydant_rec = {
        "famille": oxydant,
        "libelle": ox["libelle"],
        "mode": traitement_norm,
        "dose_circuit_mg_l": dose_ox,
        "ph_efficace": ox["ph_efficace"],
        "sous_produits_rejets": ox["sous_produits_rejets"],
        **conso_kg_j(*dose_ox),
    }

    # Alternance non-oxydant (lutte contre les résistances)
    non_ox = "dbnpa" if traitement_norm == "choc" else "isothiazolinones"
    nox = BIOCIDES_NON_OXYDANTS[non_ox]
    dose_nox = nox["dose_choc_mg_l"] or (10.0, 25.0)
    non_oxydant_rec = {
        "famille": non_ox,
        "libelle": nox["libelle"],
        "mode": "choc" if nox["dose_continu_mg_l"] is None else "continu + choc en alternance",
        "dose_choc_circuit_mg_l": dose_nox,
        "ph_efficace": nox["ph_efficace"],
        "note": nox["note"] + " — alterner oxydant / non-oxydant pour éviter les résistances",
        **conso_kg_j(*dose_nox),
    }

    # Anti-tartre / anti-corrosion
    risque_tartre = durete_th_mmol > 4.0 or cycles > 5.0
    anti_tartre = None
    if risque_tartre:
        phos = INHIBITEURS_TARTRE["phosphonates"]
        anti_tartre = {
            "famille": "phosphonates",
            "libelle": phos["libelle"],
            "dose_circuit_mg_l": phos["dose_continu_mg_l"],
            "role": phos["role"],
            "motif": f"dureté {durete_th_mmol} mmol/L (> 4) et/ou cycles {cycles} (> 5) : risque de dépôts",
            **conso_kg_j(*phos["dose_continu_mg_l"]),
        }
        alertes.append("Cycles de concentration élevés ou eau dure : renforcer l'anti-tartre et "
                        "surveiller la purge (conductivité)")
    if cycles > 6.0:
        alertes.append(f"cycles = {cycles} > 6 : augmenter la purge pour limiter entartrage et corrosion")

    azo = INHIBITEURS_CORROSION["azoles"]
    anti_corrosion = {
        "famille": "azoles",
        "libelle": azo["libelle"],
        "dose_circuit_mg_l": azo["dose_continu_mg_l"],
        "role": azo["role"],
        **conso_kg_j(*azo["dose_continu_mg_l"]),
    }

    conso_totale = round(oxydant_rec["conso_kg_j"] + non_oxydant_rec["conso_kg_j"]
                         + (anti_tartre or {}).get("conso_kg_j", 0.0)
                         + anti_corrosion["conso_kg_j"], 6)

    alertes.append("Tout prélèvement Legionella doit être effectué au moins 48 h après une injection de biocide")
    alertes.append("Produits TP 11 (BPR, règlement (UE) n° 528/2012) : AMM ANSES requise ; déclarer les "
                    "produits de décomposition dans la fiche de stratégie de traitement (rejets)")
    alertes.append("Vérifier la compatibilité des molécules entre elles (ex. glutaraldéhyde incompatible "
                    "amines/bisulfite)")
    if traitement_norm == "choc":
        alertes.append("Après choc biocide : re-analyse Legionella dans un délai de 48 h à 1 semaine")

    return {
        "bilan_eau": bilan,
        "bilan_eau_unites": {"evaporation_m3_h": "m3/h", "purge_m3_h": "m3/h", "appoint_m3_h": "m3/h"},
        "appoint_m3_j": round(appoint_m3_j, 4),
        "cycles": cycles,
        "ph": ph,
        "temperature_c": temperature_c,
        "fractions_actives": {"hocl_pct": round(frac_hocl * 100, 2), "hobr_pct": round(frac_hobr * 100, 2)},
        "oxydant_recommande": oxydant_rec,
        "non_oxydant_alternance": non_oxydant_rec,
        "anti_tartre": anti_tartre,
        "anti_corrosion": anti_corrosion,
        "conso_totale_produits_kg_j": conso_totale,
        "alertes": alertes,
        "unites": {"dose_circuit_mg_l": "mg/L (matière active/résiduel en circuit)",
                   "dose_appoint_g_m3": "g/m3", "conso_kg_j": "kg/j",
                   "conductivite_us_cm": "µS/cm", "durete_th_mmol": "mmol/L",
                   "temperature_c": "°C", "ph": "-"},
        "sources": SOURCES_REGLEMENTAIRES,
        "indicatif": "Doses indicatives (guides professionnels / fiches fournisseurs) : valider par essais sur site "
                     "et selon la fiche de stratégie de traitement de l'installation",
    }


def carnet_sanitaire(resultats_ufc_l: str, puissance_kw: float = SEUIL_ENREGISTREMENT_KW,
                     delai_prelevement_j: float = 30.0, dernier_choc_j: float = 999.0,
                     n_echantillons: int = 0, n_non_conformes: int = 0,
                     id_site: str = "", point_mesure: str = "") -> Dict[str, Any]:
    """
    Carnet de suivi sanitaire d'une TAR : entrées d'analyses Legionella avec leur
    bande réglementaire, tableau de suivi des dérives, conformité globale, échéance
    du prochain prélèvement (fréquence réglementaire selon le régime ICPE 2921),
    validité du prélèvement (règle des 48 h après injection de biocide) et actions
    en cours (arrêté du 14/12/2013).

    `resultats_ufc_l` : résultats récents (UFC/L), séparés par des virgules, du plus
    ancien au plus récent. `delai_prelevement_j` : jours depuis le dernier prélèvement.
    `dernier_choc_j` : jours depuis la dernière injection de biocide (choc).
    """
    if delai_prelevement_j < 0 or dernier_choc_j < 0:
        raise TarError("delai_prelevement_j et dernier_choc_j >= 0 requis")
    if n_echantillons < 0 or n_non_conformes < 0 or n_non_conformes > max(n_echantillons, 0):
        raise TarError("0 <= n_non_conformes <= n_echantillons requis")
    try:
        resultats = [float(x.strip()) for x in (resultats_ufc_l or "").split(",") if x.strip()]
    except ValueError as e:
        raise TarError(f"resultats_ufc_l mal formé (attendu '850,1200,...') : {e}") from e
    for r in resultats:
        if r < 0:
            raise TarError("chaque résultat doit être >= 0 UFC/L")

    classement = classement_icpe_2921(puissance_kw)
    delai_max_j = classement["delai_max_prelevement_j"]

    entrees = []
    for r in resultats:
        bande = _bande_legionella(r)
        entrees.append({"resultat_ufc_l": r, "bande": bande, "conforme": bande == "conforme"})

    # Dérives : résultats dans [1 000 ; 100 000[ ; critiques : >= 100 000
    derives = [e for e in entrees if e["bande"] == "alerte"]
    critiques = [e for e in entrees if e["bande"] == "critique"]
    # Nombre de dérives consécutives en fin de chronique
    consecutives = 0
    for e in reversed(entrees):
        if e["bande"] == "alerte":
            consecutives += 1
        else:
            break

    actions: List[Dict[str, str]] = []
    if critiques:
        actions = _actions_bande("critique")
    elif consecutives >= 3:
        actions.append({"action": "Information de l'inspection des installations classées (télécopie + courriel) : "
                                  "3 analyses consécutives dans [1 000 ; 100 000[ UFC/L, avec dates, concentrations, "
                                  "causes identifiées et actions mises en œuvre",
                        "delai": "dès la 3e dérive consécutive"})
        actions.extend(_actions_bande("alerte"))
    elif derives:
        actions = _actions_bande("alerte")

    prelevement_valide_48h = dernier_choc_j >= DELAI_INJECTION_PRELEVEMENT_J
    echeance_depassee = delai_prelevement_j > delai_max_j
    conforme = (not derives and not critiques and not echeance_depassee
                and prelevement_valide_48h and n_non_conformes == 0)

    warnings: List[str] = []
    if not prelevement_valide_48h:
        warnings.append(f"Dernier choc biocide il y a {dernier_choc_j} j < 48 h : le prélèvement est NON VALIDE "
                        "(délai minimal de 48 h entre injection de biocide et prélèvement)")
    if echeance_depassee:
        warnings.append(f"Délai depuis le dernier prélèvement ({delai_prelevement_j:.0f} j) > fréquence "
                        f"réglementaire du régime {classement['regime']} ({delai_max_j:.0f} j)")
    taux_non_conformite_pct = (round(100.0 * n_non_conformes / n_echantillons, 2)
                               if n_echantillons > 0 else None)

    return {
        "id_site": id_site,
        "point_mesure": point_mesure,
        "regime_icpe": classement["regime"],
        "arrete_applicable": classement["arrete_applicable"],
        "norme_analyse": "NF T90-431 (avril 2006)",
        "frequence_analyse": classement["frequence_analyse_legionella"],
        "entrees_analyses": entrees,
        "tableau_suivi_derives": {
            "n_derives_alerte": len(derives),
            "n_critiques": len(critiques),
            "derives_consecutives_fin_chronique": consecutives,
            "seuils_ufc_l": {"alerte_min": SEUIL_CONFORME_UFC_L, "critique_min": SEUIL_CRITIQUE_UFC_L},
        },
        "taux_non_conformite_pct": taux_non_conformite_pct,
        "n_echantillons": n_echantillons,
        "n_non_conformes": n_non_conformes,
        "echeance_prelevement": {
            "delai_max_j": delai_max_j,
            "delai_prelevement_j": delai_prelevement_j,
            "jours_restants": round(delai_max_j - delai_prelevement_j, 2),
            "en_retard": echeance_depassee,
            "alerte_proche_echeance": 0 <= delai_max_j - delai_prelevement_j <= 7,
        },
        "prelevement_valide_48h": prelevement_valide_48h,
        "dernier_choc_biocide_j": dernier_choc_j,
        "actions_en_cours": actions,
        "conforme": conforme,
        "warnings": warnings,
        "unites": {"resultat_ufc_l": "UFC/L", "delai_prelevement_j": "jours", "dernier_choc_j": "jours",
                   "delai_max_j": "jours", "taux_non_conformite_pct": "%"},
        "sources": SOURCES_REGLEMENTAIRES,
    }
