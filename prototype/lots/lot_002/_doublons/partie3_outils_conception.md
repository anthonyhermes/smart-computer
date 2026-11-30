# Partie 3 – Outils de conception et de calcul

> **Conventions** : 📐 Formule validée terrain · ⚠️ Point critique · 🔧 Application pratique · 📊 Donnée de référence
> Équations numérotées **(3.x)**. Toutes les concentrations en **mg/L** sauf mention contraire. Renvois croisés vers les autres parties indiqués **(→ Partie X.Y)**.

---

## 3.1. Bilans de matière et de débit

### 3.1.1 Débit de référence

Le **débit moyen journalier** \(Q_{mj}\) (m³/j) est le débit de base pour le dimensionnement des ouvrages de traitement. Le **débit de pointe horaire** \(Q_{ph}\) s'en déduit par :

📐
\[
Q_{ph} = f_p \times Q_{mj} / 24 \quad \text{(3.1)}
\]

avec \(f_p\) le **facteur de pointe horaire** (→ Partie 2.1.2) :

| Type de réseau | \(f_p\) | Remarques |
|---|---|---|
| Réseau séparatif urbain | 2,0–3,0 | Bassins de faible volume |
| Réseau séparatif industriel | 1,5–4,0 | Selon le procédé |
| Réseau unitaire (temps sec) | 3,0–5,0 | — |
| Réseau unitaire (temps de pluie) | **10–20** | Bassin d'égalisation obligatoire |

> ⚠️ Pour les réseaux unitaires en zone urbaine dense (\(f_p > 10\)), un **bassin d'égalisation** de volume \(V_{eg} \geq 20–30\%\) du volume moyen journalier est indispensable pour protéger les ouvrages biologiques aval.

### 3.1.2 Bilan de masse sur un mélange

Pour un mélange de deux flux \(Q_1\) (concentration \(C_1\)) et \(Q_2\) (concentration \(C_2\)) :

📐
\[
C_{mel} = \frac{Q_1 C_1 + Q_2 C_2}{Q_1 + Q_2} \quad \text{(3.2)}
\]

**Exemple :** Mélange de 500 m³/h d'eau brute (turbidité \(C_1 = 120\) NTU) et de 50 m³/h de recirculation de boues (turbidité \(C_2 = 4\,000\) NTU) :

\[
C_{mel} = \frac{500 \times 120 + 50 \times 4\,000}{550} = \frac{60\,000 + 200\,000}{550} \approx 473 \text{ NTU}
\]

### 3.1.3 Temps de séjour hydraulique (HRT)

📐
\[
\theta_H = \frac{V}{Q} \quad \text{(3.3)}
\]

où \(V\) est le volume utile (m³) et \(Q\) le débit (m³/h ou m³/j). Le HRT s'exprime en heures ou en jours selon l'application.

| Ouvrage | HRT typique |
|---|---|
| Dégrilleur | < 5 min |
| Dessableur-dégraisseur | 5–15 min |
| Bassin de coagulation (flash-mix) | 30–120 s |
| Floculateur | 15–30 min |
| Décanteur lamellaire | 30–60 min |
| Bassin d'aération (boues activées faible charge) | 6–12 h |
| Bassin d'aération (aération prolongée) | 18–36 h |
| Digesteur anaérobie mésophile | 15–30 j |

### 3.1.4 Bilan sur un ouvrage avec recirculation

Pour un clarificateur avec taux de recirculation \(r = Q_r / Q\) :

📐
\[
X_r = \frac{(1 + r) \cdot X_{MLSS}}{r} \quad \text{(3.4)}
\]

où \(X_{MLSS}\) est la concentration en MES dans le bassin d'aération (mg/L) et \(X_r\) la concentration en MES dans les boues recirculées.

**Exemple :** \(X_{MLSS} = 4\,000\) mg/L, \(r = 0{,}6\) → \(X_r = \frac{1{,}6 \times 4\,000}{0{,}6} \approx 10\,667\) mg/L.

> 📊 En exploitation, \(X_r\) est vérifié par mesure directe (tube Imhoff ou analyse MES). Un écart > 20% par rapport au calcul indique une anomalie de décantation (bulking, dénitrification dans le clarificateur).

### 3.1.5 Rendement d'un procédé

📐
\[
\eta = \frac{C_{entrée} - C_{sortie}}{C_{entrée}} \times 100 \quad (\%) \quad \text{(3.5)}
\]

Pour les procédés en série (filière multi-barrières) :

\[
\eta_{total} = 1 - \prod_{i=1}^{n}(1 - \eta_i) \quad \text{(3.6)}
\]

**Exemple :** Filière coagulation (η₁ = 80%) + filtration (η₂ = 90%) sur la turbidité :

\[
\eta_{total} = 1 - (1-0{,}80)(1-0{,}90) = 1 - 0{,}02 = 98\%
\]

---

## 3.2. Bases de dimensionnement hydraulique

### 3.2.1 Charge surfacique (vitesse ascensionnelle)

La **charge surfacique** \(C_s\) (m/h ou m³/(m²·h)) est le paramètre clé de dimensionnement des ouvrages de séparation gravitaire :

📐
\[
C_s = \frac{Q}{S} \quad \text{(3.7)}
\]

où \(S\) est la surface horizontale de l'ouvrage (m²).

| Ouvrage | \(C_s\) (m/h) | Conditions |
|---|---|---|
| Décanteur primaire | 1,5–3,0 | Eau usée urbaine |
| Décanteur secondaire (boues activées faible charge) | 0,5–1,0 | \(X_{MLSS} \leq 4\,000\) mg/L |
| Décanteur secondaire (aération prolongée) | 0,4–0,7 | \(X_{MLSS} \leq 5\,000\) mg/L |
| Décanteur lamellaire | 5–20 | Selon espacement et angle des lamelles |
| DAF (flottateur à air dissous) | 5–15 | Eau chargée en graisses/colloïdes |
| Filtre à sable (filtration lente) | 0,1–0,3 | Eau prétraitée |
| Filtre à sable (filtration rapide) | 5–15 | Eau coagulée |

> ⚠️ Pour les décanteurs secondaires, la **charge surfacique par temps de pluie** (débit de pointe) ne doit pas dépasser \(1{,}5 \times C_s\) nominal pour éviter les départs de boues.

### 3.2.2 Charge hydraulique sur un filtre

La **charge volumique** (ou vitesse de filtration) \(v_f\) (m/h) est :

\[
v_f = \frac{Q}{S_f} \quad \text{(3.8)}
\]

Valeurs typiques pour un filtre à sable bicouche (sable + anthracite) :
- Filtration normale : \(v_f = 7–12\) m/h
- Filtration à haute vitesse : \(v_f = 15–25\) m/h (nécessite un contrôle turbidité < 0,3 NTU en sortie)

### 3.2.3 Pertes de charge – Équation de Darcy-Weisbach

Pour un écoulement en conduite :

📐
\[
\Delta H = f \cdot \frac{L}{D} \cdot \frac{V^2}{2g} \quad \text{(3.9)}
\]

avec :
- \(\Delta H\) = perte de charge (m)
- \(f\) = facteur de frottement de Darcy (–)
- \(L\) = longueur de la conduite (m)
- \(D\) = diamètre intérieur (m)
- \(V\) = vitesse moyenne (m/s)
- \(g = 9{,}81\) m/s²

**Facteur de frottement :** Pour un écoulement turbulent développé (Re > 4 000), corrélation de Colebrook-White :

\[
\frac{1}{\sqrt{f}} = -2 \log\left(\frac{\varepsilon/D}{3{,}7} + \frac{2{,}51}{Re\sqrt{f}}\right) \quad \text{(3.10)}
\]

où \(\varepsilon\) est la rugosité de paroi (m). Rugosités courantes :

| Matériau | \(\varepsilon\) (mm) |
|---|---|
| Acier inoxydable | 0,015–0,05 |
| Fonte revêtue | 0,1–0,3 |
| PVC / PEHD | 0,007–0,015 |
| Béton lisse | 0,3–1,0 |

📊 Pour une première approximation, utiliser la formule simplifiée de **Hazen-Williams** :

\[
v = 0{,}8492 \cdot C_{HW} \cdot R_h^{0{,}63} \cdot J^{0{,}54} \quad \text{(3.11)}
\]

où \(R_h\) est le rayon hydraulique (m), \(J = \Delta H / L\) la pente hydraulique (m/m) et \(C_{HW}\) le coefficient de rugosité :

| Matériau | \(C_{HW}\) |
|---|---|
| PVC neuf | 150 |
| Acier inoxydable | 140 |
| Fonte revêtue | 120 |
| Béton ordinaire | 100 |

> ⚠️ Les vitesses minimales dans les conduites de distribution sont de **0,6 m/s** (pour éviter les dépôts) et maximales de **2,5 m/s** (pour limiter l'érosion et le bruit).

---

## 3.3. Formules transversales

### 3.3.1 Dosage de réactif chimique

La **masse de réactif** à injecter (kg/h) est :

📐
\[
\dot{m} = D \times Q \times 10^{-3} \quad \text{(3.12)}
\]

où \(D\) est la dose (mg/L) et \(Q\) le débit (m³/h).

**Exemple :** Coagulation à \(D = 40\) mg/L de sulfate d'aluminium Al₂(SO₄)₃ pour un débit \(Q = 200\) m³/h :

\[
\dot{m} = 40 \times 200 \times 10^{-3} = 8{,}0 \text{ kg/h}
\]

Pour une solution mère à concentration \(C_s\) (g/L), le débit de pompe doseuse est :

\[
Q_{pompe} = \frac{\dot{m} \times 10^3}{C_s \times \rho_s} \quad \text{(L/h)} \quad \text{(3.13)}
\]

### 3.3.2 Production de boues physico-chimiques

La production de boues sèches lors d'une coagulation-floculation :

📐
\[
P_{boues} = Q \times \left( D_{coag} \times f_{hydroxy} + MES_{entrée} - MES_{sortie} \right) \times 10^{-3} \quad \text{(kg MS/h)} \quad \text{(3.14)}
\]

avec le facteur d'hydrolyse \(f_{hydroxy}\) :
- Sulfate d'aluminium Al₂(SO₄)₃ : \(f = 0{,}26\) (formation de Al(OH)₃)
- Chlorure ferrique FeCl₃ : \(f = 0{,}66\) (formation de Fe(OH)₃)
- Sulfate ferreux FeSO₄ : \(f = 0{,}54\)
- Polyaluminium chlorure PAC (basé à 10% Al₂O₃) : \(f \approx 0{,}20–0{,}30\)

**Exemple :** FeCl₃ à 30 mg/L, MES entrée = 100 mg/L, MES sortie = 5 mg/L, Q = 100 m³/h :

\[
P_{boues} = 100 \times (30 \times 0{,}66 + 100 - 5) \times 10^{-3} = 100 \times 114{,}8 \times 10^{-3} = 11{,}5 \text{ kg MS/h}
\]

### 3.3.3 Production de boues biologiques

La production nette de boues biologiques (→ Partie 1.4.6) :

📐
\[
P_x = Y_{obs} \cdot (S_0 - S) \cdot Q + TSS_{non-biodég} \cdot Q \quad \text{(3.15)}
\]

avec \(Y_{obs} = \frac{Y}{1 + k_d \cdot \theta_c}\).

Ordres de grandeur :

| Filière | Production (kg MS/kg DCO éliminée) |
|---|---|
| Boues activées faible charge (SRT 10–20 j) | 0,25–0,40 |
| Aération prolongée (SRT 25–40 j) | 0,10–0,20 |
| Traitement anaérobie | 0,03–0,10 |
| Coagulation-floculation seule | 0,30–0,60 |

### 3.3.4 Bilan oxygène (besoins et transfert)

**Besoins en O₂ théoriques** pour l'élimination du carbone et la nitrification :

📐
\[
DO_{theo} = a \cdot L_r + b \cdot X_{VSS} \cdot V + 4{,}57 \cdot N_{oxy} - 2{,}86 \cdot N_{dénit} \quad \text{(kg O}_2\text{/j)} \quad \text{(3.16)}
\]

avec :
- \(a \approx 0{,}5–0{,}6\) kg O₂/kg DBO₅ éliminée (fraction oxydée)
- \(b \approx 0{,}05–0{,}10\) kg O₂/(kg MVS·j) (endogène)
- \(N_{oxy}\) = azote nitrifié (kg N/j)
- \(N_{dénit}\) = azote dénitrifié (kg N/j)
- 4,57 = consommation théorique O₂/N (valeur pratique : 4,3–4,6)
- 2,86 = O₂ économisé par dénitrification

**Puissance d'aération nécessaire** :

\[
P_{air} = \frac{DO_{theo}}{SOTR \cdot \alpha \cdot \beta \cdot \theta_T^{(T-20)} \cdot (C_s^*/C_{sat})} \quad \text{(kW)} \quad \text{(3.17)}
\]

où SOTR est la capacité d'oxygénation en eau claire (kg O₂/kWh), \(\alpha = 0{,}6–0{,}9\), \(\beta = 0{,}9–0{,}95\), \(\theta_T = 1{,}024\).

---

## 3.4. Indices et critères d'interprétation

### 3.4.1 Indice de Langelier (IL)

L'indice de Langelier évalue le risque d'entartrage ou de corrosion d'une eau (→ Partie 6.2) :

📐
\[
IL = pH_{mesuré} - pH_s \quad \text{(3.18)}
\]

avec le pH de saturation :

\[
pH_s = pK_2 - pK_s + p[Ca^{2+}] + p[TAC] + 5{,}0 \cdot \log(\mu^{1/2} - \mu^{1/2}) \quad \text{(3.19)}
\]

Forme simplifiée (sans correction d'activité, valable pour TDS < 1 000 mg/L) :

\[
pH_s \approx (pK_2 - pK_s) + p[Ca^{2+}] + p[HCO_3^-] \quad \text{(3.20)}
\]

où \(pK_2 - pK_s \approx 2{,}12\) à 15°C, 2,08 à 25°C.

| IL | Interprétation | Action |
|---|---|---|
| > +0,5 | Eau très entartrante | Réduction TH ou TAC |
| +0,1 à +0,5 | Eau légèrement entartrante | Surveillance, anti-tartre possible |
| -0,1 à +0,1 | Eau équilibrée | Aucune |
| -0,5 à -0,1 | Eau légèrement agressive | Reminéralisation partielle |
| < -0,5 | Eau très agressive | Reminéralisation obligatoire |

### 3.4.2 Indice de Ryznar (IR)

📐
\[
IR = 2 \cdot pH_s - pH_{mesuré} \quad \text{(3.21)}
\]

| IR | Interprétation |
|---|---|
| < 4 | Entartrage sévère |
| 4–5 | Entartrage modéré |
| 6–7 | Eau équilibrée |
| 7–8 | Corrosion légère |
| > 8 | Corrosion sévère |

### 3.4.3 Indice volumique des boues (SVI)

L'**Indice Volumique des Boues** (SVI) caractérise l'aptitude à la décantation des boues activées :

📐
\[
SVI = \frac{V_{30} \times 10^3}{X_{MLSS}} \quad \text{(mL/g)} \quad \text{(3.22)}
\]

où \(V_{30}\) (mL/L) est le volume de boues après 30 min de décantation dans un éprouvette de 1 L.

| SVI (mL/g) | Qualité de décantation | Cause probable |
|---|---|---|
| < 80 | Excellente | Boues bien flocculées |
| 80–120 | Bonne | Normal |
| 120–200 | Médiocre | Début de filamenteux ou moussage |
| > 200 | Mauvaise – bulking | Prolifération filamenteuse ou viscosité |

> ⚠️ Un SVI > 150 mL/g doit déclencher une investigation sur la composition de la flore microbienne (microscopie) et une révision des paramètres d'exploitation (F/M, OD, SRT).

### 3.4.4 Indice de Dilution Volumique (DSV) ou DSVI

Méthode améliorée pour les boues concentrées (X > 3 g/L) :

\[
DSVI = \frac{V_{30,dilué} \times 10^3}{X_{MLSS,dilué}} \quad \text{(mL/g)} \quad \text{(3.23)}
\]

La dilution est réalisée pour obtenir un \(V_{30} \approx 200–250\) mL/L (évite la compression artificielle des boues denses).

### 3.4.5 Indice de Taux de Filtration Spécifique (SDI)

Le **Silt Density Index** (SDI₁₅) mesure le potentiel de colmatage d'une eau sur une membrane MF/UF (→ Partie 5.3) :

📐
\[
SDI_{15} = \frac{1 - t_i/t_f}{t_{total}} \times 100 \quad (\%/min) \quad \text{(3.24)}
\]

où \(t_i\) et \(t_f\) sont les temps de filtration de 500 mL au début et à la fin d'un test de 15 min à 207 kPa (30 psi) sur membrane 0,45 µm.

| SDI₁₅ | Risque de colmatage | Application |
|---|---|---|
| < 1 | Très faible | OI sans prétraitement poussé |
| 1–3 | Faible | OI avec cartouche filtrante 5 µm |
| 3–5 | Modéré | OI avec UF en prétraitement |
| > 5 | Élevé | Prétraitement renforcé obligatoire |

---

## 3.5. Outils numériques et logiciels

### 3.5.1 PHREEQC – Modélisation des équilibres chimiques

**PHREEQC** (USGS, gratuit) est le logiciel de référence pour la modélisation géochimique des eaux. Applications en traitement de l'eau :
- Calcul des indices de saturation (CaCO₃, CaSO₄, SiO₂, BaSO₄)
- Simulation de la précipitation/dissolution lors de mélanges
- Modélisation de la spéciation des métaux (Zn, Cu, Cr) en fonction du pH
- Calcul de l'équilibre CO₂ / HCO₃⁻ / CO₃²⁻ (→ Partie 6.1)
- Simulation des saumures de membranes (risque scaling)

**Workflow type :**
```
1. Définir la composition ionique de l'eau (mesures laboratoire)
2. Équilibrer avec CO₂ atmosphérique
3. Calculer les IS pour CaCO₃, SiO₂, CaSO₄, etc.
4. Simuler la précipitation par ajout de réactif (NaOH, Ca(OH)₂)
5. Vérifier la composition du filtrat
```

### 3.5.2 GPS-X / BioWin – Simulation des procédés biologiques

Ces simulateurs commerciaux (Hydromantis, EnviroSim) implémentent les modèles ASM (Activated Sludge Models) de l'IWA :

| Modèle | Paramètres | Applications |
|---|---|---|
| ASM1 | 13 cinétiques, 8 composantes | DCO, N (nitrif/dénitif) |
| ASM2d | + 2 étapes EBPR (phosphore biologique) | DCO, N, P |
| ASM3 | Stockage intracellulaire | Systèmes à SRT variable |
| ADM1 | Digestion anaérobie | Digesteurs, biogaz |

> 🔧 Pour un dimensionnement de station, calibrer le modèle ASM1 sur au moins 3 campagnes de mesures (incluant un profil 24h) avant toute projection de capacité.

### 3.5.3 EPANET – Hydraulique des réseaux

**EPANET** (EPA, gratuit) simule les réseaux de distribution d'eau potable sous pression. Principales fonctionnalités :
- Calcul des pressions nodales et débits dans les conduites
- Simulation de la qualité de l'eau (déclin du chlore résiduel, âge de l'eau)
- Modélisation des transitoires hydrauliques (coups de bélier)
- Optimisation du fonctionnement des pompes

### 3.5.4 Feuilles de calcul type pour le dimensionnement

Une feuille de calcul de dimensionnement rapide inclut typiquement :

```
ONGLET 1 – Données d'entrée
  - Débits (Qmj, Qph, Qtp)
  - Charges polluantes (DCO, DBO₅, MES, NT, Pt)
  - Températures (été, hiver)
  - Objectifs de rejet (normes réglementaires)

ONGLET 2 – Prétraitement
  - Dégrilleur : S_grille, largeur, pertes de charge
  - Dessableur : L, l, HRT, vitesse horizontale
  - Dégraisseur / DAF : surface, flux d'air dissous

ONGLET 3 – Traitement primaire / secondaire
  - Décanteur : surface, volume, HRT, Cs
  - Bassin d'aération : V, MLSS, SRT, F/M, OD, puissance

ONGLET 4 – Boues
  - Production journalière (kg MS/j)
  - Volume à évacuer (m³/j)
  - Épaississement, déshydratation, siccité

ONGLET 5 – Bilan énergétique
  - Aération (kWh/j)
  - Pompage (kWh/j)
  - Total et ratio kWh/m³ ou kWh/kg DBO₅ éliminée
```

> 📊 Ratio énergétique de référence : 0,3–0,5 kWh/m³ pour une STEP urbaine bien optimisée, 0,5–1,5 kWh/m³ pour un traitement tertiaire avec désinfection UV.

---

*Renvois croisés : Partie 1 (formules de base, Re, G, HRT) · Partie 4 (application aux procédés) · Partie 6 (indices Langelier/Ryznar) · Partie 10 (KPI d'exploitation)*
