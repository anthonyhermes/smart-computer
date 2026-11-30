# PARTIE 4 — TRAITEMENTS BIOLOGIQUES AVANCÉS : AZOTE, PHOSPHORE ET PROCÉDÉS SPÉCIALISÉS
**Document** : Outils de conception et de calcul pour le traitement de l'eau  
**REV1 — 21/05/2026** | Auteur : Anthony Palairet | Conforme aux standards SAUR/NSI  
🔗 Suite directe de la Partie 3 REV6

---

## 📋 LÉGENDE DES NIVEAUX DE LECTURE

| Icône | Signification |
|-------|---------------|
| 📐 | Formule validée terrain |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain |
| 📊 | Exemple chiffré |
| 🔗 | Renvoi croisé |
| 🟢 | Encadré fiche terrain (fond vert) |
| 🛡️ | Consigne sécurité |
| 📜 | Référence réglementaire |
| 🌳 | Arbre de décision |
| ⭐ | Niveau de priorité |

---

## 📌 RÉSUMÉ EXÉCUTIF — PARTIE 4

**10 formules clés à retenir :**

| N° | Formule | Objet | Section |
|----|---------|-------|---------|
| 4.1 | μ_N = μ_N,max · [NH₄⁺] / (K_N + [NH₄⁺]) · OD / (K_O + OD) | Cinétique Nitrosomonas (Monod) | 4.1.2 |
| 4.2 | O₂_nitri = 4,57 · ΔN-NH₄ | Consommation O₂ nitrification (kg O₂/kg N) | 4.1.3 |
| 4.3 | θ_c,min = 1 / (μ_N,max · e^(0,098·(T-15)) − b_N) | SRT minimal pour nitrification stable | 4.1.4 |
| 4.4 | NO₃⁻_élim = DCO_dénitri / 2,86 | Dénitrification : DCO consommée (g DCO/g NO₃⁻) | 4.2.2 |
| 4.5 | V_anoxie = Q · (NO₃⁻_entrée − NO₃⁻_cible) · 2,86 / (DCO_biodégrad · μ_D) | Volume zone anoxique | 4.2.3 |
| 4.6 | ΔP_bio = Y_P · DCO_élim − 1,5 · Px | Phosphore éliminé par voie biologique | 4.3.2 |
| 4.7 | Dose_FeCl₃ = ΔP_physico / (0,37 · P_actif) | Dose précipitant pour déphosphatation | 4.3.3 |
| 4.8 | R_NH₄⁺ = V_NH₄⁺ · A_biofilm · η_biofilm | Taux d'élimination en biofilm (MBBR, lits bactériens) | 4.4.2 |
| 4.9 | CT = C_désinfectant · t_contact (mg/L·min) | Efficacité désinfection (Ct) | 4.5.2 |
| 4.10 | Log_abattement = CT_fourni / CT_requis · Log_cible | Abattement pathogènes par désinfection | 4.5.3 |

**5 KPI critiques :**

| KPI | Unité | Seuil normal | Seuil critique | Action |
|-----|-------|-------------|----------------|--------|
| N-NH₄⁺ en sortie | mg/L | < 2 | > 10 | Augmenter θ_c ou O₂ |
| N_total en sortie | mg/L | < 10 | > 15 | Vérifier dénitrification |
| P_total en sortie | mg/L | < 1 | > 2 | Ajuster dose coagulant |
| θ_c / θ_c,min | — | > 3 | < 1,5 | Réduire purge boues |
| CT chlore (E. coli) | mg/L·min | > 30 | < 10 | Prolonger contact ou ↑ dose |

---

## 4.1 NITRIFICATION BIOLOGIQUE

### 4.1.1 Principes et stœchiométrie

La nitrification est une oxydation en deux étapes réalisée par des bactéries autotrophes : [cite:1]
- **Nitrosation** (Nitrosomonas, Nitrosospira) : 
  \[ \text{NH}_4^+ + 1{,}5\ \text{O}_2 \rightarrow \text{NO}_2^- + \text{H}_2\text{O} + 2\text{H}^+ \quad (4.1) \]
- **Nitratation** (Nitrobacter, Nitrospira) : 
  \[ \text{NO}_2^- + 0{,}5\ \text{O}_2 \rightarrow \text{NO}_3^- \quad (4.2) \]
- **Bilan global** : 
  \[ \text{NH}_4^+ + 2\ \text{O}_2 \rightarrow \text{NO}_3^- + \text{H}_2\text{O} + 2\text{H}^+ \quad (4.3) \]

| Paramètre | Valeur stœchiométrique | Unité |
|-----------|----------------------|-------|
| O₂ consommé (nitrosation) | 3,16 | g O₂/g N-NH₄⁺ |
| O₂ consommé (nitratation) | 1,11 | g O₂/g N-NO₂⁻ |
| **O₂ total (nitrification complète)** | **4,57** | **g O₂/g N-NH₄⁺** |
| Alcalinité consommée | 7,14 | g CaCO₃/g N-NH₄⁺ |
| Accroissement biomasse nitrifiante | 0,10–0,15 | g MVS/g N-NH₄⁺ |

⚠️ **Piège** : La nitrification consomme de l'alcalinité (7,14 g CaCO₃/g N). Si le TAC est < 2,5 mmol/L en entrée, le pH chute en dessous de 6,5 → inhibition totale des Nitrosomonas. Prévoir une correction alcalinité (NaHCO₃ ou recirculation concentrat).

### 4.1.2 Cinétique de Monod — Nitrosomonas

📐 **Formule 4.4 — Taux de croissance spécifique :**
\[ \mu_N = \mu_{N,\max} \cdot \frac{[\text{NH}_4^+]}{K_N + [\text{NH}_4^+]} \cdot \frac{\text{OD}}{K_O + \text{OD}} \cdot \Theta^{(T-20)} \quad (4.4) \]

| Paramètre | Définition | Valeur typique |
|-----------|-----------|----------------|
| μ_N,max | Taux de croissance max (20°C) | 0,30–0,80 j⁻¹ (0,47 j⁻¹ recommandé SAUR) |
| K_N | Constante de Michaelis (NH₄⁺) | 0,5–1,0 mg N/L |
| K_O | Constante de Michaelis (O₂) | 0,3–0,5 mg O₂/L |
| θ | Coefficient de température | 1,072 (Arrhenius, 10–25°C) |
| b_N | Taux de déclin endogène | 0,04–0,08 j⁻¹ |

📊 **Exemple** — À T=15°C, NH₄⁺ = 5 mg/L (non limitant), OD = 2 mg/L :
μ_N = 0,47 × (5/(0,75+5)) × (2/(0,4+2)) × 1,072^(15-20) = 0,47 × 0,87 × 0,83 × 0,70 = **0,237 j⁻¹**

### 4.1.3 Besoins en oxygène pour la nitrification

📐 **Formule 4.5 :**
\[ O_{2,N} = 4{,}57 \cdot \Delta N\text{-}\text{NH}_4^+ \cdot Q \quad \text{(kg O}_2\text{/j)} \quad (4.5) \]

Avec correction en conditions réelles (🔗 Partie 3, §3.2.5) :
\[ \text{AOTR}_N = O_{2,N} / (\alpha \cdot \beta \cdot (C_s - C_L)/C_{s,20} \cdot \theta^{T-20}) \quad (4.6) \]

⚠️ **Piège** : Ne jamais additionner O₂_carbone + O₂_nitri avant correction AOTR — appliquer α·β·(Cs-CL) à chaque terme séparément, car les conditions peuvent différer (aération zonée).

### 4.1.4 SRT minimal pour la nitrification

📐 **Formule 4.6 — θ_c,min :**
\[ \theta_{c,\min} = \frac{1}{\mu_{N,\max} \cdot e^{0{,}098(T-15)} - b_N} \quad (4.7) \]

| T (°C) | θ_c,min (j) | θ_c recommandé (j) = 3 × θ_c,min |
|--------|-------------|-----------------------------------|
| 10 | 8,2 | 24,6 |
| 12 | 6,5 | 19,5 |
| 15 | 4,8 | 14,4 |
| 18 | 3,5 | 10,5 |
| 20 | 2,7 | 8,1 |

📜 **Réglementation** : Arrêté du 21/07/2015 (STEP > 10 000 EH en zone sensible) : N-NH₄⁺ < 2 mg/L en sortie et N_total < 10–15 mg/L selon EH.

---

## 🟢 FICHE TERRAIN 4-T1 — Diagnostic d'une nitrification défaillante

🔴 **Symptômes** : N-NH₄⁺ en sortie > 5 mg/L, pH en bassin < 6,8, N-NO₃⁻ faible ou nul.

🔍 **Diagnostic (étapes)** :
1. Mesurer N-NH₄⁺ en entrée/sortie, pH en bassin, OD (cible 2–3 mg/L), T°C, TAC
2. Calculer θ_c actuel (formule 4.7) et comparer à θ_c,min (tableau ci-dessus)
3. Vérifier ratio DCO/N-NH₄⁺ (> 6 → compétition hétérotrophes/autotrophes)
4. Analyser la boue : microscopie (filamenteux) + DSVI

✅ **Actions** :
- OD < 1,5 mg/L → Augmenter débit d'air (vérifier diffuseurs : 🔗 Partie 3, Fiche 3.2.5b)
- θ_c < θ_c,min → Réduire purge boues immédiatement
- TAC < 2 mmol/L → Injecter NaHCO₃ (dose = 7,14 × ΔN-NH₄⁺ mg/L)
- T < 10°C → Couvrir le bassin ou augmenter θ_c à 25+ j

⚠️ **Piège terrain** : Une nitrification partielle (accumulation NO₂⁻) peut indiquer une inhibition par les métaux lourds ou une surcharge ammoniacale transitoire. Mesurer le rapport NO₂⁻/NO₃⁻ en sortie (normal < 5%).

📊 **Données de référence SAUR** : α_nitrif ≥ 85% attendu pour θ_c > 3 × θ_c,min en ZRU.

---

## 4.2 DÉNITRIFICATION BIOLOGIQUE

### 4.2.1 Principes et stœchiométrie

La dénitrification réduit NO₃⁻ → N₂ par des bactéries hétérotrophes facultatives en conditions anoxiques (OD < 0,2 mg/L) : [cite:1][cite:2]
\[ 6\text{ NO}_3^- + 5\text{ CH}_3\text{OH} \rightarrow 3\text{ N}_2 + 5\text{ CO}_2 + 7\text{ H}_2\text{O} + 6\text{ OH}^- \quad (4.8) \]

Avec DCO réelle (eau usée) :
\[ \text{NO}_3^- + 0{,}35\ \text{g MVS synthétisés} \rightarrow \text{N}_2 \quad \text{consommation : 2,86 g DCO/g NO}_3^-\text{-N} \quad (4.9) \]

| Substrat carboné | Facteur de dénitrification (g DCO/g NO₃⁻-N) | Rendement dénitrification |
|-----------------|---------------------------------------------|--------------------------|
| DCO brute (influent) | 2,86 | 80–90% |
| Méthanol externe | 3,10 | > 95% |
| Acétate de sodium | 3,00 | > 95% |
| Éthanol | 2,95 | > 95% |
| Endogène (déclin cellulaire) | 8,0–12,0 | 40–60% |

### 4.2.2 Configurations des procédés de nitrification-dénitrification

```mermaid
flowchart LR
    A[Effluent brut] --> B[Zone anoxique
PRÉ-DÉNITRIFICATION]
    B --> C[Zone aérobie
NITRIFICATION]
    C --> D[Recirculation interne
Ri = 1-4×Q]
    D --> B
    C --> E[Clarificateur
Recirculation boues Rs]
    E --> B
    E --> F[Effluent traité
NO₃⁻ < 10 mg/L]
    style B fill:#fff9e6,stroke:#f5a623
    style C fill:#e6f3ff,stroke:#0066cc
```

**Configurations principales** :

| Configuration | Principe | Avantage | Limite |
|---------------|---------|----------|--------|
| Wuhrmann (post-dénitri) | Aérobie → Anoxique | Simple | Substrat endogène lent |
| Ludzack-Ettinger (pré-dénitri) | Anoxique → Aérobie | Utilise DCO brute | NO₃⁻ résiduel ~5 mg/L |
| **Bardenpho 4 étapes** | Anoxie-Aérobie-Anoxie-Aérobie | < 5 mg/L N_total | Volume plus important |
| **UCT / Johannesburg** | Avec zone anaérobie (EBPR) | N + P simultanés | Complexité hydraulique |
| SBR séquentiel | Phases temporelles | Flexibilité | Gestion cycles |

### 4.2.3 Dimensionnement de la zone anoxique

📐 **Formule 4.10 — Volume anoxique nécessaire :**
\[ V_{anox} = \frac{Q \cdot (\text{NO}_3^- \text{ à éliminer})}{\text{SDNRm} \cdot X_{\text{MVS}}} \quad (4.10) \]

Où SDNR_m (Specific Denitrification Rate, g NO₃⁻-N/g MVS/j) :

| Source de carbone | SDNR (g NO₃⁻/g MVS/j) | T (°C) |
|------------------|-----------------------|--------|
| Influent brut (pré-dénitri) | 0,030–0,080 | 20 |
| Effluent décanteur primaire | 0,020–0,040 | 20 |
| Endogène (post-dénitri) | 0,010–0,025 | 20 |
| Méthanol externe | 0,080–0,150 | 20 |

Correction température : SDNR_T = SDNR_20 × 1,08^(T-20)

📊 **Exemple** — STEP 20 000 EH, configuration Ludzack-Ettinger modifié :
- Q = 4 000 m³/j, NO₃⁻ à éliminer = 25 mg N/L, X = 3 500 mg MVS/L, SDNR = 0,050 g/g/j
- V_anox = 4 000 × 0,025 / (0,050 × 3,5) = **571 m³** (soit 3,4 h de temps de séjour)
- Vérification : V_aérobie correspondant pour θ_c = 15 j → V_aéro = 15 × Px / X = **1 200 m³**

### 4.2.4 Taux de recirculation interne optimal

📐 **Formule 4.11 :**
\[ R_i = \frac{\text{NO}_3^- \text{ formés} - \text{NO}_3^- \text{ cible}}{\text{NO}_3^- \text{ cible}} \quad (4.11) \]

| NO₃⁻ cible (mg/L) | Ri optimal | Rendement dénitrification |
|--------------------|-----------|--------------------------|
| 10 | 2,5 | 71% |
| 7 | 3,5 | 78% |
| 5 | 4,0 | 80% |
| 3 | 7,0 | 88% |

⚠️ **Piège** : Ri > 5 entraîne une consommation énergétique excessive (pompage) et peut perturber la sédimentation. La limite économique est Ri ≤ 4 (rendement marginal décroissant).

---

## 🟢 FICHE TERRAIN 4-T2 — Ajustement de la dénitrification en exploitation

🔴 **Symptômes** : N_total en sortie > 15 mg/L, accumulation de mousse en bassin anoxique, bulles de N₂ sur clarificateur (dénitrification parasite).

🔍 **Diagnostic (étapes)** :
1. Mesurer NO₃⁻ en entrée/sortie zone anoxique et en sortie STEP
2. Mesurer OD en zone anoxique (cible < 0,2 mg/L) et vérifier le taux de recirculation
3. Calculer SDNR réel : SDNR = (NO₃⁻_entrée_anox − NO₃⁻_sortie_anox) × Q / (X_MVS × V_anox × 1000)
4. Comparer DCO/N-NO₃⁻ (besoin : 2,86 g DCO/g NO₃⁻-N)

✅ **Actions** :
- SDNR faible → Vérifier DCO disponible en entrée anoxique (ratio DCO/N-NO₃⁻ doit être > 3,5)
- Dénitrification parasite → Augmenter fréquence de raclage du fond clarificateur
- N_total résiduel > 10 mg/L → Envisager carbone externe (méthanol, acétate) — coût 0,10–0,25 €/m³

⚠️ **Piège terrain** : La dénitrification en fond de clarificateur (N₂ gazeux → flottation boues) est souvent confondue avec un bulking. Identification : mousse grise légère ≠ mousse brune filamenteuse.

📊 **SAUR — Expérience Ile-de-France 2024** : Sur une STEP 40 000 EH, l'injection d'acétate de sodium (15 mg DCO/L) en tête de zone anoxique a permis de passer de N_total = 18 → 8 mg/L, pour un coût supplémentaire de 0,08 €/m³.

---

## 4.3 ÉLIMINATION BIOLOGIQUE DU PHOSPHORE (EBPR)

### 4.3.1 Principe — Bactéries accumulatrices de polyphosphates (PAO)

L'EBPR repose sur l'alternance de phases anaérobie-aérobie pour sélectionner les organismes PAO (Accumulibacter phosphatis) : [cite:3]

| Phase | Conditions | Réaction PAO |
|-------|-----------|-------------|
| **Anaérobie** | OD = 0, NO₃⁻ = 0 | Absorption AGV → PHA + relargage PO₄³⁻ |
| **Aérobie** | OD ≥ 2 mg/L | Oxydation PHA → stockage poly-P + absorption PO₄³⁻ |

Conditions requises :
- Substrat facilement biodégradable (AGV/SCFA) en zone anaérobie : min 50 mg DCO_agv/L
- Absence totale de NO₃⁻ en zone anaérobie (inhibition PAO)
- Rapport DBO₅/P ≥ 20 g/g (sinon déphosphatation physico-chimique complémentaire nécessaire)

### 4.3.2 Dimensionnement EBPR

📐 **Formule 4.12 — Phosphore éliminé par voie biologique :**
\[ \Delta P_{bio} = f_P \cdot \frac{P_x}{1000} \quad \text{(kg P/j)} \quad (4.12) \]

Où f_P = fraction en phosphore de la biomasse = 0,02–0,07 g P/g MVS (EBPR actif → haut de fourchette)

📐 **Formule 4.13 — Volume zone anaérobie :**
\[ V_{anae} = \frac{Q \cdot \text{DCO}_{agv}}{r_{AGV} \cdot X_{PAO}} \quad (4.13) \]

Temps de séjour recommandé en zone anaérobie : **1,0–2,0 h**

| DBO₅/P influent | EBPR seul suffisant ? | Rendement EBPR |
|-----------------|-----------------------|----------------|
| > 40 | Oui | P_sortie < 1 mg/L |
| 20–40 | Oui avec précaution | P_sortie 1–2 mg/L |
| < 20 | Non — compléter par P physico-chimique | P_sortie variable |

### 4.3.3 Déphosphatation physico-chimique complémentaire

📐 **Formule 4.14 — Dose de chlorure ferrique FeCl₃ :**
\[ D_{\text{FeCl}_3} = \frac{\Delta P_{physico} \times M_{\text{FeCl}_3}}{M_P \times P_{actif}} = \frac{\Delta P \times 162{,}2}{31 \times P_{actif}} \quad (4.14) \]

Soit approximativement **5,2 g FeCl₃ (à 40%) par g P à précipiter**.

Réaction de précipitation :
\[ \text{FeCl}_3 + \text{PO}_4^{3-} \rightarrow \text{FePO}_4 \downarrow + 3\text{ Cl}^- \quad (4.15) \]

| Réactif | Dose typique | Production boues sèches | Risque |
|---------|-------------|------------------------|--------|
| FeCl₃ (40%) | 5,2 g/g P | +4,0 g MES/g P | Corrosion, pH < 6 |
| PAC-Al (18%) | 7,0 g/g P | +3,5 g MES/g P | Résidu Al³⁺ |
| Chaux (Ca(OH)₂) | 8,0 g/g P | +9,0 g MES/g P | pH élevé, encrassement |
| FeSO₄ (PIX) | 6,2 g/g P | +4,5 g MES/g P | Odeur, réduction sulfate |

🛡️ **Sécurité** : FeCl₃ pur est très corrosif (pH < 1). Porter combinaison étanche, lunettes et gants nitrile. En cas de déversement : neutraliser avec NaHCO₃ sec, ne pas utiliser d'eau → formation HCl gazeux.

📜 **Réglementation** : Directive ERU (91/271/CEE) + Arrêté 22/06/2007 : P_total < 1–2 mg/L selon taille STEP et zone sensible.

---

## 🟢 FICHE TERRAIN 4-T3 — Optimisation de la déphosphatation

🔴 **Symptômes** : P_total en sortie > 2 mg/L, dépôts blancs sur ouvrages (struvite MgNH₄PO₄), coloration rougeâtre de l'effluent (excès FeCl₃).

🔍 **Diagnostic** :
1. Mesurer P_total, PO₄³⁻ et P_particulaire en entrée/sortie
2. Calculer ratio molaire Fe/P (cible : 1,2–1,5 mol/mol)
3. Vérifier point d'injection (coagulant doit être injecté avant la zone de mélange)
4. En cas d'EBPR : mesurer AGV en entrée zone anaérobie (cible ≥ 50 mg DCO/L)

✅ **Actions** :
- Excès FeCl₃ (eau colorée) → Réduire dose et ajuster via jar-test hebdomadaire
- EBPR sous-performant → Vérifier absence NO₃⁻ en zone anaérobie (< 1 mg N/L)
- Struvite sur parois → Ajouter traitement anti-précipitation en ligne ou rinçage acide citriqe mensuel

📊 **Référence** : Jar-test déphosphatation SAUR : pH optimal précipitation FePO₄ = 5,5–6,5 → réduire dose si pH bassin > 7,5.

---

## 4.4 PROCÉDÉS À CULTURES FIXÉES ET MBR

### 4.4.1 Lits bactériens et biodisques

Les procédés à biomasse fixée immobilisent les micro-organismes sur un support (plastique, pierre ponce, mousse) : [cite:1][cite:4]

| Procédé | Support | Charge volumique (g DBO₅/m³/j) | Application |
|---------|---------|-------------------------------|-------------|
| Lit bactérien classique | Pierre concassée (⌀ 5–10 cm) | 100–500 | EU domestiques |
| Lit bactérien plastique | Anneaux, rayons plastique | 500–2000 | EU industrielles |
| MBBR | Médias mobiles (KALDNES) | 1000–5000 | N/P + polissage |
| Biofiltre aéré (BAF) | Argex, pouzzolane | 1000–8000 | Filtration + bio |
| Disques biologiques | Disques rotatifs | 50–150 g/m² | STEP < 5 000 EH |

📐 **Formule 4.16 — Dimensionnement lit bactérien :**
\[ V_{\text{support}} = \frac{L_{\text{DBO}_5}}{C_v} \quad \text{et} \quad A_{\text{surface}} = \frac{L_{N}}{R_{NH_4^+}} \quad (4.16) \]

Où :
- L_DBO₅ = charge journalière entrante (g DBO₅/j)
- C_v = charge volumique cible (g/m³/j)
- R_NH₄⁺ = taux d'élimination surfacique NH₄⁺ en MBBR ≈ 0,5–1,5 g N/m²/j (médias type K5)

### 4.4.2 Réacteurs biologiques à membrane (MBR)

Le MBR combine boues activées + filtration membranaire (UF, 0,04–0,2 µm) : [cite:1]

| Paramètre | MBR | Boues activées classiques |
|-----------|-----|--------------------------|
| MLSS | 8 000–15 000 mg/L | 2 000–4 000 mg/L |
| θ_c | 15–40 j | 5–15 j |
| Volume bassin | ×0,3–0,5 vs BA | Référence |
| Qualité effluent | MES < 1 mg/L | MES 10–20 mg/L |
| Nitrification | Complète (θ_c élevé) | Conditionnelle |
| F/M | 0,05–0,20 | 0,15–0,40 |

📐 **Formule 4.17 — Flux membranaire normalisé (TMP normalisé) :**
\[ J_{\text{norm}} = J_{\text{mesuré}} \cdot \frac{\mu_T}{\mu_{20}} \quad (4.17) \]

\[ \text{PTM normalisé} = \text{PTM mesuré} \cdot \frac{\mu_{20}}{\mu_T} \quad (4.18) \]

Suivi du colmatage (🔗 Partie 3, §3.3.4) :

| PTM (bar) | État membrane | Action |
|-----------|--------------|--------|
| < 0,10 | Membrane propre | — |
| 0,10–0,20 | Colmatage réversible | Relaxation + backwash |
| 0,20–0,35 | Colmatage avancé | CIP doux (NaOCl 200 mg/L) |
| > 0,35 | Colmatage irréversible | CIP intensif (acide citrique + NaOCl) |

🛡️ **Sécurité MBR** : Les CIP avec NaOCl concentré (1 000–5 000 mg/L) nécessitent un espace ventilé (dégagement de Cl₂). EPI obligatoires : masque demi-face FFP3 + gants butyle + lunettes.

---

## 🌳 ARBRE DE DÉCISION 4.1 — Choix de la filière biologique N/P

```mermaid
flowchart TD
    A[Objectif : N_total < 10 mg/L
et/ou P_total < 1 mg/L] --> B{Taille STEP
(EH)}
    B -->|< 2 000 EH| C[Filières extensives
Filtres plantés
Lagunage 🔗 §4.6]
    B -->|2 000–20 000 EH| D{Besoin dénitrification ?}
    B -->|> 20 000 EH| E{Nitrification + dénitrification
requises ?}
    D -->|Non| F[Boues activées conventionnelles
+ déphosphatation physico-chimique]
    D -->|Oui| G{DBO₅/N > 5 ?}
    G -->|Oui| H[Ludzack-Ettinger modifié
+ EBPR si DBO₅/P > 20]
    G -->|Non| I[Injection carbone externe
ou Bardenpho 4 étapes]
    E -->|Oui| J{MES effluent
cible < 1 mg/L ?}
    J -->|Non| K[Bardenpho / UCT
+ décanteur secondaire]
    J -->|Oui| L[MBR + EBPR
θ_c = 20–30 j]
    style A fill:#e6f3ff,stroke:#0066cc
    style C fill:#e6ffe6,stroke:#2e8b57
    style L fill:#fff3cd,stroke:#ffa500
```

---

## 4.5 DÉSINFECTION ET TRAITEMENTS TERTIAIRES

### 4.5.1 Principe général — Concept CT

L'efficacité de désinfection est définie par le produit **CT** (concentration × temps de contact) : [cite:1]

📐 **Formule 4.19 :**
\[ \text{CT} = C_{\text{désinfectant}} \cdot t_{\text{contact}} \quad (\text{mg/L·min}) \quad (4.19) \]

Abattement logarithmique (loi de Chick-Watson) :
\[ \log \left(\frac{N}{N_0}\right) = -k \cdot \text{CT} \quad (4.20) \]

### 4.5.2 Désinfection au chlore

Réaction principale (hypochlorite) :
\[ \text{Cl}_2 + \text{H}_2\text{O} \rightarrow \text{HOCl} + \text{H}^+ + \text{Cl}^- \quad (4.21) \]

| pH | % HOCl actif | % OCl⁻ | Efficacité relative |
|----|-------------|---------|---------------------|
| 6,0 | 97% | 3% | ×10 vs pH 9 |
| 7,0 | 75% | 25% | ×5 |
| 7,5 | 50% | 50% | ×2,5 |
| 8,0 | 25% | 75% | Référence |
| 9,0 | 3% | 97% | ×0,1 |

📐 **Formule 4.22 — Dose de chlore résiduel nécessaire :**
\[ D_{\text{Cl}_2} = \text{CT}_{\text{requis}} / t_{\text{contact}} + D_{\text{consommée}} \quad (4.22) \]

| Cible | CT requis (mg/L·min, pH 7) |
|-------|--------------------------|
| 2 log E. coli | 0,5 |
| 4 log E. coli | 2,0 |
| 3 log Giardia | 65 (à 5°C) |
| 2 log Cryptosporidium | Inefficace (CT > 7 200) |

⚠️ **Piège** : Le chlore est inefficace contre Cryptosporidium. Pour les eaux de surface, prévoir UV ou ozone en complément.

🛡️ **Sécurité** : NaOCl (eau de Javel) : pH ≈ 12 → brûlures cutanées. Conserver < 30°C, loin des acides (dégagement Cl₂). Kit urgence : solution thiosulfate de sodium 5% pour neutralisation en cas de déversement.

### 4.5.3 Désinfection UV

📐 **Formule 4.23 — Dose UV (mJ/cm²) :**
\[ D_{UV} = E_{\text{irrad}} \cdot t \cdot \eta_{\text{réacteur}} \quad (4.23) \]

| Cible | Dose UV requise (mJ/cm²) |
|-------|--------------------------|
| 2 log E. coli | 5 |
| 4 log E. coli | 15 |
| 3 log Giardia | 5 |
| **4 log Cryptosporidium** | **10** |
| 2 log MS2 (phage) | 25 |

Transmittance UV (UVT₂₅₄) requise ≥ 65% pour efficacité — si < 55% : pré-filtrer sur charbon actif.

| Paramètre | Valeur normale | Alerte |
|-----------|--------------|--------|
| UVT₂₅₄ | > 65% | < 55% |
| Turbidité entrée UV | < 5 NTU | > 10 NTU |
| Intensité lampe | > 90% nominale | < 80% |
| Dose effective | > 40 mJ/cm² | < 30 mJ/cm² |

### 4.5.4 Ozonation

\[ \text{O}_3 \rightarrow \text{OH}^{\bullet} \text{ (radical hydroxyle)} \rightarrow \text{oxydation non sélective} \quad (4.24) \]

📐 **Formule 4.24 — Dosage ozone :**
\[ D_{\text{O}_3} = \frac{\text{CT}_{\text{requis}} + D_{\text{consommée}}}{\eta_{\text{transfert}}} \quad (4.25) \]

| Application | Dose O₃ typique (mg/L) | CT (mg/L·min) | Consommation énergie |
|-------------|----------------------|---------------|---------------------|
| Désinfection EAU brute | 2–5 | 0,5–2,0 | 0,03–0,06 kWh/g O₃ |
| Élimination goût/odeur | 1–3 | — | — |
| Micropollants (STEP) | 5–10 | — | 0,05–0,12 kWh/m³ |
| Pré-ozonation (aide coagulation) | 0,5–1,5 | — | Faible |

---

## 🟢 FICHE TERRAIN 4-T4 — Diagnostic et optimisation de la désinfection UV

🔴 **Symptômes** : Dépassement E. coli > 100 UFC/100 mL en sortie, alarme intensité lampe, turbidité élevée.

🔍 **Diagnostic** :
1. Mesurer UVT₂₅₄ avant le réacteur (méthode spectrophotométrique à 254 nm)
2. Vérifier intensité de chaque lampe (biodosimétrie ou sondes en ligne)
3. Contrôler turbidité entrée (cible < 5 NTU) et MES (< 5 mg/L)
4. Calculer dose effective : D = E × t × UVT/100 / facteur géométrique réacteur

✅ **Actions** :
- Lamppes < 80% → Remplacement (durée de vie typique : 8 000–12 000 h)
- UVT < 55% → Vérifier en amont : MES, Fer, COT, turbidité → préchloration 1 mg/L ou filtration complémentaire
- Alarme CT faible → Ralentir le débit (augmenter t_contact) et alerter ARS si réseau AEP concerné

⚠️ **Piège terrain** : Les dépôts calcaires sur les tubes de quartz réduisent UVT de 10–30% en 3 mois. Nettoyage à l'acide citrique 3% mensuel obligatoire sur sites calcaires (LSI > 0).

---

## 4.6 FILIÈRES EXTENSIVES D'ÉPURATION

### 4.6.1 Filtres plantés de roseaux (FPR)

Procédé extensif à biomasse fixée sur massif filtrant, végétalisé par Phragmites australis : [cite:1][cite:4]

📐 **Formule 4.26 — Surface nécessaire :**
\[ A = \frac{L_{DBO_5}}{C_{s,\text{FPR}}} \quad (4.26) \]

| Type FPR | Charge surfacique DBO₅ (g/m²/j) | Surface requise (m²/EH) | NGL éliminé |
|----------|--------------------------------|------------------------|-------------|
| Écoulement vertical (FPR_V) | 20–30 | 1,5–2,5 | Non |
| Écoulement horizontal (FPR_H) | 5–10 | 4–8 | Dénitrification |
| Français (2 étages FPR_V) | 25–35 | 1,0–1,5 | Partiel |

**Normes SATESE** : Pour STEP < 5 000 EH, FPR français 2 étages = solution privilégiée. Surface minimale : 1,5 m²/EH (DBO₅ = 60 g/EH/j).

### 4.6.2 Lagunage naturel et aéré

| Paramètre | Lagunage naturel | Lagunage aéré |
|-----------|-----------------|---------------|
| Surface (m²/EH) | 10–15 | 2–4 |
| Temps de séjour (j) | 15–30 | 5–10 |
| DCO abattement | 70–85% | 80–90% |
| Nitrification | Non (< 20°C) | Partielle |
| Élimination pathogènes | 2–4 log | 1–2 log |
| Coût investissement | Très faible | Faible |

📜 **Réglementation** : Arrêté du 22/06/2007 (modifié) : FPR autorisé en zone sensible si démonstration d'efficacité équivalente à boues activées.

---

## 📊 TABLEAU "QUI FAIRE SI..." — §4 TRAITEMENTS BIOLOGIQUES AVANCÉS

| Problème | Paramètre à vérifier | Seuil normal | Seuil alerte | Action corrective | Référence |
|----------|---------------------|-------------|-------------|-------------------|-----------|
| N-NH₄⁺ en sortie élevé | θ_c vs θ_c,min | > 3×θ_c,min | < 1,5×θ_c,min | Réduire purge boues | 🔧 §4.1.4 |
| Dénitrification insuffisante | SDNR réel | > 0,040 g/g/j | < 0,020 g/g/j | Carbone externe ou Ri | 🔧 §4.2.3 |
| P_total > 2 mg/L | Ratio Fe/P | 1,2–1,5 mol/mol | < 1,0 | Augmenter dose FeCl₃ | 🔧 §4.3.3 |
| Colmatage membrane MBR | PTM normalisé | < 0,15 bar | > 0,30 bar | CIP doux → intensif | 🔧 §4.4.2 |
| Dépassement E. coli sortie | Dose UV effective | > 40 mJ/cm² | < 25 mJ/cm² | Nettoyage quartz/remplacement lampe | 🔧 §4.5.3 |
| Bulking zone anoxique | OD en anoxique | < 0,2 mg/L | > 0,5 mg/L | Vérifier bypass aération | 🔗 §3.4.3 |
| Struvite sur ouvrages | Mg:NH₄:PO₄ ratio | — | produit de solubilité dépassé | Ajouter FeCl₂ en amont | 🔧 §4.3.3 |
| pH < 6,8 en bassin | TAC bassin | > 2 mmol/L | < 1,5 mmol/L | Injection NaHCO₃ | 🔧 §4.1.1 |

---

## 📊 SYNTHÈSE KPI — PARTIE 4

| KPI | Unité | Normal | Alerte | Critique | Action si critique |
|-----|-------|--------|--------|----------|-------------------|
| N-NH₄⁺ sortie | mg/L | < 2 | 2–5 | > 10 | Augmenter θ_c, vérifier O₂ |
| N_total sortie | mg/L | < 10 | 10–15 | > 15 | Vérifier Ri, SDNR, carbone |
| P_total sortie | mg/L | < 0,5 | 0,5–2 | > 2 | Augmenter FeCl₃ ou corriger EBPR |
| θ_c / θ_c,min | — | > 3 | 1,5–3 | < 1,5 | Réduire purge immédiatement |
| OD zone nitrification | mg/L | 2–3 | 1–2 | < 1 | Augmenter débit d'air |
| OD zone anoxique | mg/L | < 0,2 | 0,2–0,5 | > 0,5 | Revoir recirculation interne |
| SDNR | g NO₃⁻/g MVS/j | 0,030–0,080 | 0,015–0,030 | < 0,015 | Carbone externe + audit DCO |
| Ratio Fe/P | mol/mol | 1,2–1,5 | 1,5–2,5 | > 2,5 (surconsommation) | Réduire dose FeCl₃ |
| PTM normalisé | bar | < 0,15 | 0,15–0,30 | > 0,30 | CIP MBR |
| UVT₂₅₄ | % | > 65 | 55–65 | < 55 | Pré-filtration ou préchloration |
| Dose UV effective | mJ/cm² | > 40 | 30–40 | < 25 | Remplacement lampes + nettoyage |
| E. coli sortie (REUT) | UFC/100 mL | < 10 (qualité A) | 10–100 | > 100 | Intervention urgente désinfection |

---

## 📌 EXEMPLE SAUR 4.1 — Optimisation N/P — STEP 35 000 EH, Saône-et-Loire (2024)

**Contexte** : STEP à boues activées, configuration L-E simple. Zone sensible nitrates (DCE). Objectifs : N_total < 10 mg/L, P_total < 1 mg/L. Situation initiale : N_total = 18 mg/L, P_total = 2,8 mg/L.

| Paramètre | Avant | Après optimisation | Unité |
|-----------|-------|-------------------|-------|
| Configuration | L-E simple | L-E modifié + EBPR | — |
| θ_c | 8 j | 18 j | j |
| Ri | 1,5 | 3,5 | — |
| Dose FeCl₃ | 28 | 12 | mg/L |
| N_total sortie | 18 | 7,5 | mg/L |
| P_total sortie | 2,8 | 0,6 | mg/L |
| Consommation énergie | 0,42 | 0,48 | kWh/m³ |
| Coût réactifs/an | 45 000 | 19 000 | €/an |

**Diagnostic** : θ_c insuffisant (= 1,7×θ_c,min à 12°C) → nitrification partielle → pas assez de NO₃⁻ pour dénitrifier → N-NH₄⁺ résiduel élevé.

**Solution** : Extension bassin (V +40%) + zone anaérobie EBPR (V = 800 m³, ts = 1,5 h) + ajustement Ri à 3,5 + réduction FeCl₃ (EBPR compense 60% du P).

**Résultats** : Conformité réglementaire atteinte. Économie réactifs : 26 000 €/an. ROI extension bassin : 6,2 ans.

💡 **Leçon** : L'EBPR réduit significativement la consommation de réactifs de déphosphatation, mais nécessite impérativement un contrôle strict de NO₃⁻ en zone anaérobie (mesure en ligne recommandée).

---

## 📌 EXEMPLE SAUR 4.2 — Transition MBR sur STEP industrielle (Agroalimentaire, PACA, 2023)

**Contexte** : Effluent laitier Q = 800 m³/j, DCO = 4 500 mg/L, DBO₅/DCO = 0,55, N-NH₄⁺ = 120 mg/L. Remplacement lit bactérien saturé par MBR.

| Paramètre | Lit bactérien | MBR | Unité |
|-----------|---------------|-----|-------|
| Volume réacteur | 1 800 | 480 | m³ |
| MLSS | 2 500 | 12 000 | mg/L |
| θ_c | 8 | 25 | j |
| N-NH₄⁺ sortie | 18 | 2,1 | mg/L |
| MES sortie | 35 | 0,5 | mg/L |
| Consommation énergie | 3,2 | 4,8 | kWh/m³ |
| Surface au sol | 1 200 | 320 | m² |

**ROI** : Gain de surface (↓880 m²) = 440 k€ valeur foncière. Surcoût énergie = 28 k€/an. Amortissement différentiel : 15,7 ans. Avec pénalités rejet évitées : 8,5 ans.

---

## 🌳 ARBRE DE DÉCISION 4.2 — Interprétation et résolution des problèmes de nitrification

```mermaid
flowchart TD
    A[N-NH₄⁺ sortie > 5 mg/L] --> B{OD bassin
< 1,5 mg/L ?}
    B -->|Oui| C[Augmenter débit air
Vérifier diffuseurs
🔗 Fiche 3.2.5b]
    B -->|Non| D{θ_c < 2×θ_c,min ?}
    D -->|Oui| E[Réduire purge boues
immédiatement]
    D -->|Non| F{TAC < 1,5 mmol/L ?}
    F -->|Oui| G[Injection NaHCO₃
7,14 mg CaCO₃
par mg N éliminé]
    F -->|Non| H{T° < 10°C ?}
    H -->|Oui| I[Augmenter θ_c à 25 j
Couverture bassin]
    H -->|Non| J{DCO/N > 6 ?}
    J -->|Oui| K[Compétition hétérotrophes
Vérifier F/M
Augmenter θ_c]
    J -->|Non| L[Inhibition probable
Analyse métaux lourds
Toxicité test DBO₅]
    style A fill:#ffe6e6,stroke:#ff0000
    style C fill:#e6ffe6,stroke:#2e8b57
    style E fill:#e6ffe6,stroke:#2e8b57
```

---

## 📜 RÉFÉRENCES RÉGLEMENTAIRES — PARTIE 4

| Texte | Objet | Seuils clés |
|-------|-------|-------------|
| Directive ERU 91/271/CEE | NGL, P_total rejets EU | N_total : 10–15 mg/L selon zone ; P : 1–2 mg/L |
| Arrêté 22/06/2007 (modifié) | Autosurveillance STEP | MES < 35, DCO < 125, DBO₅ < 25, N selon taille |
| Arrêté 21/07/2015 | Zones sensibles nitrates | NGL < 10 mg/L pour STEP > 10 000 EH |
| Directive (UE) 2020/2184 | Eau potable | E. coli < 0 UFC/100 mL, Cl₂ résiduel 0,1–0,3 mg/L |
| Décret REUT n° 2022-336 | Réutilisation eaux traitées | Qualités A (irrig.) à D (zones ind.) |
| Règlement (UE) 2020/741 | REUT agriculture EU | E. coli : 10–1 000 UFC/100 mL selon classe |

---

## ✅ CHECKLIST DE VALIDATION FINALE — PARTIE 4

### Contenu Technique
- [ ] Toutes les formules sont correctes et dimensionnellement cohérentes (4.1–4.26)
- [ ] Valeurs de μ_N,max, K_N, θ_c,min conformes aux standards Metcalf & Eddy + SAUR
- [ ] Coefficients stœchiométriques O₂/N et DCO/NO₃⁻ vérifiés (4,57 et 2,86)
- [ ] Exemples chiffrés validés avec données SAUR 2023–2024

### Signalétique
- [ ] Icônes standardisées (📐⚠️🔧📊🔗🟢🛡️📜🌳) conformes Partie 1 REV3
- [ ] 4 renvois croisés vers Partie 3 (§3.2.5, §3.3.4, §3.4.3) vérifiés
- [ ] Légende icônes présente en tête de document

### Fiches Terrain (🟢)
- [ ] 4-T1 : Nitrification défaillante ✅
- [ ] 4-T2 : Dénitrification insuffisante ✅
- [ ] 4-T3 : Déphosphatation ✅
- [ ] 4-T4 : Désinfection UV ✅
- [ ] Format uniforme : Symptômes / Diagnostic / Actions / Piège / Référence

### Tableaux et KPI
- [ ] 1 tableau "Qui faire si..." (§4) ✅
- [ ] 1 synthèse KPI globale ✅
- [ ] Seuils Normal/Alerte/Critique renseignés pour tous les KPI

### Arbres de Décision
- [ ] Arbre 4.1 : Choix filière N/P ✅ (Mermaid)
- [ ] Arbre 4.2 : Résolution nitrification défaillante ✅ (Mermaid)

### Exemples SAUR
- [ ] Exemple 4.1 : Optimisation N/P (Saône-et-Loire, 2024) ✅
- [ ] Exemple 4.2 : Transition MBR industriel (PACA, 2023) ✅

### Sécurité et Réglementation
- [ ] Encadrés 🛡️ : FeCl₃, NaOCl/UV, MBR-CIP ✅
- [ ] Références réglementaires : ERU, Arrêtés, Directive 2020/2184, REUT ✅

---

## 📜 JOURNAL DES RÉVISIONS — PARTIE 4

| Version | Date | Auteur | Modifications |
|---------|------|--------|---------------|
| REV1 | 21/05/2026 | Anthony Palairet | Création Partie 4 — Traitements biologiques avancés (N, P, MBR, désinfection, filières extensives) |

---

*Partie 4 REV1 — Document généré le 21/05/2026*  
*Conforme aux standards SAUR/NSI — Suite de la Partie 3 REV6*  
*Prochaine révision prévue : après audit terrain REV1 par RPM + ingénieur process*
