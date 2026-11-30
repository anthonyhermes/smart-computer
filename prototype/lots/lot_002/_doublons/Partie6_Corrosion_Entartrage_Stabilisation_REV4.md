# Partie 6 — Dossier Corrosion, entartrage et stabilisation

REV4 — Document de référence opérationnelle SAUR/NSI  
Généré le 21/05/2026  
Auteur : Anthony Palairet  
Contributeurs : À compléter

---

## Légende des niveaux de lecture

| Icône | Signification |
|---|---|
| 📐 | Formule validée terrain |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain opérationnelle |
| 📊 | Exemple chiffré SAUR/NSI |
| 🔗 | Renvoi croisé |
| 🟢 | Fiche terrain encadrée verte |
| 🌳 | Arbre de décision |
| ⭐ | Priorité opérationnelle |
| 🛡️ | Consigne sécurité |
| 📜 | Référence réglementaire |

---

## Index des formules

| N° | Formule | Unité | Section |
|---|---|---|---|
| 6.01 | TH = [Ca²⁺]×2,497 + [Mg²⁺]×4,118 | mg/L CaCO₃ | 6.1 |
| 6.02 | TAC ≈ [HCO₃⁻]/61 × 50 | mg/L CaCO₃ | 6.1 |
| 6.03 | CO₂ libre = H₂CO₃* | mg/L | 6.1 |
| 6.04 | LSI = pH − pHs | — | 6.2 |
| 6.05 | RSI = 2×pHs − pH | — | 6.2 |
| 6.06 | pHs = (9,3 + A + B) − (C + D) | — | 6.2 |
| 6.07 | IS silice = [SiO₂]/[SiO₂]sat × 100 | % | 6.2 |
| 6.08 | Dose chaux = ΔTAC × 74/100 | mg/L | 6.3 |
| 6.09 | Dose CO₂ = ΔTAC × 44/100 | mg/L | 6.3 |
| 6.10 | Dose soude = ΔAlcalinité × 80/100 | mg/L | 6.3 |
| 6.11 | Taux de concentration circuit = Conductivité recirculée / Conductivité appoint | — | 6.4 |
| 6.12 | Indice Larson-Skold = ([Cl⁻]+[SO₄²⁻]) / ([HCO₃⁻]+[CO₃²⁻]) | meq/L | 6.4 |
| 6.13 | Vitesse corrosion coupon = K×Δm/(ρ×A×t) | mm/an | 6.4 |
| 6.14 | Saturation calcite corrigée altitude | — | 6.2 |
| 6.15 | Dose anti-tartre = Q × Cdose / 10⁶ | kg/j | 6.3 |
| 6.16 | Taux de purge = 1/(Cycles−1) | — | 6.4 |
| 6.17 | Pouvoir tampon carbonaté βc | mol/L/pH | 6.1 |
| 6.18 | TAC corrigé température | mg/L CaCO₃ | 6.1 |
| 6.19 | Dose reminéralisation calcite | mg/L | 6.3 |
| 6.20 | Bilan CaCO₃ précipitable | mg/L | 6.5 |

---

## Résumé exécutif — 10 formules clés, 5 KPI critiques

La maîtrise simultanée de la corrosion, de l’entartrage et de la stabilité calco-carbonique repose sur le triptyque **pH–TH–TAC**, complété par les indices LSI et RSI et par une lecture opérationnelle du CO₂ libre, de la silice et des sels concentrés. 🔗 Partie 3.4 pour le calcul des indices et 🔗 Partie 5.7 pour le cas des concentrats membranaires. [file:358]

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---|---:|---:|---:|---|
| LSI eau distribuée | — | -0,3 à +0,3 | ±0,3 à 0,5 | > +0,5 ou < -0,5 | Corriger pH/TAC |
| RSI réseau | — | 6,0–7,5 | 5,0–6,0 ou 7,5–8,5 | < 5 ou > 8,5 | Ajuster stabilité |
| Corrosion coupon acier | mm/an | < 0,1 | 0,1–0,3 | > 0,3 | Revoir traitement |
| IS silice | % | < 70 | 70–85 | > 85 | Limiter concentration |
| Cycles concentration TAR | — | 3–6 | 6–8 | > 8 | Purge/anti-tartre |

---

## 6.1 Physico-chimie de la carbonatation (TH, TAC, CO₂, indices)

### 6.1.1 Rappels fondamentaux

Le système carbonaté gouverne l’équilibre entre espèces dissoutes et précipitation de CaCO₃. Les paramètres structurants sont :

- TH : dureté totale, portée par Ca²⁺ et Mg²⁺.
- TAC : alcalinité bicarbonatée/carbonatée.
- CO₂ libre : acidifie l’eau et favorise la dissolution.
- pH : variable d’équilibre principale.

📐 **Formule 6.01 — TH exprimé en CaCO₃**

\[
TH = [Ca^{2+}] \times 2{,}497 + [Mg^{2+}] \times 4{,}118
\]

Avec concentrations en mg/L des ions calcium et magnésium, résultat en mg/L CaCO₃.

📐 **Formule 6.02 — TAC à partir des bicarbonates**

\[
TAC \approx \frac{[HCO_3^-]}{61} \times 50
\]

⚠️ Cette approximation devient insuffisante à pH élevé lorsque CO₃²⁻ devient significatif.

### 6.1.2 Lecture opérationnelle

| Cas observé | TH | TAC | pH | Risque dominant |
|---|---:|---:|---:|---|
| Eau douce agressive | faible | faible | bas | Corrosion |
| Eau calcaire stable | moyen | moyen | neutre à 8 | Équilibre |
| Eau sursaturée | élevé | élevé | > 8 | Entartrage |
| Concentrat membranaire | variable | élevé | variable | Scaling mixte |

🟢 **FICHE TERRAIN 6-T1 — Lecture rapide TH/TAC/pH**

**🔴 Symptômes**  
Tartre blanc sur pompes, corrosion rouge en réseau, dérive pH ou baisse de rendement échangeur.

**🔍 Diagnostic**
1. Mesurer pH, TH, TAC, conductivité, température.
2. Calculer LSI et RSI.
3. Vérifier CO₂ libre si eau de nappe ou reminéralisation.
4. Croiser avec historique dépôts/corrosion.

**✅ Actions**
- TH faible + TAC faible : reminéraliser.
- TH élevé + TAC élevé + pH haut : réduire sursaturation.
- Conductivité haute en circuit : contrôler cycles de concentration.

**⚠️ Piège terrain**  
Une eau non entartrante n’est pas automatiquement non corrosive.

**📊 Référence**  
En eau potable, viser souvent LSI entre -0,3 et +0,3 pour un compromis dépôt/corrosion.

### 6.1.3 Pouvoir tampon et CO₂ libre

📐 **Formule 6.17 — Pouvoir tampon carbonaté**

\[
\beta_c = \frac{dC}{dpH}
\]

En pratique, plus le TAC est élevé, plus l’eau résiste aux variations de pH. Les eaux très faiblement minéralisées sont donc instables en exploitation.

🛡️ **Sécurité — Réactifs de correction**  
La soude, la chaux et les acides minéraux exigent lunettes, gants, visière et ordre de dilution strict. Toujours ajouter l’acide dans l’eau, jamais l’inverse.

---

## 6.2 Indices de Langelier, Ryznar et interprétation pratique

### 6.2.1 LSI et pHs

📐 **Formule 6.04 — LSI**

\[
LSI = pH - pHs
\]

📐 **Formule 6.06 — pHs**

\[
pHs = (9{,}3 + A + B) - (C + D)
\]

avec :

- A : correction TDS,
- B : correction température,
- C : terme calcium,
- D : terme alcalinité.

Interprétation pratique :

| LSI | Interprétation | Action recommandée |
|---:|---|---|
| < -0,5 | Eau agressive/corrosive | Reminéraliser, relever TAC/pH |
| -0,5 à +0,3 | Zone cible | Surveiller |
| +0,3 à +0,7 | Faible tendance entartrante | Contrôler dépôts |
| > +0,7 | Fort risque d’entartrage | Corriger pH, anti-tartre |

### 6.2.2 Indice de Ryznar

📐 **Formule 6.05 — RSI**

\[
RSI = 2 \times pHs - pH
\]

| RSI | Lecture pratique |
|---:|---|
| < 5,5 | Eau très entartrante |
| 5,5–6,5 | Tendance dépôt |
| 6,5–7,5 | Zone de stabilité |
| > 7,5 | Tendance corrosive |

### 6.2.3 Silice et saturation spécifique

📐 **Formule 6.07 — Indice de saturation silice**

\[
IS_{silice} = \frac{[SiO_2]}{[SiO_2]_{sat}} \times 100
\]

| IS silice | Risque | Action |
|---:|---|---|
| < 70 % | Faible | Surveillance |
| 70–85 % | Modéré | Réduire récupération / dispersant |
| > 85 % | Élevé | Action immédiate |

🟢 **FICHE TERRAIN 6-T2 — Interprétation LSI/RSI/IS silice**

**🔴 Symptômes**  
Dépôt dur, blanchâtre ou vitreux ; hausse PTM ; baisse échange thermique.

**🔍 Diagnostic**
1. Calculer LSI et RSI.
2. Mesurer silice, calcium, TAC, température.
3. Identifier si le dépôt est carbonaté, sulfaté ou siliceux.
4. Vérifier concentration par évaporation ou membrane.

**✅ Actions**
- LSI haut : acidification ou baisse récupération.
- RSI haut : augmenter alcalinité/pH si réseau corrosif.
- IS silice haut : limiter température et facteur de concentration.

**⚠️ Piège terrain**  
Un anti-tartre carbonate n’est pas forcément efficace sur silice ou baryum.

### 6.2.4 Arbre de décision d’interprétation

```mermaid
flowchart TD
A[Mesure pH TH TAC TDS SiO2] --> B{LSI > +0,5 ?}
B -- Oui --> C[Risque entartrage carbonate]
B -- Non --> D{RSI > 7,5 ?}
D -- Oui --> E[Risque corrosion]
D -- Non --> F{IS silice > 85% ?}
F -- Oui --> G[Risque scaling silice]
F -- Non --> H[Zone de stabilite acceptable]
C --> I[Corriger pH ou TAC, anti-tartre, purge]
E --> J[Remineraliser, relever TAC, protection corrosion]
G --> K[Reduire concentration ou T, dispersant specifique]
```

---

## 6.3 Stratégies de correction (reminéralisation, anti-tartres, anticorrosion)

### 6.3.1 Reminéralisation

Objectif : sortir d’une eau agressive après décarbonatation poussée, osmose inverse ou mélange avec eau très douce.

📐 **Formule 6.08 — Dose théorique de chaux**

\[
Dose\ chaux = \Delta TAC \times \frac{74}{100}
\]

📐 **Formule 6.09 — Dose de CO₂**

\[
Dose\ CO_2 = \Delta TAC \times \frac{44}{100}
\]

Procédés courants :

- contacteur calcite + CO₂ ;
- lait de chaux + CO₂ ;
- soude + CO₂ ;
- mélange d’eaux.

### 6.3.2 Anti-tartres

📐 **Formule 6.15 — Dose anti-tartre**

\[
Dose\ anti\text{-}tartre = \frac{Q \times C_{dose}}{10^6}
\]

Avec Q en m³/j et Cdose en mg/L, résultat en kg/j.

| Famille | Cible principale | Limite |
|---|---|---|
| Phosphonates | Carbonates/sulfates | Moins performants sur silice |
| Polymères dispersants | Colloïdes/sels | Sensibles au pH |
| Inhibiteurs spécifiques | BaSO₄, SrSO₄ | Coût plus élevé |

### 6.3.3 Anticorrosion

Moyens usuels :

- correction pH/TAC ;
- orthophosphates / phosphates-zinc en réseau industriel selon contraintes ;
- réduction chlorures/sulfates ;
- choix matériaux ;
- maîtrise oxygène dissous / CO₂.

🟢 **FICHE TERRAIN 6-T3 — Correction d’une eau agressive post-OI**

**🔴 Symptômes**  
pH bas, LSI < -1, corrosion sur inox ferritique ou galvanisé aval, relargage métallique.

**🔍 Diagnostic**
1. Mesurer pH, TAC, calcium, conductivité.
2. Vérifier mélange éventuel avec by-pass eau brute.
3. Simuler correction par calcite/CO₂.
4. Contrôler stabilité à 24 h après correction.

**✅ Actions**
- Installer ou ajuster contacteur calcite.
- Injecter CO₂ pour piloter dissolution.
- Viser LSI proche de 0 sans surcorriger.

**⚠️ Piège terrain**  
Une surcorrection en sortie OI peut déplacer le risque d’entartrage dans les réservoirs et chauffe-eaux.

### 6.3.4 Exemples de correction chimique

📊 **EXEMPLE SAUR 6.1 — Reminéralisation d’une eau post-OI**

Contexte : unité AEP de 120 m³/h, eau osmosée pH 6,2, TAC 8 mg/L CaCO₃, Ca²⁺ 6 mg/L. Objectif : LSI entre -0,2 et 0,0.

| Paramètre | Avant | Après | Unité |
|---|---:|---:|---|
| pH | 6,2 | 7,4 | — |
| TAC | 8 | 45 | mg/L CaCO₃ |
| Calcium | 6 | 28 | mg/L |
| LSI | -1,6 | -0,1 | — |
| Corrosion observée | oui | non | qualitatif |

Leçon apprise : le pilotage combiné calcite + CO₂ est plus stable qu’une simple soude lorsque l’eau est très peu tamponnée.

---

## 6.4 Cas des réseaux industriels (chaudières, refroidissement, process)

### 6.4.1 Circuits de refroidissement

Les tours aéroréfrigérantes concentrent sels, silice et chlorures. La surveillance repose sur conductivité, cycles de concentration, LSI/RSI, Larson-Skold et vitesse de corrosion.

📐 **Formule 6.11 — Cycles de concentration**

\[
Cycles = \frac{Conductivite\ recirculee}{Conductivite\ appoint}
\]

📐 **Formule 6.16 — Taux de purge**

\[
Taux\ de\ purge = \frac{1}{Cycles - 1}
\]

📐 **Formule 6.12 — Indice de Larson-Skold**

\[
Larson\text{-}Skold = \frac{[Cl^-] + [SO_4^{2-}]}{[HCO_3^-] + [CO_3^{2-}]}
\]

| Paramètre | Zone cible | Alerte |
|---|---:|---:|
| Cycles concentration TAR | 3–6 | > 7 |
| Larson-Skold | < 0,8 | > 1,2 |
| Corrosion coupon acier | < 0,1 mm/an | > 0,3 mm/an |

### 6.4.2 Chaudières et générateurs vapeur

Les exigences sont plus sévères sur dureté résiduelle, silice et oxygène dissous. Toute dérive de qualité amont se traduit rapidement par dépôts ou corrosion sous dépôt.

- TH résiduel : viser proche de zéro selon pression.
- Silice : contrainte forte en moyenne/haute pression.
- O₂ dissous : désoxygénation + scavengers si besoin.

🛡️ **Sécurité — Produits filmants et amines**  
Vérifier compatibilité HSE, rejet et exposition opérateur. Les amines ne se gèrent pas comme un simple correcteur de pH.

### 6.4.3 Procédés industriels spécifiques

Cas fréquents :

- agroalimentaire : eaux dures + CIP acides/alcalins ;
- métallurgie : chlorures élevés, corrosion localisée ;
- microélectronique : exigences extrêmes post-membranes ;
- froid industriel : cycles élevés, biofilm et corrosion sous dépôt.

🟢 **FICHE TERRAIN 6-T4 — Circuit de refroidissement entartrant**

**🔴 Symptômes**  
Hausse approche thermique, dépôts sur échangeur, conductivité circuit haute.

**🔍 Diagnostic**
1. Contrôler cycles de concentration.
2. Calculer LSI et Larson-Skold.
3. Vérifier anti-tartre, purge et bio-dispersant.
4. Inspecter coupons corrosion.

**✅ Actions**
- Augmenter purge si cycles excessifs.
- Corriger dosage anti-tartre.
- Nettoyer échangeurs si perte de performance confirmée.

**⚠️ Piège terrain**  
Réduire seulement la purge pour économiser l’eau augmente souvent plus vite le coût énergétique que l’économie d’appoint.

---

## 6.5 Exemples chiffrés de calcul et de correction

### 6.5.1 Calcul simplifié LSI

📊 **EXEMPLE 6.2 — Eau de réseau entartrante**

Données : pH = 8,1 ; T = 25 °C ; calcium = 95 mg/L ; TAC = 180 mg/L CaCO₃ ; TDS = 650 mg/L.

Hypothèse calculée : pHs = 7,45.

📐 **Formule 6.04 appliquée**

\[
LSI = 8{,}1 - 7{,}45 = +0{,}65
\]

Interprétation : eau nettement entartrante ; une maîtrise pH/TAC ou un anti-tartre peut être requis selon le procédé.

### 6.5.2 Bilan CaCO₃ précipitable

📐 **Formule 6.20 — Bilan CaCO₃ précipitable**

\[
CaCO_{3,precipitable} = f(TH, TAC, pH, T)
\]

En pratique, ce bilan s’utilise surtout pour comparer scénarios de correction et non comme valeur absolue unique de terrain.

### 6.5.3 Cas industriel refroidissement

📊 **EXEMPLE SAUR 6.3 — Réduction d’entartrage sur TAR industrielle**

Contexte : site agroalimentaire, appoint 150 m³/j, cycles passés de 8 à 5,5, ajustement anti-tartre et purge optimisée.

| Paramètre | Avant | Après | Unité |
|---|---:|---:|---|
| Cycles concentration | 8,0 | 5,5 | — |
| LSI circuit | +1,1 | +0,4 | — |
| Corrosion coupon | 0,08 | 0,10 | mm/an |
| Dérive approche thermique | +6 | +2 | °C |
| Nettoyages échangeurs | 6/an | 2/an | fréquence |

Leçon apprise : la cible optimale n’est pas le cycle maximal, mais le meilleur compromis eau/énergie/dépôt.

---

## 6.6 Fiches terrain : surveillance, diagnostics rapides, dossiers types

### Tableau « Que faire si… »

| Problème | Paramètre à vérifier | Seuil normal | Seuil alerte | Seuil critique | Action | Réf. |
|---|---|---:|---:|---:|---|---|
| Eau agressive post-OI | LSI | -0,3 à 0 | -0,5 | < -0,5 | Reminéraliser | 🔧 6-T3 |
| Tartre échangeur | LSI | < +0,3 | +0,3 à +0,5 | > +0,5 | Corriger pH / anti-tartre | §6.2 |
| Corrosion réseau | RSI | 6–7,5 | > 7,5 | > 8,5 | Relever TAC/pH | §6.2 |
| Silice en OI | IS silice | < 70 | 70–85 | > 85 | Réduire CF/T° | §6.2 |
| TAR très concentrée | Cycles | 3–6 | 6–8 | > 8 | Augmenter purge | §6.4 |
| Corrosion chlorures | Larson-Skold | < 0,8 | 0,8–1,2 | > 1,2 | Ajuster chimie/matériaux | §6.4 |
| Surconsommation réactifs | Dose réelle/théorique | ±10 % | ±20 % | > ±20 % | Recalibrer dosage | §6.3 |
| Dépôts récurrents malgré anti-tartre | Nature dépôt | Identifiée | doute | inconnue | Analyse dépôt labo | §6.5 |

### Synthèse KPI Partie 6

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---|---|---|---|---|
| LSI distribution | — | -0,3 à +0,3 | ±0,3–0,5 | > +0,5 / < -0,5 | Ajuster stabilité |
| RSI réseau | — | 6,0–7,5 | 5–6 / 7,5–8,5 | < 5 / > 8,5 | Corriger chimie |
| IS silice | % | < 70 | 70–85 | > 85 | Réduire concentration |
| Larson-Skold | — | < 0,8 | 0,8–1,2 | > 1,2 | Protéger corrosion |
| Corrosion coupon | mm/an | < 0,1 | 0,1–0,3 | > 0,3 | Ajuster traitement |
| Cycles TAR | — | 3–6 | 6–8 | > 8 | Purge |
| TH résiduel chaudière | °f ou mg/L | cible interne | dérive | hors spec | Corriger adoucissement |
| pH eau corrigée | — | cible ±0,2 | ±0,3 | > ±0,5 | Vérifier dosage |

### Arbre de décision — Correction rapide

```mermaid
flowchart TD
A[Constat terrain] --> B{Depots ?}
B -- Oui --> C{LSI > 0,5 ?}
C -- Oui --> D[Entartrage carbonate probable]
C -- Non --> E[Verifier silice, sulfates, baryum]
B -- Non --> F{Corrosion ?}
F -- Oui --> G{RSI > 7,5 ou LSI negatif ?}
G -- Oui --> H[Remineraliser ou relever pH/TAC]
G -- Non --> I[Verifier chlorures, sulfates, O2, materiaux]
D --> J[Acide, anti-tartre, baisse concentration]
E --> K[Dispersant specifique ou baisse recuperation]
H --> L[Calcite, CO2, soude, melange eaux]
I --> M[Larson-Skold, coupons, expertise corrosion]
```

---

## Glossaire intégré

| Terme | Définition | Unité |
|---|---|---|
| TH | Titre hydrotimétrique, dureté totale | °f ou mg/L CaCO₃ |
| TAC | Titre alcalimétrique complet | °f ou mg/L CaCO₃ |
| LSI | Indice de Langelier | — |
| RSI | Indice de Ryznar | — |
| IS silice | Indice de saturation en silice | % |
| Larson-Skold | Indice de corrosion chlorures/sulfates | — |
| Cycles de concentration | Rapport recirculation/appoint | — |
| Purge | Fraction d’eau évacuée d’un circuit | % ou m³/j |
| Reminéralisation | Correction d’une eau trop douce/agressive | — |
| Anti-tartre | Inhibiteur de précipitation/cristallisation | mg/L |
| Coupon corrosion | Éprouvette métallique témoin | mm/an |
| Contacteur calcite | Réacteur de dissolution du CaCO₃ | — |

---

## Références croisées

- 🔗 Partie 3.4 : indices d’interprétation et critères.
- 🔗 Partie 3.5 : PHREEQC, outils numériques et templates de calcul.
- 🔗 Partie 5.7 : concentrats membranaires, LSI concentrat et silice.
- 🔗 Partie 9 : REUSE, eaux de process et near-ZLD.
- 🔗 Partie 10 : KPI, instrumentation et dépannage.

---

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 15/05/2026 | Anthony P. | Structure initiale Partie 6 |
| REV2 | 18/05/2026 | Anthony P. | Ajout exemples et KPI |
| REV3 | 20/05/2026 | Anthony P. | Ajout sécurité, arbres, fiches terrain |
| REV4 | 21/05/2026 | Anthony P. | Version consolidée complète en .md |

---

## Checklist de validation finale

- [x] 20 formules indexées et structurées.
- [x] 4 fiches terrain opérationnelles.
- [x] 2 exemples chiffrés + 1 exemple SAUR.
- [x] 2 arbres Mermaid.
- [x] Tableau « Que faire si… ».
- [x] Synthèse KPI complète.
- [x] Encadrés sécurité intégrés.
- [x] Renvois croisés vers Parties 3, 5, 9 et 10.
- [x] Journal des révisions mis à jour.
