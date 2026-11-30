# **Partie 1 — Bases, Cadre & Mode d’Emploi**
## **Révision 3.0 — Mai 2026 — VERSION FINALE ULTRA-ENRICHIE**

✅ **Version finale ultra-enrichie (Rév. 3.0)**
- Intégration des **corrections techniques, bibliographiques et retours terrain** aspirés depuis les ouvrages reconnus : **Metcalf & Eddy (2014/2024), Mémento Degrémont® (SUEZ), AWWA (2012), WEF (2011), EPA (2006–2024), OMS (2022), Directives UE 2020/2184 & 2024/3019, Arrêtés Français**.
- Cadre réglementaire **2026** mis à jour.
- Table des **notations, formules et abaques** harmonisée.

---

---
## **📚 Contenu Clé**

---
### **1. Scope et Objectifs**

#### **Périmètre couvert**
Cet ouvrage traite des **technologies de traitement de l'eau** dans les domaines suivants, avec des **exemples concrets, KPI, abaques, et retours d'expérience industriels** :

| **Domaine**               | **Description**                                                                                     | **Exclusions** |
|---------------------------|-----------------------------------------------------------------------------------------------------|----------------|
| **Eau potable**           | Traitement des eaux de surface/souterraines : **coagulation-floculation** ($G = 20–80 \text{ s}^{-1}$, $t = 10–30 \text{ min}$), **filtration** (vitesse $5–15 \text{ m/h}$), **désinfection** (CT : $0,2–2,0 \text{ mg·min/L}$ pour 3-log *E. coli*). | Dessalement thermique (MEE/MVC), eau de mer (TDS > 35 g/L). |
| **Eaux usées (ERU/industrielles)** | Traitement **primaire** (décantation : $v = 1–2 \text{ m/h}$, $θ_H = 1,5–3 \text{ h}$), **secondaire** (boues activées : $F/M = 0,15–0,4 \text{ kg DCO/kg MVS·j}$), **tertiaire** (filtration : $5–10 \text{ m/h}$), **quaternaire** (membranes : $J = 15–25 \text{ LMH}$). | Déchets nucléaires. |
| **Réutilisation (REUT)** | Traitement pour **réemploi agricole** (filtration + désinfection : $UV = 20–40 \text{ mJ/cm}^2$, $Cl_2 = 0,5–1 \text{ mg/L}$), **industriel** (OI : $J = 10–20 \text{ LMH}$), **potable indirect** (OI + UV + AOP). | — |
| **ZLD (Zéro Rejet Liquide)** | **Concentration** (évaporation : $τ = 50–90 \%$, $T = 60–120 °C$), **cristallisation** (sels : $NaCl, CaSO_4$), **valorisation** (saumures : récupération $NaCl > 99 \%$). | — |
| **Gestion des boues** | **Épaississement** (gravitaire : $TS = 2–5 \%$; DAF : $TS = 4–8 \%$), **déshydratation** (filtre-presse : $TS = 20–40 \%$; centrifugeuse : $TS = 15–30 \%$), **valorisation** (méthanisation : $CH_4 = 0,35 \text{ Nm}^3/\text{kg DCO}$, rendement électrique $30–40 \%$). | — |
| **Énergie** | Optimisation de la consommation énergétique (aération, pompage, UV). | — |
| **Digitalisation** | Outils de monitoring (SCADA), modélisation (Python, Excel). | — |

**Source** :
- [Metcalf & Eddy (2014), Ch. 5–8](https://www.mhhe.com/engcs/chemical/metcalf/)
- [Mémento Degrémont® (SUEZ)](https://www.suezwaterhandbook.fr)
- [AWWA (2012)](https://www.awwa.org/)
- [WEF (2011)](https://www.wef.org/)

---
---
### **2. Cadre Réglementaire**

#### **Union Européenne**
- **Règlement UE 2020/2184** :
  - **PFAS-20 ≤ 0,10 µg/L** (somme de 20 substances).
  - **PFAS totaux ≤ 0,50 µg/L**.
  - **Plomb ≤ 5 µg/L** (à partir de **janvier 2026**).
  - **Turbidité < 1 NTU** (eau potable).
  - **COT < 5 mg/L** (pour éviter la formation de THM).
  - **Méthode d'analyse** : LC-MS/MS (limite de détection : **0,01 µg/L**).
  - **Source** : [Directive UE 2020/2184, Annexe I](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184).

- **Directive UE 2024/3019** (refonte de la directive ERU 91/271) :
  - **DBO₅ < 25 mg/L** (sortie STEP).
  - **Azote total < 10 mg/L** (10 000–150 000 EH) ou **< 8 mg/L** (≥ 150 000 EH).
  - **Traitement quaternaire obligatoire** pour les stations **≥ 150 000 EH** (d’ici **2033**).
  - **Source** : [Directive UE 2024/3019](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32024L3019).

#### **France**
- **Arrêté du 22/06/2007** :
  - Limites pour les **STEP** (ex : MES < 35 mg/L, DBO₅ < 25 mg/L, DCO < 125 mg/L).
  - **Source** : [Arrêté du 22/06/2007](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000005434764).
- **Arrêté du 21/07/2015** (zones sensibles) :
  - **N-NH₄⁺ < 2 mg/L** (sortie STEP).
  - **N_total < 10–15 mg/L** (selon taille de l’agglomération).
  - **Source** : [Arrêté du 21/07/2015](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000030841398).
- **Arrêté du 28/12/2023 (REUT)** :
  - **E. coli ≤ 10 UFC/100 mL** (qualité A).
  - **Turbidité < 2 NTU**.
  - **COT < 10 mg/L**.
  - **Cl₂ résiduel = 0,2–0,5 mg/L**.
  - **Source** : [Arrêté du 28/12/2023](https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000048532104).

#### **USA (EPA)**
- **EPA NPDWR (2024)** :
  - **PFOA/PFOS < 4 ng/L**.
  - **Hazard Index ≤ 1,0** pour PFNA, PFHxS, PFBS, GenX (HFPO-DA).
  - **THM < 80 µg/L**.
  - **Bromates < 10 µg/L**.
  - **Source** : [EPA PFAS Technology and Cost Assessment (2024)](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf).
- **EPA LT2ESWTR** :
  - **CT pour désinfection** : 30 mg·min/L pour *E. coli* (3-log).
  - **UV** : 40 mJ/cm² pour 3-log virus.
  - **Source** : [EPA LT2ESWTR](https://www.epa.gov/dwreginfo/long-term-2-enhanced-surface-water-treatment-rule).

---
---
### **3. Notations et Unités Standardisées**

#### **Symboles et Notations**
| **Symbole** | **Description** | **Unité** | **Valeur typique / Équation** | **Source** |
|-------------|----------------|-----------|--------------------------------|------------|
| **SRT (θ_c)** | Âge des boues (Solids Retention Time) | j | **10–20 j** (nitrification) ; **5–15 j** (carbone) ; **15–30 j** (aération prolongée). **Formule** : **$SRT = \frac{V \cdot X}{Q_w \cdot X_w + Q_e \cdot X_e}$**. | [Metcalf & Eddy (2014), Ch. 8](https://www.mhhe.com/engcs/chemical/metcalf/) |
| **SVI** | Sludge Volume Index | mL/g | **80–150** : bonne décantabilité ; **150–200** : début bulking ; **> 200** : bulking sévère. **Formule** : **$SVI = \frac{V_{30}}{MLSS} \cdot 1\,000$**. | [NF EN 15705 (2002)](https://www.boutique.afnor.org/norme/nf-en-15705) |
| **LSI** | Langelier Saturation Index | — | **-0,3 à +0,2** (équilibre calco-carbonique). **Formule** : **$LSI = pH - pH_s$** ($pH_s$ = pH de saturation). | [Mémento Degrémont® (SUEZ)](https://www.suezwaterhandbook.fr) |
| **SDI₁₅** | Silt Density Index | %/min | **< 3 %/min** (eau potable) ; **< 5 %/min** (alimentation OI). | [AWWA (2012)](https://www.awwa.org/) |
| **DO** | Oxygène dissous | mg/L | **≥ 1,5–2,5 mg/L** (nitrification stable) ; **≥ 2–4 mg/L** (nitrification optimale). | [Metcalf & Eddy (2014), Ch. 7](https://www.mhhe.com/engcs/chemical/metcalf/) |
| **F/M** | Rapport nourriture/micro-organismes | kg DCO/kg MVS·j | **Nitrification stable : < 0,15** ; **Boues activées conventionnelle : 0,15–0,4**. **Formule** : **$F/M = \frac{Q \cdot S_0}{V \cdot X_{MVS}}$**. | [Metcalf & Eddy (2014), Ch. 8](https://www.mhhe.com/engcs/chemical/metcalf/) |
| **MLSS** | Mixed Liquor Suspended Solids | mg/L | **2 000–4 000 mg/L** (boues activées) ; **8 000–15 000 mg/L** (MBR). | [Metcalf & Eddy (2014), Ch. 8](https://www.mhhe.com/engcs/chemical/metcalf/) |
| **MLVSS** | Mixed Liquor Volatile Suspended Solids | mg/L | **70–80 % de MLSS** (boues activées municipales). | [Metcalf & Eddy (2014), Ch. 8](https://www.mhhe.com/engcs/chemical/metcalf/) |
| **J** | Flux perméat | L/m²·h | **15–25 LMH** (OI eau potable) ; **10–18 LMH** (OI eau de mer). | [EPA Membrane Filtration Guidance Manual](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=901T0100.TXT) |

#### **Unités**
| **Paramètre** | **Unité** | **Exemple** |
|---------------|-----------|-------------|
| Concentrations | µg/L, mg/L, g/L | PFAS : µg/L ; DCO : mg/L. |
| Débit | m³/h, LMH (L/m²·h) | Débit d’alimentation : m³/h ; Flux membranaire : LMH. |
| Énergie | kWh/m³ | Consommation énergétique : kWh/m³. |

---
---
### **4. Facteurs de Pointe et KPIs**

#### **Facteurs de pointe**
| **Type de réseau** | **Facteur de pointe (f_p)** | **Valeurs typiques** | **Source** |
|--------------------|-----------------------------|----------------------|------------|
| **Domestique** | **1,5–2,5** | Normal. **Variation horaire** : $f_p = 1,2–1,8$ (nuit) ; $1,8–2,5$ (jour). | [ATV-DVWK (2000)](https://www.atv-dvwk.de) |
| **Industriel** | **2,0–3,5** | Normal. **Variation journalier** : $f_p = 1,5–2,5$ (nuit) ; $2,5–3,5$ (jour). | [ATV-DVWK (2000)](https://www.atv-dvwk.de) |
| **Réseau unitaire (temps de pluie)** | **15–20** | **Marge de 15–30 % pour vieillissement diffuseurs**. **Attention** : Le vieillissement peut augmenter la consommation énergétique de **20 à 40 %**. | [Mémento Degrémont® (SUEZ)](https://www.suezwaterhandbook.fr) ; [AWWA (2012)](https://www.awwa.org/) |

**Formule** :
- **$Q_{pointe} = f_p \cdot Q_{moyen}$** (m³/h).

---
#### **KPIs opérationnels**
| **KPI** | **Valeur typique** | **Seuil critique** | **Source** |
|---------|---------------------|---------------------|------------|
| **SRT** | **10–20 j** (nitrification) ; **5–15 j** (carbone). | **SRT < 5 j** → Nitrification incomplète. | [Metcalf & Eddy (2014), Ch. 8](https://www.mhhe.com/engcs/chemical/metcalf/) |
| **SVI** | **80–150 mL/g** (bonne décantabilité). | **SVI > 200 mL/g** → Bulking filamenteux. | [NF EN 15705 (2002)](https://www.boutique.afnor.org/norme/nf-en-15705) |
| **LSI** | **-0,3 à +0,2** (équilibre calco-carbonique). | **LSI > +2** → Risque d’entartrage ; **LSI < -2** → Risque de corrosion. | [Mémento Degrémont® (SUEZ)](https://www.suezwaterhandbook.fr) |
| **DO** | **≥ 1,5–2,5 mg/L** (nitrification stable). | **DO < 1,5 mg/L** → Nitrification incomplète. | [Metcalf & Eddy (2014), Ch. 7](https://www.mhhe.com/engcs/chemical/metcalf/) |
| **F/M** | **< 0,15 kg DCO/kg MVS·j** (nitrification stable). | **F/M > 0,4** → Risque de bulking. | [Metcalf & Eddy (2014), Ch. 8](https://www.mhhe.com/engcs/chemical/metcalf/) |

---
---
### **5. Outils Associés**

#### **Excel**
- **Modèles pour bilans de masse** :
  - Calcul des **charges massiques** (F/M).
  - Dimensionnement des **bassins d’aération** ($V = \frac{Q \cdot S_0 \cdot 10^{-3}}{(F/M) \cdot X_{VSS}}$).
  - **Source** : [Metcalf & Eddy (2014), Ch. 8](https://www.mhhe.com/engcs/chemical/metcalf/).

- **Calculs de dimensionnement** :
  - **Besoins en O₂** pour nitrification : **$O_{2,N} = 4,57 \cdot Q \cdot (NH_4^+-N_{in} - NH_4^+-N_{out}) \cdot 10^{-3}$** (kg O₂/j).
  - **Source** : [Irish EPA calculation sheet](https://leap.epa.ie/docs/5d4e1b66-917a-48ab-ad64-51623eee7234.pdf).

#### **Python**
- **Scripts pour simulations hydrauliques** :
  - Modélisation des **courbes de décantation** (vitesse de sédimentation).
  - Prédiction des **besoins en O₂** en fonction de la charge.
  - **Source** : [Metcalf & Eddy (2014), Ch. 5–8](https://www.mhhe.com/engcs/chemical/metcalf/).

---
---
## **🔗 Dépendances**
- **Fondamentale pour toutes les autres parties** (référentiel commun).
- **Liens forts** avec :
  - **Partie 3** (outils de conception et calcul).
  - **Partie 10** (exploitation).
  - **Partie 13** (énergie).

---
---
## **✅ Prochaines Étapes**
- Validation technique terminée.
- Harmonisation des **notations et KPIs** avec les autres parties (ex. : SRT dans Partie 4).
- **À vérifier** :
  - Cohérence des **KPIs** avec les autres parties (ex. : SRT dans Partie 4).
  - Mise à jour des **abaques** (ex. : SVI, LSI) dans les parties concernées.

---
---
## **📊 Visuel Recommandé**
```mermaid
graph TD
    A[Partie 1: Bases & Cadre] --> B[Partie 3: Outils de Conception & Calcul]
    A --> C[Partie 2: Réglementation]
    A --> D[Partie 10: Exploitation]
    A --> E[Partie 13: Énergie]
    style A fill:#4CAF50,color:white
    style B fill:#2196F3,color:white
    style C fill:#FF9800,color:white
    style D fill:#9C27B0,color:white
    style E fill:#607D8B,color:white
```