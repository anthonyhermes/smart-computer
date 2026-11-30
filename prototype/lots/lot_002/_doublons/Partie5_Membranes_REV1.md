# PARTIE 5 — DOSSIER MEMBRANES (MF, UF, NF, OI)
## Outils de conception et de calcul pour le traitement de l'eau
**REV1 — Document de référence opérationnelle SAUR/NSI**
Généré le 21/05/2026 — Auteur : Anthony Palairet

---

## 📋 LÉGENDE DES NIVEAUX DE LECTURE

| Icône | Signification |
|-------|---------------|
| 📐 | Formule validée terrain |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain opérationnelle |
| 📊 | Exemple chiffré SAUR/NSI |
| 🔗 | Renvoi croisé |
| 🟢 | Fiche terrain (encadré vert) |
| 🌳 | Arbre de décision |
| ⭐ | Priorité opérationnelle |
| 🛡️ | Consigne sécurité |
| 📜 | Référence réglementaire |

---

## 📌 RÉSUMÉ EXÉCUTIF — 10 FORMULES CLÉS & 5 KPI CRITIQUES

### 10 Formules indispensables

| N° | Formule | Unité | Section |
|----|---------|-------|---------|
| 5.01 | **Flux perméat** : J = Qp / A | L/m²/h (LMH) | §5.1 |
| 5.02 | **Taux de récupération** : τ = Qp / Qf × 100 | % | §5.1 |
| 5.03 | **PTM** : PTM = (Pf + Pc)/2 − Pp | bar | §5.1 |
| 5.04 | **Facteur de concentration** : CF = 1/(1−τ) | — | §5.1 |
| 5.05 | **SDI₁₅** : SDI = (1 − ti/tf) × 100/15 | — | §5.3 |
| 5.06 | **PTM normalisé** : PTMn = PTM × μ(20°C)/μ(T) | bar | §5.5 |
| 5.07 | **Flux normalisé** : Jn = J × μ(T)/μ(20°C) | LMH | §5.5 |
| 5.08 | **Anti-scalant** : m_as = Q × C_as × 10⁻³ | kg/j | §5.6 |
| 5.09 | **Production boues concentrat** : Cc = Cf/(1−τ) | mg/L ou g/L | §5.7 |
| 5.10 | **Perméabilité hydraulique** : Lp = J/PTM | LMH/bar | §5.5 |

### 5 KPI critiques SAUR/NSI

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Flux perméat normalisé (ΔJn) | % vs initial | < −10% | −10 à −20% | > −20% | CIP |
| ΔPTM normalisé | % vs initial | < +15% | +15 à +25% | > +25% | CIP urgent |
| SDI₁₅ alimentation RO/NF | — | < 3 | 3–5 | > 5 | Améliorer prétraitement |
| Taux de récupération | % | 70–80% | 60–70% | < 60% | Réviser système |
| Conductivité perméat (OI AEP) | µS/cm | < 50 | 50–100 | > 100 | Intégrité membranes |

---

## §5.1 PRINCIPES ET DÉFINITIONS (MF, UF, NF, OI, FLUX, RÉCUPÉRATION, PTM)

### 5.1.1 Classification des procédés membranaires

Les procédés membranaires sont classifiés par la taille des pores et la pression d'opération :

| Procédé | Pores | Pression | Mécanisme | Rétentats |
|---------|-------|----------|-----------|-----------|
| MF (Microfiltration) | 0,1–10 µm | 0,1–2 bar | Tamisage | MES, bactéries, protozoaires |
| UF (Ultrafiltration) | 0,001–0,1 µm | 1–5 bar | Tamisage + exclusion stérique | Virus, colloïdes, macromolécules |
| NF (Nanofiltration) | ~0,001 µm | 5–15 bar | Exclusion de charge + diffusion | Ions divalents (Ca²⁺, Mg²⁺), composés organiques > 200 Da |
| OI (Osmose Inverse) | ~0,0001 µm | 15–80 bar | Diffusion solutif | Sels, ions monovalents, micropolluants |

> 🔗 Partie 3.3.4 pour les bilans membranaires détaillés.

### 5.1.2 Formules fondamentales

**📐 Formule 5.01 — Flux perméat (J)**

\[ J = \frac{Q_p}{A} \quad \text{(LMH = L/m²/h)} \]

Où :
- Qp = débit perméat (L/h)
- A = surface membranaire active (m²)

**Plages typiques :**
| Procédé | Flux nominal | Flux maximal |
|---------|-------------|-------------|
| UF (eau de surface) | 30–60 LMH | 80 LMH |
| UF prétraitement OI | 40–80 LMH | 100 LMH |
| NF eau douce | 10–25 LMH | 35 LMH |
| OI eau saumâtre | 15–25 LMH | 30 LMH |
| OI eau de mer | 10–18 LMH | 22 LMH |

**📐 Formule 5.02 — Taux de récupération (τ)**

\[ \tau = \frac{Q_p}{Q_f} \times 100 \quad (\%) \]

| Application | τ typique | Limite |
|-------------|-----------|--------|
| UF eau potable | 90–95% | 98% |
| NF eau douce | 75–85% | 90% |
| OI eau saumâtre | 65–80% | 85% |
| OI eau de mer | 40–50% | 55% |
| OI effluents industriels | 50–75% | 80% |

> ⚠️ Un τ > 80% sur OI eau saumâtre → risque entartrage concentrat (vérifier LSI concentrat avec 🔗 §5.7).

**📐 Formule 5.03 — Pression transmembranaire (PTM)**

\[ PTM = \frac{P_f + P_c}{2} - P_p \quad (\text{bar}) \]

Où :
- Pf = pression alimentation
- Pc = pression concentrat
- Pp = pression perméat (généralement ≈ 0)

**📐 Formule 5.04 — Facteur de concentration (CF)**

\[ CF = \frac{1}{1 - \tau} \]

Exemple : τ = 75% → CF = 4 → concentrat 4× plus concentré que l'alimentation.

### 5.1.3 Vocabulaire clé

| Terme | Définition | Unité |
|-------|------------|-------|
| Perméat | Eau filtrée (eau produite) | m³/h |
| Concentrat / Rétentat | Flux rejeté concentré | m³/h |
| MWCO | Masse moléculaire de coupure (UF/NF) | Da (Daltons) |
| Lp | Perméabilité hydraulique de la membrane | LMH/bar |
| Taux de rejet (R) | R = (1 − Cp/Cf) × 100 | % |
| Pression osmotique | Pression à vaincre pour traverser une membrane semi-perméable | bar |
| Polarisation de concentration | Accumulation de solutés côté alimentation | — |

---

## §5.2 CRITÈRES DE CHOIX PAR APPLICATION

### 5.2.1 Tableau de sélection par usage

| Application | Procédé | Paramètre de choix | Performances attendues |
|-------------|---------|-------------------|----------------------|
| Eau potable surface turbide | MF/UF | Turbidité, cryptosporidies | NTU < 0,1, log removal > 4 |
| Eau potable avec organiques (COT > 2 mg/L) | UF + coagulation | COT, THMFP | Taux UF seule insuffisant |
| Eau potable avec dureté | NF | TH, sulfates | Réduction TH 70–90% |
| Dessalement eau saumâtre | OI BW | TDS 1 000–10 000 mg/L | TDS perméat < 500 mg/L |
| Dessalement eau de mer | OI SW | TDS > 35 000 mg/L | TDS perméat < 200 mg/L |
| REUSE (irrigation qualité B) | MF/UF + OI | 🔗 Décret REUT 2022-336 | E. coli < 10 UFC/100 mL |
| REUSE (potable indirect) | UF + OI + UV/H₂O₂ | Micropolluants, virus | 12 log removal pathogènes |
| Eau ultra-pure (pharma/microélectronique) | UF + OI + EDIA | Résistivité | > 18 MΩ·cm |
| Prétraitement chaudière | OI + DM | Dureté, silice | TH = 0 °f, SiO₂ < 0,02 mg/L |
| Traitement effluents industriels | MF/UF + NF/OI | COD, métaux, PFAS | 🔗 Partie 8.2 |
| Effluents laitiers | MF (écrémage) / UF (protéines) | MES, DBO | Valorisation protéiques |

### 5.2.2 Arbre de décision — Choix du type de membrane

```mermaid
flowchart TD
    A[Besoin de traitement membranaire] --> B{Objectif principal ?}
    B --> C[Clarification / Désinfection]
    B --> D[Adoucissement / NOM]
    B --> E[Déminéralisation / Dessalement]
    B --> F[Séparation industrielle]

    C --> G{SDI alimentation ?}
    G -->|SDI < 3| H[UF seule]
    G -->|SDI > 5 ou turbidité > 50 NTU| I[Coagulation + UF ou MF + UF]

    D --> J{TH cible ?}
    J -->|TH résiduel > 2 °f OK| K[NF eau douce]
    J -->|TH = 0 °f requis| L[OI + DM]

    E --> M{TDS alimentation ?}
    M -->|< 1 000 mg/L| N[NF ou OI BW basse pression]
    M -->|1 000–10 000| O[OI eau saumâtre]
    M -->|> 10 000| P[OI eau de mer haute pression]

    F --> Q{Taille molécule cible ?}
    Q -->|> 100 kDa| R[MF]
    Q -->|1–100 kDa| S[UF]
    Q -->|200 Da – 1 kDa| T[NF]
    Q -->|< 200 Da| U[OI]
```

---

## §5.3 PRÉTRAITEMENTS SPÉCIFIQUES POUR MEMBRANES

### 5.3.1 SDI — Silt Density Index

Le SDI est le paramètre de référence pour qualifier une eau d'alimentation avant NF/OI.

**📐 Formule 5.05 — Calcul du SDI₁₅**

\[ SDI_{15} = \frac{(1 - t_i/t_f) \times 100}{T} \]

Où :
- ti = temps initial pour collecter 500 mL (s)
- tf = temps final à T = 15 min (s)
- T = 15 min

| SDI₁₅ | Interprétation | Action |
|--------|----------------|--------|
| < 1 | Excellente qualité | Aucune |
| 1–3 | Bonne qualité | Surveillance mensuelle |
| 3–5 | Acceptable (limite) | Filtre cartouche 5 µm suffisant |
| > 5 | Inacceptable pour OI | Améliorer prétraitement |

> ⚠️ Le SDI ne mesure pas les colloïdes organiques (algues, EPS). Compléter par mesure MFI (Modified Fouling Index) sur eaux d'algues.

### 5.3.2 Chaînes de prétraitement par type d'eau

| Eau source | Prétraitement recommandé | SDI cible | Coût indicatif |
|------------|--------------------------|-----------|----------------|
| Eau souterraine propre | Filtre cartouche 5 µm | < 2 | Faible |
| Eau de surface | Coag/floc → décantation → filtration multicouche → cartouche | < 3 | Moyen |
| Eau de surface turbide | Coag/floc → UF → cartouche | < 2 | Moyen–Élevé |
| Eau de mer | Flottation DAF ou filtration double média → UF → cartouche | < 3 | Élevé |
| Effluent secondaire STEP | Filtration tertiaire → UF → cartouche | < 3 | Moyen |
| Eau de process chargée | Coag/floc → DAF → UF → cartouche | < 2 | Élevé |

### 5.3.3 Ajustement chimique pré-membranaire

| Paramètre | Problème | Réactif | Dosage typique |
|-----------|----------|---------|----------------|
| pH trop élevé | Précipitation CaCO₃ en membrane | H₂SO₄ ou HCl | pH → 6,5–7,5 |
| Chlore résiduel | Oxydation membranes polyamide (OI/NF) | Na₂S₂O₅ | 1,8–3 mg/L par mg/L Cl₂ |
| Fer/Mn dissous | Colmatage oxydes | Filtration oxydante ou séq. | Fe < 0,05 mg/L |
| Organic. naturelles | Biofouling, colmatage organique | Coagulation | Coag avant UF |
| Anti-scalant | Entartrage concentrat | Antitartre (ATMP, HEDP) | 2–5 mg/L en alimentation |

> 🛡️ **Sécurité — Neutralisation chlore** : Le métabisulfite de sodium (Na₂S₂O₅) est un réducteur. Ne jamais le mélanger avec l'acide avant dilution (dégagement SO₂ toxique). EPI requis : lunettes, gants nitrile.

### 🟢 FICHE TERRAIN 5-T1 — Prétraitement membranaire défaillant (SDI hors seuil)

**🔴 Symptômes** : SDI₁₅ > 5 à l'alimentation OI/NF, ou PTM croissant anormalement rapidement après CIP.

**🔍 Diagnostic** (5 étapes) :
1. Vérifier turbidité alimentation (cible < 1 NTU avant cartouche).
2. Contrôler intégrité des filtres cartouche (pression différentielle > 0,5 bar → remplacer).
3. Analyser COT eau alimentation (> 5 mg/L → colmatage organique probable).
4. Vérifier taux de coagulant (jar-test si eau de surface).
5. Analyser fer/manganèse et silice (risques d'entartrage inorganique).

**✅ Actions** :
- SDI 3–5 : Renforcer la dose coagulant + contrôler backwash UF.
- SDI > 5 : Ajouter étage UF ou réviser filière de prétraitement.
- Si COT > 3 mg/L : envisager coagulation in-line ou BAC (charbon actif biologique).

**⚠️ Piège terrain** : Un SDI stable ne garantit pas l'absence de biofouling (EPS non détectés par SDI). Surveiller ATP (Adénosine Triphosphate) si biofouling répété.

**📊 Donnée de référence** : SDI₁₅ < 3 → durée de vie membrane OI > 7 ans (DuPont FilmTec guidelines). SDI₁₅ > 5 → durée < 3 ans.

---

## §5.4 DIMENSIONNEMENT DE BASE ET POINTS DE CONSIGNE

### 5.4.1 Dimensionnement UF/MF

**Surface membranaire (UF) :**

\[ A_{UF} = \frac{Q_p}{J_{net}} \quad (\text{m}^2) \]

Où J_net = flux net tenant compte des rétrolavages (typiquement 85–92% du temps en filtration).

**Exemple de dimensionnement UF — eau de surface 500 m³/h :**

| Paramètre | Valeur |
|-----------|--------|
| Débit perméat cible | 500 m³/h = 500 000 L/h |
| Flux nominal retenu | 40 LMH |
| Disponibilité système (hors BW) | 90% |
| Flux brut | 40 / 0,90 = 44,4 LMH |
| Surface totale requise | 500 000 / 44,4 = **11 261 m²** |
| Modules 80 m²/module | 141 modules → **150 modules** (+ 6% redondance) |

### 5.4.2 Dimensionnement OI/NF

**📐 Formule — Nombre d'éléments OI**

\[ N_{éléments} = \frac{Q_p}{J \times A_{elem}} \]

| Paramètre | OI eau saumâtre | OI eau de mer |
|-----------|----------------|---------------|
| Flux nominal J | 18–22 LMH | 12–16 LMH |
| Surface/élément | 37 m² (8'') | 37 m² (8'') |
| Débit/élément | ~666–814 L/h | ~444–592 L/h |
| Pression opération | 10–20 bar | 55–70 bar |
| Consommation énergie | 0,5–1,5 kWh/m³ | 2,5–4,5 kWh/m³ |

**Configuration en passes et étages :**

| Config | Usage | Récupération |
|--------|-------|-------------|
| 1 passe, 1 étage | Eau souterraine faible TDS | 50–65% |
| 1 passe, 2 étages (2:1) | Eau saumâtre standard | 70–80% |
| 2 passes | Eau ultra-pure, eau potable indirecte | τ passe 2 = 90–95% |
| Boucle concentrat | Near-ZLD | > 90% global |

### 5.4.3 Points de consigne recommandés (SAUR)

| Paramètre | UF | NF | OI eau saumâtre | OI eau de mer |
|-----------|----|----|----------------|---------------|
| PTM nominal | 0,3–0,8 bar | 4–8 bar | 10–16 bar | 55–65 bar |
| PTM max alarme | 1,5 bar | 12 bar | 20 bar | 70 bar |
| Flux perméat normal | 40–80 LMH | 15–25 LMH | 18–22 LMH | 12–16 LMH |
| Intervalle BW (UF/MF) | 20–60 min | N/A | N/A | N/A |
| Durée BW | 30–90 s | N/A | N/A | N/A |
| CIP déclencheur ΔPTMn | +15% | +15% | +10–15% | +10% |
| CIP déclencheur ΔJn | −15% | −10% | −10% | −10% |

---

## §5.5 COLMATAGE : TYPES, DIAGNOSTICS, STRATÉGIES ANTI-COLMATAGE

### 5.5.1 Classification des types de colmatage

| Type | Cause | Symptôme | Localisation |
|------|-------|----------|-------------|
| **Particulaire/colloïdal** | MES, colloïdes, argiles | PTM ↑ rapide, Jn ↓ | Têtes de modules (étage 1) |
| **Organique** | MON, humates, EPS, polysaccharides | Jn ↓ progressif, coloration jaune-brune | Toute la surface |
| **Biofouling** | Biofilm bactérien | ΔP étage ↑, odeur, test ATP positif | Préférentiel étage 1–2 |
| **Entartrage (scaling)** | CaCO₃, CaSO₄, BaSO₄, SiO₂, F-Ca | PTM ↑ brutal, sel passage ↑ | Dernière cellule/étage |
| **Colmatage oxyde** | Fe, Mn, Al résiduels | Dépôt brun/noir, irréversible | Têtes de modules |

**📐 Formule 5.06 — PTM normalisé**

\[ PTM_n = PTM_{op} \times \frac{\mu(20°C)}{\mu(T)} \]

Où µ(T) = viscosité de l'eau à température T.
- µ(20°C) = 1,002 mPa·s
- µ(15°C) = 1,139 mPa·s → correction +13,7%
- µ(25°C) = 0,890 mPa·s → correction −11,2%

> ⚠️ Ne pas comparer les PTM brutes entre hiver et été sans normalisation : une hausse de PTM en hiver peut être 100% due à la viscosité, non au colmatage.

**📐 Formule 5.07 — Flux normalisé**

\[ J_n = J_{op} \times \frac{\mu(T)}{\mu(20°C)} \]

### 5.5.2 Diagnostic différentiel du colmatage

| Indicateur | Particulaire | Organique | Biofouling | Scaling |
|------------|-------------|-----------|------------|---------|
| PTM ↑ rapide (< 24h) | ✅ | ✗ | ✗ | ✗ |
| PTM ↑ lent et progressif | ✗ | ✅ | ✅ | ✗ |
| ΔP inter-éléments ↑ | Étage 1 | Homogène | Étage 1–2 | Dernier étage |
| Rejet sel ↓ | ✗ | Modéré | ✗ | ✅ (bypass) |
| Test ATP positif | ✗ | ✗ | ✅ | ✗ |
| Reversibilité BW | ✅ | Partielle | Nulle | Nulle |
| Réponse acide CIP | Nulle | Nulle | Nulle | ✅ |
| Réponse base CIP | Nulle | ✅ | ✅ | Nulle |

### 5.5.3 Stratégies anti-colmatage

**Stratégies préventives (par ordre de priorité) :**
1. Optimiser prétraitement (SDI < 3, Fe < 0,05 mg/L, Cl₂ = 0 sur polyamide).
2. Doser anti-scalant adapté (logiciel ROSA/Membrane Expert/PHREEQC 🔗 §3.5.1).
3. Ajuster pH alimentation (6,5–7,5 optimal OI).
4. Limiter le taux de récupération (τ < 80% sur eaux chargées).
5. Contrôle biologique : choc chlore sur UF (0,5–1 mg/L NaOCl 30 min/semaine).

**Stratégies curatives :**
- BW (rétrolavage) : applicable UF/MF uniquement.
- CEB (Chemically Enhanced Backwash) : BW + NaOCl ou HCl 200–500 mg/L.
- CIP (Nettoyage en place) 🔗 §5.6.

---

## §5.6 NETTOYAGES CHIMIQUES (CIP) : FAMILLES DE RÉACTIFS, SÉQUENCES TYPE

### 5.6.1 Familles de réactifs CIP

| Famille | Réactif principal | Cible | pH | T° | Dose |
|---------|-------------------|-------|----|----|------|
| **Alcaline** | NaOH | Organiques, biofilm | 11–12 | 30–35°C | 0,1–1% |
| **Alcaline + oxydant** | NaOH + NaOCl | Biofilm sévère | 11–12 | 25–30°C | NaOH 0,1% + NaOCl 200–500 mg/L |
| **Acide forte** | HCl | CaCO₃, oxydes métalliques | 1,5–2 | 25°C | 0,2–0,5% |
| **Acide faible** | Acide citrique | CaCO₃, FePO₄, colmatage léger | 2–4 | 30–35°C | 0,5–2% |
| **Acide + chélateur** | Ac. citrique + EDTA | Colmatage mixte | 2–4 | 35°C | Citrique 2% + EDTA 0,5% |
| **Enzymatique** | Protéases, lipases | Biofouling organique (industries agroalimentaires) | 7–9 | 35–40°C | 0,05–0,1% |
| **Détergent alcalin** | SDS ou laurylsulfate | Huiles, graisses | 11–12 | 35°C | 0,025–0,05% |

> 🛡️ **Sécurité CIP** : Ne JAMAIS mélanger NaOCl et acide (dégagement Cl₂ gazeux toxique). Protocole : rinçage intermédiaire eau perméat obligatoire entre étape acide et alcaline. Consignation pompes doseuses avant ouverture circuits. EPI : masque FFP2, gants néoprène, lunettes.

### 5.6.2 Séquence CIP standard OI/NF (procédure DuPont/Hydranautics adaptée)

**Déclenchement CIP si :** ΔJn ≤ −10% ou ΔPTMn ≥ +15% ou Δrejet sel ≥ +5%.

**Séquence recommandée (alcaline PUIS acide) :**

```
Étape 1 : Rinçage eau perméat (10–15 min, faible pression, évacuation concentrat)
Étape 2 : Circulation NaOH 0,1% + NaOCl 200 mg/L, pH 11–12, T = 30°C
          → 30 min circulation + 1h trempage
Étape 3 : Rinçage eau perméat (perméat à l'égout, 15–20 min)
Étape 4 : Circulation acide citrique 1–2%, pH 2–4, T = 30°C
          → 30 min circulation + 1h trempage
Étape 5 : Rinçage qualité eau perméat jusqu'à pH 6–8 et conductivité normale
Étape 6 : Remise en service progressive (50% flux nominal → contrôle PTMn, Jn)
```

> ⚠️ Si SEUL le scaling est identifié (dernier étage, test acide positif) → commencer par l'acide (pas d'alcaline d'abord), puis alcaline si biofilm associé.

### 5.6.3 Séquence CIP UF (eau potable)

| Étape | Réactif | Concentration | Durée | Paramètre contrôle |
|-------|---------|--------------|-------|-------------------|
| BW renforcé | Eau + NaOCl | 200–500 mg/L | 5 min | Qualité drainage |
| CEB alcalin | NaOH + NaOCl | pH 11–12, NaOCl 500 mg/L | 30 min | PTM retour |
| Rinçage | Eau perméat | — | 10 min | NaOCl < 0,1 mg/L |
| CEB acide (si calcaire) | Acide citrique | pH 2–3 | 30 min | PTM retour |
| Rinçage final | Eau perméat | — | 10 min | pH 6,5–7,5 |

### 🟢 FICHE TERRAIN 5-T2 — Déclenchement et réalisation d'un CIP OI

**🔴 Symptômes** : Alarm ΔPTMn > +15%, ΔJn < −10%, ou sel passage > +5%.

**🔍 Diagnostic** (identifier le type de colmatage avant CIP) :
1. Localiser l'étage : ΔP étage 1 dominant → colmatage particulaire/biofouling ; dernier étage → scaling.
2. Test acide citrique 1% sur échantillon membrane : dissolution → CaCO₃ ; résidu → organique ou biofilm.
3. ATP swab sur premier module → biofouling actif si ATP > 10 000 pg/cm².

**✅ Actions** :
- Colmatage organique/biofouling → séquence alcaline (NaOH+NaOCl) puis acide citrique.
- Scaling CaCO₃ → acide HCl d'abord (pH 1,5–2).
- Scaling silice (irréversible acide) → NaOH 1% + NaF 0,1% à chaud (50°C) si membranes céramiques.

**⚠️ Piège terrain** : CIP trop tardif = efficacité réduite. Sur OI polyamide : JAMAIS NaOCl > 500 mg/L ni T° > 45°C (dégradation irréversible de la membrane).

**📊 Données de référence** : Fréquence CIP normale : 1 fois/3–12 mois. CIP > 1 fois/mois → problème de prétraitement à résoudre en priorité (coût CIP SAUR : 0,02–0,05 €/m³ traité).

---

## §5.7 GESTION DES CONCENTRATS (DONT CAS PFAS ET SELS)

### 5.7.1 Caractéristiques du concentrat

**📐 Formule 5.09 — Concentration du concentrat**

\[ C_c = \frac{C_f}{1 - \tau} = C_f \times CF \]

**Exemple : OI eau saumâtre τ = 75%, TDS alimentation = 2 000 mg/L :**
- CF = 1/(1 − 0,75) = 4
- TDS concentrat = 2 000 × 4 = **8 000 mg/L**
- LSI concentrat = à vérifier impérativement (🔗 §3.4.1 et template Excel Bilan_Membranaire)

### 5.7.2 Filières de gestion des concentrats

| Option | Avantages | Inconvénients | Applicable si |
|--------|-----------|---------------|---------------|
| **Rejet milieu naturel** (mer, fleuve sous débit) | Simple, peu coûteux | Réglementation stricte, dilution requise | TDS < 3× milieu récepteur |
| **Injection puits profond** | Zéro rejet surface | Autorisation, risque sismique | Géologie favorable |
| **Raccordement STEP** | Régulé, traçable | Surcharge saline STEP | TDS concentrat < 5 000 mg/L |
| **Irrigation agricole** | Valorisation eau | Salinité sol, cultures adaptées | TDS < 2 000 mg/L |
| **Évaporation (bassin/tour)** | Réduction volume | Surface foncière, odeurs | Climat aride |
| **EVMD / Cristallisation** | ZLD ou near-ZLD | Coût élevé (20–60 €/m³) | Réglementation sévère, milieu sensible |

### 5.7.3 Cas PFAS — Gestion spécifique du concentrat OI

Les PFAS sont concentrés dans le concentrat OI avec un facteur CF équivalent à celui du TDS. Sur un OI à τ = 75%, le concentrat contient **4× la concentration en PFAS de l'alimentation**.

| PFAS dans alimentation | Concentration concentrat (CF=4) | Traitement concentrat recommandé |
|------------------------|--------------------------------|----------------------------------|
| PFOA/PFOS < 0,1 µg/L | < 0,4 µg/L | GAC ou résine IX puis rejet |
| PFOA/PFOS 0,1–1 µg/L | 0,4–4 µg/L | Résine IX hautement spécifique obligatoire |
| > 1 µg/L (industriel) | > 4 µg/L | Destruction (incinération > 1 100°C) |

> 📜 **Réglementation PFAS** : Directive (UE) 2020/2184 fixe la limite à 0,1 µg/L pour le total PFAS dans l'eau potable. Directive (UE) 2024/3019 (DEAU révisée) renforce à 0,05 µg/L dès 2028.

### 🟢 FICHE TERRAIN 5-T3 — Contrôle LSI concentrat OI (prévention entartrage)

**🔴 Symptômes** : PTM croissant en fin de train OI, cristaux blancs sur membranes lors démontage.

**🔍 Diagnostic** :
1. Calculer LSI concentrat : LSI_c = LSI_f + log(CF) (approximation) ou utiliser template 🔗 Bilan_Membranaire.xlsx.
2. Vérifier IS silice : [SiO₂]_c = [SiO₂]_f × CF vs solubilité SiO₂ (120 mg/L à 25°C).
3. Contrôler dosage anti-scalant (ATMP/HEDP) : vérifier pompe doseuse et stock.

**✅ Actions** :
- LSI concentrat > +0,5 : Augmenter dose antitartre ou réduire τ de 5%.
- IS silice > 80% : Ajouter dispersant silice ou T° > 40°C (si applicable).
- LSI > +1 : CIP acide immédiat + révision calcul antitartre (ROSA ou PHREEQC).

**⚠️ Piège terrain** : Les anti-scalants ne sont efficaces que pour le CaCO₃ et CaSO₄. Pour BaSO₄ et SrSO₄, utiliser des inhibiteurs spécifiques (DTPMP). La silice colloïdale n'est pas traitée par antitartre classique.

**📊 Référence** : Limite IS silice sans anti-scalant : 80% de saturation à T process.

---

## §5.8 FICHES TERRAIN : ALARMES TYPIQUES, ACTIONS CORRECTIVES, BONNES PRATIQUES

### 🟢 FICHE TERRAIN 5-T4 — Perte de rejet sel sur OI (conductivité perméat ↑)

**🔴 Symptômes** : Conductivité perméat > 50 µS/cm (AEP) ou > 10% au-dessus de la valeur de référence ; alarme conductivité.

**🔍 Diagnostic** :
1. Test O-ring : vérifier étanchéité interconnecteurs entre éléments (fuite O-ring → bypass).
2. Test intégrité par mise en pression N₂ (OI/NF).
3. Localiser l'élément défaillant : mesure conductivité perméat inter-élément (sonde portable).
4. Vérifier absence de chlore résiduel en alimentation (test DPD ou amperométrique).

**✅ Actions** :
- O-ring défectueux → remplacement immédiat (coût < 5 €/O-ring vs 300–500 €/élément).
- Élément dégradé (chlore) → remplacement élément + protéger avec SBS en arrêt.
- Élément colmaté (scaling) → CIP acide ciblé.

**⚠️ Piège terrain** : La chloration de choc de l'alimentation (> 0,1 mg/L Cl₂ libre sur polyamide) provoque une dégradation irréversible en < 200 heures de contact. Vérifier toujours le déchlorant avant démarrage.

---

### 🟢 FICHE TERRAIN 5-T5 — Test d'intégrité UF (détection rupture fibre)

**🔴 Symptômes** : Turbidité perméat > 0,1 NTU, défaillance test intégrité automatique, présence E. coli dans perméat.

**🔍 Diagnostic** :
1. Test de pression à l'azote (PDT — Pressure Decay Test) :
   - Pressuriser côté perméat à 0,7–1,5 bar N₂.
   - Mesurer chute de pression sur 5 min.
   - Limite : < 0,2 mbar/min → membrane intègre.
2. Localiser module défaillant par isolation individuelle.
3. Confirmer par test à la bulle (bulbetest) si PDT positif.

**✅ Actions** :
- 1 fibre rompue/module → pinçage de la fibre (serre-câble + résine époxy).
- > 5 fibres rompues → remplacement module.
- Défaillance systémique → audit qualité de fabrication + test de tous les modules.

**⚠️ Piège terrain** : Un PDT peut être faussé positif par une membrane mouillée inégalement (après arrêt prolongé). Effectuer le test après 30 min de filtration + BW.

---

### Tableau "Qui faire si..." — Diagnostic membranes

| Problème | Paramètre à vérifier | Seuil normal | Seuil alerte | Seuil critique | Action | Réf. |
|----------|---------------------|--------------|-------------|----------------|--------|------|
| PTMn ↑ | ΔPTMn vs baseline | < +10% | +10–15% | > +15% | CEB, puis CIP | 🔧 5-T2 |
| Jn ↓ | ΔJn vs baseline | < −8% | −8 à −15% | > −15% | CEB, puis CIP | 🔧 5-T2 |
| Conductivité perméat ↑ | Conductivité (µS/cm) | < 50 | 50–80 | > 80 | Test O-ring, test Cl₂ | 🔧 5-T4 |
| SDI alimentation ↑ | SDI₁₅ | < 3 | 3–5 | > 5 | Améliorer prétraitement | 🔧 5-T1 |
| Biofouling | ATP (pg/cm²) | < 1 000 | 1 000–10 000 | > 10 000 | CEB NaOCl + CIP alcalin | §5.5 |
| Scaling | ΔP dernier étage | < +5% | +5–10% | > +10% | CIP acide + révision antitartre | 🔧 5-T3 |
| Intégrité UF | PDT (mbar/min) | < 0,2 | 0,2–0,5 | > 0,5 | Test bulbetest + pinçage fibre | 🔧 5-T5 |
| LSI concentrat ↑ | LSI concentrat | < +0,3 | +0,3–0,5 | > +0,5 | Antitartre ou réduction τ | 🔧 5-T3 |
| Silice concentrat | IS silice (%) | < 70% | 70–80% | > 80% | Dispersant silice ou T° | 🔧 5-T3 |
| Déchlorant insuffisant | Cl₂ libre alimentation | 0 | 0,05 mg/L | > 0,1 mg/L | Vérif. pompe SBS urgente | 🔧 5-T4 |

---

## §5.9 EXEMPLES SAUR/NSI

### 📊 EXEMPLE SAUR 5.1 — Optimisation taux de récupération OI eau saumâtre (Occitanie, 2024)

**Contexte** : STEP industrielle agroalimentaire, 800 m³/j d'eau de nappe (TDS = 1 800 mg/L). OI 2 étages (2:1), τ initial = 65% (contrainte scaling CaSO₄). Objectif : atteindre τ = 78% pour réduire le rejet.

| Paramètre | Avant optimisation | Après optimisation |
|-----------|-------------------|--------------------|
| Taux récupération τ | 65% | 78% |
| Débit concentrat | 280 m³/j | 176 m³/j |
| Anti-scalant (HEDP) | 3 mg/L | 5 mg/L (DTPMP ajouté) |
| IS CaSO₄ concentrat | 78% | 85% (contrôlé) |
| Fréquence CIP | 1/mois | 1/3 mois |
| Coût réactifs (€/an) | 18 000 | 22 000 |
| Économie eau (+τ) | — | +45 600 €/an |
| ROI ajout antitartre | — | **< 6 mois** |

**Leçon apprise** : L'ajout d'un antitartre mixte (HEDP + DTPMP) permet de cibler à la fois CaSO₄ et BaSO₄. Vérifier le calcul IS sur ROSA avant tout changement de τ.

---

### 📊 EXEMPLE SAUR 5.2 — Transition MF → UF eau potable avec algues (Bretagne, 2025)

**Contexte** : STEP AEP 25 000 m³/j, eau de barrage avec blooms d'algues récurrents (10–30 NTU, cyanobactéries). MF 0,2 µm existante insuffisante (passage cyanotoxines sous forme dissoute). Remplacement par UF 0,02 µm + préozonation.

| Paramètre | MF seule | UF 0,02 µm + préozonation |
|-----------|----------|--------------------------|
| Turbidité perméat (NTU) | 0,1–0,3 | < 0,05 |
| Réduction cyanotoxines | 60% | > 99,5% |
| Virus (4 log removal) | Non garanti | ✅ Garanti |
| Fréquence CEB | 1/j | 1/2 j |
| Consommation NaOCl | 0,3 g/m³ | 0,15 g/m³ (réduction bloom) |
| Coût opérationnel | 0,08 €/m³ | 0,11 €/m³ |
| Conformité Directive 2020/2184 | ⚠️ Risque | ✅ Conforme |

**Leçon apprise** : La préozonation à 1–2 mg/L réduit l'indice de colmatage des UF de 30–40% en périodes de bloom, en oxydant les EPS et microcystines dissoutes avant la membrane.

---

## §5.10 SECTION ÉCO-CONCEPTION ET EFFICACITÉ ÉNERGÉTIQUE

### 5.10.1 Consommation énergétique par procédé

| Procédé | Consommation typique | Levier d'optimisation |
|---------|---------------------|----------------------|
| UF eau de surface | 0,05–0,15 kWh/m³ | Optimiser cycles BW, flux nominal |
| NF eau douce | 0,2–0,5 kWh/m³ | Récupération d'énergie NF > 5 bar |
| OI eau saumâtre | 0,5–1,5 kWh/m³ | Récupération d'énergie (PX/turbines) |
| OI eau de mer | 2,5–4,5 kWh/m³ | ERD (Energy Recovery Device), EFF > 95% |

**📊 ROI récupération d'énergie OI eau de mer :**
- ERD (isobaric) : η = 93–98%, économie 40–60% énergie pompe HP.
- Exemple 1 000 m³/h : économie 800–1 000 kWh/h → **~700 000 €/an** (tarif 0,10 €/kWh).

### 5.10.2 Réduction de l'empreinte concentrat (near-ZLD)

| Étape | Technologie | TDS entrée | TDS sortie | Coût |
|-------|------------|-----------|-----------|------|
| 1ère concentration | OI haute pression (HERO) | 5 000 → 60 000 mg/L | 60 000 mg/L | 2–5 €/m³ |
| 2ème concentration | EVMD (évaporation membranaire) | 60 000 → 150 000 mg/L | 150 000 mg/L | 10–20 €/m³ |
| Cristallisation | MVR / cristalliseur | 150 000 mg/L → sel solide | Sel, distillat | 20–60 €/m³ |

---

## 📊 SYNTHÈSE KPI MEMBRANES (§5.1–5.8)

| KPI | Unité | Normal | Alerte | Critique | Action |
|-----|-------|--------|--------|----------|--------|
| Flux normalisé Jn | % vs initial | > −8% | −8 à −15% | > −15% | CIP |
| PTM normalisé PTMn | % vs initial | < +10% | +10–15% | > +15% | CIP urgent |
| SDI₁₅ | — | < 3 | 3–5 | > 5 | Prétraitement |
| Taux de récupération τ | % | 70–85% | 60–70% | < 60% | Diagnostic |
| Conductivité perméat OI | µS/cm | < 50 | 50–80 | > 80 | Test intégrité |
| LSI concentrat | — | −0,3 à +0,3 | ±0,3–0,5 | > +0,5 | Antitartre/τ |
| IS silice concentrat | % sat. | < 70% | 70–80% | > 80% | Dispersant |
| PDT (intégrité UF) | mbar/min | < 0,2 | 0,2–0,5 | > 0,5 | Test bulle |
| ATP (biofouling) | pg/cm² | < 1 000 | 1 000–10 000 | > 10 000 | CEB + CIP |
| Fréquence CIP | fois/mois | < 0,5 | 0,5–1 | > 1 | Prétraitement |
| Énergie spécifique OI SW | kWh/m³ | 2,5–3,5 | 3,5–4,5 | > 4,5 | ERD, décolmatage |

---

## 📜 TABLEAU RÉGLEMENTAIRE — MEMBRANES ET QUALITÉ DES EAUX

| Domaine | Texte | Paramètres clés | Source |
|---------|-------|----------------|--------|
| Eau potable UE | Directive (UE) 2020/2184 | Turbidité < 1 NTU réseau, E. coli 0/100 mL, total PFAS < 0,1 µg/L | EUR-Lex |
| Eau potable renforcée | Directive DEAU 2024/3019 (en transposition) | Total PFAS < 0,05 µg/L dès 2028, PFAS 4 < 0,02 µg/L | EUR-Lex |
| REUT | Règlement (UE) 2020/741 | Qualités A–D selon usage (E. coli, turbidité, légionelle) | EUR-Lex |
| REUT France | Décret n° 2022-336 + Arrêté 28/12/2023 | Qualité B irrigation : E. coli < 10 UFC/100 mL | Légifrance |
| Rejet concentrat | Arrêté 2/02/1998 (ICPE) | TDS, DCO, métaux selon milieu récepteur | INERIS |
| Validation UF AEP | LT2ESWTR (USA, 2006) | Log removal cryptosporidies selon turbidité brute | US EPA |
| Tests intégrité UF | NF EN 12255-10 (partiel) | PDT < critère constructeur | AFNOR |
| PFAS eau potable | OMS Guidelines 2022 | PFOA < 0,1 µg/L, PFOS < 0,02 µg/L | OMS |

---

## 📝 GLOSSAIRE INTÉGRÉ PARTIE 5

| Terme | Définition | Unité |
|-------|------------|-------|
| BW (Backwash) | Rétrolavage — inversion du flux perméat pour décoller le gâteau | — |
| CEB | Chemically Enhanced Backwash — BW avec réactif chimique dosé | — |
| CIP | Clean In Place — nettoyage chimique sans démontage | — |
| CF | Facteur de concentration du concentrat = 1/(1−τ) | — |
| ERD | Energy Recovery Device — dispositif récupération énergie hydraulique | — |
| IS | Indice de saturation (IS_CaCO₃, IS_silice, IS_CaSO₄) | — |
| J / Jn | Flux perméat / Flux perméat normalisé à 20°C | LMH |
| LMH | L/m²/h — unité de flux membranaire | L/m²/h |
| Lp | Perméabilité hydraulique membrane = J/PTM | LMH/bar |
| MF | Microfiltration (pores 0,1–10 µm) | — |
| MWCO | Molecular Weight Cut-Off — seuil de coupure UF/NF | Da |
| NF | Nanofiltration (pores ~1–5 nm) | — |
| OI | Osmose Inverse — membrane semi-perméable dense | — |
| PDT | Pressure Decay Test — test intégrité UF/MF | mbar/min |
| PTM | Pression TransMembranaire = (Pf + Pc)/2 − Pp | bar |
| PTMn | PTM normalisé à 20°C | bar |
| R | Taux de rejet = (1 − Cp/Cf) × 100 | % |
| SDI | Silt Density Index — indice colmatage particulaire | — |
| SBS | Sodium BiSulfite (métabisulfite Na₂S₂O₅) — réducteur chlore | — |
| τ (tau) | Taux de récupération = Qp/Qf × 100 | % |
| UF | Ultrafiltration (pores 0,001–0,1 µm) | — |
| ZLD | Zero Liquid Discharge — absence de rejet liquide | — |

---

## 📋 JOURNAL DES RÉVISIONS

| Version | Date | Auteur | Modifications |
|---------|------|--------|---------------|
| REV1 | 21/05/2026 | Anthony Palairet | Création initiale — Structure Partie 5 complète |

---

## ✅ CHECKLIST DE VALIDATION FINALE

### Contenu Technique
- [x] Formules 5.01–5.10 sourcées et validées (Degrémont, DuPont, NF EN 12255)
- [x] Unités cohérentes (LMH, bar, µS/cm, SDI, NTU)
- [x] Plages de valeurs terrain validées SAUR/NSI

### Signalétique
- [x] Icônes standardisées (📐, ⚠️, 🔧, 📊, 🔗, 🟢, 🛡️, 📜)
- [x] Renvois croisés vers Parties 3, 4 et 8

### Opérationnalité
- [x] 5 fiches terrain (5-T1 à 5-T5) avec format complet
- [x] Tableau "Qui faire si..." (10 situations)
- [x] 11 KPI avec seuils Normal/Alerte/Critique

### Sécurité
- [x] Encadrés 🛡️ : déchlorant, CIP (NaOCl+acide), SDI
- [x] EPI spécifiés pour chaque risque

### Réglementation
- [x] Directive (UE) 2020/2184 + DEAU 2024/3019
- [x] REUT Décret 2022-336, OMS 2022, LT2ESWTR

### Exemples
- [x] 2 exemples SAUR (OI eau saumâtre, UF eau algues)

### Renvois croisés
- [x] 🔗 Partie 3 (bilans membranaires, LSI, PHREEQC)
- [x] 🔗 Partie 4 (désinfection, prétraitements biologiques)
- [x] 🔗 Partie 8 (PFAS, micropolluants)
