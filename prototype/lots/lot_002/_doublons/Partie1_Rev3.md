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

### 1.1.2 Cadre réglementaire de référence

Les seuils réglementaires mentionnés dans cet ouvrage s'appuient sur les textes suivants :

| Réglementation | Domaine | Principaux paramètres | Révision |
|---------------|---------|----------------------|---------|
| **Directive UE 2020/2184** | Eau potable | Turbidité < 1 NTU ; PFAS-20 ≤ 0,10 µg/L ; Plomb ≤ 5 µg/L | Janv. 2026 |
| **Directive UE 2024/3019** | ERU (refonte 91/271) | DBO₅ < 25 mg/L, N < 15 mg/L, traitement quaternaire | Applicable à partir du **12 janv. 2026**, transposition **31 juil. 2027** |
| **EPA NPDWR** | Eau potable USA | PFOA/PFOS < 4 ng/L ; THM < 80 µg/L | 2024 (MCL PFOA/PFOS) |
| **OMS GDWQ 2022** | Eau potable mondiale | Microcystine-LR < 1 µg/L ; PFAS-4 < 0,10 µg/L | 5e éd. + 2e addendum |
| **Règlement UE 2020/741** | Réutilisation ERU | Classes A–D selon usage | En vigueur depuis 2023 |

**Unités réglementaires des nutriments** :

> ⚠️ **Convention de cet ouvrage** : Les nitrates sont systématiquement exprimés en **mg/L NO₃⁻** (forme ionique). La conversion est : 1 mg/L NO₃⁻ = 0,226 mg/L N-NO₃⁻. Le seuil UE (50 mg/L NO₃⁻) correspond donc à **11,3 mg/L N**, et le seuil EPA (10 mg/L N) correspond à **44 mg/L NO₃⁻**. Quand les deux unités coexistent dans un tableau, la colonne précise explicitement l'unité.

| Paramètre | Limite UE | Limite EPA | Unité UE | Unité EPA |
|-----------|-----------|------------|----------|-----------|
| Nitrates | 50 | 10 | **mg/L NO₃⁻** (= 11,3 mg/L N) | **mg/L N** (= 44 mg/L NO₃⁻) |
| Nitrites | 0,5 | 1 | mg/L NO₂⁻ | mg/L NO₂⁻ |
| Ammonium | 0,5 (indicatif) | — | mg/L NH₄⁺ | — |
| Phosphore | 2 mg/L (rejet STEP) | — | mg/L Pt | — |

### 1.1.3 Opérations unitaires couvertes

| Opération unitaire | Type | Filière type | Partie dédiée |
|-------------------|------|-------------|---------------|
| Dégrillage, dessablage, déshuilage | Physique | Prétraitement universel | 4.1 |
| Coagulation-floculation | Physico-chimique | Clarification eau potable, effluents industriels | 4.2 |
| Décantation, flottation (DAF) | Physique | Clarification, épaississement boues | 4.2 |
| Filtration granulaire (sable, anthracite) | Physique | Finition eau potable | 4.2 |
| Boues activées, biofilms, MBR, MBBR | Biologique | Traitement secondaire ERU | 4.3 |
| Nitrification-dénitrification | Biologique | Élimination azote ERU | 4.3 |
| Chloration, UV, ozonation, ClO₂ | Désinfection | Eau potable, REUT | 4.4 |
| Microfiltration, ultrafiltration (MF/UF) | Membranaire | Prétraitement OI, eau potable | 5 |
| Nanofiltration, osmose inverse (NF/OI) | Membranaire | PFAS, dessalement, REUT | 5 |
| Précipitation des métaux (hydroxyde, sulfure) | Physico-chimique | Effluents industriels | 7 |
| Adsorption sur charbon actif (CAG/CAP) | Physico-chimique | PFAS, micropolluants, goût-odeur | 8 |
| Échange d'ions (résines AIX/SIX) | Physico-chimique | PFAS, nitrates, adoucissement | 5, 8 |
| Évaporation, cristallisation | Thermique | ZLD, valorisation sels | 9 |
| Épaississement, déshydratation boues | Mécanique | Gestion des résidus | 11 |

### 1.1.4 Parcours de lecture par profil

| Profil | Sections prioritaires | Outils recommandés | Temps estimé |
|--------|-----------------------|-------------------|--------------|
| **Exploitant / Technicien terrain** | 1.3, 1.4 (tableaux), 4.1–4.4 (fiches terrain), 10.1–10.6 | Checklists, tableaux pathologies | Lectures courtes au fil des besoins |
| **Ingénieur concepteur** | 1.3, 3.1–3.5, 4.2–4.4, 5, 6, 7, 9 | Formules dimensionnement, arbres de décision 2.6 | Lecture complète |
| **Industriel / Responsable process** | 2.3, 7, 8, 9, 11 + fiches terrain ciblées | Tableaux comparatifs procédés, coûts | Lectures ciblées par problématique |
| **Gestionnaire collectivité** | 1.1, 2.2, 4.1–4.4 (dossiers), 10, 11 | Tableaux KPI, indicateurs réglementaires | Lecture sélective |
| **Étudiant / Enseignant** | 1.3, 1.4, 3.1–3.5, 4.2, 6.1–6.2 + exercices (Partie 12) | Exemples chiffrés, formules avec dérivations | Lecture progressive, 1.3 → 1.4 → 3 → 4 |

---

## 1.2. Comment utiliser l'ouvrage

### 1.2.1 Architecture en 4 ensembles fonctionnels

L'ouvrage est structuré en quatre ensembles complémentaires :

1. **Socle** (Parties 1–3) : Bases théoriques, cadre réglementaire, outils de calcul transversaux. À lire en priorité pour se repérer dans l'ouvrage.
2. **Dossiers procédés** (Parties 4–9) : Traitement approfondi par famille de procédés, de la théorie aux fiches terrain. Chaque dossier est autonome.
3. **Exploitation et performance** (Parties 10–11) : Instrumentation, KPI, gestion des incidents, résidus et boues. Usage quotidien pour les exploitants.
4. **Ressources et annexes** (Parties 12–13) : Cas d'étude, formulaires d'audit, tableaux réglementaires, énergie et digitalisation.

### 1.2.2 Exemples de navigation

**Exemple 1 — Colmatage d'une membrane OI** :
1. Symptômes et diagnostic → **Partie 5.5**
2. Vérification des prétraitements → **Partie 5.3**
3. Protocole de nettoyage CIP → **Partie 5.6**
4. Prévention (antiscalants, contrôle SDI) → **Partie 5.4**

**Exemple 2 — Perte de nitrification en hiver** :
1. Diagnostiquer la cause (T°C, DO, charge) → **Partie 4.3.4**
2. Vérifier les paramètres de conception (SRT, F/M) → **Partie 4.3.1**
3. Corriger (augmenter SRT, réduire charge) → **Partie 3.3 + 4.3.2**
4. Recalculer le besoin en oxygène → **Partie 1.4 (Éq. 1.38) + 3.1**

**Exemple 3 — Problème de corrosion réseau eau potable** :
1. Mesurer les indices de stabilité (Langelier, Ryznar) → **Partie 6.2**
2. Identifier la cause (CO₂ agressif, TAC trop faible) → **Partie 2.1.3 + 6.1**
3. Corriger (reminéralisation, anti-tartre) → **Partie 6.3**
4. Valider par calcul → **Partie 6.5 (exemples chiffrés)**

**Exemple 4 — Conception d'une filière de traitement des PFAS** :
1. Vérifier les seuils réglementaires et identifier les PFAS présents → **Partie 2.3.4**
2. Choisir la technologie en fonction de la concentration et du type de PFAS → **Partie 2.6.1 (arbre de décision) + 8.2.3**
3. Dimensionner le GAC (calcul EBCT, taux de renouvellement) → **Partie 8.2.5 + 5.6**
4. Gérer les résidus (charbons saturés, concentrats NF/OI) → **Partie 8.2.4 + 11.5**

### 1.2.3 Conventions typographiques

| Icône | Signification | Exemple d'usage |
|-------|--------------|----------------|
| 📐 | Formule validée — applicable directement en exploitation ou en conception | Équations dimensionnelles |
| ⚠️ | Piège terrain ou erreur fréquente à éviter | Paramètre mal compris, hypothèse non vérifiable |
| 🔧 | Fiche terrain — action corrective ou procédure opérationnelle | Dépannage, réglage, CIP |
| 📊 | Exemple chiffré résolu pas à pas | Calcul de dimensionnement complet |
| 🔗 | Renvoi vers une autre partie de l'ouvrage | → Partie 6.2 : indices de Langelier |

**Formules marquées 📐** : validées par la pratique industrielle ou issues de références reconnues (Metcalf & Eddy, Mémento Degrémont®, normes EN/ISO). Elles peuvent être appliquées directement dans le domaine de validité indiqué.

**Formules sans icône** : relations théoriques à adapter au cas par cas, nécessitant une vérification des hypothèses (régime d'écoulement, composition de l'eau, température).

### 1.2.4 Glossaire des acronymes

| Acronyme | Signification | Première occurrence |
|---------|---------------|---------------------|
| AOP | Procédé d'Oxydation Avancée (Advanced Oxidation Process) | 1.3.5 |
| AOTR | Actual Oxygen Transfer Rate (taux de transfert O₂ réel) | 1.4.3 |
| BOD | Biochemical Oxygen Demand (= DBO₅) | 1.4.5 |
| CAG | Charbon Actif en Grains | 2.3.4 |
| CAP | Charbon Actif en Poudre | 2.3.6 |
| CIP | Cleaning In Place (nettoyage en place) | 5.6 |
| COD | Chemical Oxygen Demand (= DCO) | 1.4.5 |
| COT | Carbone Organique Total | 1.4.5 |
| CSH | Charge Surfacique Hydraulique (m³/(m²·h)) | 1.4.6 |
| CT | Concentration × Temps (désinfection, mg·min/L ou mJ/cm²) | 4.4.1 |
| DAF | Dissolved Air Flotation (flottation à air dissous) | 4.2.3 |
| DBO₅ | Demande Biochimique en Oxygène à 5 jours | 1.4.5 |
| DCO | Demande Chimique en Oxygène | 1.4.5 |
| EBCT | Empty Bed Contact Time (temps de contact à lit vide) | 5.4 |
| EH | Équivalent-Habitant (60 g DBO₅/j) | 1.3.2 |
| ERU | Eaux Résiduaires Urbaines | 1.1.1 |
| F/M | Rapport Food-to-Microorganism (kg DBO₅/kg MVS·j) | 1.4.6 |
| HAL | Health Advisory Level (EPA) | 2.2.4 |
| HRT | Hydraulic Retention Time (= TRS) | 1.4.4 |
| IL/IR | Indice de Langelier / Indice de Ryznar | 3.4 |
| MBBR | Moving Bed Biofilm Reactor | 4.3.3 |
| MBR | Membrane BioReactor | 4.3.3 |
| MCL | Maximum Contaminant Level (EPA, contraignant) | 2.2.4 |
| MCLG | Maximum Contaminant Level Goal (EPA, non contraignant) | 2.2.4 |
| MES | Matières En Suspension | 1.4.5 |
| MF | Microfiltration | 5.1 |
| MVS | Matières Volatiles en Suspension (≈ 70–80 % des MES en boues activées) | 1.4.6 |
| NF | Nanofiltration | 5.1 |
| OI | Osmose Inverse | 5.1 |
| OD | Oxygène Dissous | 1.4.5 |
| PFAS | Per- and Polyfluoroalkyl Substances | 2.3.4 |
| PFR | Plug Flow Reactor (réacteur piston) | 1.4.3 |
| PTM | Pression TransMembranaire | 5.1 |
| REUT | REUtilisation des eaux Traitées | 9.1 |
| SBR | Sequencing Batch Reactor | 4.3.1 |
| SDI | Silt Density Index | 5.3 |
| SOTR | Standard Oxygen Transfer Rate (taux de transfert O₂ standard) | 1.4.3 |
| SPD | Sous-Produits de Désinfection | 2.3.3 |
| SRT | Sludge Retention Time (temps de séjour des boues = âge des boues) | 1.4.4 |
| STEP | Station d'Épuration des Eaux usées | 4.3 |
| STEU | Station de Traitement des Eaux Usées | 2.2.3 |
| SVI | Sludge Volume Index (indice de boues) | 1.4.6 |
| TAC | Titre Alcalimétrique Complet (°f) | 1.4.5 |
| TH | Titre Hydrotimétrique (dureté, °f) | 1.4.5 |
| THM | TriHaloMéthanes | 2.3.3 |
| TRS | Temps de Rétention (Séjour) Hydraulique | 1.4.4 |
| UF | Ultrafiltration | 5.1 |
| UVT₂₅₄ | Transmittance UV à 254 nm (%) | 1.3.4 |
| ZLD | Zero Liquid Discharge | 9.5 |

---

## 1.3. Principes de conception et d'exploitation

### 1.3.1 Principe 1 — Approche multi-barrières

L'approche multi-barrières (OMS, Water Safety Plans) consiste à multiplier les étapes de traitement indépendantes pour réduire le risque résiduel même en cas de défaillance d'une barrière.

**Niveaux de protection pour la production d'eau potable** :

| Niveau | Barrière | Abattement cumulé (log) | Exemple de procédé |
|--------|----------|------------------------|-------------------|
| 1 | Protection du captage (périmètres) | — | Périmètres de protection, agriculture raisonnée |
| 2 | Coagulation-floculation | 1–2 log (bactéries) | Sulfate d'aluminium + floculant |
| 3 | Décantation ou flottation | 1–2 log cumulés | Décanteur lamellaire, DAF |
| 4 | Filtration (sable, bicouche) | 1–3 log cumulés | Filtre rapide ou lent |
| 5 | Adsorption (CAG) | + 1–2 log (micro-organismes) | CAG EBCT ≥ 10 min |
| 6 | Désinfection primaire | 3–4 log totaux | UV 40 mJ/cm² ou O₃ CT ≥ 1 mg·min/L |
| 7 | Désinfection secondaire (résidu) | 4+ log totaux | Chlore résiduel 0,2–0,5 mg/L en réseau |

### 1.3.2 Principe 2 — Robustesse aux variations de débit

Toute installation de traitement doit être dimensionnée pour absorber les pointes de débit sans dégradation de la qualité traitée. Le facteur de pointe f_p est défini par :

\[f_p = \frac{Q_{max}}{Q_{moy}}\]

**Valeurs typiques de f_p** :

| Type de réseau | f_p typique | Remarques |
|---------------|------------|-----------|
| Réseau séparatif urbain | 3–6 | Pointes matinales et soirées |
| Réseau séparatif péri-urbain | 4–8 | Variation démographique forte |
| Réseau unitaire (temps sec) | 4–8 | Variation résidentielle + industrielle |
| **Réseau unitaire par temps de pluie** | **10–20** | Apports pluviaux directs |

> ⚠️ **Piège terrain** : Un facteur de pointe f_p = 15–20 pour un réseau unitaire implique un **bassin d'égalisation** dont le volume doit être calculé avec soin. La règle empirique de 20–30 % du volume moyen journalier s'applique pour les réseaux à forte variabilité pluviométrique.

**Volume du bassin d'égalisation** (Équation 1.1) :

\[V_{eq} = (Q_{max} - Q_{traitement}) \cdot \Delta t\]

où :
- V_eq = volume utile du bassin (m³),
- Q_max = débit de pointe entrant (m³/h),
- Q_traitement = débit nominal de la filière (m³/h),
- Δt = durée de la pointe (h).

> ⚠️ **Note pour les petites stations (< 5 000 EH)** : Un volume de **10–15 % du Q_moy journalier** peut suffire si un bassin de stockage temporaire est disponible (ex. clarificateur amont non chargé en période creuse). En dessous de 1 000 EH, la variabilité diurne peut être absorbée par un simple tampon en tête de filière.

**Redondance des ouvrages** :

| Taille station | Redondance recommandée | Exemple |
|---------------|------------------------|---------|
| < 5 000 EH | N+0 (1 en service, 1 en maintenance) | 1 dégrilleur + 1 de réserve |
| 5 000–50 000 EH | N+1 (1 de réserve opérationnel) | 2 clarificateurs en parallèle |
| > 50 000 EH | N+1 à N+2 selon criticité | Filières complètes en parallèle |

### 1.3.3 Principe 3 — Hiérarchie des procédés

Ordre de préférence pour la sélection des procédés (du moins au plus complexe) :

1. **Prévention à la source** (zone de protection, réduction des intrants agricoles).
2. **Procédés physiques** (dégrillage, décantation, filtration, UV).
3. **Procédés biologiques** (boues activées, biofiltres, MBBR).
4. **Procédés chimiques** (coagulation, précipitation, chloration, AOP).
5. **Procédés membranaires** (MF, UF, NF, OI).
6. **Procédés thermiques** (évaporation, cristallisation — ZLD).

Ce classement reflète la complexité croissante d'exploitation, le coût énergétique croissant et la génération croissante de résidus.

### 1.3.4 Principe 4 — Traçabilité et métrologie

La qualité du traitement ne peut être garantie sans une instrumentation adaptée. Capteurs indispensables par type de filière :

| Capteur | Paramètre mesuré | Application clé | Fréquence de contrôle |
|---------|-----------------|-----------------|----------------------|
| Turbidimètre en ligne | Turbidité (NTU) | Sortie filtre — indicateur Cryptosporidium | Continue |
| pH-mètre | pH | Coagulation, précipitation métaux, stabilisation | Continue |
| Débitmètre électromagnétique | Débit volumique | Bilans de masse, dosage réactifs | Continue |
| Analyseur d'OD | Oxygène dissous | Aération bassin biologique, Éq. 1.38 | Continue |
| Analyseur de chlore résiduel | Cl₂ libre/combiné | Désinfection — CT requis | Continue |
| Conductimètre | CE (µS/cm) | Contrôle membranes (taux de rejet), détection fuites saumure | Continue |
| Analyseur redox (mV) | Potentiel d'oxydoréduction | Dénitrification, conditions anaérobies | Continue |
| Capteur UVT₂₅₄ | Transmittance UV (%) | Contrôle du réacteur UV — dose effective | Continue |

**Seuils UVT₂₅₄ pour la désinfection UV** (Équation 1.2) :

La dose UV absorbée est directement proportionnelle à la transmittance :

\[D_{UV} = E_0 \cdot T_{UV} \cdot t\]

où T_UV est la transmittance à 254 nm (adimensionnel, 0–1) et E_0 l'irradiance (mW/cm²).

> ⚠️ **Seuils opérationnels UVT₂₅₄** :
>
> | UVT₂₅₄ (%) | Situation | Action recommandée |
> |------------|-----------|-------------------|
> | ≥ 85 | Eau limpide, traitement UV optimal | Standard — dose nominale selon cible d'abattement |
> | 70–85 | Eau légèrement chargée en MON | Augmenter la puissance UV ou réduire le débit |
> | **50–70** | **Eau chargée — efficacité réduite** | **Prétraitement obligatoire (coagulation + filtration)** |
> | < 50 | Eau très chargée — UV inefficace | Changer de technologie de désinfection (O₃, ClO₂) |

> 🔧 **Calibration** : Le capteur UVT₂₅₄ doit être étalonné mensuellement (solution de référence NIST) et nettoyé quotidiennement (dépôt de biofilm). Une dérive de –5 % de UVT₂₅₄ non corrigée peut entraîner une sous-dosation de 15–25 % de la dose UV réelle.

### 1.3.5 Principe 5 — Gestion intégrée des résidus

Chaque opération unitaire génère des résidus dont la nature et le volume doivent être anticipés dès la conception :

| Résidu | Source | Volume indicatif | Filière de traitement |
|--------|--------|-----------------|----------------------|
| Boues physico-chimiques | Coagulation, précipitation | 5–15 g MS/m³ traité | Épaississement + déshydratation (Partie 11) |
| Boues biologiques | Boues activées | 0,3–0,5 kg MVS/kg DBO₅ éliminé | Stabilisation + déshydratation (Partie 11) |
| Concentrats de membranes | NF/OI | 10–30 % du débit alimenté | Rejet contrôlé, BMED, ZLD (Partie 9.5) |
| Charbons actifs saturés (GAC) | Adsorption PFAS/micropolluants | 1–5 kg/m³ traité | Incinération ≥ 850 °C si PFAS (Partie 11.5) |
| Résines échangeuses usées | Dénitratation, déphosphoration, PFAS | Variable | Régénération ou incinération (Partie 11.5) |
| Refus de dégrillage | Prétraitement | 1–5 L/m³ d'ERU | Centre de tri / incinération (Partie 4.1) |
| Sables, graisses | Prétraitement | 10–30 L/m³ d'ERU | Centre d'enfouissement technique (CET) (Partie 4.1) |

---

## 1.4. Rappels de base : unités, conversions, notations

### 1.4.1 Unités SI et unités pratiques

| Grandeur | Symbole | Unité SI | Unités pratiques | Conversions |
|---------|---------|---------|-----------------|-------------|
| Longueur | L | m | mm, cm, km | 1 m = 100 cm = 1 000 mm |
| Surface | A | m² | cm², ha | 1 ha = 10 000 m² |
| Volume | V | m³ | L, hL | 1 m³ = 1 000 L |
| Débit volumique | Q | m³/s | m³/h, L/s, L/min | 1 L/s = 3,6 m³/h ; 1 m³/h = 0,2778 L/s |
| Débit massique | q_m | kg/s | kg/h, t/j | — |
| Concentration | C | kg/m³ | mg/L, µg/L, g/m³ | 1 mg/L = 1 g/m³ = 10⁻³ kg/m³ |
| Pression | P | Pa | bar, kPa, mCE | 1 bar = 100 kPa ; 1 mCE = 9,81 × 10⁻³ bar |
| Température | T | K | °C | T(K) = T(°C) + 273,15 |
| Masse molaire | M | g/mol | — | — |
| Viscosité dynamique | μ | Pa·s = kg/(m·s) | mPa·s = cP | 1 cP = 1 mPa·s |
| Viscosité cinématique | ν | m²/s | mm²/s = cSt | ν = μ/ρ |
| Puissance | P | W | kW, ch | 1 ch = 735,5 W ; 1 kWh = 3 600 kJ |
| Énergie | E | J | kWh, MJ | 1 kWh = 3,6 MJ |
| Dureté (TH, TAC) | — | — | °f (degrés français) | 1 °f = 10 mg/L CaCO₃ = 0,1 mmol/L |

> 📐 **Note sur les degrés français** : 1 °f = 10 mg/L exprimé en équivalent CaCO₃ = 0,1 mEq/L. Conversion utile : TH (°f) = 2,5 × [Ca²⁺] (mmol/L) + 4,1 × [Mg²⁺] (mmol/L).

**Encadré — Normes analytiques de référence** :

| Paramètre | Norme de mesure | Méthode |
|-----------|----------------|---------|
| Turbidité | NF EN ISO 7027-1 (2016) | Néphélométrie 90°, λ = 860 nm |
| pH | NF EN ISO 10523 (2012) | Électrode de verre |
| DCO | NF EN ISO 15705 (2002) | Minéralisation K₂Cr₂O₇ |
| DBO₅ | NF EN 1899-1 (1998) | Dilution-incubation 20 °C, 5 j |
| Azote total | NF EN 12260 (2003) | Oxydation thermique (TNb) |
| PFAS | NF EN ISO 21676 (2022) | LC-MS/MS (méthode officielle UE) |
| MES | NF EN 872 (2005) | Filtration 0,45 µm + gravimétrie |

### 1.4.2 Propriétés physiques de l'eau

La connaissance des propriétés physiques est indispensable pour les calculs hydrauliques et les bilans thermiques.

| T (°C) | Masse volumique ρ (kg/m³) | Viscosité dynamique μ (×10⁻³ Pa·s) | Viscosité cinématique ν (×10⁻⁶ m²/s) | Tension de surface σ (mN/m) |
|--------|--------------------------|-----------------------------------|--------------------------------------|----------------------------|
| 0 | 999,8 | 1,787 | 1,787 | 75,6 |
| 5 | 999,9 | 1,519 | 1,519 | 74,9 |
| 10 | 999,7 | 1,307 | 1,307 | 74,2 |
| 15 | 999,1 | 1,139 | 1,140 | 73,5 |
| 20 | 998,2 | 1,002 | 1,004 | 72,8 |
| 25 | 997,0 | 0,890 | 0,893 | 72,0 |
| 30 | 995,6 | 0,797 | 0,801 | 71,2 |

### 1.4.3 Cinétique des réactions chimiques et biologiques

**Loi de vitesse générale** (Équation 1.3) :

\[r = -\frac{d[A]}{dt} = k \cdot [A]^n\]

**Intégration pour les 3 ordres courants** :

| Ordre | Unité de k | Intégration | Demi-vie t₁/₂ | Application typique |
|-------|-----------|-------------|--------------|---------------------|
| 0 | mg/(L·s) | \([A]_t = [A]_0 - k \cdot t\) | \(t_{1/2} = [A]_0 / (2k)\) | Adsorption, photodégradation saturée |
| 1 | s⁻¹, min⁻¹, j⁻¹ | \([A]_t = [A]_0 \cdot e^{-kt}\) | \(t_{1/2} = \ln 2 / k = 0{,}693/k\) | Désinfection, biodégradation, radioactivité |
| 2 | L/(mg·s) | \(\frac{1}{[A]_t} - \frac{1}{[A]_0} = kt\) | \(t_{1/2} = 1/(k \cdot [A]_0)\) | Oxydation chimique (AOP), réactions bimoléculaires |

**Correction de température — Loi d'Arrhenius** (Équation 1.4) :

\[k_T = k_{20} \cdot \theta_T^{(T-20)}\]

| Processus | θ_T (20°C) | θ_T (10°C) | Référence |
|-----------|-----------|-----------|-----------|
| Nitrification | 1,07–1,12 | 1,04–1,06 | Metcalf & Eddy, 2014 |
| Dénitrification | 1,06–1,08 | 1,03–1,05 | Metcalf & Eddy, 2014 |
| Hydrolyse (boues activées) | 1,04–1,08 | 1,02–1,04 | Henze et al., 2000 |
| Biodégradation aérobie | 1,05–1,10 | 1,03–1,05 | Metcalf & Eddy, 2014 |

> 📊 **Exemple Van 't Hoff** : Pour la nitrification avec k₂₀ = 0,25 j⁻¹ et θ_T = 1,10 :
> k₁₀ = 0,25 × 1,10^(10–20) = 0,25 × 1,10⁻¹⁰ = 0,25 × 0,386 = **0,096 j⁻¹**.
> La vitesse de nitrification est réduite de 62 % entre 20 °C et 10 °C. Le SRT de conception doit être multiplié par un facteur de sécurité (typiquement 1,5–2,5) pour les régions à hivers froids.

**Réaction d'ordre 2 — cas général** (Équation 1.5) :

Pour une réaction A + B → Produits, avec [A]₀ ≠ [B]₀ :

\[\ln \frac{[B][A]_0}{[A][B]_0} = k([A]_0 - [B]_0) \cdot t\]

Pour [A]₀ = [B]₀ (cas simplifié) :

\[\frac{1}{[A]_t} - \frac{1}{[A]_0} = k \cdot t\]

### 1.4.4 Théorie des réacteurs idéaux

Les trois réacteurs idéaux constituent la base de tout modèle de conception de filières de traitement.

**Réacteur batch (discontinu)** : aucun flux entrant ou sortant pendant la réaction. Le profil de concentration est identique à celui du PFR (même temps de séjour).

**Réacteur piston (PFR)** : pas de mélange longitudinal. Profil de concentration décroissant de l'entrée à la sortie.

**Réacteur parfaitement mélangé (CSTR)** : mélange instantané et homogène. La concentration en sortie est égale à la concentration dans l'ouvrage.

**Bilan matière général sur un réacteur en régime permanent** (Équation 1.6) :

\[\text{Entrée} - \text{Sortie} + \text{Réaction} = \text{Accumulation} = 0\]

**Tableau comparatif des réacteurs** :

| Type | Ordre 0 | Ordre 1 | Ordre 2 | Volume relatif (même conversion) | Application typique |
|------|---------|---------|---------|----------------------------------|---------------------|
| **Batch / PFR** | \([A]_t = [A]_0 - kt\) | \(\ln([A]_0/[A]) = k\theta\) | \(1/[A] - 1/[A]_0 = k\theta\) | 1 (référence) | Bassin SBR, réacteur UV, PFR |
| **CSTR** | \([A] = [A]_0 - k\theta\) | \([A] = [A]_0/(1+k\theta)\) | \(\mathbf{1/[A] = 1/[A]_0 + k\theta}\) | > 1 (moins efficace à même V) | Bassin d'aération, CSTR biologique |

> ⚠️ **Formule manquante souvent oubliée** : Pour un CSTR d'ordre 2, la forme explicite en [A] est :
> \[[A] = \frac{-1 + \sqrt{1 + 4k[A]_0\theta}}{2k\theta}\]
> (solution positive de l'équation du 2nd degré issue de 1/[A] = 1/[A]₀ + kθ).

**Exemples chiffrés** :

> 📊 **Exemple 1 — PFR, réaction d'ordre 1** : [A]₀ = 50 mg/L, k = 0,23 j⁻¹, θ = 10 j.
> [A] = 50 × e^(-0,23 × 10) = 50 × e^(-2,30) = 50 × 0,100 = **5,0 mg/L** (abattement 90%).

> 📊 **Exemple 2 — CSTR + PFR en série** : [A]₀ = 45 mg/L, k = 0,05 min⁻¹, θ_CSTR = θ_PFR = 5 min.
> Après CSTR : [A]₁ = 45 / (1 + 0,05 × 5) = 45 / 1,25 = **36,0 mg/L** (abattement 20%).
> Après PFR : [A]₂ = 36,0 × e^(-0,05 × 5) = 36,0 × e^(-0,25) = 36,0 × 0,779 = **28,0 mg/L** (abattement 37,8% global).
> Comparaison : CSTR seul (θ = 10 min) → [A] = 45 / (1 + 0,5) = **30,0 mg/L** (abattement 33,3%).
> Le système CSTR + PFR est légèrement moins efficace que le CSTR seul de même θ total, mais permet une meilleure maîtrise du profil de concentration.

**Cascade de N CSTR en série** (θ_total constant) :

| N CSTR | Conversion X (%) | k·θ_total = 2, ordre 1 |
|--------|-----------------|----------------------|
| 1 | 66,7 | [A]/[A]₀ = 0,333 |
| 2 | 75,0 | [A]/[A]₀ = 0,250 |
| 3 | 79,5 | [A]/[A]₀ = 0,205 |
| 5 | 83,8 | [A]/[A]₀ = 0,162 |
| ∞ (= PFR) | 86,5 | [A]/[A]₀ = e⁻² = 0,135 |

*Démonstration : Pour N CSTR identiques : [A]/[A]₀ = 1/(1 + kθᵢ)ᴺ où θᵢ = θ_total/N.*

### 1.4.5 Temps de séjour hydraulique (HRT) et âge des boues (SRT)

**Temps de rétention hydraulique** (Équation 1.14) :

\[HRT = \theta = \frac{V}{Q} \text{ (h ou j)}\]

**Âge des boues (SRT)** (Équation 1.15) :

\[SRT = \theta_c = \frac{M_{boues \; dans \; le \; système}}{M_{boues \; extraites \; par \; jour}} = \frac{X \cdot V}{X_w \cdot Q_w + X_e \cdot Q_e}\]

**SRT cibles selon les processus biologiques** :

| Processus | SRT cible (j) | Température de référence |
|----------|--------------|--------------------------|
| Aération standard (DBO₅ seule) | 4–8 | 20°C |
| Nitrification stable | 10–15 | 15–20°C |
| Nitrification en hiver (T < 12°C) | 15–25 | 10°C |
| Dénitrification simultanée | 12–20 | 15–20°C |
| Déphosphatation biologique (EBPR) | 8–15 | 15–20°C |
| Digestion aérobie (stabilisation) | 20–30 | 20°C |
| Aération prolongée | 20–30 | Variable |

**Détection et quantification des courts-circuits hydrauliques** :

Le coefficient de dispersion axiale D* (adimensionnel) qualifie l'écoulement :

\[D^* = \frac{D_{L}}{u \cdot L}\]

| D* | Type d'écoulement | Indice de Morrill (M = t₉₀/t₁₀) |
|----|-------------------|---------------------------------|
| < 0,01 | PFR (piston) | M < 2 |
| 0,01–0,1 | Écoulement intermédiaire | 2 < M < 6 |
| > 0,1 | CSTR (mélange parfait) | M > 6 |

### 1.4.6 Paramètres de qualité de l'eau

#### Oxygène dissous (OD)

Voir § 2.1.3 pour les valeurs de saturation et la loi de Henry. En biologie des eaux usées, l'OD doit être maintenu :
- **Bassin d'aération** : 1,5–3,0 mg/L (compromis nitrification / économie d'énergie).
- **Zone anoxique** : OD < 0,2 mg/L (dénitrification efficace).
- **Zone anaérobie** : OD = 0 (déphosphatation biologique).

#### DBO₅, DCO, COT

**Définitions** :

| Paramètre | Définition | Méthode | Limite |
|-----------|-----------|---------|--------|
| DBO₅ | O₂ consommé par biodégradation à 20°C en 5 j | Dilution + incubation | Mesure lente (5 j) |
| DCO | O₂ équivalent à l'oxydation chimique complète | Réflux K₂Cr₂O₇ (2 h) | Mesure non spécifique (matières réfractaires incluses) |
| COT | Carbone organique total | Combustion catalytique + NDIR | Mesure rapide (min), incl. réfractaires |

**Ordres de grandeur des ratios** :

| Effluent | DCO/DBO₅ | Interprétation |
|---------|---------|----------------|
| ERU domestique (fr.) | 2,0–2,5 | Facilement biodégradable |
| ERU avec apports industriels | 2,5–4,0 | Biodégradabilité réduite |
| Effluent textile ou tannerie | 4–10 | Composés récalcitrants dominants |
| Effluent chimique / pharmaceutique | > 5 | Traitement physico-chimique ou AOP requis |

**Méthode de Thomas pour la détermination de k₁ et L₀** (Équation 1.25) :

La méthode de Thomas (Thomas, 1937) permet d'estimer les paramètres de la DBO ultime à partir de mesures à 5, 7 et 10 jours.

\[f(t) = \left(\frac{t}{y_t}\right)^{1/3} = \frac{1}{(k_1 L_0)^{1/3}} + \frac{k_1^{2/3}}{3{,}43 \cdot (k_1 L_0)^{1/3}} \cdot t\]

En posant a = ordonnée à l'origine et b = pente de la droite de régression :

\[k_1 \text{ (base 10)} = \frac{2{,}61 \cdot b}{a} \quad ; \quad L_0 = \frac{1}{k_1 \cdot a^3}\]

> ⚠️ **Base de k₁** : Les valeurs tabulées dans Metcalf & Eddy sont en **base 10 (log₁₀)**.
> Conversion : k₁(base e) = **2,303 × k₁(base 10)**.
> Exemple : k₁(base 10) = 0,15 j⁻¹ → k₁(base e) = 0,15 × 2,303 = **0,345 j⁻¹**.
> La demi-vie en base e se calcule : t₁/₂ = ln 2 / k₁(base e) = **2,0 j** dans cet exemple.

> 📊 **Exemple chiffré** : Mesures : DBO₃ = 150 mg/L, DBO₅ = 200 mg/L, DBO₇ = 230 mg/L.
> Calcul de f(t) = (t/y_t)^(1/3) : f(3) = (3/150)^(1/3) = 0,283 ; f(5) = (5/200)^(1/3) = 0,294 ; f(7) = (7/230)^(1/3) = 0,327.
> Régression linéaire → pente b ≈ 0,022 j⁻¹/³, ordonnée a ≈ 0,217.
> k₁(base 10) = 2,61 × 0,022 / 0,217 = **0,264 j⁻¹** ; k₁(base e) = 0,264 × 2,303 = **0,608 j⁻¹**.
> L₀ = 1 / (0,264 × 0,217³) = 1 / (0,264 × 0,0102) = **370 mg/L** (DBO ultime estimée).

#### Turbidité

La turbidité est mesurée par néphélométrie (diffusion de la lumière à 90°). Les unités NTU, FAU et NFU sont numériquement équivalentes pour les eaux de traitement (différences < 5 % pour les plages opérationnelles courantes).

**Correspondance turbidité / MES** :

> ⚠️ La relation turbidité/MES dépend fortement de la granulométrie (voir § 2.1.2 pour la nuance argile/sable).

| Turbidité (NTU) | MES estimée (mg/L) | Type de particules | Filière recommandée |
|-----------------|-------------------|--------------------|---------------------|
| < 1 | < 1–2 | Colloïdes, particules < 1 µm | Eau conforme ou UF |
| 1–10 | 1–10 | Argiles fines | Coagulation-décantation-filtration |
| 10–100 | 10–100 | Argiles, limons | Prétraitement + coagulation renforcée |
| > 100 | > 50 (variable) | Sables fins, limons | Décantation préliminaire + coagulation |

**Seuils réglementaires et opérationnels** :

| Contexte | Seuil | Référence |
|---------|-------|-----------|
| Eau potable distribuée | < 1 NTU | Directive UE 2020/2184 |
| Sortie filtre (eau potable) | < 0,1 NTU | EPA LT2ESWTR ; norme pratique |
| Alimentation membranes OI | **< 0,1 NTU** | Constructeurs membranes |
| Désinfection UV efficace (UVT₂₅₄ ≥ 70 %) | < 1 NTU | Voir § 1.3.4 |

#### TH, TAC et équilibre calco-carbonique

Voir la définition complète et les tableaux TA/TAC corrigés en § 2.1.3. Rappels de calcul :

\[TH \text{ (°f)} = \frac{[Ca^{2+}] \text{ (mg/L)}}{2{,}5} + \frac{[Mg^{2+}] \text{ (mg/L)}}{1{,}52}\]

\[TAC \text{ (°f)} = \frac{[HCO_3^-] \text{ (mg/L)}}{6{,}1} + \frac{[CO_3^{2-}] \text{ (mg/L)}}{3{,}0} + \frac{[OH^-] \text{ (mg/L)}}{1{,}7}\]

> 🔗 → **Partie 6.2** pour le calcul des indices de Langelier et Ryznar à partir de TH, TAC, pH et T°C.

#### Seuils de qualité pour les membranes

> 📐 **Seuils recommandés pour l'alimentation des membranes** (à vérifier avec le constructeur) :

| Paramètre | Alimentation NF | Alimentation OI | Référence |
|-----------|----------------|----------------|-----------|
| Turbidité | < 0,5 NTU | < 0,1 NTU | Constructeurs, AWWA M46 |
| SDI (Silt Density Index) | < 5 | < 3 | ASTM D4189 |
| DCO | < 15 mg/L | **< 5 mg/L** | Constructeurs |
| DBO₅ | < 5 mg/L | **< 1 mg/L** | Constructeurs |
| COT | < 5 mg/L | **< 2 mg/L** | Constructeurs |
| Fer (Fe) | < 0,1 mg/L | **< 0,05 mg/L** | Risque colmatage Fe(OH)₃ |
| Manganèse (Mn) | < 0,05 mg/L | **< 0,02 mg/L** | Risque dépôts MnO₂ |
| Aluminium (Al) | < 0,1 mg/L | **< 0,05 mg/L** | Gel aluminosilicate |
| Chlore résiduel (Cl₂) | < 0,1 mg/L | **= 0** (éliminer avant membrane) | Dégradation polymère PA |
| LSI (Langelier Saturation Index) | — | **–0,5 < LSI < +0** | Risque entartrage/corrosion |

> 🔗 → **Partie 5.3** pour les prétraitements spécifiques membranes (coagulation, UF en amont OI).

### 1.4.7 Formules transversales

#### Bilan de masse général (Équation 1.30)

\[\dot{m}_{entrant} = \dot{m}_{sortant} + \dot{m}_{résidu} + \dot{m}_{élimination}\]

en kg/j ou en mg/L × m³/j.

#### Flux massique (Équation 1.31)

\[F = Q \cdot C\]

où F = flux (kg/j), Q = débit (m³/j), C = concentration (kg/m³ = g/L).

#### Rendement d'élimination (Équation 1.32)

\[R \text{ (\%)} = \left(1 - \frac{C_{sortie}}{C_{entree}}\right) \times 100 = \frac{C_{entree} - C_{sortie}}{C_{entree}} \times 100\]

**Rendement en log₁₀** (désinfection, membranes) :

\[LRV = \log_{10}\left(\frac{C_{entree}}{C_{sortie}}\right)\]

#### Charge surfacique hydraulique (CSH) (Équation 1.33)

\[CSH = \frac{Q}{A} \text{ (m³/(m²·h) = m/h)}\]

où A est la surface de l'ouvrage (décanteur, filtre, flottateur).

**Valeurs typiques** :

| Ouvrage | CSH (m/h) | Remarques |
|---------|-----------|-----------|
| Décanteur lamellaire | 3–7 | Selon inclinaison des lamelles |
| Décanteur classique | 1–3 | Eaux peu chargées |
| Flottateur (DAF) | 5–20 | Avec recyclage d'eau pressurisée |
| Filtre à sable (filtration rapide) | 5–15 | Q_max à contrôler |

#### Rapport F/M (Équation 1.34)

\[F/M = \frac{Q \cdot S_0}{V \cdot X_{MVS}} \text{ (kg DBO₅/(kg MVS·j))}\]

**Plages de conception** :

| Procédé | F/M (kg DBO₅/kg MVS·j) | SRT correspondant |
|---------|------------------------|-------------------|
| Aération prolongée | 0,05–0,15 | 20–30 j |
| Boues activées standard | 0,20–0,40 | 8–12 j |
| Nitrification stable | 0,10–0,25 | 12–20 j |
| MBBR | 0,15–0,30 | Variable |

#### Production nette de biomasse Px (Équation 1.35)

\[P_x = Y \cdot (S_0 - S) \cdot Q - k_d \cdot X_{MVS} \cdot V\]

Où Y_obs = Y / (1 + k_d × θ_c) = rendement de synthèse apparent.

> 📊 **Exemple complet — STEP 10 000 EH** :
> - Q = 2 500 m³/j ; S₀ = 240 mg DBO₅/L ; S = 10 mg/L ; Y = 0,60 kg MVS/kg DBO₅ ; k_d = 0,05 j⁻¹ ; θ_c = 12 j.
> - Y_obs = 0,60 / (1 + 0,05 × 12) = 0,60 / 1,60 = **0,375 kg MVS/kg DBO₅**.
> - P_x = 0,375 × (240 – 10) × 10⁻³ × 2 500 = **216 kg MVS/j**.
> - Volume bassin d'aération : V = P_x × θ_c / X_MVS = 216 × 12 / 3,5 = **741 m³** (pour X_MVS = 3,5 kg/m³).
> - Volume de purge journalier : Q_w = P_x / X_MVS = 216 / 3,5 = **62 m³/j de boues à 3 500 mg/L MVS**.

#### Indice de boues SVI (Équation 1.36)

\[SVI = \frac{V_{30} \text{ (mL/L)}}{X_{MES} \text{ (g/L)}} \text{ (mL/g)}\]

| SVI (mL/g) | Qualité des boues | Action |
|-----------|-------------------|--------|
| < 100 | Bonne décantabilité | Normal |
| 100–150 | Décantabilité moyenne | Surveillance |
| > 150 | Bulking filamenteux naissant | Contrôle des filamenteux |
| > 200 | Bulking sévère | Action corrective urgente (chloration sélective, MCRT) |

#### Indice de Langelier IL et indice de Ryznar IR (Équation 1.37)

\[IL = pH_{mes} - pH_s \quad ; \quad IR = 2 \cdot pH_s - pH_{mes}\]

où pH_s = pH de saturation en CaCO₃ (calculé à partir de T, TH, TAC, force ionique).

| IL | IR | Interprétation | Action |
|----|----|----------------|--------|
| > +0,5 | < 5,5 | Forte tendance à l'entartrage | Antiscalant, acidification |
| 0 à +0,5 | 5,5–6,5 | Légèrement entartrant (film protecteur) | Optimal pour réseau métallique |
| –0,5 à 0 | 6,5–7,0 | Équilibre quasi-stable | OK |
| < –0,5 | > 7,0 | Tendance corrosive | Reminéralisation (CO₂ + calcaire) |
| < –2,0 | > 9,0 | Très agressif | Intervention urgente |

> 🔗 → **Partie 6.2** pour le calcul détaillé de pH_s et les abaques de correction.

### 1.4.8 Tableau des notations

| Symbole | Grandeur | Unité SI | Commentaire |
|---------|---------|---------|------------|
| A | Surface | m² | Surface de décantation, filtration |
| b_H | Taux de déclin des hétérotrophes | j⁻¹ | Typiquement 0,05–0,08 j⁻¹ |
| b_A | Taux de déclin des autotrophes (nitrifiants) | j⁻¹ | Typiquement 0,05–0,15 j⁻¹ |
| C | Concentration | mg/L (= g/m³) | 1 mg/L = 1 g/m³ |
| C* | Concentration de saturation OD | mg/L | Loi de Henry (Éq. 2.4) |
| CT | Concentration × Temps (désinfection) | mg·min/L ou mJ/cm² | Indicateur d'inactivation |
| D* | Coefficient de dispersion axiale adimensionnel | — | D* = D_L / (u·L) |
| DBO₅ | Demande biochimique en O₂ (5 j, 20°C) | mg O₂/L | — |
| DCO | Demande chimique en O₂ | mg O₂/L | — |
| d_p | Diamètre de particule | m (ou µm) | — |
| EBCT | Temps de contact à lit vide | min ou h | Volume lit / débit |
| F | Flux massique (Q × C) | kg/j | — |
| F/M | Rapport substrat / biomasse | kg DBO₅/(kg MVS·j) | — |
| f_p | Facteur de pointe de débit | — | Q_max / Q_moy |
| G | Gradient de vitesse | s⁻¹ | G = √(P/(μ·V)) |
| g | Accélération de la pesanteur | 9,81 m/s² | Standard international |
| HRT | Temps de rétention hydraulique (= θ) | h ou j | V/Q |
| IL | Indice de Langelier | — | pH_mes – pH_s |
| IR | Indice de Ryznar | — | 2·pH_s – pH_mes |
| k | Constante cinétique | Variable selon l'ordre | Voir Tableau 1.10 |
| k₁ | Constante de désoxygenation DBO | j⁻¹ (base e ou log₁₀) | Modèle Streeter-Phelps |
| **k₂** | **Constante de réaération** | **j⁻¹** | **Modèle Streeter-Phelps (sag curve) → Partie 3.4** |
| k_d | Taux de déclin / endogène | j⁻¹ | Boues activées : 0,05–0,15 j⁻¹ |
| k_H | Constante de Henry | mg/(L·atm) | Solubilité des gaz |
| K_La | Coefficient volumique de transfert O₂ | h⁻¹ | — |
| K_S | Constante de demi-saturation (Monod) | mg/L | Substrat à µ = µ_max/2 |
| L | Longueur caractéristique | m | — |
| L₀ | DBO ultime | mg O₂/L | Méthode de Thomas |
| μ | Viscosité dynamique de l'eau | Pa·s (mPa·s = cP) | Tableau 1.7 |
| µ_max | Taux de croissance maximal (Monod) | j⁻¹ | Nitrification : µ_max = 0,3–0,5 j⁻¹ à 20°C |
| MES | Matières en suspension | mg/L | — |
| MVS | Matières volatiles en suspension | mg/L | ≈ 70–80 % de MES pour boues activées |
| ν | Viscosité cinématique (= μ/ρ) | m²/s (cSt) | Tableau 1.7 |
| OD | Oxygène dissous | mg/L | — |
| P | Puissance | W ou kW | Transmise au fluide |
| P_x | Production nette de biomasse | kg MVS/j | Éq. 1.35 |
| pH_s | pH de saturation en CaCO₃ | — | Calcul Langelier |
| Q | Débit volumique | m³/h ou m³/j | — |
| Q_w | Débit de purge des boues | m³/j | — |
| R | Rendement d'élimination | % | Éq. 1.32 |
| Re | Nombre de Reynolds | — | V·L·ρ/μ = V·L/ν |
| Re_p | Reynolds particulaire | — | v_t·d_p/ν |
| ρ | Masse volumique de l'eau | kg/m³ | Tableau 1.7 |
| ρ_p | Masse volumique des particules | kg/m³ | Argile : 2 600–2 800 kg/m³ |
| S₀ | Concentration en substrat (entrée) | mg/L | — |
| S | Concentration en substrat (sortie) | mg/L | — |
| SDI | Silt Density Index | — | Indicateur colmatage membranes |
| SOTR | Standard Oxygen Transfer Rate | kg O₂/(kWh) | Eau claire, 20°C, 0 mg/L OD |
| SRT | Sludge Retention Time (âge des boues) | j | Éq. 1.15 |
| SUVA₂₅₄ | UV specific absorbance à 254 nm | L/(mg·m) | Éq. 2.19 |
| SVI | Sludge Volume Index | mL/g | Éq. 1.36 |
| t₁/₂ | Demi-vie | j ou h ou s | — |
| TAC | Titre alcalimétrique complet | °f | 1 °f = 10 mg/L CaCO₃ |
| TH | Titre hydrotimétrique (dureté) | °f | — |
| θ_c | Âge des boues (= SRT) | j | — |
| θ_T | Coefficient de correction thermique (Arrhenius) | — | Éq. 1.4 |
| UVT₂₅₄ | Transmittance UV à 254 nm | % | > 70 % requis pour UV efficace |
| V | Volume de l'ouvrage | m³ | — |
| v_t | Vitesse terminale de Stokes | m/s | Loi de Stokes, Re_p < 1 |
| X | Concentration en biomasse (boues activées) | mg MVS/L | — |
| Y | Rendement de synthèse vrai | kg MVS/kg DBO₅ | — |
| Y_A | Rendement des autotrophes (nitrifiants) | kg MVS/kg N | ≈ 0,10–0,14 kg MVS/g N |
| Y_H | Rendement des hétérotrophes | kg MVS/kg DBO₅ | ≈ 0,40–0,65 |
| Y_obs | Rendement observé (net) | kg MVS/kg DBO₅ | Y_obs = Y/(1 + k_d·θ_c) |

---

## Références de la Partie 1

- **Metcalf & Eddy / AECOM** (2014), *Wastewater Engineering : Treatment and Resource Recovery*, 5e éd., McGraw-Hill.
- **Mémento Degrémont®** (SUEZ, mise à jour continue), *Traitement de l'eau potable, des eaux usées et des boues* — www.suezwaterhandbook.fr
- **OMS** (2022), *Guidelines for Drinking-water Quality*, 5e éd., 2e addendum.
- **Directive (UE) 2020/2184** du Parlement européen et du Conseil, JOUE L 435, 23 décembre 2020.
- **Directive (UE) 2024/3019** du Parlement européen et du Conseil du 27 novembre 2024, JOUE L, 12 décembre 2024.
- **EPA** (2006), *LT2ESWTR* — Long-Term 2 Enhanced Surface Water Treatment Rule.
- **NF EN ISO 7027-1** (2016) : Qualité de l'eau — Turbidité.
- **NF EN 15705** (2002) : Qualité de l'eau — Détermination de l'indice de boues (SVI).
- **Thomas H.A.** (1937), The Pollution Load Capacity of Streams, *Water & Sewage Works*, 89, 206–207.
- **Streeter H.W., Phelps E.B.** (1925), *A Study of the Pollution and Natural Purification of the Ohio River*, USPHS Bulletin 146.
