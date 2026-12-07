# Analyse marché — Traitement de l'eau en milieu industriel & utilities : offres des acteurs vs couverture Hermes Local, et gaps à combler

- **Branche** : `vibe/lot9-analyse-marche` (base `main` = decb7d1)
- **Date** : analyse réalisée à partir de sources web publiques (voir §7) ; les dates dans les sources décrivent ces sources, pas la date du jour.
- **Périmètre** : SAUR, Veolia (Eau + Water Technologies), Suez, Ovive, Ovivo (ex-Evoqua), Sogedo, Eurotec Développement, plus le marché plus large du traitement d'eau industriel et des utilities (eau potable, assainissement collectif/non collectif, DSP, supervision, smart water) en France.
- **Méthode** : recherche web (portails métiers, sites des acteurs, Légifrance, ministères, presse spécialisée) → matrice offre marché × acteurs × couverture Hermes Local (état `main` = decb7d1, registre `hermes_local/espaces/registry.py` : 57 skills `eaux_*`, 17 domaines, niveaux de confiance 1–4, `DOMAINES_FUTURS`) → gaps priorisés (chantiers C27+, priorités P0/P1/P2).
- **Rappel des niveaux de confiance** (registre) : 1 = stœchiométrie/bilans fermés/audit déterministe · 2 = thermodynamique/équilibres aqueux · 3 = dimensionnement préliminaire (abaques, corrélations, régime permanent) · 4 = modèles non calés sur site.

---

## 1. Panorama des acteurs analysés

| Acteur | Positionnement | Segments eau couverts (d'après sources publiques) |
|---|---|---|
| **SAUR** (groupe) | 3ᵉ acteur français de l'eau ; opérateur privé indépendant | DSP eau potable & assainissement des collectivités ; **industrie** via Saur Industries / Nijhuis Saur Industries (Mobile Water Solutions), Gestagua, **Coldep** (capture/concentration de micropolluants, rachet nov. 2025), Aqua-Chem ; contrats sur villes industrielles (Marafiq, Arabie saoudite) ; **digital/IA** (objectif « automatiser 80 % des activités d'ici 2025 ») ; méthanisation de STEP (ex. Verdié avec Stereau) |
| **Veolia** | Majeur mondial | Eau potable/assainissement collectivités (DSP) ; **Veolia Water Technologies** pour l'industrie : eaux de process, dessalement, **REUT** (ex. Argelès-sur-Mer, plus grand projet REUT de France ; STMicroelectronics Singapour livré en 4 mois), semi-conducteurs/eau ultrapure ; **Hubgrade** (solutions digitales eau/assainissement) ; programme GreenUp 2027 |
| **Suez** | Majeur mondial | DSP eau potable & assainissement (ex. « L'eau du Douaisis », 7 ans, janv. 2025) ; industrie (osmose, charbon actif, haute pureté) ; **AQUADVANCED®** (Water Networks : détection de fuites en temps réel ; Assainissement : pilotage dynamique, anticipation pluie) ; **monreseaudeau.fr** (relation client/facturation) ; boues : Pyrolis S2B avec PYREG (séchage 90 % + pyrolyse) |
| **Ovive** | Acteur majeur français des **effluents industriels et lixiviats** (>25 ans) | Prétraitement industriel (dégrillage, déshuilage, tamisage), procédés anaérobie/aérobie, boues industrielles, **réutilisation d'eau industrielle**, accompagnement « de l'essai labo à la station finale » (jar-test → pilote → station) |
| **Ovivo** (ex-Evoqua Water Technologies) | Équipementier mondial (>150 ans) | Osmose inverse, **EDI** (électrodéionisation), déminéralisation, **tours de refroidissement** (TrueSense : chimie en ligne), fresh water makers, boiler feed / power generation, désinfection UV, génération d'hypochlorite sur site (OSEC) |
| **Sogedo** | Opérateur indépendant familial (1954), 4ᵉ acteur national, >790 communes surtout rurales/périurbaines, 27 centres d'exploitation, DG Lyon | Eau potable + assainissement **collectif et non collectif (SPANC)** en DSP et prestations étendues ; travaux de réseaux (rachat de **Cholton**, 2025) ; interventions sur équipements BT/MT, **automatismes, télégestion et supervision** (d'après RAD 2025) |
| **Eurotec Développement** | Ensemblier/intégrateur **clé en main** français, IAA et industrie | Études → travaux : prétraitement des effluents, STEP, traitement eau (souterraine, surface, réseau d'adduction), **reuse**, boues (transfert, stockage liquide, épaississement, déshydratation) ; France et étranger |

**Marché (ordres de grandeur issus des sources)** : ~22 800 STEU collectives en France pour ~106 M EH (SDES 2023) ; ANC = ~5 M d'installations (~20 % de la population) ; marché du traitement de l'eau en France en croissance (+10,8 % de CA entre mai 2024 et mai 2025 selon Made in FR) ; produits chimiques de traitement d'eau industrielle : ~41,7 Md$ mondial en 2025 (Market Research Future) ; DERU 2 (directive 2024/3019/UE) : traitement quaternaire des micropolluants (rendement 80 % sur 12 substances cibles) pour les STEU > 10 000 EH, neutralité énergétique visée, transposition prévue d'ici 2027.

---

## 2. Matrice : offre marché × acteurs × couverture Hermes Local

Légende couverture : **Oui** = skill(s) existants couvrant le besoin · **Partiel** = quelques skills, angle incomplet · **Non** = rien. Chantier proposé entre parenthèses (C27+ = nouveaux chantiers proposés ici ; C1–C21 = plan de développement existant).

| # | Thème d'offre marché | Acteurs qui le proposent | Couvert par Hermes Local aujourd'hui | Pertinence pour un outil local industriel |
|---|---|---|---|---|
| 1 | Production & distribution d'eau potable (captage, potabilisation, stockage, réseau) | SAUR, Veolia, Suez, Sogedo | **Partiel** : `eaux_desinfection` (C.t, breakpoint, UV), `eaux_reseau_simple` (Darcy/singulières seulement) ; pas de modélisation réseau AEP, pas de bilan qualité EDCH | Moyenne (plutôt collectivités) — mais utile pour sites industriels autonomes (Eurotec : eau souterraine/surface/réseau) |
| 2 | Qualité sanitaire eau potable (contrôle sanitaire ARS, légionellose ECS, paramètres EDCH) | Tous les utilities | **Non** | Moyenne — sujet HSE réglementaire (cf. C38) |
| 3 | Exploitation STEP / traitement biologique (nitrification, dénitrification, boues activées) | SAUR, Veolia, Suez, Sogedo, Ovive, Eurotec | **Oui** : `eaux_nitrification`, `eaux_denitrification`, `eaux_aeration` (ASM1), `eaux_aeration_asm2d`, `eaux_clarification`, `eaux_digestion` (ADM1), `eaux_bio_avance` (MBBR, filtres plantés, SBR), `eaux_fractionnement` | **Forte** |
| 4 | Autosurveillance réglementaire & reporting (arrêté 21/07/2015 modifié, bilans 24 h, RSDE/substances dangereuses, rapport annuel, télédéclaration SANDRE/OSUR, conformité DERU) | Tous (obligation légale exploitants & délégataires) | **Partiel** : `eaux_conforme` (concentrations vs limites + rendements), `eaux_ingerer_labo` (CSV Sandre, < LQ), `eaux_report` (rapport HTML) — mais pas de bilan 24 h, pas de calendrier d'autosurveillance, pas de RSDE, pas de rapport annuel délégataire (RAD/RPQS) | **Forte — P0** (C27) |
| 5 | Assainissement non collectif (ANC / SPANC : dimensionnement ≤ 20 EH, contrôles périodiques) | Sogedo, SAUR, Suez, Veolia | **Non** | Moyenne-forte (Sogedo = ANC rural ; 5 M installations) — P1/P2 (C35) |
| 6 | Réseaux : modélisation hydraulique AEP (EPANET/WNTR) et assainissement (SWMM/PySWMM), SIG, schémas directeurs | SAUR, Veolia, Suez, Sogedo (via Cholton), Eurotec (études) | **Partiel** : `eaux_reseau_simple` (1 conduite) ; `DOMAINES_FUTURS` listent déjà `reseau_avance` (WNTR/EPANET) et `assainissement` (PySWMM) non activés | **Forte — P0/P1** (C28) |
| 7 | Détection de fuites, rendement réseau, sectorisation (DMA), ILP/ILV, compteurs communicants | Veolia (Hubgrade), Suez (AQUADVANCED Water Networks), SAUR, Sogedo | **Non** (hors `eaux_debitmetrie` : lois hauteur-débit) | **Forte** pour utilities ; moyenne pour industriels — P1 (C29) |
| 8 | Smart water : supervision SCADA, télégestion, plateformes digitales, IA prédictive | Tous : Hubgrade (Veolia), AQUADVANCED (Suez), IA Saur, télégestion Sogedo | **Partiel** : `eaux_consignes_automate` (export de seuils vers supervision) ; pas d'ingestion de données télérelevées, pas de calcul d'indicateurs de supervision/alarmes | **Forte — P1** (C30) |
| 8b | Eaux de process industrielles, eau ultrapure (semi-conducteurs, pharma), EDI | Veolia W. Tech., Suez, Ovivo, Nijhuis Saur | **Partiel** : `eaux_osmose`, `eaux_nanofiltration`, `eaux_echange_ions`, `eaux_membrane_uf`, `eaux_zld` — pas d'EDI, pas de chaîne ultrapure | Forte pour industriels ciblés — P2/P3 (C43) |
| 9 | Prétraitement industriel & convention de déversement (dégrillage, bac à graisse, déshuilage, caractérisation effluent, seuils d'admissibilité au réseau) | Ovive, Eurotec, Saur Industries | **Partiel** : `eaux_decanteur`, `eaux_daf`, `eaux_coagulation`, `eaux_floculation`, `eaux_precipitation` (métaux), `eaux_neutralisation`, `eaux_jar_test` — mais pas de modèle de convention de rejet ni de bac à graisse/déshuilage | **Forte — P1** (C34) |
| 10 | REUT / réutilisation d'eau (classes qualité par usage, bilans de reuse) | Veolia, Suez, Ovive, Eurotec | **Partiel** : `eaux_pinch` (cascade de réutilisation) — pas de classes qualité REUT ni de barrière sanitaire | Forte — P1/P2 (C39) |
| 11 | Tours de refroidissement (TAR) : bilan eau, chimie, **légionellose (ICPE 2921, arrêtés 14/12/2013), traitement biocide, carnet sanitaire, analyse de risque** | Ovivo (TrueSense), Saur, Veolia, Suez, tous les industriels équipés | **Partiel** : `eaux_tour` (évaporation/purge/cycles de concentration) — rien sur légionellose, biocides, ICPE | **Forte — P1** (C33) |
| 12 | Eau de chaudière / vapeur (dureté, purge, sels) | Ovivo (boiler feed), industriels | **Oui** : `eaux_chaudiere` | Forte (déjà couvert) |
| 13 | Maintenance membranes : colmatage, normalisation (débit à 25 °C, ΔP), CIP, antiscalants, prédictif | Ovivo, Veolia, Suez, Ovive | **Partiel** : `eaux_colmatage` (lois de Hermia + R²), `eaux_membrane_uf` — pas de normalisation NF ni de protocole CIP | Forte — P2 (C42) |
| 14 | Gestion des boues : production, épaississement, déshydratation, méthanisation, compostage, séchage, épandage, PFAS, filières | Eurotec, Suez (Pyrolis), Saur (méthanisation), Veolia | **Partiel** : `eaux_boues` (production kg MS/j), `eaux_digestion` (ADM1) — pas de siccité, pas de bilan filière, pas de réglementation épandage/PFAS | **Forte — P1** (C36) |
| 15 | Micropolluants & traitement quaternaire (DERU 2 : ozonation, charbon actif, 80 % / 12 substances cibles, échéances) | Suez, Veolia, Saur/Coldep | **Non** (`eaux_gac` existe pour le charbon actif en tertiaire, pas de quaternaire ni de substances cibles) | **Forte réglementaire — P1** (C37) |
| 16 | Efficacité énergétique STEP & ISO 50001 (kWh/m³, kWh/kg DCO éliminée, neutralité énergétique DERU 2, optimisation pompage/aération) | Tous (DERU 2 art. 11) | **Partiel** : `eaux_oxygene_opex` (AOR→SOR, OPEX €/m³), `eaux_pompage` (HMT, NPSH), `eaux_acv` — pas de bilan énergétique global ni d'indicateurs ISO 50001 | **Forte — P1** (C31) |
| 17 | Gestion des réactifs & stocks (prévision conso, seuils de réapprovisionnement, coûts €/m³, achats groupés, FDS) | Tous (marchés publics : chlorure ferrique, NaOCl, chaux, polymères, charbon actif…) | **Partiel** : `eaux_dose`, `eaux_coagulation`, `eaux_jar_test`, `eaux_neutralisation` — pas de gestion de stock ni de prévision | **Forte — P1** (C32) |
| 18 | GMAO / maintenance des équipements, contrats d'exploitation, SLA, pénalités, RPQS (ILP, taux de renouvellement) | Sogedo, SAUR, Veolia, Suez (délégataires) | **Non** | Moyenne-forte pour exploitants — P2 (C40) |
| 19 | HSE & sécurité des procédés : ATEX (biogaz, ICPE 2781), stockage produits dangereux, ICPE, fiches de sécurité | Tous (obligations ICPE) | **Non** | Moyenne — P2 (C38) |
| 20 | Reporting ESG / CSRD / DPEF : prélèvements par source, rejets, intensité eau, trajectoire | Grands groupes (Veolia, Suez, Saur) | **Partiel** : `eaux_acv` (screening CO₂ depuis une fiche) — pas d'indicateurs eau CSRD | Moyenne — P2 (C41) |
| 21 | Relation client / facturation usagers / médiation de l'eau | Veolia, Suez (monreseaudeau.fr), SAUR, Sogedo (RDS, PFAC) | **Non** | Faible pour un outil industriel local — P3 (hors périmètre) |
| 22 | Travaux & construction de réseaux (Cholton/Sogedo), canalisations | Sogedo/Cholton, Stereau (Saur) | **Non** (hors `eaux_reseau_simple`) | Faible — P3 |
| 23 | Chimie des eaux, bilans, dimensionnement procédés (décanteur, DAF, UF, GAC, osmose, ZLD, tours, chaudière…), métrologie (cohérence analyses, LQ, réconciliation, débitmétrie), incertitude, conception de filière | Cœur de métier Ovive/Eurotec/Ovivo/Veolia W.Tech. | **Oui** : 57 skills `eaux_*`, domaines chimie/bilans/thermo/dimensionnement/procede_watertap/metrologie/exploitation/restitution/dynamique/incertitude/reuse/acv/donnees/conception — avec `fiche_calcul` auditable, niveaux de confiance, golden-master | **Forte — le socle est là** |

**Lecture de la matrice** : le cœur « calcul procédé » (ligne 23) est solide et différenciant. Les trous se concentrent dans la **couche exploitation/réglementaire/réseau** (lignes 4, 6, 7, 8, 15, 16, 17, 14, 9, 11) — exactement ce dont ont besoin au quotidien les exploitants de STEP/réseaux (Sogedo, SAUR, Suez, Veolia) et les industriels avec prétraitement (Ovive, Eurotec, Ovivo).

---

## 3. Gaps prioritaires (chantiers proposés C27+)

Pour chaque gap : chantier, fichiers envisagés, skills envisagés, niveau de confiance visé, priorité justifiée. Convention : tout nouveau skill respecte les règles de non-régression de la roadmap eaux (registre `skills_registry.json`, validation `fiche_calcul`, golden hash, confiance explicite, warning « non calé sur site » au niveau 4).

| Chantier | Gap | Fichiers envisagés | Skills envisagés | Confiance | Priorité & justification |
|---|---|---|---|---|---|
| **C27** | Autosurveillance réglementaire STEP & télédéclaration SANDRE (arrêté 21/07/2015 modifié : bilans 24 h, calendrier, RSDE/arrêté 31/01/2008 révisé, rapport annuel, conformité DERU) | `hermes_local/espaces/eaux_reglementaire.py` (+ fixtures SANDRE) | `eaux_bilan_24h`, `eaux_rsde`, `eaux_calendrier_autosurveillance`, `eaux_rapport_annuel`, `eaux_conformite_deru` | 1–2 | **P0** : obligation légale quotidienne de tout exploitant (SAUR/Suez/Veolia/Sogedo, Ovive, Eurotec) ; `eaux_conforme` + `eaux_ingerer_labo` en sont la brique amont — le chainage est direct |
| **C28** | Réseaux avancés : activer `DOMAINES_FUTURS` — WNTR/EPANET (AEP) et PySWMM (assainissement, ruissellement, débordements) en import différé (pattern WaterTAP) | `hermes_local/espaces/eaux_reseau.py`, `eaux_assainissement.py` | `eaux_epanet_modele`, `eaux_pyswmm_modele`, `eaux_schema_directeur` | 3–4 | **P0/P1** : compétence cœur des bureaux d'études et exploitants (Eurotec études, Sogedo/Cholton travaux, Sogedo SIG) ; déjà listé en futur, jamais activé |
| **C29** | Bilan eau de réseau & détection de fuites : sectorisation DMA, rendement, ILP, ILV, pertes m³/j/km, hiérarchisation secteurs fuyards | `hermes_local/espaces/eaux_reseau_bilan.py` | `eaux_bilan_reseau`, `eaux_ilp_ilv`, `eaux_sectorisation_dma`, `eaux_fuites_priorisation` | 1–3 | **P1** : cœur du smart water (AQUADVANCED, Hubgrade) ; calculs déterministes parfaitement adaptés au local |
| **C30** | Supervision / télégestion : ingestion de données télérelevées (compteurs, sondes), calcul d'indicateurs temps réel, seuils d'alerte, export consignes (complète `eaux_consignes_automate`) | `hermes_local/espaces/eaux_supervision.py` | `eaux_ingerer_telemesure`, `eaux_indicateurs_supervision`, `eaux_alarmes`, `eaux_tableau_bord_site` | 1 (calculs) | **P1** : tous les acteurs vendent du SCADA (Hubgrade, AQUADVANCED, télégestion Sogedo) ; un outil local qui ingère les exports et calcule les indicateurs hors cloud est différenciant (souveraineté) |
| **C31** | Efficacité énergétique STEP & ISO 50001 : bilan élec (pompes, surpresseurs), kWh/m³, kWh/kg DCO éliminée, trajectoire neutralité DERU 2 | `hermes_local/espaces/eaux_energie.py` | `eaux_bilan_energetique`, `eaux_kpi_energie` (kWh/m³, kWh/kg DCO), `eaux_iso50001_suivi`, `eaux_neutralite_deru2` | 3 | **P1** : DERU 2 art. 11 rend l'énergie réglementaire ; `eaux_oxygene_opex`/`eaux_pompage` sont les briques amont |
| **C32** | Réactifs & stocks : prévision de conso depuis les bilans, seuils de réappro, stock mini, coût réactifs €/m³ et €/kg polluant éliminé, traçabilité FDS | `hermes_local/espaces/eaux_reactifs.py` | `eaux_stock_prevision`, `eaux_seuil_reappro`, `eaux_cout_reactifs`, `eaux_fds` (référentiel produits) | 1–3 | **P1** : poste achats majeur (marchés publics réactifs : FeCl₃, NaOCl, chaux, polymères, CAP) ; `eaux_dose`/`eaux_coagulation` existent déjà |
| **C33** | Tours de refroidissement & légionellose : ICPE 2921, arrêtés 14/12/2013, analyse de risque (ARM), carnet sanitaire, stratégie biocide/anti-tartre, seuils légionelles | `hermes_local/espaces/eaux_tar.py` | `eaux_tar_legionelle` (ARM, seuils), `eaux_tar_biocide` (dose, résiduel), `eaux_tar_carnet_sanitaire`, extension de `eaux_tour` (chimie) | 2–3 | **P1** : obligation ICPE forte pour tout industriel équipé (Ovivo/TrueSense vend exactement ça) ; `eaux_tour` couvre le bilan eau, pas la partie sanitaire |
| **C34** | Prétraitement industriel & convention de déversement : caractérisation effluent industriel, admissibilité au réseau (règlement de service, CSD), bac à graisse/déshuilage/tamisage dimensionnés | `hermes_local/espaces/eaux_pretraitement.py` | `eaux_caracteriser_effluent`, `eaux_convention_rejet` (seuils vs admissibilité), `eaux_bac_a_graisse`, `eaux_deshuilage`, `eaux_tamisage` | 2–3 | **P1** : cœur de métier d'Ovive et Eurotec ; briques existantes (DAF, décanteur, coagulation) à compléter |
| **C35** | ANC / SPANC : dimensionnement filières ≤ 20 EH (fosse toutes eaux + épandage/filtre à sable/tertre, micro-stations, filtres plantés), fréquences de contrôle | `hermes_local/espaces/eaux_anc.py` | `eaux_anc_dimensionner`, `eaux_anc_filiere`, `eaux_spanc_controle` | 3 | **P2** : 5 M d'installations, Sogedo/collectivités rurales ; moins critique pour l'industriel pur |
| **C36** | Boues : filières & réglementation — siccité, tonnage, épandage (plans, périodes, distances), compostage, méthanisation (lien ADM1), séchage, stockage, PFAS | `hermes_local/espaces/eaux_boues_filiere.py` | `eaux_boues_siccité`, `eaux_filiere_boues` (bilan masse + coût), `eaux_epandage_conforme`, `eaux_boues_pfas` (screening) | 2–3 | **P1** : sujet réglementaire et économique majeur (épandage bloqué PFAS, pyrolyse Suez/PYREG) ; `eaux_boues` ne fait que la production |
| **C37** | Micropolluants & quaternaire DERU 2 : 12 substances cibles, rendement 80 %, dimensionnement ozonation/CAP, échéances (>10 000 EH), coûts | `hermes_local/espaces/eaux_quaternaire.py` | `eaux_quaternaire_rendement`, `eaux_ozonation_dim`, `eaux_cap_quaternaire` (complète `eaux_gac`), `eaux_deru2_echeancier` | 3–4 | **P1** : obligation DERU 2 qui monte (horizon 2035/2040) ; Saur/Coldep, Suez, Veolia se positionnent déjà |
| **C38** | HSE procédés eau : ATEX biogaz (ICPE 2781, zonage, DRPCE), stockage produits dangereux, ICPE STEP, fiches de sécurité, PPSPS-type | `hermes_local/espaces/eaux_hse.py` | `eaux_atex_zonage`, `eaux_icpe_rubriques`, `eaux_stockage_dangereux`, `eaux_fds_resume` | 2 | **P2** : sécurité des personnes d'abord, mais calculs moins « métier eau » ; utile en support documentaire local |
| **C39** | REUT qualité par usage : classes qualité (arrêté REUT), barrières sanitaires, bilan reuse eau industrielle (complète `eaux_pinch`) | `hermes_local/espaces/eaux_reut.py` | `eaux_reut_classe_qualite`, `eaux_reut_bilan`, `eaux_reut_barrieres` | 2–3 | **P2** : marché en forte croissance (Veolia/Suez/Ovive/Eurotec) mais cadre encore en évolution |
| **C40** | GMAO & contrats d'exploitation : inventaire équipements, ordres de travail, maintenance préventive, SLA/indicateurs de performance, pénalités, RPQS (ILP, taux renouvellement réseau) | `hermes_local/espaces/eaux_contrats.py` | `eaux_equipement_inventaire`, `eaux_ot_suivi`, `eaux_sla_indicateurs`, `eaux_rpqs` | 1–2 | **P2** : besoin réel des délégataires (Sogedo RAD), mais hors cœur calcul ; données surtout déclaratives |
| **C41** | Reporting ESG/CSRD eau : prélèvements par source, rejets, intensité eau/produit, trajectoire, export état de durabilité | `hermes_local/espaces/eaux_esg.py` | `eaux_esg_indicateurs`, `eaux_prelevements_bilan`, `eaux_intensite_eau`, extension `eaux_acv` | 1–2 | **P2** : grands groupes concernés par CSRD ; calculs simples mais transverses |
| **C42** | Maintenance membranes avancée : normalisation (débit à 25 °C, ΔP, sel), diagnostic type de colmatage, protocole CIP, antiscalant, prédictif | extension de `eaux_colmatage` / `eaux_membrane_uf` dans `eaux_dim.py` | `eaux_membrane_normalisation`, `eaux_cip_protocole`, `eaux_fouling_diagnostic` | 3 | **P2** : complète un skill existant (Hermia) ; besoin Ovivo/Veolia/Suez |
| **C43** | EDI & eau ultrapure (semi-conducteurs, pharma, power) : chaîne RO+EDI, résistivité, TOC | `hermes_local/espaces/eaux_ultrapure.py` | `eaux_edi`, `eaux_chaine_ultrapure`, `eaux_resistivite` | 3–4 | **P3** : niche (Ovivo EDI, STMicro/Veolia) |
| **C44** | Relation client / facturation usagers, médiation de l'eau | (hors package eaux) | — | — | **P3 — hors périmètre** d'un outil industriel local (B2C, données personnelles) |

---

## 4. Feuille de route proposée

En cohérence avec `docs/plan-developpement.md` (lots avec validation entre lots) et `docs/roadmap-atelier-eaux.md` :

1. **Lot 9a — Socle réglementaire & réseau (P0)** : C27 (autosurveillance SANDRE/DERU) + C28 (WNTR/EPANET + PySWMM en import différé). Livrable : un exploitant de STEP peut ingérer ses données labo + télémesures et produire son bilan 24 h, son RSDE et les indicateurs réseau — 100 % local.
2. **Lot 9b — Exploitation quotidienne (P1)** : C30 (supervision/télégestion), C29 (fuites/rendement), C31 (énergie/ISO 50001), C32 (réactifs/stocks), C33 (TAR/légionellose), C34 (prétraitement/convention de rejet), C36 (boues/filières).
3. **Lot 9c — Préparation réglementaire moyen terme (P1/P2)** : C37 (quaternaire DERU 2), C35 (ANC), C39 (REUT).
4. **Lot 9d — Support transverse (P2/P3)** : C38 (HSE/ATEX), C40 (GMAO/contrats/RPQS), C41 (ESG/CSRD), C42 (membranes avancées), C43 (ultrapure). C44 reste hors périmètre.

**Règles de non-régression** (héritées de la roadmap eaux) : chaque nouveau skill entre dans `skills_registry.json` (test de cohérence CI), passe la validation `fiche_calcul`, a un hash golden dans `tests/golden_fiches.json`, déclare sa confiance, et émet le warning « non calé sur site » au niveau 4. Zéro dépendance lourde par défaut (pur Python stdlib pour les niveaux 1–3 ; WNTR/PySWMM en option, comme WaterTAP).

---

## 5. Choix structurants (voir ADR-0012)

- Les nouveaux thèmes « exploitation industrielle de l'eau » (C27–C43) ne sont pas que du « traitement des eaux » : ils débordent sur les réseaux, la supervision, l'énergie, la HSE et les contrats. Décision proposée (ADR-0012) : les loger dans un **nouveau package façade `industrie/` (hermes-industrie)** sur des modules `hermes_local/espaces/ind_*`, en miroir d'ADR-0008 (`eaux/`), plutôt que d'alourdir `hermes-eaux` — le lot 9 (matériaux, électricité, automatisme, maintenance, électromécanique) en sera le premier client.
- Activer `reseau_avance` (WNTR/EPANET) et `assainissement` (PySWMM) de `DOMAINES_FUTURS` en C28, en import différé, confiance plafonnée à 4.

---

## 6. Synthèse exécutive

- Hermes Local couvre très bien le **calcul procédé** (57 skills, chimie → dimensionnement → exploitation, avec auditabilité `fiche_calcul`). C'est le socle différenciant face aux offres des ensembliers (Ovive, Eurotec, Ovivo).
- Les **gaps sont dans la couche exploitation/réglementation/réseau** : autosurveillance SANDRE & DERU 2 (C27), réseaux EPANET/PySWMM (C28), fuites & rendement (C29), supervision/télégestion (C30), énergie/ISO 50001 (C31), réactifs & stocks (C32), TAR/légionellose (C33), prétraitement & convention de rejet (C34), boues (C36), quaternaire micropolluants (C37).
- **Top 10 recommandé** : C27, C28, C30, C29, C31, C32, C33, C34, C36, C37 — tous des besoins quotidiens d'exploitants (SAUR/Suez/Veolia/Sogedo) et d'industriels (Ovive/Eurotec/Ovivo), tous calculables en déterministe local, tous en cohérence avec les briques existantes.

---

## 7. Sources utilisées (sélection)

**Acteurs**
- SAUR : saur.com (applications *industrial water*, digital/IA), fr.wikipedia.org/wiki/Groupe_Saur (Gestagua, Coldep, Aqua-Chem, Marafiq, méthanisation Verdié/Stereau)
- Veolia : veolia.fr (REUT), veoliawatertechnologies.com (Hubgrade, REUT eaux industrielles, Argelès-sur-Mer), veolia.com (GreenUp, STMicroelectronics Singapour)
- Suez : suez.com (AQUADVANCED Water Networks/Assainissement, *industrial water*, communiqué Douaisis 2025, monreseaudeau.fr, innovation IA), revue-ein.com (SICAIL/SO'EAU, SIAAP)
- Ovive : ovive.fr (besoins : prétraitement, traitement des eaux industrielles, réutilisation ; lixiviats ; actus « essai labo → station »)
- Ovivo/Evoqua : ovivowater.com (EDI, déminéralisation, power/boiler feed, fresh water makers), hellawater.com (TrueSense tours de refroidissement), franceenvironnement.com (EVOQUA Nanterre, OSEC)
- Sogedo : sogedo.fr (agences, assainissement DSP/ANC), middle-france.com/eti/sogedo (790 communes, indépendance), lejournaldesentreprises.com (rachat Cholton 2025), sydec40.fr (RAD 2025 : BT/MT, automatismes, télégestion/supervision)
- Eurotec Développement : eurotecwater.com (travaux, études, expertise : prétraitement, STEP, eau souterraine/surface/réseau, reuse, boues, brochure 2026 EN)

**Marché & réglementation**
- Marché : madeinfr.fr (+10,8 % CA mai 2024→mai 2025), businesscoot.com (étude France 05/2025), marketresearchfuture.com (chimie traitement eau industrielle 41,7 Md$ 2025), revenuebase.ai (top ensembliers/équipementiers France : OVIVE, Nijhuis Saur…), atep-france.fr (ANC 2020–2025)
- Chiffres clés : statistiques.developpement-durable.gouv.fr & notre-environnement.gouv.fr (22 827 STEU / ~22 800, 106 M EH, 2023), mon-eau.com (conformité 91/271/CEE)
- Réglementation assainissement : legifrance.gouv.fr (arrêté 21/07/2015 modifié, art. 19/20, annexe II ; arrêté 31/01/2008 révisé RSDE), assainissement.developpement-durable.gouv.fr (portail, commentaire technique autosurveillance/conformité, cahier bilans 24 h, rapport DERU 2 n°015692-01, stats), ecologie.gouv.fr & f-reg.fr & lafilierefrancaisedeleau.fr (DERU 2 directive 2024/3019/UE : quaternaire art. 8, neutralité énergétique art. 11, transposition ~2027)
- TAR/légionellose : aida.ineris.fr & installationsclassees.developpement-durable.gouv.fr (rubrique 2921), sante.gouv.fr (obligations légionellose), analyse-eau.fr (obligations 2026), revue-ein.com (gestion prédictive légionelles ECS/TAR), travail-industrie.com (carnet sanitaire)
- Conventions de rejet : tecbio.fr, reglement de service assainissement territorial (art. 22–24 convention de déversement), enviroveille.com (CSD)
- ANC : assainissement-non-collectif.developpement-durable.gouv.fr, tricel.fr (prescriptions techniques, ≤ 20 EH), touteseaux.com (réglementation 2026), règlement SPANC Grand Lyon
- Boues : filiere-eau.fr (valorisation), recy.net (PFAS, pyrolyse Suez-PYREG 2025/2026), revue-ein.com (conditionnement)
- Réactifs : marches-publics.info (FeCl₃ 35–40 % vrac), lacentraledesmarches.com (Angers 2027–2031, Le Mans 2025–2028 : floculants, FeCl₃, NaOCl, chaux, soude, H₂SO₄, charbon actif), swde.be (hypochlorite, zéro stock), umq.ca (regroupements d'achat)
- Smart water / supervision : filiere-eau.fr (capteurs, modélisation), infranum.fr (rendement 50→70 %, ~45 % des fuites par télégestion), hydreos.fr, christaud.com (sectorisation), revue-ein.com (IA télégestion/supervision ; AQUADVANCED Water-Link, Bordeaux, SIAAP, Xylem Vue, e-Water Efficiency Aquassay, Hubgrade)
- Réseaux : github.com/USEPA/WNTR, f2cadacademy.com (formation EPANET), hydro-blog.com, sigea.educagri.fr (SWMM)
- Énergie : revue-ein.com (DERU 2 & efficacité énergétique STEP, pompes SCT Seepex), vsa.ch & fr.ch (guides énergie STEP, neutralité énergétique)
- Membranes : afrique-formation.com (colmatage RO, CIP), dimm.be (maintenance osmoseur), loyalmem.com (normalisation 25 °C, ΔP, compaction)
- Contrats/RPQS/relation client : sedif.com (contrat de concession, RDS « service Client, gestion relation usager et facturation »), aquareso.fr & agglo-lenslievin.fr & siaepa (RPQS 2025 : ILP m³/j/km, taux de renouvellement), mediation-eau.fr (guide 2024), suez.com (service client eau)
- ESG : portail-rse.beta.gouv.fr & cnis.fr & service-public.fr (CSRD, ~7 000 entreprises en France)
- HSE : travail-industrie.com (méthanisation/anoxie), ineris.fr (guide méthanisation, OMEGA 36 ATEX oct. 2025), zone-atex.com (ATEX méthanisation 7 mesures), aria.developpement-durable.gouv.fr (BARPI méthanisation/biogaz)

*Note méthodologique : les recherches web datent de 2025–2026 selon les sources ; certaines pages (ex. « 2026 ») sont des publications récentes citées par les moteurs de recherche.*
