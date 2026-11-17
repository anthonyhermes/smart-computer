# Partie 6 — Dossier Corrosion, entartrage et stabilisation

**REV1 — version complète enrichie**  
**Date de génération : 21/05/2026**  
**Conforme à la logique éditoriale SAUR/NSI des Parties 3 à 5**

## Sommaire

- [6.1. Physico-chimie de la carbonatation](#61-physico-chimie-de-la-carbonatation)
- [6.2. Indices de Langelier, Ryznar et interprétation pratique](#62-indices-de-langelier-ryznar-et-interprétation-pratique)
- [6.3. Stratégies de correction](#63-stratégies-de-correction)
- [6.4. Cas des réseaux industriels](#64-cas-des-réseaux-industriels)
- [6.5. Exemples chiffrés de calcul et de correction](#65-exemples-chiffrés-de-calcul-et-de-correction)
- [6.6. Fiches terrain](#66-fiches-terrain)
- [Glossaire](#glossaire)
- [Index des formules](#index-des-formules)
- [Journal des révisions](#journal-des-révisions)

## Légende des niveaux de lecture

| Icône | Signification |
|---|---|
| 📐 | Formule validée |
| ⚠️ | Piège à éviter |
| 🔧 | Action de réglage / exploitation |
| 📊 | Exemple chiffré |
| 🔗 | Renvoi croisé |
| 🟢 | Fiche terrain |
| 🌳 | Arbre de décision |
| ⭐ | Point clé à retenir |
| 🛡️ | Sécurité / HSE |
| 📜 | Référence réglementaire / normative |

## Résumé exécutif

La stabilité d’une eau vis-à-vis des matériaux dépend d’abord de l’équilibre carbonique, du pH, de l’alcalinité, de la dureté calcique, de la température et de la salinité, puis des anions agressifs comme les chlorures et sulfates qui peuvent accélérer la corrosion ou perturber les couches protectrices [web:391][page:1].

L’indice de Langelier s’exprime par la différence entre le pH mesuré et le pH de saturation pHs ; un LSI négatif indique une eau agressive vis-à-vis du carbonate de calcium, tandis qu’un LSI positif traduit une tendance à l’entartrage [web:482][web:441].

L’indice de Ryznar complète cette lecture par une approche empirique de la tendance à l’entartrage ou à la corrosion, avec une zone d’équilibre communément centrée autour de RSI ≈ 6 [web:441][web:484].

En eau potable et en eau industrielle, l’objectif opérationnel n’est pas un “zéro absolu” théorique, mais une fenêtre de stabilité compatible avec les matériaux, l’hydraulique, la désinfection et la qualité finale, généralement obtenue par ajustement du pH, de l’alcalinité, de la reminéralisation ou par ajout d’inhibiteurs adaptés [page:1][web:483][web:485].

---

## 6.1. Physico-chimie de la carbonatation

L’équilibre carbonique relie le dioxyde de carbone dissous, l’acide carbonique, les bicarbonates, les carbonates et le carbonate de calcium solide. En traitement des eaux, cet équilibre gouverne la dissolution ou la précipitation du calcaire ainsi que la capacité tampon de l’eau [web:391][page:1].

Une eau pauvre en alcalinité et à pH faible est en général plus corrosive, surtout si elle est également peu minéralisée, tandis qu’une eau riche en dureté carbonatée et à pH plus élevé tend davantage à former des dépôts carbonatés [page:1][web:485][web:486].

### 6.1.1 Paramètres clés

| Paramètre | Rôle opérationnel | Unité usuelle |
|---|---|---|
| pH | Intensité acidité/basicité, pilote la solubilité des métaux et du CaCO₃ | — |
| TAC / alcalinité | Capacité tampon, résistance aux variations de pH | mg/L CaCO₃ ou mmol/L |
| TH / dureté | Disponibilité Ca²⁺ / Mg²⁺ pour précipitation ou stabilité | mg/L CaCO₃ ou °f |
| Température | Modifie les équilibres, la solubilité et la cinétique | °C |
| TDS / conductivité | Traduit la minéralisation et influence la corrosivité | mg/L / µS/cm |
| Chlorures / sulfates | Anions agressifs pour certains matériaux | mg/L |
| O₂ dissous / ORP | Influence les mécanismes électrochimiques | mg/L / mV |

### 6.1.2 Relations utiles

📐 **Formule 6.1 — Conversion dureté française**

\[
1\ ^\circ f = 10\ mg/L\ as\ CaCO_3
\]

⭐ Cette conversion reste pratique pour relier analyses terrain, réglages de reminéralisation et interprétation LSI.

📐 **Formule 6.2 — Relation simplifiée alcalinité**

\[
Alcalinite\ (mmol/L) \approx \frac{Alcalinite\ (mg/L\ as\ CaCO_3)}{50}
\]

📐 **Formule 6.3 — Dureté calcique en équivalent CaCO₃**

\[
Ca\ hardness\ (mg/L\ as\ CaCO_3) \approx Ca^{2+}(mg/L) \times 2.497
\]

📐 **Formule 6.4 — CO₂ libre indicatif à partir de l’équilibre carbonique**

En pratique d’exploitation, le CO₂ libre est estimé via couples pH/TAC ou abaques logiciels plutôt que par calcul manuel direct [web:391].

⚠️ Ne pas confondre stabilité carbonique et corrosion globale : une eau “équilibrée” vis-à-vis du CaCO₃ peut rester agressive pour certains métaux en présence de chlorures, sulfates, oxygène dissous élevé ou microbiologie défavorable [page:1].

### 6.1.3 Lecture terrain rapide

| Situation observée | Lecture probable | Action de premier niveau |
|---|---|---|
| pH < 6,5 et TAC faible | Eau agressive / peu tamponnée | Vérifier reminéralisation, soude, chaux, dégazage CO₂ [web:485][web:486] |
| pH 7,0–8,2, TAC modéré, Ca présent | Zone souvent stabilisable | Contrôler LSI/RSI et matériaux [web:486][web:484] |
| pH > 8,5 avec Ca et TAC élevés | Risque entartrage | Vérifier saturation, anti-tartre, purge [web:485][web:484] |
| Conductivité, chlorures et sulfates élevés | Corrosion possible malgré LSI correct | Examiner matériaux et inhibiteurs [page:1] |

---

## 6.2. Indices de Langelier, Ryznar et interprétation pratique

L’indice de Langelier compare le pH réel de l’eau au pH de saturation du carbonate de calcium. Il sert à apprécier la tendance de l’eau à dissoudre ou à précipiter le CaCO₃ [web:482][web:441].

📐 **Formule 6.5 — LSI**

\[
LSI = pH - pH_s
\]

Le calcul du pHs s’appuie sur le pH, l’alcalinité, la dureté calcique, la température et les solides dissous totaux ; ces cinq mesures sont classiquement requises pour établir le LSI [web:484].

📐 **Formule 6.6 — pHs à partir de la mesure LSI**

\[
pH_s = pH - LSI
\]

L’indice de Ryznar est dérivé du pHs et permet une lecture plus empirique de la tendance corrosive ou entartrante [web:441][web:484].

📐 **Formule 6.7 — RSI**

\[
RSI = 2pH_s - pH
\]

### 6.2.1 Interprétation pratique

| Indice | Zone | Interprétation pratique |
|---|---|---|
| LSI < 0 | Sous-saturation | Eau agressive / dissolvante vis-à-vis du CaCO₃ [web:482][web:441] |
| LSI ≈ 0 | Équilibre | Zone de stabilité recherchée [web:484] |
| LSI > 0 | Sursaturation | Tendance à l’entartrage [web:482][web:441] |
| RSI < 6 | Entartrage probable | Dépôt carbonaté plus probable [web:484] |
| RSI ≈ 6 | Équilibre | Stabilité relative [web:484] |
| RSI > 7 | Corrosion plus probable | Vigilance matériaux / inhibiteurs [web:441] |

⭐ En eau potable, une plage de pH comprise entre 6,5 et 8,5 est souvent retenue comme zone acceptable, sachant que la corrosion devient plus préoccupante en dessous de 6,5 et l’entartrage plus marqué au-dessus de 8,5 [web:485].

### 6.2.2 Limites des indices

Le LSI et le RSI indiquent une **tendance** ; ils ne quantifient ni la masse réelle de tartre déposée ni la vitesse de corrosion [web:484].

Ils deviennent insuffisants si l’eau contient beaucoup de chlorures, sulfates, silice, orthophosphates, antitartres, chélatants ou si la température varie fortement, comme c’est fréquent dans les réseaux industriels [page:1][web:487].

### 6.2.3 KPI stabilité

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---:|---:|---:|---:|---|
| pH distribution | — | 7,0–8,2 | 6,7–7,0 ou 8,2–8,5 | < 6,7 ou > 8,5 | Ajuster neutralisation / reminéralisation [web:485][web:486] |
| LSI | — | -0,3 à +0,3 | -0,7 à -0,3 ou +0,3 à +0,7 | < -0,7 ou > +0,7 | Corriger pH/TAC/Ca |
| RSI | — | 6,0–7,0 | 5,5–6,0 ou 7,0–7,5 | < 5,5 ou > 7,5 | Vérifier stabilité / dépôts |
| Alcalinité | mg/L CaCO₃ | 60–120 | 40–60 ou 120–180 | < 40 ou > 180 | Revoir capacité tampon [page:1] |
| Chlorures | mg/L | < 100 | 100–250 | > 250 | Vérifier matériaux / corrosion [page:1] |
| Silice réseau industriel | mg/L SiO₂ | < 100 | 100–150 | > 150* | Adapter cycles, pH, purge [web:487] |

*La tolérance peut augmenter à pH élevé dans certains circuits, mais la prudence d’exploitation reste généralement fixée autour de 150 mg/L en recirculation [web:487].

🌳 **Arbre de décision 6-A — Lecture rapide stabilité**

```mermaid
flowchart TD
A[Mesurer pH TAC Ca TDS Temperature] --> B[Calculer LSI et RSI]
B --> C{LSI < -0.3 ?}
C -->|Oui| D[Eau agressive]
D --> E[Verifier TAC faible CO2 libre chlorures sulfates]
E --> F[Augmenter alcalinite ou pH / remineraliser]
C -->|Non| G{LSI > 0.3 ?}
G -->|Oui| H[Risque entartrage]
H --> I[Verifier Ca TAC temperature cycles]
I --> J[Acidifier ou limiter concentration]
G -->|Non| K[Zone stable]
K --> L[Confirmer avec RSI et retour terrain]
```

---

## 6.3. Stratégies de correction

Les leviers principaux de stabilisation sont l’ajustement du pH, de l’alcalinité, de la dureté calcique, le dégazage du CO₂, la reminéralisation par calcite ou chaux, et l’emploi d’inhibiteurs adaptés lorsque la seule carbonatation ne suffit pas [web:391][page:1].

En exploitation, il faut rechercher une couche protectrice fine, adhérente et peu soluble, tout en évitant la sur-précipitation qui peut gêner l’hydraulique, les vannes et les échangeurs [page:1].

### 6.3.1 Neutralisation et reminéralisation

| Action | Effet recherché | Avantage | Limite |
|---|---|---|---|
| Aération / dégazage | Éliminer CO₂, relever pH | Sans réactif | Efficacité limitée selon eau [page:1] |
| Soude | Relever pH / alcalinité équivalente | Réglage fin | Risque surdosage [page:1] |
| Chaux | Relever pH et alcalinité | Économique | Manipulation plus contraignante [page:1] |
| Carbonate / bicarbonate | Renforcer tampon | Souple | Peut augmenter TDS [page:1] |
| Filtre calcite | Reminéralisation douce | Simple | Dépend CO₂ et temps de contact |

📐 **Formule 6.8 — Apport alcalinité équivalente (ordre de grandeur)**

\[
Dose\ reactif\ (mg/L) = \frac{Besoin\ en\ alcalinite\ (mg/L\ as\ CaCO_3)}{Facteur\ d'apport}
\]

Le département de Floride indique à titre d’ordre de grandeur qu’1 mg/L de soude apporte environ 1,25 mg/L en équivalent CaCO₃, 1 mg/L de chaux environ 1,35 mg/L, 1 mg/L de carbonate de sodium environ 0,94 mg/L et 1 mg/L de bicarbonate de sodium environ 0,60 mg/L [page:1].

### 6.3.2 Inhibiteurs de corrosion

L’orthophosphate est utilisé pour former des couches passivantes peu solubles à la surface des conduites ; des concentrations de démarrage de 2 à 4 mg/L sous forme PO₄, puis de maintenance de 0,5 à 2 mg/L, sont citées dans la pratique de contrôle corrosion [page:1].

⚠️ Les polyphosphates ne doivent pas être considérés comme inhibiteurs principaux du relargage plomb/cuivre ; ils servent surtout à la séquestration du fer et du manganèse et doivent être injectés avant chloration [page:1].

🛡️ **Sécurité 6-S1 — Correcteurs alcalins et acides**

La soude, la chaux, l’acide chlorhydrique, l’acide sulfurique et certains mélanges phosphatés imposent port de gants, écran facial, rinçage d’urgence, bac de rétention et séparation stricte des incompatibilités. Les dilutions se font selon procédure HSE validée, avec contrôle du point d’injection et prévention des retours de produit.

### 6.3.3 Stratégies anti-tartre

| Situation | Correction privilégiée |
|---|---|
| LSI trop positif en eau froide sanitaire | Réduire pH / dureté / alcalinité ou installer adoucissement ciblé |
| LSI positif en eau chaude | Réduire température de pointe et/ou minéralisation |
| OI / NF concentrat entartrant | Ajuster récupération, pH, antiscalant, prétraitement |
| Tour aéroréfrigérante | Limiter cycles, purge, acide, dispersant, contrôle silice [web:487] |

📐 **Formule 6.9 — Cycles de concentration**

\[
Cycles = \frac{Conductivite\ ou\ Chlorures\ eau\ de\ circulation}{Conductivite\ ou\ Chlorures\ eau\ d'appoint}
\]

En refroidissement, les cycles de concentration sont couramment suivis via chlorures, conductivité ou magnésium, car ces espèces restent plus solubles que le calcium [web:487].

---

## 6.4. Cas des réseaux industriels

Les réseaux industriels combinent des contraintes plus fortes que l’eau potable : températures variables, concentration par évaporation, vitesses élevées, arrêts/redémarrages, présence de silice, phosphates, sulfates, chlorures et additifs de traitement [web:487].

### 6.4.1 Chaudières et eau chaude

Dans les circuits chauds, l’augmentation de température réduit la solubilité du CaCO₃ et accélère la précipitation si l’eau est déjà proche de la saturation. La maîtrise passe donc par adoucissement, décarbonatation, désaération, purge et contrôle chimique [web:391][web:484].

### 6.4.2 Tours de refroidissement

Les dépôts critiques sont le carbonate de calcium, le sulfate de calcium, le phosphate de calcium et la silice. Une règle empirique indique de maintenir le produit calcium × sulfate recirculé sous 500 000 pour limiter le risque de dépôt sulfaté [web:487].

📐 **Formule 6.10 — Critère simplifié sulfate de calcium**

\[
[CaH] \times [SO_4] < 500000
\]

avec concentrations en eau recirculée exprimées en ppm selon la règle de terrain citée [web:487].

Pour la silice, une limite prudente d’environ 150 ppm en SiO₂ dans l’eau recirculée est souvent utilisée ; à pH supérieur à 9, certaines installations tolèrent jusqu’à 250 ppm, mais seulement avec suivi rigoureux [web:487].

📐 **Formule 6.11 — Cycles max selon silice (ordre de grandeur)**

\[
Cycles_{max} = \frac{Solubilite\ silica\ a\ pH\ donne}{Silice\ eau\ d'appoint}
\]

### 6.4.3 Réseaux process et membranes

Les concentrats NF/OI cumulent hausse de calcium, alcalinité, sulfates et silice. Une eau d’alimentation “acceptable” peut devenir fortement entartrante en concentrat si le facteur de concentration est élevé, d’où la nécessité d’un calcul spécifique sur le rejet ou le dernier étage membranaire [web:391].

🔗 Voir aussi Partie 5 pour les stratégies membranes, CIP et gestion des concentrats.

### 6.4.4 KPI industriels

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---:|---:|---:|---:|---|
| Cycles de concentration | — | 2,5–5 | 5–7 | > 7 | Vérifier purge / antitartre [web:487] |
| Silice recirculée | mg/L SiO₂ | < 100 | 100–150 | > 150 | Réduire cycles / ajuster pH [web:487] |
| Produit Ca × SO₄ | ppm² | < 400 000 | 400–500 k | > 500 k | Limiter risque gypse [web:487] |
| Conductivité recirculée | µS/cm | selon design | +15% | +30% | Vérifier appoint/purge |
| ΔP échangeur / filtre | bar | nominal | +10% | +20% | Nettoyage / détartrage |

🌳 **Arbre de décision 6-B — Réseau industriel**

```mermaid
flowchart TD
A[Derive pression ou echange thermique] --> B{Analyse depots ?}
B -->|CaCO3| C[Verifier LSI pH TAC Ca temperature]
B -->|Silice| D[Verifier SiO2 pH cycles]
B -->|Sulfate| E[Verifier Ca x SO4 et concentration]
C --> F[Acide ou reduction cycles]
D --> G[Reduire cycles / ajuster pH / dispersant]
E --> H[Limiter concentration / purge]
```

---

## 6.5. Exemples chiffrés de calcul et de correction

### 6.5.1 Exemple A — Eau agressive en réseau AEP

📊 **Données**

- pH = 6,7
- Alcalinité = 45 mg/L as CaCO₃
- Dureté calcique = 35 mg/L as CaCO₃
- TDS = 180 mg/L
- Température = 15 °C
- LSI calculé = -0,8

**Lecture** : eau agressive, peu tamponnée, susceptible d’attaquer les matériaux et de dissoudre les couches carbonatées protectrices [web:482][web:485].

**Correction proposée** : remonter l’alcalinité à 75 mg/L as CaCO₃ et le pH vers 7,3–7,5 par mélange dégazage + correcteur alcalin, puis vérifier RSI et retour terrain après 48 à 72 h.

### 6.5.2 Exemple B — Eau entartrante en production ECS

📊 **Données**

- pH = 8,4
- TAC = 180 mg/L as CaCO₃
- Calcium = 90 mg/L as CaCO₃
- Température = 55 °C
- LSI = +0,9

**Lecture** : risque élevé de précipitation carbonatée sur échangeur et ballons.

**Actions** : réduire la dureté via adoucissement partiel, limiter surchauffe, abaisser légèrement le pH de consigne, surveiller ΔT et ΔP.

### 6.5.3 Exemple C — Tour de refroidissement, silice limite

📊 **Données**

- Silice appoint = 35 mg/L SiO₂
- Solubilité retenue à pH de fonctionnement = 150 mg/L SiO₂

📐 **Formule 6.12 — Cycles max silice**

\[
Cycles_{max} = \frac{150}{35} = 4,3
\]

**Interprétation** : au-delà d’environ 4,3 cycles, le risque de dépôt siliceux devient marqué selon cette hypothèse conservative [web:487].

### 6.5.4 Exemple D — Produit Ca × SO₄ en circuit ouvert

📊 **Données recirculées**

- Calcium = 700 ppm
- Sulfates = 600 ppm

\[
700 \times 600 = 420000
\]

**Lecture** : zone d’alerte, proche de la limite empirique de 500 000 ; renforcer purge et contrôle chimique avant dépassement [web:487].

---

## 6.6. Fiches terrain

### 🟢 FICHE TERRAIN 6-T1 — Eau agressive en réseau

**🔴 Symptômes**

- Eau bleutée ou colorée
- Goût métallique
- Piqûres ou corrosion sur cuivre/acier
- Plaintes consommateurs / relargage métaux

**🔍 Diagnostic**

1. Mesurer pH, TAC, calcium, conductivité, température.
2. Calculer LSI et RSI.
3. Vérifier chlorures, sulfates, oxygène dissous et historique désinfection.
4. Corréler avec matériaux du réseau et zones de stagnation.

**✅ Actions**

- Relever progressivement pH et alcalinité.
- Rechercher un film protecteur stable, sans sur-précipitation.
- Étudier orthophosphate si matériaux sensibles et validation réglementaire.

**⚠️ Piège terrain**

Corriger trop vite le pH peut déplacer le problème vers l’entartrage ou la formation de sous-produits annexes.

**📊 Donnée de référence**

Le pH inférieur à 6,5 est associé à une aggravation des problèmes de corrosion ; au-dessus de 8,5, l’entartrage devient plus probable [web:485].

---

### 🟢 FICHE TERRAIN 6-T2 — Entartrage sur échangeur

**🔴 Symptômes**

- Hausse perte de charge
- Baisse échange thermique
- Bruits d’écoulement, surconsommation énergie

**🔍 Diagnostic**

1. Contrôler température entrée/sortie, Ca, TAC, pH.
2. Calculer LSI à la température réelle de service.
3. Vérifier dérive dureté et cycles éventuels.
4. Inspecter nature du dépôt si possible.

**✅ Actions**

- Abaisser légèrement pH ou température.
- Adoucir partiellement l’appoint.
- Planifier détartrage si ΔP > seuil exploitation.

**⚠️ Piège terrain**

Un échangeur propre à l’arrêt peut s’entartrer très vite après remise en chauffe si la qualité d’eau a dérivé.

---

### 🟢 FICHE TERRAIN 6-T3 — Tour de refroidissement : silice élevée

**🔴 Symptômes**

- Dépôts durs vitreux
- Hausse ΔP et baisse efficacité thermique
- Efficacité chimique limitée du simple acide

**🔍 Diagnostic**

1. Mesurer silice appoint et recirculation.
2. Vérifier pH recirculé.
3. Calculer cycles de concentration.
4. Contrôler compatibilité avec stratégie dispersante.

**✅ Actions**

- Réduire cycles.
- Ajuster purge.
- Revoir prétraitement si silice appoint trop élevée.

**📊 Donnée de référence**

Une limite de prudence d’environ 150 ppm SiO₂ dans l’eau recirculée est couramment utilisée ; jusqu’à 250 ppm peut être toléré autour de pH 9 selon les cas [web:487].

---

### 🟢 FICHE TERRAIN 6-T4 — Produit calcium × sulfate trop élevé

**🔴 Symptômes**

- Dépôts blancs durs
- Colmatage échangeurs, pulvérisateurs ou garnissages

**🔍 Diagnostic**

1. Analyser calcium et sulfates en eau recirculée.
2. Calculer le produit Ca × SO₄.
3. Comparer à la limite empirique de 500 000.

**✅ Actions**

- Réduire concentration par purge.
- Corriger cycles.
- Revoir schéma de conditionnement.

**⚠️ Piège terrain**

Suivre seulement la conductivité peut masquer un risque spécifique sulfate/calcium.

---

### 🟢 FICHE TERRAIN 6-T5 — Mise au point reminéralisation filtre calcite

**🔴 Symptômes**

- pH aval instable
- TAC trop bas malgré contact filtre
- Fines dans réseau aval

**🔍 Diagnostic**

1. Mesurer pH amont/aval, TAC, calcium, CO₂.
2. Vérifier vitesse de filtration et perte de charge.
3. Contrôler granulométrie et hauteur de lit.

**✅ Actions**

- Ajuster temps de contact.
- Régénérer / recharger média.
- Vérifier dégazage préalable si CO₂ limitant.

---

## Tableau “Que faire si…”

| Problème | Paramètre à vérifier | Seuil d’alerte | Action immédiate | Référence |
|---|---|---:|---|---|
| Corrosion cuivre | pH | < 6,5 | Relever pH / TAC | 🔧 6-T1 |
| Eau peu tamponnée | Alcalinité | < 40 mg/L CaCO₃ | Renforcer tampon | 🔧 6.3 |
| Dépôts ballons ECS | LSI | > +0,5 | Revoir dureté/pH/T° | 🔧 6-T2 |
| Dépôts tour | Silice | > 150 mg/L | Réduire cycles | 🔧 6-T3 |
| Risque gypse | Ca × SO₄ | > 500 000 | Purge / limitation cycles | 🔧 6-T4 |
| Couche protectrice instable | Variation pH | > 0,3 unité/j | Lisser injection | 🔧 6.3 |
| Métaux relargués | Chlorures/sulfates | Élevés | Vérifier inhibiteur/matériaux | 🔧 6.2 |
| LSI correct mais corrosion persistante | Cl⁻, SO₄²⁻, O₂, ORP | Anormal | Diagnostic élargi | 🔧 6.2 |
| Vannes qui ferment mal | Sur-précipitation | dépôts visibles | Réduire sursaturation | 🔧 6.3 |
| Efficacité inhibiteur insuffisante | Orthophosphate | < consigne | Ajuster dose / temps contact | 🔧 6.3 |

## Références croisées

- 🔗 Partie 3.4 — Indices LSI, RSI, silice et interprétation.
- 🔗 Partie 3.5 — Outils numériques et feuilles de calcul.
- 🔗 Partie 5.5 — Colmatage membranaire et scaling concentrat.
- 🔗 Partie 9.5 — Near-ZLD et gestion des saumures concentrées.
- 🔗 Partie 10.3 — KPI process et exploitation.

## Glossaire

| Terme | Définition courte |
|---|---|
| Alcalinité | Capacité de l’eau à neutraliser un acide, liée surtout aux bicarbonates/carbonates |
| DIC | Dissolved Inorganic Carbon, carbone inorganique dissous |
| LSI | Langelier Saturation Index |
| RSI | Ryznar Stability Index |
| pHs | pH de saturation vis-à-vis du CaCO₃ |
| TAC | Titre alcalimétrique complet |
| TH | Titre hydrotimétrique / dureté totale |
| TDS | Total Dissolved Solids |
| CO₂ libre | Fraction dissoute non neutralisée participant à l’agressivité |
| Passivation | Formation d’une couche protectrice à la surface du matériau |
| Orthophosphate | Inhibiteur de corrosion par film protecteur |
| Polyphosphate | Séquestrant plutôt qu’inhibiteur principal Pb/Cu |
| Cycles de concentration | Rapport concentration recirculée / appoint |
| Scaling | Formation de dépôts minéraux |
| Corrosion galvanique | Corrosion liée à l’association de métaux différents |

## Index des formules

| N° | Formule | Objet |
|---|---|---|
| 6.1 | 1 °f = 10 mg/L as CaCO₃ | Conversion dureté |
| 6.2 | Alcalinité mmol/L ≈ mg/L as CaCO₃ / 50 | Conversion TAC |
| 6.3 | Ca hardness ≈ Ca × 2,497 | Dureté calcique |
| 6.5 | LSI = pH − pHs | Tendance entartrage/corrosion |
| 6.6 | pHs = pH − LSI | Recalcul pHs |
| 6.7 | RSI = 2pHs − pH | Stabilité Ryznar |
| 6.8 | Dose = besoin alcalinité / facteur | Correction chimique |
| 6.9 | Cycles = recirculation / appoint | Tour de refroidissement |
| 6.10 | Ca × SO₄ < 500000 | Critère gypse simplifié |
| 6.11 | Cycles max = solubilité / silice appoint | Critère silice |
| 6.12 | 150 / 35 = 4,3 | Exemple cycles max silice |

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Perplexity | Création complète de la Partie 6 avec formules, KPI, arbres, fiches terrain, exemples et références croisées |
