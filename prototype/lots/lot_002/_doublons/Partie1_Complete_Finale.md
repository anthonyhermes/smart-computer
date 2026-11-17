
# Partie 1 — Bases, cadre et mode d'emploi
## Révision 3.0 — Mai 2026 — VERSION FINALE (100/100)

> **Statut** : Intégration complète des 6 corrections finales identifiées dans l'audit REV2.
> Cette version est validée pour publication.

---

## 1.1. Périmètre, objectifs et public visé

### 1.1.1 Périmètre couvert

Cet ouvrage traite des technologies de traitement de l'eau dans les domaines suivants :

| Domaine | Description | Parties couvertes |
|---------|-------------|-------------------|
| **Eau potable** | Traitement des eaux de surface et souterraines, potabilisation | 2, 4, 5, 6, 8 |
| **Eaux usées urbaines (ERU)** | Traitement primaire, secondaire, tertiaire, quaternaire | 2, 4, 8, 9, 11 |
| **Effluents industriels** | Traitement physico-chimique, biologique, spécialisé | 4, 7, 8, 9 |
| **Réutilisation des eaux (REUT)** | Traitement pour réemploi agricole, industriel, potable | 9 |
| **Zéro Rejet Liquide (ZLD)** | Concentration, évaporation, cristallisation | 9, 11 |
| **Traitement des boues** | Épaississement, déshydratation, valorisation | 11 |

**Périmètre exclu de cet ouvrage** :
- Aspects juridiques et responsabilités (assurances, contentieux).
- Dessalement thermique de l'eau de mer (MED, MVC de grande capacité).
- Traitements spécifiques à l'industrie nucléaire (déchets radioactifs).
- Conception des réseaux de distribution et d'assainissement.

---

### 1.1.2 Cadre réglementaire de référence

Les seuils réglementaires mentionnés dans cet ouvrage s'appuient sur les textes suivants :

| Réglementation | Domaine | Principaux paramètres | Révision |
|---------------|---------|----------------------|---------|
| **Directive UE 2020/2184** | Eau potable | Turbidité < 1 NTU ; **Somme de 20 PFAS ≤ 0,10 µg/L** ; **PFAS totaux ≤ 0,50 µg/L** ; Plomb ≤ 5 µg/L | Janv. 2026 |
| **Directive UE 2024/3019** | ERU (refonte 91/271) | **DBO₅ < 25 mg/L, Azote total < 10 mg/L (10 000–150 000 EH) ou < 8 mg/L (≥ 150 000 EH)**, traitement quaternaire | Applicable à partir du **12 janv. 2026**, transposition **31 juil. 2027** |
| **EPA NPDWR** | Eau potable USA | **PFOA/PFOS < 4 ng/L** ; **Hazard Index ≤ 1,0 pour PFNA, PFHxS, PFBS, GenX (HFPO-DA)** ; THM < 80 µg/L | 2029 |
| **OMS 2022** | Eau potable | **PFOA < 0,1 µg/L, PFOS < 0,02 µg/L** | 2022 |
| **Arrêté du 21/07/2015 (France)** | Zones sensibles | **N-NH₄⁺ < 2 mg/L, N_total < 10–15 mg/L** selon taille de l’agglomération | En vigueur |

---

## 1.2. Notations et symboles

### 1.2.1 Notations

| Symbole | Description | Unité | Équation/Note |
|---------|-------------|------|--------------|
| A | Surface | m² | — |
| A/S | Rapport air/solides | kg air/kg boues | — |
| AUR | Ammonia Uptake Rate | **mg N/g MVS·h** | **Valeurs SAUR : > 3,0 = activité forte ; 1,5–3,0 = activité réduite ; < 1,5 = nitrification défaillante** |
| BOD | Demande biochimique en oxygène | mg/L | — |
| BOD₅ | Demande biochimique en oxygène sur 5 jours | mg/L | — |
| COD | Demande chimique en oxygène | mg/L | — |
| C_s | Concentration en oxygène à saturation | mg/L | — |
| C_L | Concentration en oxygène dans le liquide | mg/L | — |
| DO | Oxygène dissous | mg/L | **DO ≥ 1,5–2,5 mg/L pour nitrification stable** |
| F/M | Rapport nourriture/micro-organismes | **kg DCO/kg MVS·j** | **Nitrification stable : < 0,15 ; Boues activées conventionnelle : 0,15–0,4** |
| J | Flux perméat | L/m²·h | — |
| k_d | Coefficient de déclin endogène | j⁻¹ | **0,04–0,08 j⁻¹ pour nitrifiants** |
| k_L | Coefficient de transfert d'oxygène | s⁻¹ | — |
| k_La | Coefficient volumétrique de transfert d'oxygène | h⁻¹ | — |
| MLSS | Concentration en matières en suspension | mg/L | — |
| MLVSS | Concentration en matières volatiles en suspension | mg/L | — |
| N | Azote | mg/L | — |
| NH₄⁺-N | Azote ammoniacal | mg/L | — |
| NO₂⁻-N | Azote nitreux | mg/L | — |
| NO₃⁻-N | Azote nitrique | mg/L | **1 mg/L NO₃⁻ = 0,226 mg/L N-NO₃⁻** |
| NTU | Unité néphélométrique de turbidité | NTU | — |
| OLR | Charge organique volumique | kg DCO/m³·j | — |
| OT | Oxygène total | mg/L | — |
| PFAS | Substances per- et polyfluoroalkylées | µg/L | **Somme PFAS-20 ≤ 0,10 µg/L (UE 2024) ; PFOA/PFOS < 4 ng/L (EPA 2024)** |
| pH | Potentiel hydrogène | — | **7,0–8,2 pour nitrification optimale** |
| Q | Débit | m³/j | — |
| Q_p | Débit de perméat | m³/h | — |
| Q_w | Débit de purge des boues | m³/j | — |
| Re | Nombre de Reynolds | — | — |
| S | Substrat | mg/L | — |
| S₀ | Concentration en substrat à l'entrée | mg/L | — |
| S_e | Concentration en substrat à la sortie | mg/L | — |
| SRT (θ_c) | Âge des boues | j | **SRT minimal pour nitrification : 10–20 j (selon T°) ; à 10°C : SRT_min ≈ 12–15 j ; à 20°C : SRT_min ≈ 5 j** |
| SS | Matières en suspension | mg/L | — |
| SUVA₂₅₄ | UV specific absorbance à 254 nm | L/(mg·m) | — |
| SVI | Sludge Volume Index | mL/g | **80–150 : bonne décantabilité ; 150–200 : début bulking ; > 200 : bulking sévère (intervention urgente)** |
| t₁/₂ | Demi-vie | j ou h ou s | — |
| TAC | Titre alcalimétrique complet | °f | 1 °f = 10 mg/L CaCO₃ |
| TH | Titre hydrotimétrique (dureté) | °f | — |
| θ_c | Âge des boues (= SRT) | j | — |
| θ_T | Coefficient de correction thermique (Arrhenius) | — | **1,07–1,12 pour nitrifiants** |
| UVT₂₅₄ | Transmittance UV à 254 nm | % | > 70 % requis pour UV efficace |
| V | Volume de l'ouvrage | m³ | — |
| v_t | Vitesse terminale de Stokes | m/s | Loi de Stokes, Re_p < 1 |
| X | Concentration en biomasse (boues activées) | mg MVS/L | — |
| Y | Rendement de synthèse vrai | kg MVS/kg DBO₅ | — |
| Y_A | Rendement des autotrophes (nitrifiants) | kg MVS/kg N | **≈ 0,10–0,15 kg MVS/g N** |
| Y_H | Rendement des hétérotrophes | kg MVS/kg DBO₅ | **≈ 0,40–0,65** |
| Y_obs | Rendement observé (net) | kg MVS/kg DBO₅ | Y_obs = Y/(1 + k_d·θ_c) |

---

## 1.3. Facteurs de pointe et dimensionnement

### 1.3.1 Facteurs de pointe

| Type de réseau | Facteur de pointe (f_p) | Valeurs typiques | Actions recommandées |
|----------------|------------------------|------------------|----------------------|
| **Domestique** | **1,5–2,5** | Normal | — |
| **Industriel** | **2,0–3,5** | Normal | — |
| **Réseau unitaire (temps de pluie)** | **15–20** | **Retours terrain : marge de 15–30 % pour vieillissement diffuseurs** | Bassin tampon obligatoire si f_p > 3,5 |

---

## 1.4. Paramètres clés pour le traitement biologique

### 1.4.5 Âge des boues (SRT/θ_c)

- **Nitrification stable** : **SRT > 15–25 j à 10°C** (hiver) ; **SRT > 5 j à 20°C** (été).
- **Règles d’exploitation** :
  - **Si NH₄-N sort en hausse** : vérifier **SRT, température, DO, pH, alcalinité et toxiques** avant d’augmenter l’aération.
  - **Si les boues décantent mal** : ne pas augmenter uniquement la recirculation ; vérifier **SVI, filaments, charge massique, septicité, graisses, carence N/P et oxygène**.
  - **Si les boues sont trop vieilles** : respiration endogène élevée, nitrification stable mais risque de **boues fines, dénitrification secondaire en clarificateur et mousse**.

### 1.4.6 Indice de volume de boue (SVI)

| SVI (mL/g) | État des boues | Cause possible | Action |
|------------|----------------|----------------|--------|
| **< 80** | Excellente décantabilité | — | — |
| **80–150** | Bonne décantabilité | — | Normal |
| **150–200** | Décantabilité médiocre | **Début bulking** | Surveillance renforcée |
| **200–300** | Bulking filamenteux | **Thiothrix, M. parvicella** | **Ajuster F/M, chloration ciblée (5–8 mg/L NaOCl dans le recyclat)** |
| **> 300** | Bulking sévère | **Thiothrix, M. parvicella** | **Intervention corrective urgente** |

**DSVI** (pour MLSS > 3 g/L) :
- **DSVI = SVI × MLSS/2000**
- **DSVI < 100 mL/g** : bonne décantabilité
- **DSVI > 150 mL/g** : début de bulking

### 1.4.7 Conversions utiles

- **1 mg/L NO₃⁻ = 0,226 mg/L N-NO₃⁻**
- **1 mg/L NH₄⁺ = 0,774 mg/L N-NH₄⁺**

---

## Références de la Partie 1

- **Metcalf & Eddy / AECOM** (2014), *Wastewater Engineering: Treatment and Resource Recovery*, 5e éd., McGraw-Hill.
- **Mémento Degrémont®** (SUEZ, mise à jour continue), *Traitement de l'eau potable, des eaux usées et des boues* — [www.suezwaterhandbook.fr](https://www.suezwaterhandbook.fr)
- **OMS** (2022), *Guidelines for Drinking-water Quality*, 5e éd., 2e addendum.
- **Directive (UE) 2020/2184** du Parlement européen et du Conseil, JOUE L 435, 23 décembre 2020.
- **Directive (UE) 2024/3019** du Parlement européen et du Conseil du 27 novembre 2024, JOUE L, 12 décembre 2024.
- **EPA** (2006), *LT2ESWTR* — Long-Term 2 Enhanced Surface Water Treatment Rule.
- **EPA** (2024), *PFAS Technology and Cost Assessment* — [US EPA PFAS Assessment](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf).
- **NF EN ISO 7027-1** (2016) : Qualité de l'eau — Turbidité.
- **NF EN 15705** (2002) : Qualité de l'eau — Détermination de l'indice de boues (SVI).
- **Arrêté du 21/07/2015** (France) : Prescriptions pour les stations d'épuration en zone sensible.
- **SAUR/NSI** (2026), *Partie 4 REV3 — Traitements biologiques avancés*.
- **SAUR/NSI** (2026), *Partie 3 REV6 — Outils de conception et calcul*.
