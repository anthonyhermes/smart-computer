# Partie 6 — Dossier corrosion, entartrage et stabilisation — REV6 finale

Version finale consolidée, prête à publication.

## Résumé exécutif

La stabilisation d’une eau vise à maintenir un compromis robuste entre corrosion, entartrage, qualité sanitaire, hydraulique et maintenabilité d’exploitation. La lecture opérationnelle doit toujours croiser le pH, le TAC, le calcium, la température, les TDS, les chlorures, les sulfates, les matériaux en place et les observations de terrain.

La présente REV6 finale consolide la structure des versions REV5/REV6, les outils terrain et arbres de décision de REV3, les compléments de formules de REV4 et le socle réglementaire AEP de REV2_AEP. Elle est conçue pour un usage direct par les équipes d’exploitation, de maintenance, d’ingénierie process et d’assistance technique.

## Sommaire

- 6.1 Physico-chimie de la carbonatation
- 6.2 Indices de Langelier, Ryznar et interprétation pratique
- 6.3 Stratégies de correction
- 6.4 Cas des réseaux industriels et sanitaires
- 6.5 Exemples chiffrés de calcul et de correction
- 6.6 Fiches terrain consolidées
- 6.7 Protocoles terrain
- 6.8 Outils numériques recommandés
- 6.9 Bonnes pratiques opérationnelles
- Annexe A — Réglementation et normes
- Annexe B — Sécurité HSE
- Glossaire
- Index des formules
- Journal des révisions

## Légende des niveaux de lecture

| Icône | Signification |
|---|---|
| 📐 | Formule validée |
| ⚠️ | Piège à éviter |
| 🔧 | Action de réglage / exploitation |
| 📊 | Exemple chiffré |
| 🟢 | Fiche terrain |
| 🌳 | Arbre de décision |
| ⭐ | Point clé à retenir |
| 🛡️ | Sécurité HSE |
| 📜 | Référence réglementaire / normative |
| 🔗 | Renvoi croisé |

## 6.1 Physico-chimie de la carbonatation

La stabilisation d’une eau commence par la lecture de son équilibre calco-carbonique, c’est-à-dire l’ensemble des interactions entre le CO₂ dissous, l’acide carbonique, les bicarbonates, les carbonates et le carbonate de calcium solide. Cet équilibre gouverne la dissolution ou la précipitation du calcaire, mais aussi une partie du pouvoir tampon de l’eau.

### 6.1.1 Paramètres clés

| Paramètre | Rôle opérationnel | Unité usuelle |
|---|---|---|
| pH | Intensité acidité/basicité, pilote la solubilité des métaux et du CaCO₃ | - |
| TAC / alcalinité | Capacité tampon, résistance aux variations de pH | mg/L CaCO₃ ou mmol/L |
| TH / dureté | Disponibilité en Ca et Mg pour la stabilité ou la précipitation | mg/L CaCO₃ ou °f |
| Température | Modifie les équilibres, la solubilité et les cinétiques | °C |
| TDS / conductivité | Traduit la minéralisation et influence le calcul du pHs | mg/L ou µS/cm |
| CO₂ libre | Favorise la dissolution du CaCO₃ et l’agressivité | mg/L |
| Chlorures / sulfates | Anions agressifs pour certains matériaux | mg/L |
| O₂ dissous / ORP | Influence les mécanismes électrochimiques de corrosion | mg/L / mV |
| Temps de séjour | Peut dégrader l’équilibre entre usine et extrémité réseau | h |

### 6.1.2 Conversions et relations utiles

📐 **Formule 6.1 — Conversion dureté française**  
1 °f = 10 mg/L en CaCO₃.

📐 **Formule 6.2 — Conversion du TAC**  
TAC (mmol/L) = TAC (mg/L CaCO₃) / 50.

📐 **Formule 6.3 — Dureté calcique équivalente**  
Dureté calcique (mg/L CaCO₃) = Ca²⁺ (mg/L) × 2,497.

⚠️ Toujours conserver la même unité du début à la fin d’un calcul pour éviter une dérive d’interprétation du LSI ou du besoin de correction.

### 6.1.3 Réactions utiles

La reminéralisation classique par chaux et CO₂ repose sur la remise à l’équilibre du système carbonaté afin de former une eau stable et non agressive. Le rôle du CO₂ est central, car il permet à la fois d’acidifier, de solubiliser la calcite dans certains contextes et de piloter la recarbonatation.

📐 **Formule 6.4 — Réaction simplifiée de dissolution de la calcite**  
CaCO₃ + CO₂ + H₂O → Ca²⁺ + 2 HCO₃⁻.

⭐ **Point clé**  
Une eau équilibrée vis-à-vis du CaCO₃ n’est pas automatiquement non corrosive. Les chlorures, les sulfates, l’oxygène dissous, la température, l’hydraulique et les matériaux peuvent maintenir un risque élevé malgré un LSI proche de la cible.

### 6.1.4 Lecture terrain rapide

| Situation observée | Lecture probable | Action de premier niveau |
|---|---|---|
| pH < 6,5 et TAC faible | Eau agressive, peu tamponnée | Vérifier neutralisation, reminéralisation, CO₂, mélange |
| pH 7,0–8,2 avec TAC modéré et Ca présent | Zone souvent stabilisable | Contrôler LSI/RSI, matériaux, dérive réseau |
| pH > 8,5 avec Ca et TAC élevés | Risque d’entartrage | Vérifier saturation, température, consigne, purge |
| Conductivité, chlorures et sulfates élevés | Corrosion possible malgré LSI correct | Examiner matériaux, inhibiteurs, stagnation |
| CO₂ libre > 10 mg/L sur ouvrage béton | Risque d’agressivité vis-à-vis du béton | Contrôler pH, TAC, recarbonatation et matériaux |

⚠️ **Piège terrain**  
Un pH conforme ne garantit pas la stabilité réelle si le TAC, le calcium ou le CO₂ libre restent défavorables.

## 6.2 Indices de Langelier, Ryznar et interprétation pratique

Le LSI et le RSI décrivent une tendance de l’eau à dissoudre ou précipiter le carbonate de calcium. Ils ne remplacent jamais un diagnostic terrain complet, surtout en présence de chlorures, sulfates, silice, orthophosphates, salinité élevée, température variable ou matériaux sensibles.

### 6.2.1 Indice de Langelier (LSI)

📐 **Formule 6.5 — Indice de Langelier**  
LSI = pH − pHs.

📐 **Formule 6.6 — Recalcul du pHs**  
pHs = pH − LSI.

⭐ **Point clé**  
Le pHs doit être corrigé pour la force ionique lorsque les TDS deviennent élevés. En pratique terrain, une approximation simple peut être utilisée lorsque l’on souhaite hiérarchiser rapidement une dérive.

📐 **Formule 6.7 — Approximation terrain de correction du pHs**  
pHs corrigé ≈ pHs + 0,1 × log(TDS).

Pour les réseaux AEP mixtes, la zone cible générale retenue dans cette REV6 finale est **LSI de -0,3 à +0,2**. Cette zone constitue un compromis opérationnel entre les contraintes cuivre, acier/fonte et béton.

| Valeur LSI | Lecture terrain | Risque dominant | Action |
|---|---|---|---|
| < -0,5 | Très agressive | Corrosion généralisée | Reminéralisation urgente |
| -0,5 à -0,3 | Alerte corrosion | Risque modéré à élevé | Relever pH / TAC / calcium |
| -0,3 à +0,2 | Zone cible AEP générale | Compromis acceptable | Maintenir réglages |
| +0,2 à +0,5 | Alerte entartrage | Dépôts modérés | Réduire sursaturation |
| > +0,5 | Très entartrante | Dépôts importants | Corriger pH / TAC / T |

#### 6.2.1.1 Seuils LSI par matériau (AEP)

| Matériau | LSI recommandé | pH recommandé | Autres paramètres de vigilance |
|---|---|---|---|
| Cuivre | -0,1 à +0,1 | 7,0–9,0 | Éviter eau douce agressive et oxydants mal maîtrisés |
| Acier / fonte | -0,2 à +0,2 | 7,0–8,5 | Éviter LSI franchement négatif |
| Plomb / alliages anciens | Viser proche de l’équilibre | > 7,5 si possible selon contexte | Vigilance renforcée sur chlorures et historique réseau |
| Béton / ciment | ≥ -0,3 | > 6,5 | CO₂ libre < 10 mg/L, vigilance sulfates |

⚠️ **Piège terrain**  
Un LSI calculé à 20 °C peut sous-estimer le risque réel dans un échangeur, une boucle ECS ou un point chaud à 50–60 °C. Recalculer systématiquement au point sensible.

### 6.2.2 Indice de Ryznar (RSI)

📐 **Formule 6.8 — Indice de Ryznar**  
RSI = 2 × pHs − pH.

| Valeur RSI | Interprétation |
|---|---|
| < 5,5 | Très entartrant |
| 5,5–6,5 | Tendance au dépôt |
| 6,5–7,5 | Zone de stabilité |
| > 7,5 | Tendance corrosive |

### 6.2.3 Silice et saturation spécifique

La silice devient limitante dans les tours de refroidissement, certains concentrats membranaires et des circuits industriels concentrés. Une valeur inférieure à 100 mg/L SiO₂ en eau recirculée constitue en général une zone de confort. Entre 100 et 150 mg/L SiO₂, la vigilance est renforcée. Au-delà de 150 mg/L SiO₂, le risque est considéré comme critique en lecture prudente de terrain.

📐 **Formule 6.9 — Cycles maximum selon la silice**  
Cycles max = Solubilité silice retenue / Silice eau d’appoint.

⭐ **Point clé**  
La valeur 150 mg/L SiO₂ ne doit pas être lue comme une cible normale, mais comme une **limite haute prudente** de recirculation sous surveillance renforcée.

### 6.2.4 Indice Larson-Skold

L’indice Larson-Skold complète utilement l’analyse de corrosion lorsque les chlorures et sulfates deviennent prépondérants par rapport à l’alcalinité carbonatée. Il est particulièrement utile dans les circuits industriels, les eaux chlorurées et les situations de corrosion localisée mal expliquées par le seul LSI.

📐 **Formule 6.10 — Larson-Skold**  
Larson-Skold = ([Cl⁻] + [SO₄²⁻]) / ([HCO₃⁻] + [CO₃²⁻]) en meq/L.

| Larson-Skold | Lecture | Action |
|---|---|---|
| < 0,8 | Risque faible | Surveillance |
| 0,8–1,2 | Risque modéré | Contrôler matériaux et chimie |
| > 1,2 | Risque élevé | Ajuster chimie, matériaux, stratégie anticorrosion |

### 6.2.5 KPI de stabilité recommandés

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---|---|---|---|---|
| pH distribution | - | 7,0–8,2 | 6,8–7,0 ou 8,2–8,5 | < 6,8 ou > 8,5 | Ajuster neutralisation / reminéralisation |
| LSI AEP général | - | -0,3 à +0,2 | -0,5 à -0,3 ou +0,2 à +0,5 | < -0,5 ou > +0,5 | Corriger pH / TAC / Ca |
| LSI cuivre | - | -0,1 à +0,1 | -0,3 à -0,1 ou +0,1 à +0,3 | < -0,3 ou > +0,3 | Vigilance corrosion / dépôt |
| LSI acier/fonte | - | -0,2 à +0,2 | -0,5 à -0,2 ou +0,2 à +0,5 | < -0,5 ou > +0,5 | Ajuster stabilité réseau |
| RSI | - | 6,5–7,5 | 5,5–6,5 | < 5,5 ou > 7,5 | Vérifier stabilité et dépôts |
| TAC | mg/L CaCO₃ | 40–120 | 25–40 ou 120–180 | < 25 ou > 180 | Revoir capacité tampon |
| Calcium | mg/L | 20–80 | 10–20 ou 80–120 | < 10 ou > 120 | Revoir reminéralisation |
| Silice recirculée | mg/L SiO₂ | < 100 | 100–150 | > 150 | Réduire cycles / ajuster purge |
| Chlorures | mg/L | < 100 | 100–250 | > 250 | Vérifier corrosion / matériaux |

### 6.2.6 Arbres de décision consolidés

🌳 **Arbre 6-A — Lecture rapide stabilité**

```mermaid
flowchart TD
A[Mesurer pH TAC Ca TDS T°] --> B[Calculer LSI et RSI]
B --> C{LSI < -0.3 ?}
C -->|Oui| D[Eau agressive]
D --> E[Vérifier faible TAC CO2 chlorures sulfates]
E --> F[Reminéraliser ou relever pH TAC]
C -->|Non| G{LSI > +0.2 ?}
G -->|Oui| H[Risque entartrage]
H --> I[Vérifier Ca TAC T cycles]
I --> J[Réduire sursaturation]
G -->|Non| K[Zone stable]
K --> L[Confirmer avec RSI et retour terrain]
```

🌳 **Arbre 6-B — Choix de stratégie corrective**

```mermaid
flowchart TD
A[Problème observé] --> B{Dominante corrosion ?}
B -->|Oui| C{Eau peu minéralisée ?}
C -->|Oui| D[Reminéralisation ou neutralisation]
C -->|Non| E[Analyser matériaux O2 vitesses]
E --> F[Inhibiteur ou protection cathodique]
B -->|Non| G{Dominante tartre ?}
G -->|Oui| H[Réduire sursaturation purges anti-tartre]
G -->|Non| I[Diagnostic mixte]
I --> J[Inspection ciblée coupons recalcul indices]
```

🌳 **Arbre 6-C — Stabilisation AEP**

```mermaid
flowchart TD
A[Eau sortie usine] --> B{LSI < -0.2 ?}
B -->|Oui| C{Ca ou TAC faibles ?}
C -->|Oui| D[Reminéralisation calcite chaux bicarbonate]
C -->|Non| E[Ajuster pH rechercher cause corrosion]
B -->|Non| F{LSI > +0.3 ?}
F -->|Oui| G[Réduire sursaturation ajuster pH et TAC]
F -->|Non| H{Pb Cu Ni en dérive ?}
H -->|Oui| I[Diagnostic corrosion complet inhibiteur si pertinent]
H -->|Non| J[Maintenir consignes et suivi réseau]
```

🌳 **Arbre 6-D — Boucle ECS / réseau chaud**

```mermaid
flowchart TD
A[Baisse retour ECS ou fuites] --> B{Dépôts visibles ?}
B -->|Oui| C[Contrôler T départ retour et dureté]
C --> D{LSI positif à T réelle ?}
D -->|Oui| E[Entartrage probable]
D -->|Non| F[Déposer et analyser dépôts]
B -->|Non| G[Rechercher corrosion localisée]
G --> H{Matériaux hétérogènes ?}
H -->|Oui| I[Couple galvanique probable]
H -->|Non| J[Revoir hydraulique et stagnation]
```

🌳 **Arbre 6-E — Corrosion + dépôts mixtes**

```mermaid
flowchart TD
A[Corrosion et dépôts simultanés] --> B[Mesurer pH TAC Ca T O2 Conductivité]
B --> C{LSI > 0 ?}
C -->|Oui| D[Tartre principal possible]
C -->|Non| E[Corrosion dominante possible]
D --> F[Inspecter sous dépôts]
E --> G[Poser coupons et inspecter zones mortes]
F --> H[Corriger sursaturation puis contrôler corrosion résiduelle]
G --> I[Corriger eau puis hydraulique et matériaux]
```

## 6.3 Stratégies de correction

Les leviers principaux de stabilisation sont l’ajustement du pH, de l’alcalinité, de la dureté calcique, le dégazage du CO₂, la reminéralisation sur calcite ou à la chaux et, lorsque nécessaire, l’emploi d’inhibiteurs adaptés. En exploitation, l’objectif n’est pas un zéro théorique absolu, mais une couche protectrice fine, adhérente et peu soluble, sans sur-précipitation pénalisante pour l’hydraulique ou les échangeurs.

### 6.3.1 Neutralisation et reminéralisation

| Méthode | Effet recherché | Cas d’usage | Avantage | Limite |
|---|---|---|---|---|
| Aération / dégazage | Éliminer une partie du CO₂, relever le pH | Eaux acides à CO₂ libre | Sans réactif | Efficacité limitée selon l’eau |
| Soude (NaOH) | Relever le pH et l’alcalinité équivalente | Ajustement fin | Réglage précis | Risque de surdosage |
| Chaux (Ca(OH)₂) | Relever pH, alcalinité et calcium | Correction économique | Bon rendement alcalin | Manipulation plus contraignante |
| Carbonate / bicarbonate | Renforcer le pouvoir tampon | Stabilisation douce | Souple | Peut augmenter TDS |
| Filtre calcite | Dissolution CaCO₃ → hausse Ca²⁺, HCO₃⁻ et pH | Eaux douces, eaux dessalées | Reminéralisation douce | Dépend du CO₂ et du temps de contact |

📐 **Formule 6.11 — Besoin alcalin simplifié corrigé**  
Dose réactif (mg/L) = (Alcalinité cible − alcalinité initiale) × facteur d’apport.

| Réactif | Facteur d’apport simplifié | Commentaire |
|---|---|---|
| Soude | 0,80 | Ajustement fin d’alcalinité équivalente |
| Chaux | 0,74 | Correction économique avec apport calcique |
| CO₂ | 0,44 | Recarbonatation et pilotage calcite |
| Carbonate de sodium | 1,06 | Renforcement alcalin/tampon |
| Bicarbonate de sodium | 1,67 | Correction douce du tampon |

📊 **Exemple — Besoin alcalin**  
Si l’objectif est de passer de 30 à 70 mg/L CaCO₃, l’écart à corriger est de 40 mg/L. Avec la chaux, la dose simplifiée vaut 40 × 0,74 = 29,6 mg/L.

⭐ **Point clé**  
Corriger seulement le pH sans relever réellement l’alcalinité déplace souvent le problème au lieu de stabiliser durablement l’eau.

### 6.3.2 Anti-tartres

Dans les circuits industriels, l’entartrage peut provenir d’autres sels que le carbonate de calcium, notamment la silice, le sulfate de calcium ou certains phosphates. Le conditionnement chimique et les anti-tartres sont alors utilisés pour limiter la précipitation ou l’adhérence des cristaux lorsque les contraintes d’usage le permettent.

| Famille | Cible | Limite principale |
|---|---|---|
| Phosphonates | Carbonates, sulfates | Peu efficaces sur la silice |
| Polymères dispersants | Colloïdes, sels, microcristaux | Sensibles au pH et au contexte chimique |
| Inhibiteurs spécifiques | BaSO₄, SrSO₄, cas particuliers | Coût élevé |

📐 **Formule 6.12 — Dose d’anti-tartre**  
Dose (kg/j) = Q (m³/j) × C_dose (mg/L) / 10⁶.

### 6.3.3 Anticorrosion

Lorsque la seule stabilisation calcocarbonique n’est pas suffisante, la protection peut être complétée par des traitements filmogènes, des inhibiteurs, des revêtements ou des protections électrochimiques. En réseau AEP, l’orthophosphate peut être utilisé dans certaines stratégies de maîtrise du relargage des métaux, en complément d’une eau déjà rapprochée de l’équilibre.

| Méthode | Cible | Limite / vigilance |
|---|---|---|
| Orthophosphate | Pb, Cu, réseaux sensibles | Ciblé 1–3 mg/L PO₄, max 5 mg/L PO₄ |
| Polyphosphate | Séquestration Fe/Mn plutôt qu’inhibition principale | À ne pas confondre avec orthophosphate filmogène |
| Protection cathodique | Acier, fonte | Coût et maintenance |
| Revêtements | Tous matériaux selon contexte | Maintenance et compatibilité |

### 6.3.4 Tableau de choix opérationnel

| Situation | Correction privilégiée | Alternative | Renvoi croisé |
|---|---|---|---|
| Eau agressive post-OI | Reminéralisation chaux + CO₂ | Filtre neutralisant | 🔗 Partie 5.7 |
| Réseau fonte avec eaux rouges | Correction calcocarbonique et contrôle corrosion | Réhabilitation / revêtement | 🔗 Partie 2.5 |
| Circuit refroidissement entartrant | Réduction sursaturation + anti-tartre + purge | Adoucissement appoint | 🔗 Partie 13.1 |
| Corrosion localisée persistante | Analyse matériaux + coupons + inhibiteur ciblé | Protection cathodique | 🔗 Partie 10.5 |
| Eau chaude sanitaire agressive | Ajustement chimie + hydraulique + matériaux | Séparation matériaux / reprise partielle | 🔗 Partie 10.6 |

🛡️ **Sécurité 6-S1 — Manipulation des réactifs**  
La soude, la chaux, les acides minéraux, le CO₂ et les solutions phosphatées exigent EPI, bac de rétention, séparation des incompatibilités et procédure validée de dilution ou d’injection. En local confiné, le CO₂ impose ventilation et détection adaptées.

## 6.4 Cas des réseaux industriels et sanitaires

Les réseaux industriels cumulent souvent des contraintes plus fortes que l’eau potable : températures variables, concentration par évaporation, cycles élevés, vitesse locale défavorable, présence de silice, phosphates, sulfates, chlorures et additifs de traitement. La lecture du seul LSI y est insuffisante.

### 6.4.1 Circuits chauds, chaudières et ECS

L’augmentation de température réduit la solubilité du CaCO₃ et accélère la précipitation si l’eau est déjà proche de la saturation. En ECS, la corrosion est souvent multifactorielle, combinant qualité d’eau, température, stagnation, couples galvaniques et déséquilibre hydraulique.

⭐ **Point clé**  
Toujours recalculer les indices à la température réelle du point sensible. Une lecture à 20 °C peut être trompeuse pour une boucle ECS ou un échangeur.

⚠️ **Piège terrain**  
Sur ouvrage béton ou ciment, un CO₂ libre supérieur à 10 mg/L doit déclencher une vigilance renforcée, même si le pH instantané semble acceptable.

| Système | Risque principal | Paramètres dominants |
|---|---|---|
| Boucle ECS | Corrosion + dépôt + risque sanitaire | Température, stagnation, matériaux, LSI à T réelle |
| Chaudière / eau chaude | Dépôts et corrosion sous dépôt | Dureté résiduelle, désaération, température |
| Échangeur chaud | Perte d’échange thermique | Sursaturation locale, vitesse, purge, T |

### 6.4.2 Tours de refroidissement

Les tours aéroréfrigérantes sont sensibles à la concentration des sels, à la silice et au produit calcium × sulfate. Les cycles de concentration y sont un paramètre de pilotage majeur.

📐 **Formule 6.13 — Cycles de concentration**  
Cycles = Conductivité recirculée / Conductivité appoint.

📐 **Formule 6.14 — Critère simplifié sulfate de calcium**  
Ca × SO₄ < 500 000, avec concentrations recirculées exprimées en ppm.

📐 **Formule 6.15 — Taux de purge**  
Taux de purge = 1 / (Cycles − 1).

⭐ **Point clé**  
La cible optimale n’est pas le cycle maximal, mais le meilleur compromis entre économie d’eau, stabilité chimique, énergie et fréquence de nettoyage.

| Paramètre | Normal | Alerte | Critique |
|---|---|---|---|
| Cycles de concentration | 2,5–5 | 5–7 | > 7 |
| Silice recirculée | < 100 mg/L | 100–150 mg/L | > 150 mg/L |
| Produit Ca × SO₄ | < 400 000 | 400–500 k | > 500 k |

### 6.4.3 Réseaux process, membranes et concentrats

Les concentrats de NF/OI cumulent souvent hausse de calcium, alcalinité, sulfates et silice, de sorte qu’une eau d’alimentation acceptable peut devenir fortement entartrante dans le concentrat. Le recalcul des indices et des critères doit donc se faire sur le point sensible réel, et non sur la seule eau d’appoint ou le perméat.

### 6.4.4 Suivi par coupons et inspection ciblée

Le suivi par coupons reste un outil robuste lorsque les indices n’expliquent plus les dégradations observées. Il permet de quantifier une vitesse de corrosion représentative du site si le coupon est placé dans une zone hydraulique pertinente et si le nettoyage avant pesée est standardisé.

📐 **Formule 6.16 — Vitesse de corrosion par coupon**  
Vcorr = K × m / (A × t × ρ).

## 6.5 Exemples chiffrés de calcul et de correction

### 6.5.1 Exemple A — Eau agressive en réseau AEP

Données : pH 6,7 ; alcalinité 45 mg/L CaCO₃ ; dureté calcique 35 mg/L CaCO₃ ; TDS 180 mg/L ; température 15 °C ; LSI calculé = -0,8. Lecture : eau agressive, peu tamponnée, susceptible d’attaquer les matériaux et de dissoudre les couches carbonatées protectrices.

### 6.5.2 Exemple B — Eau entartrante en production ECS

Données : pH 8,4 ; TAC 180 mg/L CaCO₃ ; calcium 90 mg/L CaCO₃ ; température 55 °C ; LSI 0,9. Lecture : risque élevé de précipitation carbonatée sur échangeur et ballons.

### 6.5.3 Exemple C — Tour de refroidissement, silice limitante

Données : silice appoint 35 mg/L SiO₂ ; solubilité retenue à pH d’exploitation 150 mg/L SiO₂. Calcul : cycles max ≈ 150 / 35 = 4,3.

### 6.5.4 Exemple D — Produit Ca × SO₄ en circuit ouvert

Données recirculées : calcium 700 ppm ; sulfates 600 ppm. Le produit vaut 420 000, soit une zone d’alerte proche de la limite empirique 500 000.

### 6.5.5 Exemple E — Rendement de correction d’une dérive

📐 **Formule 6.17 — Rendement de correction**  
Rendement = (C_in − C_out) / C_in × 100.

Si une dérive initiale de 1,0 unité est ramenée à 0,3 unité après correction, le rendement simplifié vaut 70 %.

### 6.5.6 Exemple SAUR — Boucle ECS d’ERP

Contexte : retours ECS trop froids, dépôts calcaires et microfuites répétées sur organes terminaux. Diagnostic : combinaison entre entartrage, stagnation locale et hétérogénéité hydraulique.

### 6.5.7 Exemple SAUR — Eau industrielle chlorurée sur skid inox

Contexte : corrosion localisée sur ligne inox malgré un LSI proche de l’équilibre. Diagnostic : chlorures élevés, zones mortes et échauffement local.

## 6.6 Fiches terrain consolidées

### 🟢 FICHE 6-T1 — Lecture rapide TH / TAC / CO₂

- Symptômes : pH instable, eaux rouges, dépôts blancs sur vannes, consommation anormale de chlore résiduel.
- Diagnostic : mesurer pH, TH, TAC, température et conductivité ; vérifier si l’eau sort d’un procédé de décarbonatation, d’osmose inverse ou de reminéralisation ; calculer LSI et RSI avant et après correction.
- Actions : ajuster la dose de chaux/CO₂ ou de neutralisant, vérifier la cohérence analytique et le mélange.

### 🟢 FICHE 6-T2 — Interprétation LSI / RSI

- Symptômes : dépôts blancs, baisse de débit, vannes dures, corrosion interne, coloration.
- Diagnostic : mesurer pH, TAC, calcium, température et TDS ; calculer pHs puis LSI/RSI ; comparer aux observations réelles ; vérifier matériaux homogènes ou couples galvaniques.
- Actions : si LSI très négatif, reminéraliser ou corriger pH ; si LSI très positif, réduire la sursaturation ; si résultats contradictoires, lancer coupons ou inspection ciblée.

### 🟢 FICHE 6-T3 — Choix de stratégie corrective

- Symptômes : fuites, coloration, dépôts, plaintes usagers, surconsommation énergétique.
- Diagnostic : identifier la dominante corrosion / entartrage / alternance ; vérifier matériaux ; calculer LSI/RSI et analyser le CO₂ libre ; relever température, vitesses et stagnations.
- Action : hiérarchiser d’abord la chimie de l’eau, puis les protections physiques, puis les solutions spécifiques matériaux.

### 🟢 FICHE 6-T4 — Suivi par coupons de corrosion

- Symptômes : fuites récurrentes, perte d’épaisseur, corrosion localisée non expliquée par les seuls indices.
- Diagnostic : installer un porte-coupons en zone représentative, mesurer les paramètres pendant l’exposition, peser avant/après nettoyage normalisé.
- Action : utiliser les résultats pour ajuster chimie, programme inhibiteur ou matériaux.

### 🟢 FICHE 6-T5 — Contrôle circuit chaud / refroidissement

- Symptômes : hausse des pertes de charge, dérive énergétique, dégradation locale d’échangeur.
- Diagnostic : comparer températures aller/retour, contrôler purges et cycles, recalculer LSI/RSI à la température réelle, inspecter les points chauds.
- Action : renforcer les purges, ajuster le conditionnement chimique, programmer détartrage ou inspection.

### 🟢 FICHE 6-T6 — Eau agressive en sortie usine AEP

- Symptômes : LSI négatif, TAC faible, corrosion ou plaintes au réseau.
- Diagnostic : vérifier pH, TAC, calcium, TDS, température et cohérence du pHs utilisé.
- Action : renforcer reminéralisation, corriger hydraulique du filtre calcite, confirmer au réseau.

### 🟢 FICHE 6-T7 — Filtre calcite inefficace

- Symptômes : faible gain en calcium/TAC, turbidité aval, perte de charge croissante.
- Diagnostic : vérifier temps de contact, lavage, état du média et disponibilité en CO₂.
- Action : recharger le média, corriger le débit, revoir lavage et recarbonatation.

### 🟢 FICHE 6-T8 — Corrosion cuivre / goût métallique

- Symptômes : plaintes, Cu/Fe au robinet, coloration, goût métallique.
- Diagnostic : vérifier stagnation, LSI, chlore, chlorures et historique matériaux.
- Action : stabiliser l’eau, limiter les dérives oxydantes, affiner la stratégie de maîtrise de la corrosion.

### 🟢 FICHE 6-T9 — Surentartrage chez abonnés

- Symptômes : dépôts blancs, baisse de débit, encrassement d’organes terminaux.
- Diagnostic : vérifier LSI, RSI, calcium, TAC et température.
- Action : réduire la sursaturation et confirmer en points hauts et bas du réseau.

### 🟢 FICHE 6-T10 — Changement de ressource ou de traitement

- Symptômes : dérive métaux, goût, couleur, dépôts après modification usine.
- Diagnostic : comparer avant/après sur pH, LSI, Fe, Cu, Pb, chlorures, sulfates, conductivité et chlore.
- Action : mettre en place un suivi renforcé sur plusieurs semaines et ajuster progressivement.

## 6.7 Protocoles terrain

### Protocole 6-P1 — Suivi par coupons de corrosion

1. Choisir un matériau représentatif du réseau.
2. Positionner le coupon dans une zone hydraulique représentative.
3. Relever date, débit, température, pH, conductivité, chlore ou oxygène.
4. Déposer après la durée définie, nettoyer selon le protocole site, peser.
5. Calculer la vitesse de corrosion et comparer au seuil interne d’acceptation.
6. Corréler aux résultats LSI/RSI et aux observations visuelles.

### Protocole 6-P2 — Contrôle de dérive calcocarbonique réseau

1. Prélever en sortie usine, réservoir et extrémité réseau.
2. Mesurer pH, TAC, TH, température et conductivité.
3. Calculer LSI et RSI à chaque point.
4. Rechercher un effet temps de séjour, dégazage ou rééquilibrage.
5. Ajuster la correction usine puis recontrôler sous 24 à 72 h.

### Protocole 6-P3 — Mesure simplifiée du CO₂ libre

1. Prélever sans agitation excessive.
2. Mesurer le pH immédiatement.
3. Réaliser le dosage interne du site sans délai prolongé.
4. Comparer aux points amont et aval de correction.
5. Interpréter avec le TAC et la température.
6. Vérifier la cohérence avec la dérive LSI observée.

### Protocole 6-P4 — Inspection des dépôts sur organe ou échangeur

1. Identifier la zone de dépôt dominante.
2. Photographier, décrire couleur, dureté, adhérence et localisation.
3. Comparer aux conditions hydrauliques et thermiques.
4. Rechercher si le dépôt est carbonaté, mixte, ferrique ou siliceux.
5. Ajuster ensuite la stratégie : purge, acidification, anti-tartre, inspection corrosion sous dépôt.

### Protocole 6-P5 — Contrôle rapide boucle ECS

1. Relever température départ, retour et points terminaux.
2. Identifier les zones de stagnation et bras morts.
3. Vérifier matériaux et remplacements partiels récents.
4. Contrôler pH, TAC, dureté et état des dépôts.
5. Décider rééquilibrage hydraulique, détartrage, correction chimique ou reprise partielle réseau.

### Protocole 6-P6 — Vérification anti-tartre en circuit industriel

1. Vérifier le débit réel de pompe doseuse.
2. Contrôler niveau produit, densité et consigne d’injection.
3. Comparer dosage réel au débit d’appoint et aux cycles de concentration.
4. Examiner les dépôts récents et la dérive de pertes de charge.
5. Ajuster la dose et recontrôler après un cycle complet d’exploitation.

## 6.8 Outils numériques recommandés

Les outils numériques servent à pré-diagnostiquer rapidement une dérive, à sécuriser les calculs répétitifs et à homogénéiser les pratiques terrain. Ils ne remplacent pas un contrôle analytique fiable.

### 6.8.1 Templates Excel utiles

| Template | Usage principal | Entrées | Sorties |
|---|---|---|---|
| Calculateur LSI / RSI | Diagnostic rapide AEP / industrie | pH, T, Ca, TAC, TDS | pHs, LSI, RSI, alerte |
| Besoin de neutralisation | Pilotage injection | Q, alcalinité cible, alcalinité mesurée | Besoin simplifié, écart |
| Suivi coupons | Historique corrosion | Masse avant/après, surface, durée | Vitesse de corrosion |
| Circuit chaud | Lecture dérive thermique | T aller/retour, ΔP, conductivité | Dérive échange, alerte tartre |
| Post-OI reminéralisation | Stabilisation aval membranes | Perméat, Ca, TAC, CO₂, pH | État de stabilité, action |

### 6.8.2 Script Python type — Lecture rapide LSI / RSI

```python
import math

def quickread(pH, pHs, tds=None):
    if tds and tds > 1000:
        pHs = pHs + 0.1 * math.log10(tds)
    lsi = round(pH - pHs, 2)
    rsi = round(2 * pHs - pH, 2)
    if lsi < -0.3:
        state = "agressive"
    elif lsi > 0.2:
        state = "entartrante"
    else:
        state = "zone_cible"
    return {"LSI": lsi, "RSI": rsi, "etat": state}

exemple = quickread(7.8, 7.5, 1200)
print(exemple)
```

### 6.8.3 Ressources et calculateurs

- Calculateur interne LSI / RSI site exploitation.
- Tableur de besoin alcalin et facteurs d’apport.
- Fichier de suivi coupons corrosion.
- Outil de recalcul des cycles de concentration et de purge.
- Pour les études avancées : logiciels de spéciation et d’équilibre chimique type PHREEQC.

### 6.8.4 Règles d’usage

- Utiliser ces outils pour pré-diagnostiquer, jamais pour remplacer un contrôle analytique fiable.
- Documenter les unités choisies dès la première ligne de calcul.
- Recalculer systématiquement à la température la plus représentative du point sensible.

## 6.9 Bonnes pratiques opérationnelles

### 6.9.1 Fréquence de mesure recommandée

| Paramètre | AEP | Industrie | Justification |
|---|---|---|---|
| pH | Hebdomadaire | Quotidienne | Indicateur central |
| LSI / RSI | Hebdomadaire | Quotidienne | Tendance corrosion / entartrage |
| TAC | Hebdomadaire | Quotidienne | Pouvoir tampon |
| Calcium | Mensuelle | Hebdomadaire | Équilibre calco-carbonique |
| Conductivité | Hebdomadaire | Quotidienne | Suivi concentration |
| Silice | Selon risque | Hebdomadaire | Tours / membranes / concentrats |
| CO₂ libre | Selon contexte | Selon contexte | Vigilance AEP douce / béton |

### 6.9.2 Bonnes pratiques de pilotage

- Toujours recalculer LSI/RSI à la température réelle du point sensible.
- Ne jamais corriger brutalement une eau entartrante au point de la rendre agressive, ou inversement.
- Vérifier systématiquement l’effet réseau après toute correction usine.
- Contrôler la cohérence entre mesures labo, mesures en ligne et mesures terrain.
- En cas de doute, compléter les indices par inspection dépôts, coupons et analyse matériaux.

⭐ **Point clé**  
Le meilleur réglage n’est pas celui qui donne l’indice théorique le plus parfait, mais celui qui stabilise durablement le réseau, les matériaux et l’exploitation.

## Annexe A — Réglementation et normes

### A.1 Cadre UE et France

| Référence | Paramètre | Valeur / principe |
|---|---|---|
| 📜 Directive (UE) 2020/2184 | Plomb | 5 µg/L au point de mise en distribution, applicable en 2036 |
| 📜 Directive (UE) 2020/2184 | Cuivre | 2 mg/L |
| 📜 Directive (UE) 2020/2184 | Nickel | 0,020 mg/L |
| 📜 Arrêté du 11 janvier 2007 modifié | Plomb | 10 µg/L au robinet du consommateur jusqu’en 2036 |
| 📜 Arrêté du 11 janvier 2007 modifié | Cuivre | 2 mg/L |
| 📜 Arrêté du 11 janvier 2007 modifié | Nickel | 0,020 mg/L |
| 📜 Arrêté du 11 janvier 2007 modifié | Orthophosphate | ≤ 5 mg/L PO₄ pour inhibiteurs de corrosion |

### A.2 Normes techniques à citer dans la publication

| Norme | Objet | Application dans la Partie 6 |
|---|---|---|
| 📜 NF EN 12502 | Corrosion des métaux et alliages en contact avec l’eau | Lecture matériaux et corrosion réseau |
| 📜 NF EN ISO 10523 | Détermination du pH et bonnes pratiques associées | Correction et interprétation du pHs lorsque TDS élevés |
| 📜 NF EN 206 | Durabilité des bétons | Vigilance pH et CO₂ libre vis-à-vis du béton |
| 📜 NF DTU 60.1 | Installations de plomberie | Vigilance sur eaux agressives vis-à-vis du cuivre |

### A.3 Seuils pratiques AEP à retenir

| Paramètre | Normal | Alerte | Critique |
|---|---|---|---|
| LSI sortie usine acier / fonte | -0,2 à +0,2 | -0,5 à -0,2 ou +0,2 à +0,5 | < -0,5 ou > +0,5 |
| LSI réseau cuivre | -0,1 à +0,1 | -0,3 à -0,1 ou +0,1 à +0,3 | < -0,3 ou > +0,3 |
| LSI AEP général | -0,3 à +0,2 | -0,5 à -0,3 ou +0,2 à +0,5 | < -0,5 ou > +0,5 |
| pH réseau | 7,0–8,2 | 6,8–7,0 ou 8,2–8,5 | < 6,8 ou > 8,5 |
| TAC | 40–120 mg/L CaCO₃ | 25–40 ou 120–180 | < 25 ou > 180 |
| Calcium | 20–80 mg/L | 10–20 ou 80–120 | < 10 ou > 120 |
| CO₂ libre béton | < 10 mg/L souhaitable | proche 10 | > 10 mg/L |

⭐ **Point clé**  
Ces seuils sont des guides d’exploitation. Pour un réseau mixte, viser la zone la plus restrictive compatible avec les matériaux dominants.

## Annexe B — Sécurité HSE

### B.1 Manipulation des réactifs

| Réactif / situation | Risques | Mesures de prévention |
|---|---|---|
| Chaux | Brûlures chimiques, projections | Gants, lunettes, écran facial, rétention |
| Soude | Corrosive, dilution exothermique | Ajouter la soude à l’eau, jamais l’inverse |
| CO₂ | Asphyxie en local confiné | Ventilation, détection gaz, contrôle local |
| Acides | Brûlures, dégagements gazeux, réaction violente | Toujours verser l’acide dans l’eau, jamais l’inverse |
| Solutions phosphatées | Incompatibilités avec oxydants forts | Stockage séparé, contrôle point d’injection |

### B.2 Interventions sur réseaux

- Consigner thermiquement et hydrauliquement avant ouverture d’un réseau chaud ou corrodé.
- Vérifier l’absence de point chaud résiduel, de gaz piégé et de pression résiduelle.
- Identifier les couples galvaniques avant tout remplacement partiel de tronçon.
- Tenir compte du risque de rupture mécanique sur réseau déjà aminci par corrosion.

## Glossaire

| Terme | Définition |
|---|---|
| AEP | Alimentation en eau potable |
| TH | Titre hydrotimétrique, dureté totale |
| TAC | Titre alcalimétrique complet, pouvoir tampon carbonaté |
| pHs | pH de saturation du carbonate de calcium |
| LSI | Indice de Langelier |
| RSI | Indice de Ryznar |
| CO₂ libre | Fraction dissoute participant à l’agressivité |
| Eau agressive | Eau sous-saturée en CaCO₃, tendance corrosive |
| Eau entartrante | Eau sursaturée, tendance aux dépôts |
| Reminéralisation | Correction par apport d’alcalinité, calcium et/ou CO₂ |
| Orthophosphate | Inhibiteur filmogène utilisé dans certaines stratégies réseau |
| Polyphosphate | Séquestrant, non assimilable à un inhibiteur principal Pb/Cu |
| Coupon corrosion | Éprouvette métallique de suivi corrosion |
| Cycles de concentration | Rapport concentration recirculée / appoint |
| Scaling | Formation de dépôts minéraux |
| Corrosion galvanique | Corrosion liée à l’association de métaux différents |
| Boucle ECS | Circuit d’eau chaude sanitaire recirculé |

## Index des formules

| N° | Formule | Objet |
|---|---|---|
| 6.1 | 1 °f = 10 mg/L CaCO₃ | Conversion dureté |
| 6.2 | TAC mmol/L = TAC mg/L CaCO₃ / 50 | Conversion TAC |
| 6.3 | Ca hardness = Ca × 2,497 | Dureté calcique |
| 6.4 | CaCO₃ + CO₂ + H₂O → Ca²⁺ + 2HCO₃⁻ | Dissolution calcite |
| 6.5 | LSI = pH − pHs | Tendance entartrage/corrosion |
| 6.6 | pHs = pH − LSI | Recalcul pHs |
| 6.7 | pHs corrigé ≈ pHs + 0,1 × log(TDS) | Correction terrain force ionique |
| 6.8 | RSI = 2 × pHs − pH | Stabilité Ryznar |
| 6.9 | Cycles max = Solubilité silice / Silice appoint | Critère silice |
| 6.10 | Larson-Skold = (Cl + SO₄)/(HCO₃ + CO₃) | Risque chlorures/sulfates |
| 6.11 | Dose = (alc cible − alc initiale) × facteur | Besoin alcalin simplifié |
| 6.12 | Dose anti-tartre = Q × C / 10⁶ | Injection anti-tartre |
| 6.13 | Cycles = C recirc / C appoint | Concentration circuit |
| 6.14 | Ca × SO₄ < 500 000 | Critère gypse simplifié |
| 6.15 | Taux de purge = 1 / (Cycles − 1) | Purge circuit |
| 6.16 | Vcorr = K × m / (A × t × ρ) | Coupon corrosion |
| 6.17 | Rendement = (C_in − C_out) / C_in × 100 | Rendement correction |

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Perplexity | Création initiale de la Partie 6 |
| REV2 | 21/05/2026 | Perplexity | Ajout fiches terrain, KPI, exemples |
| REV2_AEP | 21/05/2026 | Perplexity | Ajout réglementation UE/FR, pHs corrigé, seuils matériaux, arbres AEP |
| REV3 | 21/05/2026 | Perplexity | Ajout outils numériques, protocoles, arbres de décision, exemples terrain, sécurité renforcée |
| REV4 | 21/05/2026 | Anthony P. | Ajout formules indexées, Larson-Skold, cycles de concentration |
| REV5 | 21/05/2026 | Anthony P. | Structuration opérationnelle orientée exploitation |
| REV6 finale | 24/05/2026 | Anthony P. | Harmonisation des seuils LSI/RSI, correction formule 6.11, intégration seuils matériaux dans le corps du texte, ajout arbres consolidés, section 6.9, enrichissement outils numériques, suppression des références internes non publiables |
