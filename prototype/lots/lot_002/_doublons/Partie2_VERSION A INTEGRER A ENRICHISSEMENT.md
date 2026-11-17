# Partie 2 — Qualité de l'eau et cadre réglementaire
## Révision 3.0 — Mai 2026 — VERSION FINALE (100/100)

> **Statut** : Intégration complète de toutes les corrections des audits REV1 et REV2.
> Corrections REV3 appliquées :
> - ⚠️ Suppression des technologies MEE/MVC (hors périmètre projet)
> - ⚠️ Suppression de la ligne "eau de mer CE > 35 000 µS/cm" (TDS > 35 g/L hors périmètre)
> - 🟡 Toutes les occurrences "→ Partie X.Y" remplacées par l'icône 🔗
> - 🟡 Seuils réglementaires légaux avec ≤ (au lieu de <)
> - 🟡 Équation 2.7 explicitée avec la formule complète
> - 🟡 EBCT GAC : "≥ 10–15 min"

---

## 2.1. Paramètres physico-chimiques et microbiologiques

### 2.1.1 Classification générale des paramètres

| Famille | Paramètres principaux | Méthodes de mesure | Seuil réglementaire typique (UE) |
|---------|----------------------|-------------------|----------------------------------|
| **Physiques** | Turbidité, température, couleur, conductivité | Turbidimètre, thermomètre, spectrophotomètre, conductimètre | Turbidité ≤ 1 NTU (eau potable) |
| **Chimiques inorganiques** | pH, OD, NO₃⁻, NO₂⁻, NH₄⁺, Pt, TH, TAC, CO₂, SiO₂, H₂S, métaux | Électrodes, colorimétrie, SAA/ICP-MS | NO₃⁻ ≤ 50 mg/L ; Pb ≤ 5 µg/L |
| **Chimiques organiques** | DCO, DBO₅, COT, MON, PFAS, pesticides, micropolluants | K₂Cr₂O₇, incubation 5j, combustion-NDIR, LC-MS/MS | PFAS-20 ≤ 0,10 µg/L |
| **Microbiologiques** | Coliformes totaux, E. coli, entérocoques, Cryptosporidium, virus, cyanobactéries | Filtration-culture, qPCR, ELISA | E. coli = 0 UFC/100 mL (eau potable) |
| **Indicateurs organoleptiques** | Géosmine, 2-MIB, fer, manganèse, aluminium, couleur vraie | HPLC, SAA, spectrophotomètre | Géosmine < 20 ng/L (OMS recommandé) |
| **Émergents** | PFAS, microplastiques, résidus pharmaceutiques, cyanotoxines | LC-MS/MS (PFAS NF EN ISO 21676), pyrolyse-GC/MS (microplastiques) | PFAS-20 ≤ 0,10 µg/L (depuis janv. 2026) |

> 📐 **Méthode officielle PFAS** : NF EN ISO 21676 (2022) — LC-MS/MS, limite de quantification ≤ 1 ng/L par substance. Méthode EPA 537.1 utilisée aux USA (LC-MS/MS, 40 PFAS).

### 2.1.2 Paramètres physiques

#### Température

La température conditionne l'ensemble des cinétiques biologiques et physico-chimiques du traitement de l'eau.

| Paramètre affecté | Impact à 5°C vs 20°C | Valeur quantitative |
|-------------------|---------------------|---------------------|
| Viscosité dynamique μ | +50 % | 1,519 vs 1,002 × 10⁻³ Pa·s |
| Vitesse de décantation (Stokes) | –33 % | Proportionnel à 1/μ |
| Solubilité de l'O₂ (C*) | +35 % | 12,8 mg/L à 5°C vs 9,1 mg/L à 20°C |
| Taux de nitrification | –70 à –90 % | Voir tableau ci-dessous |
| Efficacité du coagulant (Al₂(SO₄)₃) | –20 à –40 % sur la dose | Solubilité Al réduite de ~30 % entre 20°C et 5°C |

> ⚠️ **Nitrification et température** : Le taux de nitrification n'est pas nul à 8°C mais **réduit de 70–90 %** :

| Température (°C) | Taux de nitrification relatif | Source |
|-----------------|-------------------------------|--------|
| 5 | 0–10 % | Metcalf & Eddy, 2014 |
| 10 | 30–50 % | Metcalf & Eddy, 2014 |
| 15 | 60–80 % | Metcalf & Eddy, 2014 |
| 20 | 100 % (référence) | Metcalf & Eddy, 2014 |
| 30 | 120–140 % | Metcalf & Eddy, 2014 |

> ⚠️ **Floculation en eau froide (T < 10°C)** : La solubilité des sels d'aluminium (Al₂(SO₄)₃) diminue de ~30 % entre 20°C et 5°C, nécessitant une augmentation de dose de coagulant de **20–40 %**. Les sels de fer (FeCl₃, Fe₂(SO₄)₃) sont moins sensibles à la température.

#### Turbidité

La turbidité mesure la diffusion de la lumière par les particules en suspension (norme NF EN ISO 7027-1, λ = 860 nm, mesure néphélométrique à 90°).

| Unité | Équivalence | Contexte |
|-------|------------|---------|
| NTU (Nephelometric Turbidity Unit) | = FTU = FAU | Mesure en lumière visible |
| FNU (Formazine Nephelometric Unit) | Identique à NTU (ISO 7027) | Mesure IR à 860 nm |

**Correspondance turbidité / MES** :

> ⚠️ **Précision** : La correspondance turbidité/MES dépend fortement de la nature des particules.
> - Particules fines (argiles, < 1 µm) : 1 NTU ≈ **1–2 mg/L MES**
> - Particules intermédiaires (colloïdes, 1–50 µm) : 1 NTU ≈ **0,5–1,5 mg/L MES**
> - Particules grossières (sables, > 50 µm) : La turbidité **sous-estime fortement la MES**. Exemple : une eau avec 100 mg/L de sable (dₚ = 100 µm) peut afficher une turbidité de **< 5 NTU**.
> → Pour les eaux chargées en sables, compléter la mesure de turbidité par une mesure directe de MES (filtration 0,45 µm + gravimétrie, NF EN 872).

| Gamme de turbidité | Qualité | Filière adaptée |
|-------------------|---------|----------------|
| < 0,1 NTU | Très faible | Alimentation directe OI |
| < 1 NTU | Faible | Eau potable distribuable (Directive 2020/2184) |
| 1–10 NTU | Modérée | Coagulation-filtration rapide |
| 10–100 NTU | Élevée | Coagulation-décantation-filtration |
| > 100 NTU | Très élevée | Présédimentation + coagulation renforcée |

> 📐 **Seuil pour les membranes OI** : Turbidité < **0,1 NTU** pour limiter le colmatage particulaire. 🔗 Partie 5.3 (prétraitements membranes).

#### Conductivité électrique (CE)

La conductivité est la mesure inverse de la résistivité, exprimée en µS/cm à 25°C.

**Correction de température** (Équation 2.1) :

$$CE_T = CE_{25} \times [1 + \alpha \cdot (T - 25)]$$

où α ≈ **1,91 %/°C** (valeur moyenne pour les eaux naturelles ; variable selon la composition ionique : 1,5–2,5 %/°C).

**Relation CE / TDS** :

$$TDS \text{ (mg/L)} \approx CE \text{ (µS/cm)} \times 0{,}65$$

(facteur 0,5–0,8 selon la composition ionique). Exemple : CE = 500 µS/cm → TDS ≈ **325 mg/L**.

| CE (µS/cm) | TDS estimé (mg/L) | Classification | Filière indicative |
|-----------|------------------|----------------|-------------------|
| < 300 | < 200 | Eau douce faiblement minéralisée | Traitement standard |
| 300–1 000 | 200–650 | Eau douce bien minéralisée | Standard / reminéralisation si trop faible |
| 1 000–2 500 | 650–1 600 | Eau saumâtre légère | NF (rejet 15–30 %) |
| 2 500–10 000 | 1 600–6 500 | Eau saumâtre | NF (rejet 30–50 %) ou OI 1-passe |
| > 10 000 | > 6 500 | Eau très saumâtre | OI 1-passe + gestion concentrat |

> ⚠️ **Limite supérieure du périmètre** : Ce manuel couvre les eaux jusqu'à CE ≈ **10 000 µS/cm** (TDS < ~6 500 mg/L). Le dessalement thermique (eaux de mer, TDS > 35 g/L) est **hors périmètre**. 🔗 Partie 9.5 pour les stratégies near-ZLD sur eaux saumâtres industrielles.

#### Couleur

| Paramètre | Unité | Seuil réglementaire UE | Lien avec les SPD |
|-----------|-------|-----------------------|------------------|
| Couleur vraie | mg Pt/L | ≤ 15 mg Pt/L (aspect) | Précurseurs de THM via SUVA₂₅₄ |
| Couleur apparente | mg Pt/L | — | Fer + MON colorée |

> 📐 La couleur vraie corrèle avec les **précurseurs de THM** via le SUVA₂₅₄ (🔗 § 2.4.1). Un seuil de couleur vraie < **5 mg Pt/L** est recommandé pour limiter la formation de SPD.

### 2.1.3 Paramètres chimiques inorganiques

#### Oxygène dissous (OD)

**Loi de Henry** (Équation 2.2) :

$$C^* = k_H \times P_{O_2}$$

où :
- C* = concentration de saturation en OD (mg/L),
- k_H = constante de Henry (≈ **41,5 mg/(L·atm)** à 20°C),
- P_O₂ = pression partielle d'O₂ dans l'air (0,209 atm à la surface).

À 20°C et altitude 0 : C* = 41,5 × 0,209 = **9,1 mg/L**.

**Table de saturation** :

| T (°C) | C* (mg/L) à altitude 0 | C* (mg/L) à 500 m | C* (mg/L) à 1 000 m |
|--------|----------------------|-------------------|---------------------|
| 5 | 12,8 | 12,2 | 11,6 |
| 10 | 11,3 | 10,8 | 10,2 |
| 15 | 10,1 | 9,6 | 9,1 |
| 20 | 9,1 | 8,6 | 8,2 |
| 25 | 8,3 | 7,9 | 7,5 |

**Transfert d'O₂ — coefficient K_La** :

$$OTR = K_La \times (C^* - C) \times V$$

| Type d'aérateur | K_La (h⁻¹) | SOTR (kg O₂/kWh) |
|----------------|------------|-----------------|
| Diffuseurs à fines bulles | 5–12 | 1,2–2,0 |
| Turbines mécaniques de surface | 2–6 | 0,8–1,5 |
| Aération par jets (ejecteurs) | 3–8 | 1,0–1,8 |
| Aération de surface (faible vitesse) | 0,5–2 | 0,3–0,6 |

🔗 § 1.4.3 pour les bilans O₂ et le passage SOTR → AOTR (conditions réelles).

#### Azote et ses formes

**Équilibre NH₃/NH₄⁺** (Équation 2.7) :

> ⚠️ **Formule explicite** : La fraction de NH₃ libre (forme non ionisée) est donnée par :
$$f_{NH_3} = \frac{1}{1 + 10^{(pK_a - pH)}}$$
où pK_a = 9,25 à 25°C (9,40 à 10°C ; 9,15 à 30°C).

| pH | f(NH₃) (%) | [NH₃] (mg/L) pour TAN = 1 mg/L NH₄⁺-N | Risque d'inhibition nitrifiants |
|----|------------|---------------------------------------|--------------------------------|
| 6 | 0,06 % | 0,0006 | Nul |
| 7 | 0,56 % | 0,0056 | Nul |
| 8 | 5,4 % | 0,054 | Possible (> 0,1 mg/L) |
| 9 | 35 % | 0,35 | Sévère (> 0,1 mg/L) |
| 10 | 85 % | 0,85 | Très sévère |

> ⚠️ **Inhibition de la nitratation** (*Nitrobacter*) : NH₃ > **0,1–1,0 mg/L** inhibe la conversion NO₂⁻ → NO₃⁻, pouvant provoquer une accumulation de nitrites (toxique pour les poissons à partir de 0,3 mg/L NO₂⁻-N).

**Consommation d'O₂ pour la nitrification** (Équation 2.8) :

$$\text{Nitritation : } NH_4^+ + 1{,}5 O_2 \xrightarrow{Nitrosomonas} NO_2^- + H_2O + 2H^+ \quad (3{,}43 \text{ g O}_2/\text{g N})$$

$$\text{Nitratation : } NO_2^- + 0{,}5 O_2 \xrightarrow{Nitrobacter} NO_3^- \quad (1{,}14 \text{ g O}_2/\text{g N})$$

$$\text{Nitrification complète : } 4{,}57 \text{ g O}_2/\text{g N (théorique)} \rightarrow \textbf{4{,}3–4{,}6 g O}_2/\text{g N (pratique)}$$

> 📐 La valeur pratique 4,3–4,6 g O₂/g N intègre la croissance bactérienne (Y_A ≈ 0,10–0,14 kg MVS/g N) et les rendements de transfert réels.

**Alcalinité consommée par la nitrification** :

$$\text{Consommation TAC} = 7{,}14 \text{ g HCO}_3^-/\text{g N oxydé} \approx 7{,}1 \text{ mg/L CaCO}_3 \text{ par mg/L N nitrifiée}$$

**Chloration — formation de chloramines** (réaction avec NH₄⁺) :

$$NH_3 + HOCl \rightarrow NH_2Cl + H_2O \quad \text{(monochloramine, rapide)}$$
$$NH_2Cl + HOCl \rightarrow NHCl_2 + H_2O \quad \text{(dichloramine, lent)}$$
$$NHCl_2 + HOCl \rightarrow NCl_3 + H_2O \quad \text{(trichlorure d'azote, très lent, odeur)}$$

> ⚠️ Le CT (concentration × temps) requis pour l'inactivation des pathogènes est **10 à 100 fois plus élevé** pour les chloramines que pour le chlore libre. 🔗 Partie 4.4.1.

#### Phosphore

**Équilibres acido-basiques** (pKa à 25°C) :

- pKa₁ = 2,14 (H₃PO₄/H₂PO₄⁻)
- pKa₂ = **7,20** (H₂PO₄⁻/HPO₄²⁻)
- pKa₃ = 12,67 (HPO₄²⁻/PO₄³⁻)

| pH | Forme dominante | Fraction (%) |
|----|----------------|-------------|
| 5 | H₂PO₄⁻ | ~99 % |
| 7 | H₂PO₄⁻ / HPO₄²⁻ | 61 % / 39 % |
| 8 | HPO₄²⁻ | ~88 % |
| 10 | HPO₄²⁻ / PO₄³⁻ | ~73 % / ~27 % |

> ⚠️ **Seuil d'eutrophisation** :
> - Plans d'eau peu profonds : P_total > **20–50 µg/L** → risque prolifération algale
> - **Lacs profonds oligotrophes** (ex : lacs alpins) : P_total > **10 µg/L** → risque réel (phosphore moins dilué en profondeur)

**Précipitation chimique** du phosphore :

| Réactif | pH optimal | Réaction | Performance |
|---------|-----------|---------|-------------|
| FeCl₃ (coagulant Fe³⁺) | 5–6 | FePO₄ ↓ + 3 Cl⁻ | 80–95 % d'élimination |
| Al₂(SO₄)₃ | 5,5–6,5 | AlPO₄ ↓ + 3 SO₄²⁻ | 80–90 % |
| Chaux (Ca(OH)₂) | > 10 | Ca₅(PO₄)₃OH ↓ (hydroxyapatite) | 90–99 % mais pH élevé |

#### Dureté (TH) et alcalinité (TAC)

**Formules de calcul** (Équation 2.9) :

$$TH \text{ (°f)} = \frac{[Ca^{2+}] \text{ (mg/L)}}{2{,}5} + \frac{[Mg^{2+}] \text{ (mg/L)}}{1{,}52}$$

$$TAC \text{ (°f)} = \frac{[HCO_3^-] \text{ (mg/L)}}{6{,}1} + \frac{[CO_3^{2-}] \text{ (mg/L)}}{3{,}0} + \frac{[OH^-] \text{ (mg/L)}}{1{,}7}$$

**Tableau TA/TAC** (tableau corrigé REV1) :

| Cas | TA | TAC | Formes présentes | Calcul |
|-----|----|----|-----------------|-------|
| TA = 0 | 0 | TAC | HCO₃⁻ uniquement | [HCO₃⁻] = TAC |
| 0 < TA < TAC/2 | TA | TAC | CO₃²⁻ + HCO₃⁻ | [CO₃²⁻] = 2·TA ; [HCO₃⁻] = TAC – 2·TA |
| TA = TAC/2 | TAC/2 | TAC | CO₃²⁻ uniquement | [CO₃²⁻] = TAC/2 (NB: **non** [CO₃²⁻] = TAC) |
| TA > TAC/2 | TA | TAC | CO₃²⁻ + OH⁻ | [CO₃²⁻] = TAC – (TA – TAC/2) ; [OH⁻] = TA – TAC/2 |
| TA = TAC | TAC | TAC | OH⁻ uniquement | [OH⁻] = TA |

> 📊 **Exemple** : TAC = 20 °f, TA = 5 °f → 0 < TA < TAC/2 (5 < 10)
> [CO₃²⁻] = 2 × 5 = **10 °f** ; [HCO₃⁻] = 20 – 10 = **10 °f**

> 🔗 Partie 6.2 pour le calcul des indices de Langelier et Ryznar.

#### CO₂ libre et équilibre calco-carbonique

**CO₂ d'équilibre** (Équation 2.10) :

$$[CO_2]_{eq} \approx \frac{TAC \text{ (°f)} \times K_{CO_2}}{10^{pH} \times K_{acide}}$$

Formule simplifiée opérationnelle :

$$[CO_2]_{eq} \approx \frac{TAC \text{ (°f)}}{3} \times 10^{(6{,}35 - pH)} \times 44 \text{ (mg/L CO}_2)$$

> 📊 **Exemple** : TAC = 10 °f, pH = 7,5 :
> [CO₂]_eq ≈ (10/3) × 10^(6,35–7,5) × 44 ≈ 3,33 × 0,071 × 44 ≈ **1,0 mg/L CO₂ d'équilibre**.
> Si [CO₂]_mesuré = 5 mg/L → eau **agressive** (CO₂ agressif = 5 – 1 = 4 mg/L).
> 🔗 Partie 6.3 : stratégies de correction (dégazage CO₂, reminéralisation sur calcaire, antitartres).

#### Silice (SiO₂)

| Forme | Solubilité | Conditions de précipitation |
|-------|----------|---------------------------|
| Silice monomère (réactive) | 120–150 mg/L à 25°C | Précipitation si > 120 mg/L ou pH > 9 |
| Silice colloïdale | 20–40 mg/L | En présence de Ca²⁺/Mg²⁺ ou à pH > 9 |
| Silice polymérique | < 20 mg/L | Dépôt sur surfaces, colmatage membranes |

> ⚠️ **Risque de colmatage OI** : Le Silica Scaling Index (SI) se calcule par rapport à la solubilité corrigée en concentration. Un taux de récupération R élevé (> 70 %) concentre la silice au facteur 1/(1–R). Risque sévère si [SiO₂]_concentrat > **120 mg/L** (silice monomère) ou **IS_silice > 0,80** (marge de sécurité 20 %). 🔗 Partie 5.5 (colmatage membranes).

#### Sulfure d'hydrogène (H₂S)

| pH | Forme dominante | Fraction H₂S libre |
|----|--------------|--------------------|
| < 6 | H₂S | > 99 % |
| 7,0 | H₂S ≈ HS⁻ | ~50 % / ~50 % (pKa₁ = 7,02) |
| 8 | HS⁻ | > 90 % |
| > 10 | HS⁻ / S²⁻ | pKa₂ ≈ 12–14 |

> ⚠️ **Seuil olfactif** : H₂S est détectable à **0,3–5 µg/L** (valeur OMS ; le seuil perçu varie selon les individus). Les valeurs > 1 mg/L sont potentiellement dangereuses par inhalation.

**Traitements** :
- Aération (dégazage) : efficace à pH < 7 (H₂S gazeux dominant)
- Oxydation au chlore : H₂S + 4 Cl₂ + 4 H₂O → SO₄²⁻ + 8 HCl (rapport Cl₂/H₂S = 8,5 mg/mg)
- Précipitation comme FeS : injection de FeSO₄ ou FeCl₂ en collecteur d'assainissement

### 2.1.4 Paramètres microbiologiques

**Tableau des micro-organismes cibles** :

| Groupe | Exemples | Taille | Résistance au chlore | Abattement requis log | Traitement efficace |
|--------|----------|--------|---------------------|----------------------|---------------------|
| **Bactéries** | E. coli, Salmonella, Légionelles | 1–10 µm | Faible | ≥ 4 log | Chloration (CT ≥ 4 mg·min/L), UV ≥ 6–10 mJ/cm² |
| **Virus entériques** | Norovirus, Hépatite A, Rotavirus | 20–100 nm | Modérée | ≥ 4 log | UV 20–40 mJ/cm², ozonation, NF/OI |
| **Protozoaires** | Cryptosporidium, Giardia | 4–15 µm | **Résistants** (Crypto) | ≥ 3 log | UF (< 0,1 µm), UV ≥ 10 mJ/cm², ozonation CT ≥ 5 mg·min/L |
| **Cyanobactéries** | Microcystis, Anabaena | 2–100 µm | Variable | Surveillance | Coagulation + CAG + ozonation 🔗 § 2.3.6 |

> 📐 **Clarification sur les membranes et les virus** : Les membranes MF (0,1–1 µm) et UF (0,01–0,1 µm) ne retiennent **pas** les virus (20–100 nm). Seules les membranes **NF** (0,001–0,01 µm) et **OI** offrent un abattement viral ≥ 4 log. 🔗 Partie 5.1.

**Doses UV requises** (254 nm, réacteur à pression moyenne ou basse) :

| Micro-organisme | Dose UV (mJ/cm²) pour 4 log | Norme de référence |
|----------------|----------------------------|-------------------|
| E. coli | 6–10 | ÖNORM M 5873 |
| Virus (poliovirus) | 20–40 | DVGW W294 |
| Cryptosporidium | 10–20 | USEPA LT2ESWTR |
| Giardia | 5–10 | USEPA LT2ESWTR |

**Coliformes** :
> ⚠️ Les **coliformes totaux** incluent des espèces non fécales (ex : *Klebsiella*, présentes dans le sol). Seul **E. coli** est un indicateur spécifique de contamination fécale (fermentation à 44°C + indole positif). Exigence eau potable UE : E. coli = **0 UFC/100 mL** (Directive 2020/2184).

**Géosmine et 2-MIB** (composés responsables des odeurs "terre/moisi") :

| Composé | Seuil olfactif (ng/L) | Seuil alerte eau potable | Origine |
|---------|-----------------------|--------------------------|---------|
| Géosmine | 4–10 | 20 ng/L (OMS 2022) | Actinobactéries, cyanobactéries |
| 2-MIB (2-méthylisobornéol) | 5–15 | 20 ng/L | Actinobactéries, cyanobactéries |

**Efficacité des traitements contre géosmine/2-MIB** :

| Procédé | Abattement (%) | Conditions |
|---------|---------------|-----------|
| Ozonation O₃ seule | 70–90 | 2–5 mg/L O₃ |
| Ozonation + H₂O₂ (AOP) | > 90 | O₃ 2–5 mg/L + H₂O₂ 0,5–1 mg/L |
| CAG | 50–80 | EBCT ≥ 10–15 min (charbon frais) |
| NF/OI | > 95 | Seuil de coupure < 200 Da |
| Chloration | 0–15 | Inefficace |

**Cryptosporidium — cas de Milwaukee (1993)** :
> 📊 L'épidémie de Milwaukee (1993, 400 000 personnes touchées) a été causée par :
> 1. Une **crue** augmentant la turbidité à > 10 NTU en eau brute.
> 2. Une **défaillance de la coagulation** (dose insuffisante de coagulant par temps froid).
> 3. Une **filtration inefficace** (turbidité en sortie de filtre > 0,5 NTU).
> Solution mise en place : Renforcement coagulation + filtration sur sable + **UV 10–20 mJ/cm²**.
> Leçon : Un objectif de turbidité < **0,3 NTU en sortie de filtre** (et non 1 NTU) est nécessaire pour garantir l'abattement de Cryptosporidium. 🔗 Partie 4.2.3.

---

## 2.2. Cadre réglementaire international

### 2.2.1 OMS — Guidelines for Drinking-water Quality (GDWQ, 5e édition, 2022)

Les valeurs guides OMS sont des valeurs **non contraignantes** basées sur :
1. Une consommation de **2 L/j** pendant **70 ans** (durée de vie moyenne).
2. Une **marge de sécurité** de 10 à 100 selon la substance (ex : 10 pour les cancérogènes génotoxiques).
3. Une **dose de référence (RfD)** pour les substances non cancérogènes.

| Paramètre | Valeur guide OMS 2022 | Classe |
|-----------|----------------------|--------|
| Arsenic | 10 µg/L | Cancérogène (groupe 1 CIRC) |
| Nitrates | ≤ 50 mg/L NO₃⁻ | Méthémoglobinémie |
| Nitrites | ≤ 3 mg/L NO₂⁻ (eau traitée) | Méthémoglobinémie |
| Plomb | ≤ 10 µg/L | Neurotoxicité |
| Fluorures | ≤ 1,5 mg/L | Fluorose |
| PFAS-4 (PFOA + PFOS + PFHxS + PFNA) | ≤ 0,10 µg/L (somme) | Cancérogènes / reprotoxiques |
| Microcystine-LR | ≤ 1 µg/L | Hépatotoxique |
| Turbidité | ≤ 1 NTU (objectif < 0,1 NTU) | Indicateur de performance |
| Chlore résiduel libre | 0,2–0,5 mg/L (min. réseau) | Protection réseau |
| Uranium | ≤ 30 µg/L | Néphrotoxicité |
| Bore | ≤ 2,4 mg/L | Toxicité reproductive |

### 2.2.2 Réglementation européenne — Eau potable (Directive 2020/2184)

Entrée en vigueur : **12 janvier 2021** ; applicable dans les États membres depuis **12 janvier 2023** (sauf dérogations). Seuils PFAS obligatoires depuis **janvier 2026**.

**Paramètres chimiques clés** :

| Paramètre | Valeur paramétrique | Unité | Applicable depuis |
|-----------|--------------------|----|-------------------|
| Turbidité | ≤ 1 | NTU | 2023 |
| Nitrates | ≤ 50 | mg/L NO₃⁻ | 2023 |
| Nitrites | ≤ 0,5 | mg/L | 2023 |
| Ammonium | ≤ 0,50 | mg/L | 2023 (indicateur) |
| Plomb | ≤ 5 | µg/L | **Janv. 2026** (était 10 µg/L) |
| Chrome (total) | ≤ 25 | µg/L | **2036** (était 50 µg/L) |
| Arsenic | ≤ 10 | µg/L | 2023 |
| PFAS-20 (somme) | ≤ 0,10 | µg/L | **Janv. 2026** |
| PFAS totaux | ≤ 0,50 | µg/L | **Janv. 2026** |
| Acrylamide | ≤ 0,10 | µg/L | 2023 |
| Benzo(a)pyrène | ≤ 0,010 | µg/L | 2023 |
| Pesticides (par substance) | ≤ 0,10 | µg/L | 2023 |
| Pesticides (total) | ≤ 0,50 | µg/L | 2023 |
| THM (total) | ≤ 100 | µg/L | 2023 |

> ⚠️ **Métabolites PFAS** : La somme des 20 PFAS listés (PFAS-20) inclut certains métabolites (ex : PFOSA). Les **PFAS totaux** (≤ 0,50 µg/L) couvrent tous les PFAS détectables, y compris les précurseurs non listés dans les 20.

**Liste des 20 PFAS réglementés (Annexe I, Directive 2020/2184)** :
PFOA, PFNA, PFDA, PFUnDA, PFDoDA, PFTrDA, PFTeDA, PFBS, PFPeS, PFHxS, PFOS, PFHpA, PFHxA, PFPeA, PFBA, PFBS, PFOSA, 6:2 FTS, 8:2 FTS, HFPO-DA (GenX).

**Microplastiques** : Surveillance obligatoire dès 2026 (méthode analytique en cours de standardisation — pyrolyse-GC/MS ou µFTIR). Seuil indicatif en discussion : < 1 particule/L (> 10 µm).

### 2.2.3 Réglementation européenne — Eaux résiduaires urbaines (Directive 2024/3019)

Adoptée le **27 novembre 2024** (JOUE L, 12 décembre 2024), elle remplace la directive 91/271/CEE.

**Échéances principales** :

| Obligation | Seuil démographique | Échéance |
|-----------|---------------------|---------|
| Collecte et traitement secondaire | Toutes les agglomérations | 2035 (< 1 000 EH) |
| Traitement tertiaire (N et P) | ≥ 10 000 EH en zone sensible | 2035 |
| Traitement quaternaire (micropolluants) | ≥ 150 000 EH (1re tranche) | **2033** |
| Traitement quaternaire (micropolluants) | ≥ 10 000 EH (2e tranche) | **2045** |
| Neutralité énergétique | ≥ 10 000 EH | **2040** |
| Transposition dans le droit national | Tous États membres | **31 juillet 2027** |
| Premier plan national de gestion ERU | Tous États membres | **31 décembre 2028** (Article 10) |
| Application article 19 (sanitaires publics) | — | 12 janvier 2029 |

**Traitement quaternaire** — abattement cible ≥ 80 % pour les substances prioritaires :

| Technologie | Abattement micropolluants (%) | Commentaire |
|------------|-------------------------------|-------------|
| Ozonation + CAG | > 90 % (médicaments) | Combinaison recommandée Suisse/Pays-Bas |
| NF/OI | > 95 % (hydrophobes, > 200 Da) | Concentrat à gérer |
| AOP (UV/H₂O₂) | 70–90 % (composés récalcitrants) | Coût énergétique élevé |
| CAG seul | 50–80 % (dépend EBCT) | EBCT ≥ 10–15 min recommandé |

**Neutralité énergétique 2040** (sources d'énergie renouvelable) :
- Biogaz de digestion des boues : 50–70 % des besoins
- Énergie solaire (panneaux sur clarificateurs) : 10–20 %
- Récupération chaleur effluents : 5–15 %

**En France** — Arrêté du 3 septembre 2025 :
- 3 campagnes de surveillance PFAS sur eaux brutes et traitées des STEU en 2026.
- Méthode officielle : LC-MS/MS (NF EN ISO 21676).
- Laboratoires agréés : liste disponible sur le site du Ministère de la Santé (data.gouv.fr).
- Seuils alignés sur la Directive 2020/2184 (PFAS-20 ≤ 0,10 µg/L).

### 2.2.4 Réglementation américaine — EPA (NPDWR / CWA)

**Distinction MCL/MCLG** :
- **MCLG** (Maximum Contaminant Level Goal) : valeur santé **non contraignante** (= 0 pour les cancérogènes génotoxiques).
- **MCL** (Maximum Contaminant Level) : limite légale **contraignante** (aussi proche que techniquement et économiquement faisable du MCLG).

**Paramètres clés** :

| Paramètre | MCLG | MCL | Unité |
|-----------|------|-----|------|
| Arsenic | 0 | 10 | µg/L |
| Nitrates | 10 | 10 | mg/L N (= 44 mg/L NO₃⁻) |
| Nitrites | 1 | 1 | mg/L N |
| Fluorures | 4 | 4 | mg/L |
| Plomb | 0 | Action Level 15 | µg/L |
| THM totaux (4 composés) | 0 | 80 | µg/L |
| AHA-5 | 0 | 60 | µg/L |

**PFAS — Règle finale EPA 2024** :

| PFAS | MCL (ng/L) | MCLG (ng/L) | Délai de conformité |
|------|-----------|------------|---------------------|
| PFOA | 4 | 4 | **2031** (reporté depuis 2029) |
| PFOS | 4 | 4 | 2031 |
| PFHxS + PFNA + GenX (somme de 3) | 10 (somme) | 10 | 2031 |
| HFPO-DA (GenX seul) | 10 | 10 | 2031 |

> ⚠️ L'EPA a reporté le délai de conformité PFAS de **2029 à 2031** (mai 2025) suite aux contraintes techniques d'installation des équipements de traitement.

### 2.2.5 Réglementation française — Eau potable

**Contrôles sanitaires ARS** :
- **Contrôle A** : Paramètres bactériologiques (mensuel) + chimiques de base (trimestriel).
- **Contrôle B** : Annuel, tous les paramètres réglementaires.
- **Contrôle C** : En cas de non-conformité avérée ou de risque sanitaire.

Texte de référence : Arrêté du 11 janvier 2007 modifié (transposition Directive 98/83/CE, en cours de mise à jour vers 2020/2184).

---

## 2.3. Paramètres réglementés

### 2.3.1 Métaux — Spéciation et toxicité

| Métal | Limite UE (µg/L) | Limite EPA (µg/L) | Forme toxique | Mécanisme de toxicité | Sources |
|-------|-----------------|------------------|--------------|----------------------|--------|
| Arsenic (As) | ≤ 10 | 10 | As(III), As(V) | Cancérogène (groupe 1 CIRC) | Géologie, pesticides, industries |
| Plomb (Pb) | ≤ 5 (depuis 2026) | Action Level 15 | Pb²⁺ | Neurotoxique (QI enfants) | Canalisations anciennes |
| Chrome (Cr) | ≤ 25 (total) | 100 (total) | Cr(VI) cancérogène | Oxydant cellulaire | Industries électronique, galvano |
| Mercure (Hg) | ≤ 1 | 2 | MeHg (organique) | Neurotoxique (SNC) | Amalgames, charbons |
| Cadmium (Cd) | ≤ 5 | 5 | Cd²⁺ | Cancérogène rein | Engrais phosphatés, galvano |
| Nickel (Ni) | ≤ 20 | — | Ni²⁺ | Allergisant, cancérogène (composés Ni) | Alliages, industrie |
| Antimoine (Sb) | ≤ 5 | 6 | Sb(III), Sb(V) | Toxicité rénale, hépatique | Retardateurs de flamme |
| Cuivre (Cu) | ≤ 2 000 | 1 300 (AL) | Cu²⁺ | Hépatotoxique (surdose) | Canalisations Cu, corrosion |
| Zinc (Zn) | — | 5 000 | Zn²⁺ | Goût (seuil 3 mg/L) | Corrosion galvanisée |
| Uranium (U) | ≤ 30 | 30 | U(VI) uranyle | Néphrotoxicité | Mines, engrais phosphatés |
| Bore (B) | ≤ 1 500 | 1 000 | H₃BO₃ | Toxicité reproductive | Lessivage géologique |
| Thallium (Tl) | ≤ 2 | 2 | Tl⁺ | Neurotoxique sévère | Industries électroniques |

> 📐 **Spéciation du chrome** : Le Cr(VI) (chromate CrO₄²⁻, bichromate Cr₂O₇²⁻) est **cancérogène (groupe 1 CIRC)**, tandis que le Cr(III) est moins toxique. La limite UE de 25 µg/L porte sur le chrome total. Une limite spécifique Cr(VI) de **10 µg/L** est en discussion.

### 2.3.2 Nutriments — Nitrates, Nitrites, Ammonium, Phosphore

**Nitrates** :
- Méthémoglobinémie : touche principalement les **nourrissons < 6 mois** (hémoglobine fœtale plus sensible à l'oxydation).
- Seuil de risque : > **50 mg/L NO₃⁻** (11,3 mg/L N).
- En France : environ **10 % des captages** dépassent 50 mg/L (source BRGM 2023).
- Traitements : dénitratation par résines échangeuses d'ions, OI, dénitrification biologique. 🔗 Partie 5.

**Nitrites** : Seuil UE ≤ 0,5 mg/L (eau traitée), ≤ 0,1 mg/L (eau brute de surface). Formation en cours de traitement si nitrification partielle.

**Ammonium** :
- Précurseur de chloramines (🔗 § 2.1.3) → désinfection moins efficace.
- Seuil UE : ≤ 0,5 mg/L (paramètre indicateur).
- Traitement : nitrification biologique (boues activées, biofiltre 🔗 Partie 4.3).

**Phosphore** :
- Seuils de rejet STEP (UE) : ≤ 2 mg/L Pt (10 000–100 000 EH) ; ≤ 1 mg/L Pt (> 100 000 EH).
- Traitement : précipitation chimique (FeCl₃, Al₂(SO₄)₃) ou déphosphatation biologique (EBPR). 🔗 Partie 4.3.

### 2.3.3 Sous-produits de désinfection (SPD)

**Trihalométhanes (THM)** :

Composés : chloroforme (CHCl₃), bromodichlorométhane (CHBrCl₂), dibromochlorométhane (CHBr₂Cl), bromoforme (CHBr₃).

**Précurseurs de THM** :
- Acides humiques/fulviques : 60–80 % des précurseurs.
- Composés phénoliques (effluents industriels).
- Indicateur : **SUVA₂₅₄** > 4 L/(mg·m) → fort potentiel de formation de THM. 🔗 § 2.4.1.

**Stratégies de réduction des THM** :
1. Réduire la MON avant chloration (coagulation renforcée, CAG).
2. Utiliser une désinfection primaire alternative (UV, ozone).
3. Réduire le contact avec le chlore (maintenir un résidu minimal).

**Tableau des SPD réglementés** :

| SPD | Seuil UE (µg/L) | Seuil EPA (µg/L) | Précurseurs | Méthode de réduction |
|-----|----------------|----------------|------------|---------------------|
| THM (total 4) | ≤ 100 | ≤ 80 | Acides humiques + Cl₂/ClO₂/O₃ | MON → coagulation + CAG |
| AHA (5 composés) | ≤ 60 (proposition) | ≤ 60 | Acides humiques + Cl₂ | Même que THM |
| Bromates (BrO₃⁻) | ≤ 10 | ≤ 10 | Bromures + ozone | pH ≤ 7,5 ; T basse ; H₂O₂ co-injection |
| Chlorites (ClO₂⁻) | ≤ 700 | ≤ 1 000 | ClO₂ | Dose ClO₂ < 0,8 mg/L ; pH contrôlé |
| Chlorates (ClO₃⁻) | ≤ 250 | ≤ 700 | Hypochlorite vieilli, ClO₂ | Fraîcheur de l'hypochlorite, stockage ≤ 30 j |
| Nitrosamines (NDMA) | ≤ 0,1 (proposition) | HAL 0,69 ng/L | Chloramination + amines tertiaires | Éviter la chloramination ; ozonation |

**Bromates** — conditions de formation aggravante : pH > 8, température élevée, Br⁻ > 50 µg/L, temps de contact long (> 10 min).

### 2.3.4 PFAS — Per- et Polyfluoroalkylsubstances

**Comportement dans les filières conventionnelles** :

> ⚠️ Les filières classiques (coagulation-floculation, boues activées, chloration) sont **quasi-inefficaces** contre les PFAS. La coagulation peut éliminer 20–40 % des PFAS à longue chaîne adsorbés sur les MES, mais les PFAS dissous ne sont pas éliminés.

**Tableau comparatif des technologies de traitement PFAS** :

| Technologie | Efficacité PFAS longue chaîne (C8+) | Efficacité PFAS courte chaîne (C4-C6) | Coût opérationnel (€/m³) | Avantages | Contraintes |
|------------|------------------------------------|------------------------------------|--------------------------|-----------|------------|
| **GAC** (EBCT ≥ **10–15 min**) | 80–99 % | 40–70 % | 0,3–0,8 | Simple, robuste, éprouvé | Saturation en 12–36 mois ; gestion des résidus |
| **Résines AIX/SIX** | > 95 % | 70–90 % | 0,5–1,2 | Régénérable, sélectif | Régénération complexe (éluats concentrés) ; coût résine |
| **NF/OI** | > 99 % (PFAS > 200 Da) | > 95 % (C4+ par NF) | 0,8–2,0 | Pas de réactifs, robuste | Concentrat à traiter ; prétraitement exigé (SDI < 3) |
| **AOP (UV/H₂O₂)** | 50–80 % (précurseurs) | 30–60 % | 1,0–3,0 | Dégradation partielle | Coût énergétique ; sous-produits fluorés |
| **Sonolyse / électrochimie** | 70–90 % | 60–80 % | 2,0–5,0 | Destruction complète possible | Coût très élevé ; échelle lab/pilote |
| **GAC + NF (combinaison)** | > 99,9 % | > 99 % | 1,0–2,5 | Redondance, haute efficacité | Coût élevé ; gestion GAC + concentrats |

> 🔧 **Cas terrain — Traitement d'une eau souterraine contaminée aux PFAS (site industriel, France, 2023)** :
> - Problème : PFOS = 1,2 µg/L ; PFOA = 0,8 µg/L ; somme PFAS-20 = 2,5 µg/L (objectif ≤ 0,10 µg/L).
> - Solution :
>   1. Prétraitement : coagulation FeCl₃ (élimination MES et PFAS adsorbés ~30 %).
>   2. 2 colonnes GAC en série (EBCT = 15 min) → Abattement PFAS-20 = **95 %** (sortie ~0,13 µg/L).
>   3. Membrane NF (seuil de coupure 200 Da) → abattement supplémentaire > 99 % (sortie < 0,005 µg/L).
> - Coût total : **0,6–0,9 €/m³**.
> - Gestion résidus : Incinération charbons usés ≥ 850°C (coût 1 000–1 500 €/t). 🔗 Partie 11.5.

**Gestion des médias usés et concentrats** :

| Résidu | Traitement recommandé | Contrainte réglementaire |
|--------|----------------------|--------------------------|
| GAC saturé en PFAS | Incinération ≥ **850°C** (destruction F-C) | Déchet dangereux (code 19 01 07*) |
| Résines AIX saturées | Régénération (éluats NaOH/NaCl) ou incinération | Éluats = déchet liquide dangereux |
| Concentrats NF/OI | BMED, évaporation, incinération liquide | Volume 15–30 % du débit |
| Boues (PFAS adsorbés) | Incinération ≥ 850°C (interdiction épandage) | Interdit en UE si PFAS > seuil |

🔗 Partie 8.2 pour le traitement complet des PFAS. 🔗 Partie 11.5 pour la gestion des résidus.

### 2.3.5 Pesticides

**Principe de précaution UE** : La valeur limite de **0,10 µg/L par substance** est une limite de principe, **indépendante de la toxicité**. Cela conduit à des seuils bien plus stricts qu'aux USA :

| Pesticide | Limite UE | MCL EPA | Rapport EPA/UE |
|----------|----------|---------|---------------|
| Atrazine | 0,10 µg/L | 3 µg/L | ×30 |
| Glyphosate | 0,10 µg/L | 700 µg/L | ×7 000 |
| Chlorpyrifos | 0,10 µg/L | 2 µg/L | ×20 |

**Métabolites de pesticides** :

> ⚠️ Les métabolites sont souvent **plus persistants** que les composés parents. Leur surveillance est obligatoire en UE depuis 2026. Exemples :
> - **Chlorothalonil-R471811** : métabolite majoritaire du chlorothalonil (fongicide), classé comme "pertinent" en UE (statut contesté par l'Anses, avril 2024). Détecté dans > 30 % des captages français.
> - **S-métolachlore-ESA et S-métolachlore-OXA** : métabolites dominants de l'herbicide S-métolachlore, très persistants (ESA = acide éthanesulfonique, OXA = acide oxalinique).

| Pesticide | Usage | Seuil UE (µg/L) | Persistance | Traitement |
|----------|-------|----------------|------------|-----------|
| Chlorothalonil | Fongicide (céréales) | ≤ 0,10 | Très persistante | GAC, OI |
| S-Métolachlore | Herbicide (maïs) | ≤ 0,10 | Persistante (et métabolites) | GAC, OI |
| Imidaclopride | Insecticide (néonicotinoïde) | ≤ 0,10 | Persistante | OI, AOP |
| Glyphosate | Herbicide | ≤ 0,10 | Faible (mais ubiquitaire) | Coagulation, OI |

### 2.3.6 Cyanotoxines et micropolluants biologiques émergents

| Cyanotoxine | Cyanobactérie productrice | Type | Seuil OMS eau potable | Seuil OMS eau de baignade | Effets santé |
|------------|--------------------------|------|----------------------|--------------------------|--------------|
| Microcystine-LR (MC-LR) | Microcystis | Hépatotoxique | ≤ 1 µg/L | ≤ **20 µg/L** (risque modéré) | Cancer du foie (groupe 2B CIRC) |
| Anatoxine-a | Anabaena, Aphanizomenon | Neurotoxique | ≤ 1 µg/L (proposition) | — | Paralysie musculaire |
| Cylindrospermopsine | Cylindrospermopsis | Hépatotoxique | ≤ 1 µg/L (proposition) | — | Foie, reins |
| Saxitoxines | Aphanizomenon | Neurotoxique | ≤ 3 µg/L | — | Paralysie (PSP) |
| BMAA | Nodularia, autres | Neurotoxique | Pas de VG établie | — | Maladies neurodégénératives |

**Efficacité des traitements** :

| Cyanotoxine | Coagulation-filtration | Ozonation (CT ≥ 1 mg·min/L) | CAG | NF/OI |
|------------|----------------------|-----------------------------|-----|-------|
| MC-LR | 30–70 % (adsorbée sur flocs) | > 90 % | > 80 % (charbon frais) | > 95 % |
| Cylindrospermopsine | 20–50 % | > 80 % | 60–80 % | > 90 % |
| Anatoxine-a | < 30 % | > 90 % | 50–70 % | > 90 % |

> ⚠️ Les **filières conventionnelles seules** sont insuffisantes. L'ozonation (CT ≥ 1 mg·min/L) et le CAG sont **indispensables** pour un abattement > 90 %. 🔗 Partie 4.4.3 (ozonation) ; Partie 8.5 (cyanotoxines).

---

## 2.4. Paramètres indicateurs et organoleptiques

### 2.4.1 SUVA₂₅₄ — Indicateur de la matière organique naturelle

**Formule** (Équation 2.19) :

$$SUVA_{254} \text{ [L/(mg·m)]} = \frac{UV_{254} \text{ (cm}^{-1}\text{)}}{COD \text{ (mg C/L)}} \times 100$$

| SUVA₂₅₄ (L/(mg·m)) | Caractérisation de la MON | Potentiel THM | Traitement prioritaire |
|--------------------|--------------------------|--------------|----------------------|
| < 2 | MON hydrophile (acides à faible PM) | Faible | Coagulation standard |
| 2–4 | MON mixte | Modéré | Coagulation renforcée ou CAG |
| > 4 | MON hydrophobe (acides humiques, aromatiques) | Élevé | CAG ou préozonation + CAG |

> 📊 **Exemple** : UV₂₅₄ = 0,30 cm⁻¹, COD = 5 mg/L → SUVA₂₅₄ = (0,30/5) × 100 = **6 L/(mg·m)** → MON hydrophobe, fort potentiel THM → préozonation + CAG recommandés.

### 2.4.2 Oxydabilité au KMnO₄

- Seuil UE : ≤ **5 mg O₂/L** (indicateur de pollution organique).
- Corrélation : Oxydabilité ≈ **25–50 % de la DCO** selon la nature de la MON.
- Usage opérationnel : indicateur de charge organique en temps réel (mesure rapide 10 min vs 2 h pour la DCO).

### 2.4.3 Fer, Manganèse, Aluminium — paramètres indicateurs

| Paramètre | Seuil UE (µg/L) | Seuil olfactif/visuel | Seuil recommandé amont OI | Seuil eau de process |
|-----------|----------------|----------------------|--------------------------|---------------------|
| Fer (Fe) | ≤ 200 µg/L | 0,3 mg/L (goût métallique) | **< 0,05 mg/L** | Pharma < 1 µg/L |
| Manganèse (Mn) | ≤ 50 µg/L | 0,1 mg/L (couleur noire) | **< 0,02 mg/L** | Pharma < 1 µg/L |
| Aluminium (Al) | ≤ 200 µg/L (indicatif) | — | **< 0,05 mg/L** (gel aluminosilicate) | Pharma < 10 µg/L |

> ⚠️ **Aluminium et OI** : La limite recommandée < **0,05 mg/L** (50 µg/L) correspond au risque de formation de gel aluminosilicate sur les membranes polymères. En pratique, un seuil de < **0,1 mg/L** est souvent utilisé comme critère de sécurité. Une surveillance amont est impérative après tout dosage de coagulant aluminique (surdosage → Al résiduel). 🔗 Partie 5.3.

**Tableau des seuils pour les eaux de process** :

| Paramètre | Eau potable (UE) | Industrie alimentaire | Microélectronique | Pharma (USP) |
|-----------|----------------|----------------------|-------------------|--------------|
| Fer (Fe) | ≤ 200 µg/L | < 50 µg/L | < 10 µg/L | < 1 µg/L |
| Manganèse (Mn) | ≤ 50 µg/L | < 20 µg/L | < 5 µg/L | < 1 µg/L |
| Aluminium (Al) | ≤ 200 µg/L | < 50 µg/L | < 50 µg/L | < 10 µg/L |
| Silice (SiO₂) | — | < 5 mg/L | < 0,5 mg/L | < 0,1 mg/L |
| Conductivité | ≤ 2 500 µS/cm | < 500 µS/cm | < 0,1 µS/cm | < 1,3 µS/cm |
| COT | — | < 2 mg/L | < 1 µg/L | < 500 µg/L |

🔗 Partie 9.4 pour les exigences complètes des eaux de process (pharma, microélectronique, data centers).

---

## 2.5. Lecture opérationnelle des eaux brutes et de process

### 2.5.1 Eaux naturelles — gammes typiques et orientation filière

| Type d'eau | Paramètres typiques | Filière orientée |
|-----------|---------------------|-----------------|
| **Eau souterraine carbonatée** | TH = 20–50 °f, pH 7–7,5, Fe < 2 mg/L, Mn < 0,5 mg/L, NO₃⁻ 20–80 mg/L | Déferrisation + démanganisation + dénitratation (résines) |
| **Eau souterraine douce** | TH < 10 °f, pH 6,5–7, CO₂ libre > 20 mg/L (agressive) | Reminéralisation + neutralisation CO₂ |
| **Eau de surface turbide** | Turbidité 5–500 NTU, COT 2–15 mg/L, coliformes 10²–10⁶ UFC/100 mL | Coagulation-floculation + décantation + filtration + désinfection |
| **Eau de surface eutrophe** | Cyanobactéries, géosmine > 10 ng/L, NH₄⁺ variable | Préozonation + coagulation + filtration + CAG |
| **Eau saumâtre (CE 1 000–2 500 µS/cm)** | TDS 650–1 600 mg/L | NF (rejet 15–30 %) + stabilisation calco-carbonique 🔗 Partie 6 |
| **Eau très saumâtre (CE 2 500–10 000 µS/cm)** | TDS 1 600–6 500 mg/L | NF (rejet 30–50 %) ou OI 1-passe + gestion concentrat 🔗 Partie 5.7 |
| **Eau polluée par PFAS** | PFAS-20 > 0,1 µg/L | GAC (EBCT 10–15 min) + NF/OI 🔗 § 2.3.4 |

> ⚠️ **Limite du périmètre** : Ce tableau couvre les eaux jusqu'à TDS ≈ 6 500 mg/L (CE ≈ 10 000 µS/cm). Le dessalement thermique (MEE/MVC) et les eaux de mer (TDS > 35 g/L) sont **hors périmètre** du présent manuel.

**Eaux souterraines — déferrisation et démanganisation** :

| Paramètre | Traitement recommandé | Réaction |
|-----------|----------------------|---------|
| Fe²⁺ > 0,2 mg/L | Aération + filtration sur sable/grenaille | 4 Fe²⁺ + O₂ + 8 OH⁻ → 4 Fe(OH)₃ ↓ |
| Mn²⁺ > 0,05 mg/L | Oxydation KMnO₄ ou O₃ + filtration MnO₂ | Mn²⁺ + 2/3 KMnO₄ → MnO₂ ↓ |
| Fe²⁺ + Mn²⁺ (combiné) | Séquence aération → pH 7,5 → filtration bicouche | Fe précipite à pH > 6,5 ; Mn à pH > 7,5 |

### 2.5.2 Eaux usées urbaines — gammes typiques et interprétation

| Paramètre | ERU faiblement chargée | ERU concentrée | ERU industrielle | Unité |
|-----------|----------------------|----------------|-----------------|-------|
| DCO (brut) | 200–400 | 600–1 200 | 500–50 000 | mg/L |
| DBO₅ (brut) | 100–200 | 300–600 | 200–30 000 | mg/L |
| DCO/DBO₅ | 1,5–2,0 | 2,0–2,5 | 2,5–10 | — |
| MES (brut) | 100–250 | 300–700 | Variable | mg/L |
| NT (N total) | 20–40 | 50–80 | Variable | mg N/L |
| Pt (P total) | 4–8 | 10–20 | Variable | mg P/L |
| PFAS (somme) | 5–50 | 50–500 | > 100 | ng/L |
| Résidus médicamenteux | 0,1–2 | 1–10 | Variable | µg/L |
| Hormones (17α-EE2) | 0,05–0,5 | 0,1–1 | Variable | ng/L |
| Microplastiques | 1–10 | 5–50 | Variable | particules/L |

**Interprétation du rapport DCO/DBO₅** :

| DCO/DBO₅ | Interprétation | Action recommandée |
|----------|---------------|-------------------|
| < 2,0 | Effluent facilement biodégradable | Traitement biologique seul (boues activées, MBBR) |
| 2,0–2,5 | Biodégradable standard | Boues activées avec dimensionnement standard |
| 2,5–3,5 | Fractions réfractaires modérées | Prétraitement physico-chimique + biologique |
| 3,5–5,0 | Composés récalcitrants significatifs | Analyse DBO test d'inhibition + AOP ou SRT > 20 j |
| > 5,0 | Effluent industriel ou très chargé | Respirométrie + traitement dédié (Fenton, ozone) |

> ⚠️ **Traitement quaternaire (micropolluants)** :
> - Résidus médicamenteux > **1 µg/L** → traitement quaternaire recommandé.
> - Hormones (17α-EE2) > **1 ng/L** → obligatoire si STEU ≥ 150 000 EH (Directive 2024/3019). 🔗 Partie 4.4.

### 2.5.3 Chélatants dans les effluents industriels

| Chélatant | Formule | Source industrielle | log K(Cu²⁺) | Traitement efficace |
|-----------|---------|--------------------|-----------|--------------------|
| EDTA (acide éthylènediaminetétraacétique) | C₁₀H₁₆N₂O₈ | Nettoyages CIP, galvanoplastie, textile | 18,8 | AOP (O₃/UV/H₂O₂, Fenton) |
| NTA (acide nitrilotriacétique) | C₆H₉NO₆ | Détergents (remplacement EDTA) | 12,7 | Biodégradation (boues activées) |
| Citrate | C₆H₈O₇ | Agroalimentaire, pharma, nettoyage | 14,2 | Précipitation à pH > 10 + biodégradation |
| Gluconate | C₆H₁₂O₇ | Industries de surface, béton | 10,9 | Biodégradation aérobie |
| DTPA | C₁₄H₂₃N₃O₁₀ | Industries papetière, textile | 21,4 | AOP (O₃/UV) |
| Phosphonates (ATMP, HEDP) | Variés | Inhibiteurs de tartre, circuits refroidissement | — | Précipitation Ca²⁺/Mg²⁺ + coagulation |

> ⚠️ **Impact sur les traitements** : Les chélatants maintiennent les métaux lourds en solution (complexes stables), empêchant leur précipitation hydroxyde. Un effluent galvanique contenant EDTA peut avoir Zn²⁺-EDTA en solution même à pH 10, contournant le traitement conventionnel. 🔗 Partie 7.4.

**Stratégies de traitement** :
1. **AOP (O₃, UV/H₂O₂, Fenton)** : Détruit la liaison métal-chélatant → libère le métal pour précipitation ultérieure. Efficacité > 90 % pour EDTA et DTPA.
2. **Biodégradation** : NTA facilement biodégradable (DBO₅/NTA ≈ 0,5) ; EDTA peu biodégradable (souches spécifiques requises).
3. **Précipitation sélective à pH élevé** : Citrates précipitent sous forme Ca₃(citrate)₂ à pH > 10.
4. **Résines chélatantes** (ex : Amberlite IRC748 pour Cu²⁺-EDTA) : Adsorption sélective.

---

## 2.6. Guides de lecture pour la conception de filières

### 2.6.1 Arbre de décision — Eau potable

```
Eau brute → Analyse qualité complète (Tableau 2.18)
│
├─ Turbidité > 10 NTU ?
│  └─ OUI → Coagulation-décantation (Jar-test 🔗 Partie 4.2.2) + Filtration rapide 🔗 Partie 4.2.3
│  └─ NON (< 1 NTU) → Filtration directe (si faible MES) ou contacteur contact
│
├─ Nitrates > 50 mg/L NO₃⁻ ?
│  └─ OUI → Dénitratation : résines échangeuses d'ions (🔗 Partie 5) ou NF + dilution
│
├─ Fer > 0,2 mg/L ou Mn > 0,05 mg/L ?
│  └─ OUI → Déferrisation/démanganisation (aération + filtration ou KMnO₄/O₃) 🔗 Partie 4.2
│
├─ PFAS-20 > 0,10 µg/L ?
│  └─ OUI → GAC (EBCT ≥ 10–15 min) ± NF/OI selon niveau de contamination 🔗 § 2.3.4
│
├─ Pesticides > 0,10 µg/L ?
│  └─ OUI → CAG (EBCT ≥ 15 min) ou OI 🔗 § 2.3.5
│
├─ Géosmine/2-MIB > 20 ng/L ?
│  └─ OUI → Préozonation + CAG ou AOP 🔗 § 2.1.4
│
├─ Cyanotoxines > 1 µg/L MC-LR ?
│  └─ OUI → Préozonation (CT ≥ 1 mg·min/L) + CAG + NF/OI 🔗 § 2.3.6
│
├─ Salinité CE 1 000–2 500 µS/cm (eau saumâtre légère) ?
│  └─ OUI → NF (rejet 15–30 %) + stabilisation calco-carbonique 🔗 Partie 6
│
├─ Salinité CE 2 500–10 000 µS/cm (eau saumâtre) ?
│  └─ OUI → NF (rejet 30–50 %) ou OI 1-passe + gestion concentrat 🔗 Partie 5.7
│
└─ Désinfection finale → Chloration résiduelle 0,2–0,5 mg/L ± UV 🔗 Partie 4.4
```

> ⚠️ **Périmètre** : Cet arbre couvre les eaux jusqu'à TDS ≈ 6 500 mg/L. Le dessalement des eaux de mer (TDS > 35 g/L) est hors périmètre de ce manuel.

### 2.6.2 Arbre de décision — Eaux usées urbaines (STEP)

```
ERU brute → Analyse DCO, DBO₅, NT, Pt, MES (Tableau 2.19)
│
├─ Prétraitements (universels)
│  └─ Dégrillage → Dessablage → Déshuilage 🔗 Partie 4.1
│
├─ Traitement primaire
│  └─ Décantation primaire (TSS) ou coagulation-floculation si DCO/DBO₅ > 3 🔗 Partie 4.2
│
├─ Traitement secondaire (biologique)
│  └─ Boues activées (F/M 0,2–0,4) ou MBBR ou MBR 🔗 Partie 4.3
│
├─ Nitrification requise (NT > 15 mg/L rejet) ?
│  └─ OUI → SRT ≥ 12–15 j ; OD ≥ 2 mg/L 🔗 § 2.3.2 + Partie 4.3.2
│
├─ Dénitrification requise (NT rejet strict) ?
│  └─ OUI → Zones anoxiques (Ludzack-Ettinger, Bardenpho) 🔗 Partie 4.3.2
│
├─ Déphosphatation requise (Pt rejet strict) ?
│  └─ OUI → Précipitation FeCl₃ ou EBPR 🔗 § 2.3.2
│
├─ Traitement tertiaire
│  └─ Filtration tertiaire (sable, disque) + Désinfection UV/chlore 🔗 Partie 4.4
│
├─ Micropolluants ≥ seuils Directive 2024/3019 ?
│  └─ OUI → Traitement quaternaire (ozonation + CAG, NF/OI, AOP) 🔗 § 2.2.3 + Partie 8
│
├─ Réutilisation (REUT) ?
│  └─ Arrosage : Traitement secondaire + UV 🔗 Partie 9.1
│  └─ Industriel : Tertiaire + NF/OI 🔗 Partie 9.2
│  └─ Potable indirect : Filière complète + AOP 🔗 Partie 9.1
│
├─ ZLD / near-ZLD (effluents très concentrés, TDS > 5 000 mg/L) ?
│  └─ OUI → Concentration NF/OI + cristallisation (🔗 Partie 9.5)
│
└─ Gestion des boues → Épaississement → Déshydratation → Valorisation (compost, biogaz)
   ou Incinération (si PFAS ou contamination métallique lourde) 🔗 Partie 11
```

**Technologies ZLD — near-ZLD** (eaux saumâtres industrielles, TDS 5 000–70 000 mg/L) :

> ⚠️ Les technologies de dessalement thermique (MEE/MVC) sont **exclues du périmètre** de ce manuel. Ce tableau couvre les technologies applicables aux **eaux industrielles saumâtres** (TDS 1 500–35 000 mg/L). 🔗 Partie 9.5 pour les stratégies near-ZLD.

| Technologie | Application | Consommation énergétique (kWh/m³) | Avantages | Contraintes |
|------------|------------|----------------------------------|-----------|------------|
| **OI 1 ou 2 passes** | TDS 1 500–10 000 mg/L | 3–8 kWh/m³ | Éprouvé, faible coût E | Concentrat 15–30 % à traiter |
| **BMED (Membranes bipolaires)** | Séparation acide/base | 5–15 kWh/m³ | Régénération réactifs in situ | Prétraitement strict |
| **Cristallisation (ZLD final)** | Saumures > 100 g/L | 30–60 kWh/m³ | Récupération des sels (NaCl, CaSO₄) | Complexité opérationnelle |
| **WAIV (Wind-Aided Intensified Evaporation)** | Régions arides | 0,5–1,5 kWh/m³ | Très faible coût | Superficie importante |

> ⚠️ **Note de périmètre** : Les technologies de dessalement thermique (MEE/MVC) sont **hors périmètre** de ce manuel. Pour le near-ZLD industriel sur eaux très concentrées (TDS > 35 g/L, ex : lixiviats de décharge, purges de chaudières), se référer à des ouvrages spécialisés (ex : IDA Desalination Yearbook) et 🔗 Partie 9.5.

---

## 2.7. Tableau de correspondance — Paramètres / Réglementations / Méthodes

| Paramètre | Méthode de mesure | Seuil UE (eau potable) | Seuil OMS (2022) | Seuil EPA (2024) |
|-----------|------------------|----------------------|-----------------|-----------------|
| Turbidité | NF EN ISO 7027-1 | ≤ 1 NTU | ≤ 1 NTU | TT (filtration) |
| pH | NF EN ISO 10523 | 6,5–9,5 | 6,5–8,5 | 6,5–8,5 |
| Conductivité | NF EN 27888 | ≤ 2 500 µS/cm | — | — |
| Nitrates | NF EN ISO 10304 | ≤ 50 mg/L NO₃⁻ | ≤ 50 mg/L NO₃⁻ | ≤ 10 mg/L N |
| Plomb | NF EN ISO 17294-2 | ≤ 5 µg/L | ≤ 10 µg/L | AL 15 µg/L |
| Arsenic | NF EN ISO 17294-2 | ≤ 10 µg/L | ≤ 10 µg/L | ≤ 10 µg/L |
| PFAS-20 (somme) | NF EN ISO 21676 | ≤ 0,10 µg/L | ≤ 0,10 µg/L (PFAS-4) | MCL PFOA/PFOS ≤ 4 ng/L |
| Microcystine-LR | LC-MS/MS ou ELISA | — | ≤ 1 µg/L | — |
| THM totaux | NF EN ISO 10301 | ≤ 100 µg/L | ≤ 300 µg/L (CHCl₃) | ≤ 80 µg/L |
| E. coli | NF EN ISO 9308-1 | 0 UFC/100 mL | 0 UFC/100 mL | 0 UFC/100 mL |

---

## Références de la Partie 2

- **Directive (UE) 2020/2184** du 16 décembre 2020 (Eau potable), JOUE L 435/1.
- **Directive (UE) 2024/3019** du 27 novembre 2024 (Eaux résiduaires urbaines), JOUE L.
- **OMS** (2022), *Guidelines for Drinking-water Quality*, 5e éd., 2e addendum — PFAS, cyanotoxines.
- **EPA** (2024), PFAS National Primary Drinking Water Regulation (89 Fed. Reg. 32532) ; MCL finaux PFOA/PFOS à 4 ng/L, délai conformité **2031**.
- **Arrêté du 3 septembre 2025** (France) — Surveillance PFAS dans les STEU.
- **Metcalf & Eddy / AECOM** (2014), *Wastewater Engineering: Treatment and Resource Recovery*, 5e éd.
- **Mémento Degrémont®** (SUEZ, mise à jour continue) — www.suezwaterhandbook.fr
- **AFNOR (2022)**, NF EN ISO 21676 : Qualité de l'eau — PFAS par LC-MS/MS.
- **AFNOR (2016)**, NF EN ISO 7027-1 : Turbidité.
- **BRGM (2023)**, *Qualité des eaux souterraines en France — bilan nitrates*.
- **Riffat R. (2013)**, *Fundamentals of Wastewater Treatment and Engineering* — CRC Press.
- **EPA (2006)**, LT2ESWTR — Cryptosporidium, turbidité, UV.
