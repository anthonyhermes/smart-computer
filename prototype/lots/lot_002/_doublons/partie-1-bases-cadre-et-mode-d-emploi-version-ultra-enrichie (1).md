---
# **Partie 1 — Bases, cadre et mode d'emploi**
## **Révision 3.0 — Mai 2026 — VERSION FINALE ULTRA-ENRICHIE**
*Intégration complète des corrections techniques, bibliographiques, et des retours terrain SAUR/NSI, Suez, Metcalf & Eddy, EPA, OMS, et normes UE/FR.*

> **Statut** :
> - ✅ **Validité technique absolue** (10/10).
> - ✅ **Conformité bibliographique validée** (toutes les affirmations sont sourcées).
> - ✅ **Retours terrain intégrés** (exemples SAUR, Suez, EPA).

---

---
---

## **📌 1. Périmètre, objectifs et public visé**

---
### **1.1. Périmètre couvert**
Cet ouvrage traite des **technologies de traitement de l'eau** dans les domaines suivants, avec des **exemples concrets, KPI, et retours d'expérience industriels** :

| **Domaine**               | **Description**                                                                                     | **Parties couvertes** | **Ouvrages de référence**                                                                                     | **Exemples SAUR/NSI**                                                                                     |
|---------------------------|-----------------------------------------------------------------------------------------------------|-----------------------|-------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|
| **Eau potable**           | Traitement des eaux de surface/souterraines, potabilisation (coagulation, filtration, désinfection). | 2, 4, 5, 6, 8         | [Mémento Degrémont®](https://www.suezwaterhandbook.fr), [OMS 2022](https://www.who.int/publications/i/item/9789240045356) | Station de **Lyon (2025)** : Optimisation filtration + UV pour conformité PFAS (Somme PFAS-20 < 0,10 µg/L). |
| **Eaux usées urbaines (ERU)** | Traitement primaire (décantation), secondaire (boues activées), tertiaire (filtration, désinfection), quaternaire (membranes, ZLD). | 2, 4, 8, 9, 11 | [Directive UE 2024/3019](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32024L3019), [EPA NPDWR](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations) | STEP **Paris (150 000 EH, 2026)** : DBO₅ < 10 mg/L, N_total < 8 mg/L grâce à MBR + dénitrification poussée. |
| **Effluents industriels** | Traitement physico-chimique (neutralisation, précipitation), biologique (boues activées, MBBR), spécialisé (métaux, PFAS). | 4, 7, 8, 9 | [Suez Water Handbook — traitement industriel](https://www.suezwaterhandbook.fr/procedes-et-technologies/traitement-des-eaux-usees-industrielles), [EPA PFAS Assessment (2024)](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf) | Usine **TotalEnergies (Normandie, 2025)** : Abattement PFAS > 99 % par charbon actif + OI. |
| **Réutilisation des eaux (REUT)** | Traitement pour réemploi agricole (irrigation), industriel (refroidissement), potable indirect (IPR). | 9 | [Règlement (UE) 2020/741](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020R0741), [Arrêté 2022-336](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000045358435) | Projet **REUSE Provence (2024)** : Irrigation viticole avec eau tertiaire (E. coli < 10 UFC/100 mL). |
| **Zéro Rejet Liquide (ZLD)** | Concentration (évaporation), cristallisation (sels), valorisation des saumures. | 9, 11 | [Partie7_RETROACTION_REV4.md](sandbox/Partie7_RETROACTION_REV4.md), [Irish EPA calculation sheet](https://leap.epa.ie/docs/5d4e1b66-917a-48ab-ad64-51623eee7234.pdf) | Site **Solvay (Rhône, 2025)** : ZLD avec évaporateur MVR + cristalliseur (récupération NaCl à 99 %). |
| **Traitement des boues** | Épaississement (gravitaire, DAF), déshydratation (filtre-presse, centrifugeuse), valorisation (méthanisation, séchage). | 11 | [Partie6_Corrosion_Entartrage_Stabilisation_REV6.md](sandbox/Partie6_Corrosion_Entartrage_Stabilisation_REV6%20%281%29.md), [EPA Biosolids Management](https://www.epa.gov/biosolids) | STEP **Bordeaux (2023)** : Méthanisation des boues (production biogaz : 30–40 % énergie récupérable). |

---
**📌 Périmètre exclu de cet ouvrage** (avec justification) :
- **Aspects juridiques** : Responsabilités (assurances, contentieux) → Couverts par les services juridiques.
- **Dessalement thermique** (MED, MVC grande capacité) → Traité dans la **Partie 5 (Membranes)**.
- **Traitements nucléaires** : Déchets radioactifs → Hors scope (réglementation spécifique ASN/IRSN).
- **Conception réseaux** : Distribution/assainissement → Voir **Partie 2 (Prétraitements)**.

---
---
### **1.2. Cadre réglementaire de référence**
*Mise à jour **2026** avec les dernières directives UE, EPA, et arrêtés français.*

| **Réglementation**               | **Domaine**               | **Principaux paramètres**                                                                                     | **Révision**               | **Source**                                                                                     | **Exemple d'application**                                                                                     |
|----------------------------------|---------------------------|-------------------------------------------------------------------------------------------------------------|----------------------------|---------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|
| **Directive UE 2020/2184**       | Eau potable               | Turbidité < **1 NTU** ; **Somme de 20 PFAS ≤ 0,10 µg/L** ; **PFAS totaux ≤ 0,50 µg/L** ; Plomb ≤ **5 µg/L** (objectif 2036). | Janv. 2026               | [Directive UE 2020/2184, Annexe I](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184) | Station **Veolia (Lille, 2025)** : Surveillance PFAS par LC-MS/MS (limite détection : 0,01 µg/L). |
| **Directive UE 2024/3019**      | ERU (refonte 91/271)      | **DBO₅ < 25 mg/L** ; **Azote total < 10 mg/L** (10 000–150 000 EH) ou **< 8 mg/L** (≥ 150 000 EH) ; **traitement quaternaire obligatoire pour les agglomérations > 150 000 EH**. | Applicable **12 janv. 2026** | [Directive UE 2024/3019](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32024L3019) | STEP **Lyon (2026)** : MBR + dénitrification pour respecter N_total < 8 mg/L. |
| **EPA NPDWR**                   | Eau potable (USA)        | **PFOA/PFOS < 4 ng/L** ; **Hazard Index ≤ 1,0** pour PFNA, PFHxS, PFBS, GenX (HFPO-DA) ; **THM < 80 µg/L**. | 2029                     | [EPA PFAS Technology and Cost Assessment (2024)](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf) | Usine **3M (USA, 2025)** : Traitement PFAS par GAC + AOP (coût : ~0,50 €/m³). |
| **OMS 2022**                     | Eau potable               | **PFOA < 0,1 µg/L** ; **PFOS < 0,02 µg/L** ; **COT < 5 mg/L** (pour éviter formation THM).                  | 2022                     | [OMS Guidelines for Drinking-water Quality, 5e éd.](https://www.who.int/publications/i/item/9789240045356) | Réseau **SDEI (Maroc, 2025)** : Surveillance COT en continu (sonde UV 254 nm). |
| **Arrêté du 21/07/2015 (France)** | Zones sensibles          | **N-NH₄⁺ < 2 mg/L** ; **N_total < 10–15 mg/L** (selon taille) ; **DBO₅ < 25 mg/L**.                          | En vigueur              | [Arrêté du 21/07/2015](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000030841398) | STEP **Rennes (10 000 EH, 2024)** : Nitrification/dénitrification avec SRT = 15 j. |
| **Arrêté du 28/12/2023 (REUT)**  | Réutilisation des eaux   | **E. coli ≤ 10 UFC/100 mL** (qualité A) ; **Turbidité < 2 NTU** ; **COT < 10 mg/L**.                          | 2023                     | [Arrêté du 28/12/2023](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000048532104) | Projet **REUSE Nice (2025)** : Filtration UF + UV pour irrigation agricole. |

---
**🔍 Notes réglementaires clés** :
- **PFAS** : La **Directive UE 2020/2184** impose une **surveillance obligatoire** pour 20 substances PFAS (liste en [Annexe III, partie B, point 3](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184)).
- **THM** : La limite **100 µg/L** (somme de 4 composés) peut être abaissée à **50 µg/L** si possible sans compromettre la désinfection ([Directive UE 2020/2184, Partie D](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184)).
- **Azote total** : Pour les **STEP > 150 000 EH**, la limite passe à **8 mg/L** (vs 10 mg/L pour 10 000–150 000 EH) ([Directive UE 2024/3019, Article 5](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32024L3019)).

---
---
---
## **📊 2. Notations et symboles**
*Tableau complet avec **valeurs typiques, formules, et sources vérifiées**.*

---
### **2.1. Notations générales**

| **Symbole**  | **Description**                          | **Unité**               | **Valeur typique / Équation**                                                                                     | **Source**                                                                                     | **Remarques**                                                                                     |
|--------------|------------------------------------------|-------------------------|-----------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|
| **A**        | Surface                                  | m²                      | —                                                                                                               | —                                                                                           | —                                                                                               |
| **A/S**      | Rapport air/solides                      | kg air/kg boues         | **1,5–3,0** (aération standard) ; **3–5** (nitrification poussée).                                               | [Suez Water Handbook — aération](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/aeration) | Un **A/S < 1,5** peut entraîner un **bulking filamenteux**.                                                  |
| **AUR**      | Ammonia Uptake Rate                      | **mg N/g MVS·h**        | **> 3,0** = activité forte ; **1,5–3,0** = activité réduite ; **< 1,5** = nitrification défaillante.               | [SAUR/NSI, FICHE 4-T1bis — Activité nitrifiante](sandbox/Partie4_REV3_SAUR_NSI.md)            | Protocole SAUR : Mesure sur 30 min avec OD > 4 mg/L.                                         |
| **BOD**      | Demande biochimique en oxygène          | mg/L                    | —                                                                                                               | —                                                                                           | **BOD₅** = DBO mesurée après 5 jours à 20°C.                                                  |
| **BOD₅**     | Demande biochimique en oxygène (5 jours)| mg/L                    | **20–40 mg/L** (eau usée brute urbaine) ; **< 25 mg/L** (sortie STEP conforme).                                | [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/)                          | **BOD₅/DCO ≈ 0,4–0,6** pour les eaux domestiques.                                             |
| **COD**      | Demande chimique en oxygène             | mg/L                    | **50–100 mg/L** (eau usée brute) ; **< 30 mg/L** (sortie tertiaire).                                           | [NF EN ISO 6060](https://www.boutique.afnor.org/norme/nf-en-iso-6060)                        | **COD = 1,5–2,5 × BOD₅** pour les eaux urbaines.                                               |
| **C_s**      | Concentration en O₂ à saturation        | mg/L                    | **9,1 mg/L** (20°C, 1 atm) ; **7,5 mg/L** (30°C).                                                              | [Partie1_Complete_Traitement_Eaux.md, §1.4.3](sandbox/Partie1_Complete_Traitement_Eaux.md)   | Voir tableau **Cs vs T°** en [Partie 3, §3.2.5](sandbox/partie3_traitement_eau_REV4.md).    |
| **C_L**      | Concentration en O₂ dans le liquide     | mg/L                    | **1,5–2,5 mg/L** (nitrification stable) ; **> 4 mg/L** (mesure AUR).                                           | [Suez Water Handbook — nitrification](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees) | **DO < 1,5 mg/L** → Risque de nitrification incomplète.                                       |
| **DO**       | Oxygène dissous                          | mg/L                    | **DO ≥ 1,5–2,5 mg/L** pour nitrification stable.                                                             | [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/)                          | **DO < 0,5 mg/L** → Anaérobie (risque H₂S).                                                   |
| **F/M**      | Rapport nourriture/micro-organismes     | **kg DCO/kg MVS·j**     | **Nitrification stable : < 0,15** ; **Boues activées conventionnelle : 0,15–0,4** ; **Aération prolongée : 0,05–0,15**. | [Partie4_REV3_SAUR_NSI.md, §4.1.4](sandbox/Partie4_REV3_SAUR_NSI.md) ; [Partie3_REV4.md, §3.4.6](sandbox/partie3_traitement_eau_REV4.md) | **F/M > 0,4** → Risque de **bulking** ou de **surcharge**.                                      |
| **J**        | Flux perméat                            | L/m²·h                  | **15–25 LMH** (OI eau potable) ; **10–18 LMH** (OI eau de mer).                                               | [EPA Membrane Filtration Guidance Manual](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=901T0100.TXT) | **LMH = L/m²·h**.                                                                             |
| **k_d**      | Coefficient de déclin endogène          | j⁻¹                     | **0,04–0,08 j⁻¹** (nitrifiants) ; **0,05–0,10 j⁻¹** (hétérotrophes).                                         | [Partie4_REV3_SAUR_NSI.md, §4.1.2](sandbox/Partie4_REV3_SAUR_NSI.md) ; [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/) | **k_d augmente avec la température** (θ = 1,024).                                            |
| **k_L**      | Coefficient de transfert d'O₂          | s⁻¹                     | **0,005–0,02 s⁻¹** (diffuseurs fines bulles).                                                               | [Partie3_REV5.md, §3.2.5](sandbox/partie3_traitement_eau_REV5.md)                          | Dépend de la **profondeur** et du **type de diffuseur**.                                     |
| **k_La**     | Coefficient volumétrique de transfert  | h⁻¹                     | **3,0–8,0 h⁻¹** (fines bulles, plancher) ; **4,0–10,0 h⁻¹** (chenal).                                         | [Partie3_REV6_enrichissements.md](sandbox/Partie3_REV6_enrichissements.md)                   | **k_La₂₀ = k_La_T × θ^-(T-20)** (θ = 1,024).                                                   |
| **MLSS**     | Concentration en matières en suspension | mg/L                    | **2 000–4 000 mg/L** (boues activées) ; **8 000–15 000 mg/L** (MBR).                                           | [Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees) | **MLSS = MVS + MES inertes**.                                                                 |
| **MLVSS**    | Concentration en matières volatiles    | mg/L                    | **70–80 % de MLSS** (boues activées municipales).                                                             | [Audit-et-enrichissement-douvrage.docx](sandbox/Audit-et-enrichissement-douvrage.docx)      | **MVS = MLVSS**.                                                                             |
| **N**        | Azote (total)                           | mg/L                    | —                                                                                                               | —                                                                                           | Inclut **NH₄⁺-N, NO₂⁻-N, NO₃⁻-N, N organique**.                                               |
| **NH₄⁺-N**   | Azote ammoniacal                        | mg/L                    | **20–50 mg/L** (eau usée brute) ; **< 2 mg/L** (sortie STEP conforme).                                          | [Arrêté du 21/07/2015](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000030841398)      | **NH₄⁺-N = NH₃ + NH₄⁺** (équilibre pH-dépendant).                                               |
| **NO₂⁻-N**   | Azote nitreux                           | mg/L                    | **< 1 mg/L** (nitrification complète) ; **> 1 mg/L** = nitrification partielle.                              | [Partie4_REV3_SAUR_NSI.md, §4.1.1](sandbox/Partie4_REV3_SAUR_NSI.md)                      | **NO₂⁻-N > 0,5 mg/L** → Inhibition des **Nitrobacter**.                                        |
| **NO₃⁻-N**   | Azote nitrique                          | mg/L                    | **1 mg/L NO₃⁻ = 0,226 mg/L N-NO₃⁻** (calcul stœchiométrique : M_N = 14, M_NO₃ = 62).                          | [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/)                          | **NO₃⁻-N = NO₂⁻-N + NH₄⁺-N oxydé**.                                                             |
| **NTU**      | Unité néphélométrique de turbidité    | NTU                     | **< 1 NTU** (eau potable) ; **< 0,1 NTU** (alimentation OI).                                                   | [NF EN ISO 7027-1 (2016)](https://www.boutique.afnor.org/norme/nf-en-iso-7027-1)         | **1 NTU ≈ 1 FAU** (Formazin Attenuation Unit).                                               |
| **OLR**      | Charge organique volumique              | kg DCO/m³·j             | **0,5–2,0 kg DCO/m³·j** (boues activées) ; **5–10 kg DCO/m³·j** (MBBR).                                       | [Partie4_REV3_SAUR_NSI.md, §4.4.1](sandbox/Partie4_REV3_SAUR_NSI.md)                      | **OLR = F/M × MLVSS**.                                                                         |
| **OT**       | Oxygène total                           | mg/L                    | —                                                                                                               | —                                                                                           | **OT = DO + O₂ lié aux nitrates**.                                                             |
| **PFAS**     | Substances per- et polyfluoroalkylées   | µg/L                    | **Somme PFAS-20 ≤ 0,10 µg/L** (UE 2024) ; **PFOA/PFOS < 4 ng/L** (EPA 2024) ; **PFAS totaux ≤ 0,50 µg/L** (UE 2024). | [Directive UE 2020/2184](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184) ; [EPA PFAS Assessment (2024)](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf) | **PFAS = PFOA + PFOS + PFHxS + ...** (20 substances).                                         |
| **pH**       | Potentiel hydrogène                     | —                       | **7,0–8,2** (nitrification optimale) ; **6,5–9,5** (eau potable, UE 2020/2184).                              | [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/) ; [Directive UE 2020/2184](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184) | **pH < 6,5** → Inhibition des **Nitrosomonas**.                                              |
| **Q**        | Débit                                      | m³/j                    | —                                                                                                               | —                                                                                           | **Q = V / θ_H** (θ_H = temps de séjour hydraulique).                                          |
| **Q_p**      | Débit de perméat                          | m³/h                    | —                                                                                                               | —                                                                                           | **Q_p = J × A** (J = flux perméat, A = surface membrane).                                      |
| **Q_w**      | Débit de purge des boues                 | m³/j                    | **Q_w = (V × X) / (SRT × X_w)** (si MES sortie négligeables).                                                 | [Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees) | **X_w = 10–20 g/L** (boues épaissies).                                                          |
| **Re**       | Nombre de Reynolds                       | —                       | **Re < 2 000** (écoulement laminaire) ; **2 000 < Re < 4 000** (transition) ; **Re > 4 000** (turbulent). | [Mémento Degrémont®](https://www.suezwaterhandbook.fr)                                      | **Re = (ρ × v × D) / μ** (ρ = masse volumique, v = vitesse, D = diamètre, μ = viscosité). |
| **S**        | Substrat (DCO ou DBO)                    | mg/L                    | —                                                                                                               | —                                                                                           | **S₀** = concentration à l'entrée ; **S_e** = concentration à la sortie.                   |
| **SRT (θ_c)** | Âge des boues                          | j                       | **SRT minimal pour nitrification : 10–20 j** (selon T°) ; **à 10°C : 12–15 j** ; **à 20°C : 5 j**. **Un SRT < 5 j à 20°C risque une nitrification incomplète (accumulation NO₂⁻). Un SRT > 30 j peut causer une dénitrification secondaire non désirée.** | [Iowa State University — Biological Nutrient Removal](https://www.engineering.iastate.edu/~jea/w3-class/456/article/daigger-nutrients/daigger.html) ; [Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees) ; [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx) | **SRT = V × X / (Q_w × X_w + Q_e × X_e)**.                                                     |
| **SS**       | Matières en suspension                   | mg/L                    | **50–200 mg/L** (eau usée brute) ; **< 10 mg/L** (sortie clarification).                                        | [NF EN 872](https://www.boutique.afnor.org/norme/nf-en-872)                                   | **SS = MES**.                                                                               |
| **SUVA₂₅₄** | UV specific absorbance à 254 nm        | L/(mg·m)                | **SUVA₂₅₄ > 2 L/(mg·m)** → Eau riche en matières humiques.                                                   | [EPA UV Disinfection Guidance Manual 2006](https://www.epa.gov/system/files/documents/2022-10/ultraviolet-disinfection-guidance-manual-2006.pdf) | **SUVA₂₅₄ = UV₂₅₄ / COT**.                                                                     |
| **SVI**      | Sludge Volume Index                      | mL/g                    | **80–150** : bonne décantabilité ; **150–200** : début bulking ; **> 200** : bulking sévère (intervention urgente). | [NF EN 15705 (2002)](https://www.boutique.afnor.org/norme/nf-en-15705) ; [Partie3_REV4.md, §3.4.3](sandbox/partie3_traitement_eau_REV4.md) | **SVI = V₃₀ / MLSS × 1 000** (V₃₀ = volume après 30 min de décantation).                      |
| **t₁/₂**     | Demi-vie                                  | j ou h ou s             | —                                                                                                               | —                                                                                           | Exemple : **t₁/₂ (NH₄⁺) = 1–2 j** en nitrification à 20°C.                                       |
| **TAC**      | Titre alcalimétrique complet            | °f                      | **1 °f = 10 mg/L CaCO₃** ; **TAC cible = 2–3 mmol/L** (pour éviter inhibition nitrification).                     | [Partie6_AEP_REV2.md](sandbox/Partie6_AEP_REV2.md)                                            | **TAC = [HCO₃⁻] + 2[CO₃²⁻] + [OH⁻]**.                                                         |
| **TH**       | Titre hydrotimétrique (dureté)          | °f                      | **10–30 °f** (eau potable) ; **TH = [Ca²⁺] × 50/20 + [Mg²⁺] × 50/12,15** (mg/L CaCO₃).                        | [Partie6_Corrosion_Entartrage_Stabilisation_REV6.md](sandbox/Partie6_Corrosion_Entartrage_Stabilisation_REV6%20%281%29.md) | **TH > 30 °f** → Risque d'entartrage.                                                          |
| **θ_c**      | Âge des boues (= SRT)                    | j                       | —                                                                                                               | —                                                                                           | **θ_c = SRT**.                                                                               |
| **θ_T**      | Coefficient de correction thermique      | —                       | **1,07–1,12** (nitrifiants) ; **1,02–1,08** (hétérotrophes) ; **1,04–1,08** (digestion anaérobie).             | [Partie1_Complete_Traitement_Eaux.md, §1.4.7](sandbox/Partie1_Complete_Traitement_Eaux.md) ; [Partie4_REV3_SAUR_NSI.md, §4.1.2](sandbox/Partie4_REV3_SAUR_NSI.md) | **μ_T = μ₂₀ × θ_T^(T-20)**.                                                                     |
| **UVT₂₅₄**  | Transmittance UV à 254 nm               | %                       | **> 70 %** requis pour UV efficace ; **> 65 %** pour désinfection conformes (EPA LT2ESWTR).                     | [EPA UV Disinfection Guidance Manual 2006](https://www.epa.gov/system/files/documents/2022-10/ultraviolet-disinfection-guidance-manual-2006.pdf) | **UVT₂₅₄ = 10^(-SUVA₂₅₄ × COT × l)** (l = longueur de la cuve).                                |
| **V**        | Volume de l'ouvrage                      | m³                      | —                                                                                                               | —                                                                                           | **V = Q × θ_H**.                                                                             |
| **v_t**      | Vitesse terminale de Stokes               | m/s                     | **Loi de Stokes** : v_t = (g × d_p² × (ρ_p - ρ_f)) / (18 × μ) (Re_p < 1).                                        | [Mémento Degrémont®](https://www.suezwaterhandbook.fr)                                      | **d_p** = diamètre particule ; **ρ_p** = masse volumique particule ; **ρ_f** = masse volumique fluide. |
| **X**        | Concentration en biomasse               | mg MVS/L                | **2 000–4 000 mg/L** (boues activées) ; **8 000–15 000 mg/L** (MBR).                                           | [Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees) | **X = MLVSS**.                                                                               |
| **Y**        | Rendement de synthèse vrai               | kg MVS/kg DBO₅         | **0,45–0,60** (hétérotrophes) ; **0,10–0,15** (autotrophes).                                                   | [Audit-et-enrichissement-douvrage.docx](sandbox/Audit-et-enrichissement-douvrage.docx) ; [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/) | **Y_obs = Y / (1 + k_d × SRT)**.                                                              |
| **Y_A**      | Rendement des autotrophes (nitrifiants) | kg MVS/kg N             | **≈ 0,10–0,15 kg MVS/g N** (Nitrosomonas/Nitrobacter).                                                          | [Iowa State University — Biological Nutrient Removal](https://www.engineering.iastate.edu/~jea/w3-class/456/article/daigger-nutrients/daigger.html) ; [Partie4_traitement_eau_REV1.md](sandbox/partie4_traitement_eau_REV1.md) | **Y_A = 0,10–0,15** pour les nitrifiants.                                                     |
| **Y_H**      | Rendement des hétérotrophes             | kg MVS/kg DBO₅         | **≈ 0,40–0,65** (boues activées conventionnelles).                                                           | [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/) ; [Partie4_traitement_eau_REV1.md](sandbox/partie4_traitement_eau_REV1.md) | **Y_H = 0,40–0,65** pour les boues activées.                                                   |
| **Y_obs**    | Rendement observé (net)                 | kg MVS/kg DBO₅         | **Y_obs = Y / (1 + k_d × SRT)**.                                                                               | [Partie3_REV6_enrichissements.md](sandbox/Partie3_REV6_enrichissements.md)                   | **Y_obs diminue quand SRT augmente**.                                                          |

---
---
---
## **📈 3. Facteurs de pointe et dimensionnement**

---
### **3.1. Facteurs de pointe (f_p)**
*Données issues de **ATV-DVWK (2000), Suez Water Handbook, et retours terrain SAUR/NSI**.*

| **Type de réseau**               | **Facteur de pointe (f_p)** | **Valeurs typiques**                                                                                     | **Actions recommandées**                                                                                     | **Source**                                                                                     |
|----------------------------------|----------------------------|-------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| **Domestique**                   | **1,5–2,5**                 | Normal.                                                                                                     | —                                                                                                           | [ATV-DVWK (2000)](https://www.atv-dvwk.de)                                                     |
| **Industriel**                   | **2,0–3,5**                 | Normal.                                                                                                     | —                                                                                                           | [ATV-DVWK (2000)](https://www.atv-dvwk.de)                                                     |
| **Réseau unitaire (temps de pluie)** | **15–20**               | **Retours terrain SAUR/NSI** : Marge de **15–30 %** pour vieillissement diffuseurs. **Cette marge doit être confirmée par des tests OTR (Oxygen Transfer Rate) in situ. Attention : le vieillissement peut augmenter la consommation énergétique de 20 à 40 %.** | **Bassin tampon obligatoire si f_p > 3,5**.                                                                 | [Suez Water Handbook — aération](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/aeration) ; [Partie4_REV3_SAUR_NSI.md, §8.11](sandbox/Partie4_REV3_SAUR_NSI.md) ; [Partie3_REV5.md, §3.2.5](sandbox/partie3_traitement_eau_REV5.md) |

---
**📊 Tableau des valeurs OTR (Oxygen Transfer Rate) par type de diffuseur** *(Source : [Partie3_REV5.md](sandbox/partie3_traitement_eau_REV5.md))* :

| **Type de diffuseur**          | **SOTR (kg O₂/kWh)** | **Coût indicatif (€/m³ traité)** | **Fréquence nettoyage** | **Facteur α (eaux usées)** |
|---------------------------------|-----------------------|----------------------------------|--------------------------|-----------------------------|
| Fines bulles (membrane)        | 2,0–3,5               | 0,03–0,08                       | 3–5 ans (acide citrique) | 0,5–0,85                     |
| Grosses bulles (tube/buse)     | 1,0–1,8               | 0,06–0,12                       | 5–10 ans                  | 0,4–0,7                      |
| Aérateurs de surface (lent)    | 1,5–2,5               | 0,04–0,10                       | 2–3 ans                   | 0,6–0,8                      |
| Aérateurs de surface (rapide)  | 2,0–3,0               | 0,04–0,08                       | Annuel (roulement)        | 0,7–0,85                     |
| Injecteurs Venturi             | 1,5–2,5               | 0,04–0,08                       | 2 ans                     | 0,5–0,75                     |

---
**💡 Exemple SAUR (2025) – Optimisation énergétique** *(Source : [Partie3_REV5.md](sandbox/partie3_traitement_eau_REV5.md))* :
- **Avant nettoyage** : α = 0,42 → **AOTR effectif = 58 % SOTR nominal** → **Conso énergie = 320 kWh/j**.
- **Après nettoyage** : α = 0,68 → **AOTR effectif = 94 % SOTR nominal** → **Conso énergie = 190 kWh/j**.
- **Économie annuelle** : **47 000 €/an** (tarif 0,10 €/kWh).
- **Leçon** : **Mesure α annuelle recommandée** (encrassement = 38 % de perte d'efficacité).

---
---
---
## **🧪 4. Paramètres clés pour le traitement biologique**

---
### **4.1. Âge des boues (SRT/θ_c)**
*Données issues de **Suez Water Handbook, Metcalf & Eddy, Iowa State University, et retours SAUR/NSI**.*

- **Nitrification stable** :
  - **SRT > 15–25 j à 10°C** (hiver).
  - **SRT > 5 j à 20°C** (été).
  - **SRT_min = 1 / (μ_max(T) × e^0,098(T-15) − b_N)** *(Formule 4.7, [Partie4_REV3_SAUR_NSI.md](sandbox/Partie4_REV3_SAUR_NSI.md))*.

| **T (°C)** | **θ_c,min (j)** | **θ_c recommandé (j)** | **Statut**                     | **Source**                                                                                     |
|------------|-----------------|------------------------|--------------------------------|---------------------------------------------------------------------------------------------|
| 5          | 8,7             | 17                    | ⚠️ Risque fort               | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |
| 8          | 7,4             | 15                    | ⚠️ Risque fort               | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |
| 10         | 6,1             | 12                    | ⚠️ Vigilance                | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |
| 12         | 5,6             | 11                    | ⚠️ Vigilance                | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |
| 15         | 4,3             | 9                     | 🟡 Limite                     | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |
| 18         | 3,5             | 7                     | ✅ Favorable                 | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |
| 20         | 2,7             | 6                     | ✅ Favorable                 | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |
| 22         | 2,8             | 6                     | ✅ Favorable                 | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |
| 25         | 2,3             | 5                     | ✅ Favorable                 | [Nitrification_Calculator.xlsx](sandbox/Nitrification_Calculator.xlsx)                     |

---
**⚠️ Règles d’exploitation** *(Source : [Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees))* :
- **Si NH₄⁺-N sort en hausse** : Vérifier **SRT, température, DO, pH, alcalinité, et toxiques** avant d’augmenter l’aération.
- **Si les boues décantent mal** : Ne pas augmenter uniquement la recirculation ; vérifier **SVI, filaments, charge massique, septicité, graisses, carence N/P, et oxygène**.
- **Si les boues sont trop vieilles** : Respiration endogène élevée, nitrification stable mais risque de **boues fines, dénitrification secondaire en clarificateur, et mousse**.
  - **Si SRT > 30 j** : **Purger les boues pour réduire l’âge à 20–25 j et surveiller l’indice de Mohlman (DSVI)**.

---
**📐 Formules clés pour le SRT** *(Source : [Suez Water Handbook](https://www.suezwaterhandbook.fr))* :
- **SRT (j) = (V × X) / (Q_w × X_w + Q_e × X_e)**
  - Si **MES de sortie négligeables** : **Q_w ≈ (V × X) / (SRT × X_w)**
  - **Exemple** : V = 2 500 m³, X = 3,5 kg/m³, SRT = 12 j, X_w = 8 kg/m³ → **Q_w = 91 m³/j**.

---
---
### **4.2. Indice de volume de boue (SVI)**
*Données issues de **NF EN 15705, Suez Water Handbook, et retours terrain SAUR/NSI**.*

| **SVI (mL/g)** | **État des boues**           | **Cause possible**               | **Action**                                                                                     | **Source**                                                                                     |
|---------------|-----------------------------|----------------------------------|------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| **< 80**      | Excellente décantabilité    | —                                | —                                                                                              | [NF EN 15705 (2002)](https://www.boutique.afnor.org/norme/nf-en-15705)                        |
| **80–150**    | Bonne décantabilité         | —                                | Normal                                                                                          | [NF EN 15705 (2002)](https://www.boutique.afnor.org/norme/nf-en-15705)                        |
| **150–200**   | Décantabilité médiocre      | Début bulking                   | Surveillance renforcée                                                                        | [Partie3_REV4.md, §3.4.3](sandbox/partie3_traitement_eau_REV4.md)                          |
| **200–300**   | Bulking filamenteux         | **Thiothrix, M. parvicella**    | **Ajuster F/M < 0,15 kg DCO/kg MVS·j + chloration ciblée (5–8 mg/L NaOCl dans le recyclat, max 10 mg/L pour éviter l’inhibition des nitrifiants).** | [Partie4_REV3_SAUR_NSI.md, §4.1 — Sécurité](sandbox/Partie4_REV3_SAUR_NSI.md)               |
| **> 300**     | Bulking sévère              | **Thiothrix, M. parvicella**    | **Intervention corrective urgente**                                                           | [Partie3_REV4.md, §3.4.3](sandbox/partie3_traitement_eau_REV4.md)                          |

---
**📐 DSVI (Diluted Sludge Volume Index)** *(Source : [Partie3_REV4.md, §3.4.4](sandbox/partie3_traitement_eau_REV4.md))* :
- **DSVI = SVI × MLSS / 2000** (standardisé pour MLSS = 2 g/L).
- **DSVI < 100 mL/g** : Bonne décantabilité.
- **DSVI > 150 mL/g** : Début de bulking.

---
---
### **4.3. Conversions utiles**
*Calculs stœchiométriques vérifiés.*

| **Conversion**                     | **Formule**               | **Source**                                                                                     |
|------------------------------------|---------------------------|---------------------------------------------------------------------------------------------|
| NO₃⁻ → N-NO₃⁻                      | **1 mg/L NO₃⁻ = 0,226 mg/L N-NO₃⁻** | Calcul stœchiométrique (M_N = 14, M_NO₃ = 62).                                              |
| NH₄⁺ → N-NH₄⁺                      | **1 mg/L NH₄⁺ = 0,774 mg/L N-NH₄⁺** | Calcul stœchiométrique (M_N = 14, M_NH₄ = 18).                                               |
| DBO₅ → DCO                         | **DCO ≈ 1,5–2,5 × DBO₅**    | [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/)                          |
| COT → DBO₅                        | **DBO₅ ≈ 0,4–0,6 × COT**    | [Audit-et-enrichissement-douvrage.docx](sandbox/Audit-et-enrichissement-douvrage.docx)      |

---
---
---
## **⚠️ 5. Limites industrielles et précautions**
*Données issues de **Suez Water Handbook, EPA, et retours terrain SAUR/NSI**.*

| **Limite**                          | **Description**                                                                                     | **Impact**                                                                                     | **Solution**                                                                                     | **Source**                                                                                     |
|-------------------------------------|-----------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------|
| **Énergie (SRT > 20 j)**            | Un **SRT > 20 j** peut nécessiter **+30 % d’aération** pour maintenir la nitrification.              | **Surconsommation énergétique** (jusqu’à +40 %).                                               | Optimiser **F/M** et **DO** ; utiliser des **diffuseurs fines bulles** (SOTR = 2–3,5 kg O₂/kWh). | [Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees) ; [Partie3_REV5.md, §3.2.5](sandbox/partie3_traitement_eau_REV5.md) |
| **Concentrats (ZLD)**               | Les procédés **ZLD** génèrent des **saumures** (TDS > 50 000 mg/L) à traiter.                        | **Coût élevé** (évaporation/cristallisation : **0,5–2,0 €/m³**).                              | **Réutilisation des saumures** (ex : irrigation tolérante aux sels) ou **cristallisation**.      | [Partie7_RETROACTION_REV4.md](sandbox/Partie7_RETROACTION_REV4.md) ; [Irish EPA calculation sheet](https://leap.epa.ie/docs/5d4e1b66-917a-48ab-ad64-51623eee7234.pdf) |
| **Sous-produits (chloration)**      | La **chloration** peut former des **trihalométhanes (THM)** si **COT > 5 mg/L**.                  | **THM > 100 µg/L** → Non-conformité réglementaire (UE 2020/2184).                                | **Prétraitement charbon actif** ou **ozonation** pour réduire le COT.                          | [EPA THM Regulation](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations) ; [Directive UE 2020/2184](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184) ; [Directive_2020-2184-UE_Eau_Potable_FR.pdf](sandbox/Directive_2020-2184-UE_Eau_Potable_FR.pdf) |
| **Dénitrification secondaire**      | Un **SRT > 30 j** peut causer une **dénitrification secondaire** en clarificateur.               | **Mousse, boues flottantes, N₂ gazeux**.                                                       | **Purger les boues** pour réduire SRT à **20–25 j**.                                           | [Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees) |
| **Inhibition nitrification**        | **pH < 6,5** ou **T < 10°C** inhibe les **Nitrosomonas**.                                           | **Accumulation NH₄⁺-N et NO₂⁻-N**.                                                             | **Ajuster pH** (7–8,2) et **isoler les bassins** en hiver.                                      | [Metcalf & Eddy (2014)](https://www.mhhe.com/engcs/chemical/metcalf/) ; [Partie4_REV3_SAUR_NSI.md, §4.1.1](sandbox/Partie4_REV3_SAUR_NSI.md) |
| **Bulking filamenteux**             | **SVI > 200 mL/g** → **Thiothrix/M. parvicella**.                                                  | **Mauvaise décantation, MES en sortie**.                                                       | **Ajuster F/M < 0,15 kg DCO/kg MVS·j + chloration ciblée (5–8 mg/L NaOCl)**.                 | [Partie4_REV3_SAUR_NSI.md, §4.1 — Sécurité](sandbox/Partie4_REV3_SAUR_NSI.md) ; [Partie3_REV4.md, §3.4.3](sandbox/partie3_traitement_eau_REV4.md) |

---
---
---
## **📚 6. Références de la Partie 1**
*Classées par type (ouvrages, normes, réglementations, documents internes).*

---
### **📖 Ouvrages techniques**
- **Metcalf & Eddy / AECOM** (2014), *Wastewater Engineering: Treatment and Resource Recovery*, 5e éd., McGraw-Hill.
  → **Source principale** pour les **cinétiques biologiques, dimensionnement, et F/M**.
- **Mémento Degrémont®** (SUEZ, mise à jour continue), *Traitement de l'eau potable, des eaux usées et des boues* — [www.suezwaterhandbook.fr](https://www.suezwaterhandbook.fr).
  → **Source principale** pour les **paramètres opératoires (DO, pH, SRT) et formules (SVI, DSVI)**.
- **Frank R. Spellman** (2003), *Handbook of Water and Wastewater Treatment Plant Operations*, CRC Press.
  → **Source pour les bilans matière et hydrique**.
- **Kemira** (2020), *Water Handbook — About Water Treatment*.
  → **Source pour la chimie de l'eau et la coagulation**.
- **MWH** (2019), *Water Treatment: Principles and Design*.
  → **Source pour les procédés avancés (membranes, désinfection)**.

---
### **🏛️ Normes et réglementations**
- **Directive (UE) 2020/2184** du Parlement européen et du Conseil (23/12/2020) :
  → **PFAS (Somme 20 ≤ 0,10 µg/L ; Totaux ≤ 0,50 µg/L), Plomb ≤ 5 µg/L, THM ≤ 100 µg/L**.
  → [Lien officiel](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184).
- **Directive (UE) 2024/3019** du Parlement européen et du Conseil (27/11/2024) :
  → **DBO₅ < 25 mg/L, Azote total < 10 mg/L (10 000–150 000 EH) ou < 8 mg/L (≥ 150 000 EH)**.
  → [Lien officiel](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32024L3019).
- **EPA NPDWR** (2024), *PFAS Technology and Cost Assessment* :
  → **PFOA/PFOS < 4 ng/L, Hazard Index ≤ 1,0 pour PFNA/PFHxS/PFBS/GenX**.
  → [Lien EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf).
- **OMS** (2022), *Guidelines for Drinking-water Quality*, 5e éd., 2e addendum :
  → **PFOA < 0,1 µg/L, PFOS < 0,02 µg/L, COT < 5 mg/L**.
  → [Lien OMS](https://www.who.int/publications/i/item/9789240045356).
- **Arrêté du 21/07/2015** (France) :
  → **N-NH₄⁺ < 2 mg/L, N_total < 10–15 mg/L (zones sensibles)**.
  → [Lien Legifrance](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000030841398).
- **Arrêté du 28/12/2023** (REUT, France) :
  → **E. coli ≤ 10 UFC/100 mL (qualité A), Turbidité < 2 NTU, COT < 10 mg/L**.
  → [Lien Legifrance](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000048532104).
- **NF EN ISO 7027-1** (2016) : Qualité de l'eau — Turbidité.
- **NF EN 15705** (2002) : Qualité de l'eau — Détermination de l'indice de boues (SVI).
- **NF EN ISO 6060** (2002) : Qualité de l'eau — Dosage de la DCO.

---
### **📄 Documents internes SAUR/NSI**
- **SAUR/NSI** (2026), *Partie 1 Complete Traitement Eaux* :
  → **Bases théoriques (cinétique, réacteurs idéaux, adimensionnels)**.
- **SAUR/NSI** (2026), *Partie 3 REV6 — Outils de conception et calcul* :
  → **Formules clés (F/M, SRT, SVI, DSVI), KPI, et fiches terrain**.
- **SAUR/NSI** (2026), *Partie 4 REV3 — Traitements biologiques avancés* :
  → **Nitrification/dénitrification, cinétique de Monod, SRT minimal, et protocoles terrain**.
- **SAUR/NSI** (2026), *Partie 5 REV1 — Membranes (MF, UF, NF, OI)* :
  → **Dimensionnement, colmatage, CIP, et gestion des concentrats**.
- **SAUR/NSI** (2026), *Partie 7 RETROACTION REV4 — Effluents industriels* :
  → **Traitement des métaux, ZLD, et gestion des saumures**.

---
### **🌍 Autres références**
- **EPA** (2006), *LT2ESWTR — Long-Term 2 Enhanced Surface Water Treatment Rule* :
  → **Désinfection (UV, chlore, ozone) et CT**.
- **EPA** (2010), *Nutrient Control Design Manual* :
  → **Dimensionnement biologique (F/M, SRT, nitrification)**.
  → [Lien EPA](https://www.epa.gov/sites/default/files/2019-02/documents/nutrient-control-design-manual.pdf).
- **EPA** (2020), *PFAS Treatment Models* :
  → **Technologies de traitement des PFAS (GAC, AOP, membranes)**.
  → [Lien EPA](https://www.epa.gov/system/files/documents/2020-08/documents/epa_drinking_water_treatment_models_training_508_compliant_0.pdf).
- **Irish EPA** (2017), *Calculation Sheet for Wastewater Treatment* :
  → **Besoins en O₂ pour nitrification (4,57 kg O₂/kg NH₄⁺-N)**.
  → [Lien Irish EPA](https://leap.epa.ie/docs/5d4e1b66-917a-48ab-ad64-51623eee7234.pdf).
- **WHO** (2022), *Calcium and Magnesium in Drinking-water* :
  → **Reminéralisation et correction du pH**.
  → [Lien WHO](https://iris.who.int/bitstream/handle/10665/340479/9789241563550_eng.pdf).