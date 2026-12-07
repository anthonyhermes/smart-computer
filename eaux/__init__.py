"""
Package métier « eaux » (chantier C9, lot 7c1).

Ré-exporte l'API publique de l'atelier traitement des eaux de
``hermes_local.espaces.eaux*`` **sans déplacer aucun code** : le cœur
reste dans ``hermes-local``, ce package n'est qu'une façade d'import
(voir ``docs/adr/0008-package-eaux.md``).

Tous les calculs sont 100 % déterministes (aucun appel à un modèle d'IA).

Compatibilité : Python 3.12+
"""

from hermes_local.core.orchestrateur import Etape
from hermes_local.espaces.eaux import (
    CRITERES,
    FILIERS_BIOLOGIQUES,
    EauxError,
    bilan_charges,
    chaudiere,
    comparer_filieres,
    depassement,
    dose_coagulant,
    dose_reactif,
    epaississement,
    gac_freundlich,
    production_boues,
    siccite_desydratation,
    tour_refroidissement,
)
from hermes_local.espaces.eaux_dim import (
    G,
    KSP_HYDROXYDES,
    MM_METAUX,
    RHO,
    bassin_tampon,
    bilan_evaporation,
    breakpoint_chlore,
    bpe_elevation,
    ct_desinfection,
    daf,
    decanteur_hazen,
    dose_uv,
    equilibre_phreeqc,
    filiere,
    filtres_plantes,
    floculation,
    fractionnement_dco,
    lsi_rsi,
    mbbr,
    membrane_uf,
    npsh,
    opex_m3,
    pertes_charge,
    permeabilite,
    pompage,
    ratio_fe_p,
    sbr,
    solubilite_metal,
    sor_depuis_aor,
    stress_dtg,
)
from hermes_local.espaces.eaux_exploitation import (
    EauxExploitError,
    consignes_automate,
    debitmetrie,
    denitrification,
    jar_test,
    neutralisation,
    nitrification,
    precipitation_metaux,
    reconciliation,
    sensibilite,
    speciation,
    stripping,
    sulfures,
)
from hermes_local.espaces.eaux_ingestion import (
    SANDRE,
    IngestionError,
    ingerer_labo,
    parser_export_labo,
)
from hermes_local.espaces.eaux_metier import (
    EauxMetierError,
    coherence_analyse,
    conformite_rejet,
    note_calcul,
    nutriments,
)
from hermes_local.espaces.eaux_parcours import (
    SEUILS_REJET_INDUSTRIEL,
    calculer_bilan,
    executer_parcours,
    lire_mesures_csv,
    parcours_analyse_rejet,
)
from hermes_local.espaces.eaux_phase3 import (
    EauxPhase3Error,
    acv,
    archiver_fiche,
    balayage,
    colmatage,
    concevoir,
    dynamique,
    incertitude,
    lister_fiches_site,
    pinch,
    reseau_simple,
    rejouer_fiche,
)
from hermes_local.espaces.eaux_report import (
    ReportError,
    rapport_html,
    rapport_pdf,
)
from hermes_local.espaces.eaux_watertap import (
    bassin_aeration,
    bassin_aeration_asm2d,
    clarification,
    digestion_anaerobie,
    echange_ions,
    nanofiltration,
    osmose_inverse,
)

__version__ = "0.1.0"

__all__ = [
    # eaux.py — calculs de base
    "EauxError",
    "depassement",
    "bilan_charges",
    "dose_reactif",
    "FILIERS_BIOLOGIQUES",
    "CRITERES",
    "comparer_filieres",
    "production_boues",
    "siccite_desydratation",
    "epaississement",
    "dose_coagulant",
    "gac_freundlich",
    "tour_refroidissement",
    "chaudiere",
    # eaux_dim.py — couche physique (niveau 3-4)
    "G",
    "RHO",
    "KSP_HYDROXYDES",
    "MM_METAUX",
    "decanteur_hazen",
    "daf",
    "floculation",
    "pertes_charge",
    "pompage",
    "npsh",
    "lsi_rsi",
    "solubilite_metal",
    "ratio_fe_p",
    "membrane_uf",
    "permeabilite",
    "ct_desinfection",
    "breakpoint_chlore",
    "dose_uv",
    "sor_depuis_aor",
    "opex_m3",
    "bpe_elevation",
    "bilan_evaporation",
    "mbbr",
    "filtres_plantes",
    "sbr",
    "bassin_tampon",
    "equilibre_phreeqc",
    "stress_dtg",
    "fractionnement_dco",
    "filiere",
    # eaux_metier.py — conformité réglementaire
    "EauxMetierError",
    "coherence_analyse",
    "conformite_rejet",
    "nutriments",
    "note_calcul",
    # eaux_parcours.py — parcours C19
    "SEUILS_REJET_INDUSTRIEL",
    "Etape",
    "lire_mesures_csv",
    "calculer_bilan",
    "parcours_analyse_rejet",
    "executer_parcours",
    # eaux_ingestion.py — exports labo (SANDRE)
    "IngestionError",
    "SANDRE",
    "parser_export_labo",
    "ingerer_labo",
    # eaux_report.py — livrables HTML/PDF
    "ReportError",
    "rapport_html",
    "rapport_pdf",
    # eaux_exploitation.py — exploitation STEP
    "EauxExploitError",
    "debitmetrie",
    "nitrification",
    "denitrification",
    "sulfures",
    "stripping",
    "jar_test",
    "sensibilite",
    "reconciliation",
    "consignes_automate",
    "neutralisation",
    "precipitation_metaux",
    "speciation",
    # eaux_phase3.py — phase 3 (ACV, fiches, balayage)
    "EauxPhase3Error",
    "dynamique",
    "colmatage",
    "incertitude",
    "pinch",
    "acv",
    "archiver_fiche",
    "rejouer_fiche",
    "concevoir",
    "reseau_simple",
    "lister_fiches_site",
    "balayage",
    # eaux_watertap.py — modèles WaterTAP 0D (dépendance optionnelle, import paresseux)
    "osmose_inverse",
    "nanofiltration",
    "digestion_anaerobie",
    "bassin_aeration",
    "clarification",
    "bassin_aeration_asm2d",
    "echange_ions",
]
