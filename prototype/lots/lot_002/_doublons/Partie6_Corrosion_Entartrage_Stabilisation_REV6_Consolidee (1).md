# Partie 6 — Dossier corrosion, entartrage et stabilisation — REV6 consolidée

Version consolidée prête à publication.

## Résumé exécutif

La stabilité d’une eau vis-à-vis des matériaux et des ouvrages repose sur un compromis entre agressivité, entartrage, qualité sanitaire et maintenabilité d’exploitation.[file:2][file:8][file:1] Une eau trop sous-saturée en carbonate de calcium tend à dissoudre les couches protectrices et à favoriser la corrosion, tandis qu’une eau trop sursaturée favorise les dépôts carbonatés, les pertes de charge et la dérive thermique des équipements.[file:2][file:1]

En pratique, le diagnostic ne peut pas reposer sur un seul indice.[file:8][file:1] Il faut croiser au minimum le pH, le TAC, le calcium, la température, les TDS, les chlorures, les sulfates, le LSI, le RSI, les matériaux en place, l’hydraulique locale et, lorsque nécessaire, des observations de terrain ou un suivi par coupons de corrosion.[file:8][file:2]

La présente REV6 consolidée fusionne la structure opérationnelle de REV5/REV6, les outils terrain et numériques de REV3, les compléments de formules de REV4 et le socle réglementaire AEP de REV2_AEP.[file:2][file:8][file:4][file:1] Elle vise un usage direct par les équipes d’exploitation, de maintenance, d’ingénierie process et d’assistance technique.[file:8][file:2]

## Sommaire

- 6.1 Physico-chimie de la carbonatation
- 6.2 Indices de Langelier, Ryznar et interprétation pratique
- 6.3 Stratégies de correction
- 6.4 Cas des réseaux industriels et sanitaires
- 6.5 Exemples chiffrés de calcul et de correction
- 6.6 Fiches terrain consolidées
- 6.7 Protocoles terrain
- 6.8 Outils numériques recommandés
- Annexe A — Réglementation et normes
- Annexe B — Sécurité HSE
- Glossaire
- Index des formules
- Journal des révisions

## Légende des niveaux de lecture

| Icône | Signification |
|---|---|
| 📐 | Formule valide |
| ⚠️ | Piège à éviter |
| 🔧 | Action de réglage / exploitation |
| 🧪 | Exemple chiffré |
| 🗂️ | Fiche terrain |
| 🌳 | Arbre de décision |
| 🛡️ | Sécurité HSE |
| 📜 | Référence réglementaire / normative |

## 6.1 Physico-chimie de la carbonatation

La stabilisation d’une eau commence par la lecture de son équilibre calco-carbonique, c’est-à-dire l’ensemble des interactions entre le CO₂ dissous, l’acide carbonique, les bicarbonates, les carbonates et le carbonate de calcium solide.[file:2][file:8][file:1] Cet équilibre gouverne la dissolution ou la précipitation du calcaire, mais aussi une partie du pouvoir tampon de l’eau.[file:2][file:1]

### 6.1.1 Paramètres clés

| Paramètre | Rôle opérationnel | Unité usuelle |
|---|---|---|
| pH | Intensité acidité/basicité, pilote la solubilité des métaux et du CaCO₃ [file:2][file:1] | - |
| TAC / alcalinité | Capacité tampon, résistance aux variations de pH [file:2][file:8] | mg/L CaCO₃ ou mmol/L |
| TH / dureté | Disponibilité en Ca et Mg pour la stabilité ou la précipitation [file:2][file:8] | mg/L CaCO₃ ou °f |
| Température | Modifie les équilibres, la solubilité et les cinétiques [file:2][file:8] | °C |
| TDS / conductivité | Traduit la minéralisation et influence le calcul du pHs [file:2][file:1] | mg/L ou µS/cm |
| CO₂ libre | Favorise la dissolution du CaCO₃ et l’agressivité [file:8][file:1] | mg/L |
| Chlorures / sulfates | Anions agressifs pour certains matériaux [file:2][file:1] | mg/L |
| O₂ dissous / ORP | Influence les mécanismes électrochimiques de corrosion [file:2][file:8] | mg/L / mV |
| Temps de séjour | Peut dégrader l’équilibre entre usine et extrémité réseau [file:8][file:1] | h |

### 6.1.2 Conversions et relations utiles

📐 **Formule 6.1 — Conversion dureté française**  
1 °f = 10 mg/L en CaCO₃.[file:2][file:8][file:1]

📐 **Formule 6.2 — Conversion du TAC**  
TAC (mmol/L) = TAC (mg/L CaCO₃) / 50.[file:2][file:1]

📐 **Formule 6.3 — Dureté calcique équivalente**  
Dureté calcique (mg/L CaCO₃) = Ca²⁺ (mg/L) × 2,497.[file:2][file:1]

⚠️ Toujours conserver la même unité du début à la fin d’un calcul pour éviter une dérive d’interprétation du LSI ou du besoin de correction.[file:8][file:1]

### 6.1.3 Réactions utiles

La reminéralisation classique par chaux et CO₂ repose sur la remise à l’équilibre du système carbonaté afin de former une eau stable et non agressive.[file:8][file:1] Le rôle du CO₂ est central, car il permet à la fois d’acidifier, de solubiliser la calcite dans certains contextes et de piloter la recarbonatation.[file:8][file:1]

📐 **Formule 6.4 — Réaction simplifiée de dissolution de la calcite**  
CaCO₃ + CO₂ + H₂O → Ca²⁺ + 2 HCO₃⁻.[file:1][file:8]

⚠️ Une eau équilibrée vis-à-vis du CaCO₃ n’est pas nécessairement non corrosive pour tous les métaux si les chlorures, les sulfates, l’oxygène dissous, la température ou l’hydraulique sont défavorables.[file:2][file:8][file:1]

### 6.1.4 Lecture terrain rapide

| Situation observée | Lecture probable | Action de premier niveau |
|---|---|---|
| pH < 6,5 et TAC faible | Eau agressive, peu tamponnée [file:2][file:1] | Vérifier neutralisation, reminéralisation, CO₂, mélange [file:2][file:8] |
| pH 7,0–8,2 avec TAC modéré et Ca présent | Zone souvent stabilisable [file:2][file:1] | Contrôler LSI/RSI, matériaux, dérive réseau [file:2][file:8] |
| pH > 8,5 avec Ca et TAC élevés | Risque d’entartrage [file:2][file:1] | Vérifier saturation, température, consigne, purge [file:2] |
| Conductivité, chlorures et sulfates élevés | Corrosion possible malgré LSI correct [file:2][file:1] | Examiner matériaux, inhibiteurs, stagnation [file:2][file:8] |

## 6.2 Indices de Langelier, Ryznar et interprétation pratique

Le LSI et le RSI décrivent une tendance de l’eau à dissoudre ou précipiter le carbonate de calcium.[file:2][file:8][file:1] Ils ne quantifient ni la masse réelle de tartre déposée ni la vitesse de corrosion, et deviennent insuffisants lorsque l’eau contient beaucoup de chlorures, sulfates, silice, orthophosphates, complexants ou lorsque la température varie fortement.[file:2][file:8]

### 6.2.1 Indice de Langelier (LSI)

📐 **Formule 6.5 — Indice de Langelier**  
LSI = pH − pHs.[file:2][file:1]

📐 **Formule 6.6 — Recalcul du pHs**  
pHs = pH − LSI.[file:2]

Le pHs dépend du pH, de l’alcalinité, de la dureté calcique, de la température et des solides dissous totaux.[file:2][file:1] En eau fortement minéralisée ou lorsque les TDS deviennent significatifs, le pHs doit être évalué avec correction de force ionique, ce que REV2_AEP intègre explicitement.[file:1]

| Valeur LSI | Lecture terrain | Risque dominant |
|---|---|---|
| < -0,5 | Eau agressive [file:8] | Corrosion, dissolution des couches protectrices [file:8][file:1] |
| -0,5 à +0,3 | Zone cible de stabilité [file:2][file:8] | Compromis acceptable corrosion / entartrage [file:2] |
| +0,3 à +0,7 | Entartrage modéré [file:2] | Dépôts carbonatés, pertes de charge [file:2][file:8] |
| > +0,7 | Entartrage fort [file:2] | Colmatage, dérive thermique, blocages [file:2] |

### 6.2.2 Indice de Ryznar (RSI)

📐 **Formule 6.7 — Indice de Ryznar**  
RSI = 2 × pHs − pH.[file:2][file:1]

| Valeur RSI | Interprétation |
|---|---|
| < 5,5 | Très entartrant [file:2] |
| 5,5–6,5 | Tendance au dépôt [file:2] |
| 6,5–7,5 | Zone de stabilité [file:2][file:8] |
| > 7,5 | Tendance corrosive [file:2][file:8] |

### 6.2.3 Indice de saturation silice

La silice devient limitante dans les tours de refroidissement, certains concentrats membranaires et des circuits industriels concentrés.[file:2][file:8] Une limite prudente d’environ 150 mg/L SiO₂ en eau recirculée est retenue dans le document REV6, avec tolérance parfois plus élevée autour de pH 9 sous surveillance renforcée.[file:2]

📐 **Formule 6.8 — Cycles maximum selon la silice**  
Cycles max = Solubilité silice retenue / Silice eau d’appoint.[file:2]

### 6.2.4 Indice Larson-Skold

L’indice Larson-Skold est utile pour compléter l’analyse de corrosion lorsque les chlorures et sulfates deviennent prépondérants par rapport à l’alcalinité carbonatée.[file:4][file:2] Il apporte une lecture complémentaire là où LSI et RSI ne suffisent plus à expliquer la corrosion localisée de certains matériaux.[file:4][file:8]

📐 **Formule 6.9 — Larson-Skold**  
Larson-Skold = ([Cl⁻] + [SO₄²⁻]) / ([HCO₃⁻] + [CO₃²⁻]) en meq/L.[file:4]

| Larson-Skold | Lecture | Action |
|---|---|---|
| < 0,8 | Risque faible [file:4] | Surveillance |
| 0,8–1,2 | Risque modéré [file:4] | Contrôler matériaux et chimie |
| > 1,2 | Risque élevé [file:4] | Ajuster chimie, matériaux, stratégie anticorrosion |

### 6.2.5 KPI de stabilité recommandés

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---|---|---|---|---|
| pH distribution | - | 7,0–8,2 [file:2][file:1] | 6,7–7,0 ou 8,2–8,5 [file:2] | < 6,7 ou > 8,5 [file:2] | Ajuster neutralisation / reminéralisation |
| LSI exploitation | - | -0,3 à +0,2 [file:2][file:1] | -0,7 à -0,3 ou +0,2 à +0,7 [file:2] | < -0,7 ou > +0,7 [file:2] | Corriger pH / TAC / Ca |
| RSI | - | 6,0–7,5 [file:2][file:8] | 5,5–6,0 ou 7,5 [file:2] | < 5,5 ou > 7,5 [file:2] | Vérifier stabilité et dépôts |
| TAC | mg/L CaCO₃ | 40–120 [file:1] | 25–40 ou 120–180 [file:1] | < 25 ou > 180 [file:1] | Revoir capacité tampon |
| Calcium | mg/L | 20–80 [file:1] | 10–20 ou 80–120 [file:1] | < 10 ou > 120 [file:1] | Revoir reminéralisation |
| Silice recirculée | mg/L SiO₂ | < 100 [file:2] | 100–150 [file:2] | > 150 [file:2] | Réduire cycles / ajuster purge |
| Chlorures | mg/L | < 100 [file:2] | 100–250 [file:2] | > 250 [file:2] | Vérifier corrosion / matériaux |

🌳 **Arbre 6-A — Lecture rapide stabilité**  
1. Mesurer pH, TAC, calcium, TDS et température.[file:2]  
2. Calculer LSI et RSI.[file:2][file:8]  
3. Si LSI < -0,3, rechercher faible TAC, CO₂ libre, chlorures, sulfates et déficit de reminéralisation.[file:2][file:1]  
4. Si LSI > +0,3, vérifier Ca, TAC, température, cycles de concentration et dérive de consigne.[file:2]  
5. En zone stable, confirmer avec le retour terrain, les matériaux et l’évolution réseau.[file:2][file:8]

## 6.3 Stratégies de correction

Les leviers principaux de stabilisation sont l’ajustement du pH, de l’alcalinité, de la dureté calcique, le dégazage du CO₂, la reminéralisation sur calcite ou à la chaux et, lorsque nécessaire, l’emploi d’inhibiteurs adaptés.[file:2][file:8][file:1] En exploitation, l’objectif n’est pas un zéro théorique absolu, mais une couche protectrice fine, adhérente et peu soluble, sans sur-précipitation pénalisante pour l’hydraulique ou les échangeurs.[file:2][file:8]

### 6.3.1 Neutralisation et reminéralisation

| Méthode | Effet recherché | Cas d’usage | Avantage | Limite |
|---|---|---|---|---|
| Aération / dégazage | Éliminer une partie du CO₂, relever le pH [file:2] | Eaux acides à CO₂ libre [file:2] | Sans réactif | Efficacité limitée selon l’eau [file:2] |
| Soude (NaOH) | Relever le pH et l’alcalinité équivalente [file:2] | Ajustement fin | Réglage précis | Risque de surdosage [file:2] |
| Chaux (Ca(OH)₂) | Relever pH, alcalinité et calcium [file:1][file:2] | Correction économique | Bon rendement alcalin | Manipulation plus contraignante [file:2] |
| Carbonate / bicarbonate | Renforcer le pouvoir tampon [file:2][file:1] | Stabilisation douce | Souple | Peut augmenter TDS [file:2] |
| Filtre calcite | Dissolution CaCO₃ → hausse Ca²⁺, HCO₃⁻ et pH [file:1] | Eaux douces, eaux dessalées | Reminéralisation douce | Dépend du CO₂ et du temps de contact [file:1][file:2] |

📐 **Formule 6.10 — Besoin alcalin simplifié**  
Dose réactif (mg/L) = (Alcalinité cible − alcalinité initiale) / facteur d’apport.[file:1][file:2]

Pour les filtres calcite, le temps de contact hydraulique visé est d’environ 10 minutes ou plus pour des eaux très faiblement minéralisées, sous validation site.[file:1] Le pilotage doit toujours être validé par mesures pH, TAC et calcium en sortie, puis confirmé au réseau, car une correction satisfaisante sur le papier peut devenir instable après mélange, stockage ou variations saisonnières.[file:1]

⚠️ Corriger seulement le pH sans relever réellement l’alcalinité déplace souvent le problème au lieu de stabiliser durablement l’eau.[file:1][file:8]

### 6.3.2 Anti-tartres

Dans les circuits industriels, l’entartrage peut provenir d’autres sels que le carbonate de calcium, notamment la silice, le sulfate de calcium ou certains phosphates.[file:2][file:8] Le conditionnement chimique et les anti-tartres sont alors utilisés pour limiter la précipitation ou l’adhérence des cristaux lorsque les contraintes d’usage le permettent.[file:8][file:2]

| Famille | Cible | Limite principale |
|---|---|---|
| Phosphonates | Carbonates, sulfates [file:2] | Peu efficaces sur la silice [file:2] |
| Polymères dispersants | Colloïdes, sels, microcristaux [file:2] | Sensibles au pH et au contexte chimique [file:2] |
| Inhibiteurs spécifiques | BaSO₄, SrSO₄, cas particuliers [file:2] | Coût élevé [file:2] |

📐 **Formule 6.11 — Dose d’anti-tartre**  
Dose (kg/j) = Q (m³/j) × C_dose (mg/L) / 10⁶.[file:2]

### 6.3.3 Anticorrosion

Lorsque la seule stabilisation calcocarbonique n’est pas suffisante, la protection peut être complétée par des traitements filmogènes, des inhibiteurs, des revêtements ou des protections électrochimiques.[file:8][file:2] En réseau AEP, l’orthophosphate peut être utilisé dans certaines stratégies de maîtrise du relargage des métaux, en complément d’une eau déjà rapprochée de l’équilibre.[file:1]

| Méthode | Cible | Limite / vigilance |
|---|---|---|
| Orthophosphate | Pb, Cu, certains réseaux sensibles [file:1][file:2] | Ciblé 1–3 mg/L PO₄, max 5 mg/L PO₄ [file:1] |
| Polyphosphate | Séquestration Fe/Mn plutôt qu’inhibition principale [file:2][file:1] | À ne pas confondre avec orthophosphate filmogène |
| Protection cathodique | Acier, fonte [file:2][file:8] | Coût et maintenance |
| Revêtements | Tous matériaux selon contexte [file:2][file:8] | Maintenance et compatibilité |

### 6.3.4 Tableau de choix opérationnel

| Situation | Correction privilégiée | Alternative | Référence croisée |
|---|---|---|---|
| Eau agressive post-OI | Reminéralisation chaux + CO₂ [file:8][file:1] | Filtre neutralisant [file:8] | Partie 5.7 [file:8] |
| Réseau fonte avec eaux rouges | Correction calcocarbonique et contrôle corrosion [file:8] | Réhabilitation / revêtement [file:8] | Partie 2.5 [file:8] |
| Circuit refroidissement entartrant | Réduction sursaturation + anti-tartre + purge [file:8][file:2] | Adoucissement appoint | Partie 13.1 [file:8] |
| Corrosion localisée persistante | Analyse matériaux + coupons + inhibiteur ciblé [file:8] | Protection cathodique [file:8] | Partie 10.5 [file:8] |
| Eau chaude sanitaire agressive | Ajustement chimie + hydraulique + matériaux [file:8] | Séparation matériaux / reprise partielle | Partie 10.6 [file:8] |

🛡️ **Sécurité 6-S1 — Manipulation des réactifs**  
La soude, la chaux, les acides minéraux, le CO₂ et les solutions phosphatées exigent EPI, bac de rétention, séparation des incompatibilités et procédure validée de dilution ou d’injection.[file:2][file:8] En local confiné, le CO₂ impose ventilation et détection adaptées, et toute intervention sur réseau chaud ou corrodé doit intégrer les risques de brûlure, rupture mécanique et dégagement gazeux.[file:8]

## 6.4 Cas des réseaux industriels et sanitaires

Les réseaux industriels cumulent souvent des contraintes plus fortes que l’eau potable : températures variables, concentration par évaporation, cycles élevés, vitesse locale défavorable, présence de silice, phosphates, sulfates, chlorures et additifs de traitement.[file:2][file:8] La lecture du seul LSI y est encore plus insuffisante qu’en AEP.[file:2][file:8]

### 6.4.1 Circuits chauds, chaudières et ECS

L’augmentation de température réduit la solubilité du CaCO₃ et accélère la précipitation si l’eau est déjà proche de la saturation.[file:2][file:8] En ECS, la corrosion est souvent multifactorielle, combinant qualité d’eau, température, stagnation, couples galvaniques et déséquilibre hydraulique.[file:8]

| Système | Risque principal | Paramètres dominants |
|---|---|---|
| Boucle ECS | Corrosion + dépôt + risque sanitaire [file:8] | Température, stagnation, matériaux, LSI à T réelle [file:8] |
| Chaudière / eau chaude | Dépôts et corrosion sous dépôt [file:8][file:2] | Dureté résiduelle, désaération, température [file:8] |
| Échangeur chaud | Perte d’échange thermique [file:8][file:2] | Sursaturation locale, vitesse, purge, T [file:8] |

### 6.4.2 Tours de refroidissement

Les tours aéroréfrigérantes sont sensibles à la concentration des sels, à la silice et au produit calcium × sulfate.[file:2][file:8] Les cycles de concentration y sont un paramètre de pilotage majeur.[file:2]

📐 **Formule 6.12 — Cycles de concentration**  
Cycles = Conductivité recirculée / Conductivité appoint, ou chlorures recirculés / chlorures appoint.[file:2]

📐 **Formule 6.13 — Critère simplifié sulfate de calcium**  
Ca × SO₄ < 500 000, avec concentrations recirculées exprimées en ppm.[file:2]

| Paramètre | Normal | Alerte | Critique |
|---|---|---|---|
| Cycles de concentration | 2,5–5 [file:2] | 5–7 [file:2] | > 7 [file:2] |
| Silice recirculée | < 100 mg/L [file:2] | 100–150 mg/L [file:2] | > 150 mg/L [file:2] |
| Produit Ca × SO₄ | < 400 000 [file:2] | 400–500 k [file:2] | > 500 k [file:2] |

### 6.4.3 Réseaux process, membranes et concentrats

Les concentrats de NF/OI cumulent souvent hausse de calcium, alcalinité, sulfates et silice, de sorte qu’une eau d’alimentation acceptable peut devenir fortement entartrante dans le concentrat.[file:2] Le recalcul des indices et des critères doit donc se faire sur le point sensible réel, et non sur la seule eau d’appoint ou le perméat.[file:2][file:8]

### 6.4.4 Suivi par coupons et inspection ciblée

Le suivi par coupons reste un outil robuste lorsque les indices n’expliquent plus les dégradations observées.[file:8] Il permet de quantifier une vitesse de corrosion représentative du site si le coupon est placé dans une zone hydraulique pertinente et si le nettoyage avant pesée est standardisé.[file:8]

📐 **Formule 6.14 — Vitesse de corrosion par coupon**  
Vcorr = K × m / (A × t × ρ). [file:8]

## 6.5 Exemples chiffrés de calcul et de correction

### 6.5.1 Exemple A — Eau agressive en réseau AEP

Données : pH 6,7 ; alcalinité 45 mg/L CaCO₃ ; dureté calcique 35 mg/L CaCO₃ ; TDS 180 mg/L ; température 15 °C ; LSI calculé = -0,8.[file:2] La lecture est celle d’une eau agressive, peu tamponnée, susceptible d’attaquer les matériaux et de dissoudre les couches carbonatées protectrices.[file:2]

Action proposée : relever l’alcalinité vers 75 mg/L CaCO₃ et le pH vers 7,3–7,5, puis vérifier le RSI et le retour terrain sous 48 à 72 h.[file:2]

### 6.5.2 Exemple B — Eau entartrante en production ECS

Données : pH 8,4 ; TAC 180 mg/L CaCO₃ ; calcium 90 mg/L CaCO₃ ; température 55 °C ; LSI 0,9.[file:2] La lecture est un risque élevé de précipitation carbonatée sur échangeur et ballons.[file:2]

Action proposée : réduire légèrement la dureté ou la surchauffe, abaisser la consigne de pH et surveiller température et perte de charge.[file:2]

### 6.5.3 Exemple C — Tour de refroidissement, silice limitante

Données : silice appoint 35 mg/L SiO₂ ; solubilité retenue à pH d’exploitation 150 mg/L SiO₂.[file:2] Le calcul donne cycles max ≈ 150 / 35 = 4,3, au-delà desquels le risque de dépôt siliceux devient marqué selon l’hypothèse retenue.[file:2]

### 6.5.4 Exemple D — Produit Ca × SO₄ en circuit ouvert

Données recirculées : calcium 700 ppm ; sulfates 600 ppm.[file:2] Le produit vaut 420 000, soit une zone d’alerte proche de la limite empirique 500 000.[file:2]

### 6.5.5 Exemple SAUR — Reminéralisation après OI AEP

Contexte : eau perméat très agressive en sortie d’osmose inverse, corrosion observée sur réseau aval.[file:8] Diagnostic : déficit de calcium et d’alcalinité, absence de couche protectrice carbonate.[file:8] Solution : correction par reminéralisation et réajustement du pH, avec stabilisation du LSI dans la zone cible.[file:8]

### 6.5.6 Exemple SAUR — Boucle ECS d’ERP

Contexte : retours ECS trop froids, dépôts calcaires et microfuites répétées sur organes terminaux.[file:8] Diagnostic : combinaison entre entartrage, stagnation locale et hétérogénéité hydraulique.[file:8] Solution : détartrage ciblé, rééquilibrage de boucle, reprise de consigne thermique et vérification de stabilité de l’eau.[file:8]

### 6.5.7 Exemple SAUR — Eau industrielle chlorurée sur skid inox

Contexte : corrosion localisée sur ligne inox malgré un LSI proche de l’équilibre.[file:8] Diagnostic : chlorures élevés, zones mortes et échauffement local, ce qui confirme que les indices calco-carboniques ne suffisent pas à eux seuls à expliquer le dommage.[file:8]

## 6.6 Fiches terrain consolidées

### FICHE 6-T1 — Lecture rapide TH / TAC / CO₂

- **Symptômes** : pH instable, eaux rouges, dépôts blancs sur vannes, consommation anormale de chlore résiduel.[file:8]
- **Diagnostic** : mesurer pH, TH, TAC, température et conductivité ; vérifier si l’eau sort d’un procédé de décarbonatation, d’osmose inverse ou de reminéralisation ; calculer LSI et RSI avant et après correction.[file:8]
- **Actions** : ajuster la dose de chaux/CO₂ ou de neutralisant, vérifier la cohérence analytique et le mélange.[file:8]
- **Piège terrain** : un LSI correct en usine n’exclut pas une dérive en réseau si dégazage, température ou temps de séjour évoluent.[file:8]

### FICHE 6-T2 — Interprétation LSI / RSI

- **Symptômes** : dépôts blancs, baisse de débit, vannes dures, corrosion interne, coloration.[file:8]
- **Diagnostic** : mesurer pH, TAC, calcium, température et TDS ; calculer pHs puis LSI/RSI ; comparer aux observations réelles ; vérifier matériaux homogènes ou couples galvaniques.[file:8]
- **Actions** : si LSI très négatif, reminéraliser ou corriger pH ; si LSI très positif, réduire la sursaturation ; si résultats contradictoires, lancer coupons ou inspection ciblée.[file:8]

### FICHE 6-T3 — Choix de stratégie corrective

- **Symptômes** : fuites, coloration, dépôts, plaintes usagers, surconsommation énergétique.[file:8]
- **Diagnostic** : identifier la dominante corrosion / entartrage / alternance ; vérifier matériaux ; calculer LSI/RSI et analyser le CO₂ libre ; relever température, vitesses et stagnations.[file:8]
- **Action** : hiérarchiser d’abord la chimie de l’eau, puis les protections physiques, puis les solutions spécifiques matériaux.[file:8]

### FICHE 6-T4 — Suivi par coupons de corrosion

- **Symptômes** : fuites récurrentes, perte d’épaisseur, corrosion localisée non expliquée par les seuls indices.[file:8]
- **Diagnostic** : installer un porte-coupons en zone représentative, mesurer les paramètres pendant l’exposition, peser avant/après nettoyage normalisé.[file:8]
- **Action** : utiliser les résultats pour ajuster chimie, programme inhibiteur ou matériaux.[file:8]

### FICHE 6-T5 — Contrôle circuit chaud / refroidissement

- **Symptômes** : hausse des pertes de charge, dérive énergétique, dégradation locale d’échangeur.[file:8]
- **Diagnostic** : comparer températures aller/retour, contrôler purges et cycles, recalculer LSI/RSI à la température réelle, inspecter les points chauds.[file:8]
- **Action** : renforcer les purges, ajuster le conditionnement chimique, programmer détartrage ou inspection.[file:8]

### FICHE 6-T6 — Eau agressive en sortie usine AEP

- **Symptômes** : LSI négatif, TAC faible, corrosion ou plaintes au réseau.[file:1]
- **Diagnostic** : vérifier pH, TAC, calcium, TDS, température et cohérence du pHs utilisé.[file:1]
- **Action** : renforcer reminéralisation, corriger hydraulique du filtre calcite, confirmer au réseau.[file:1]
- **Piège terrain** : corriger uniquement le pH sans relever réellement l’alcalinité.[file:1]

### FICHE 6-T7 — Filtre calcite inefficace

- **Symptômes** : faible gain en calcium/TAC, turbidité aval, perte de charge croissante.[file:1]
- **Diagnostic** : vérifier temps de contact, lavage, état du média et disponibilité en CO₂.[file:1]
- **Action** : recharger le média, corriger le débit, revoir lavage et recarbonatation.[file:1]

### FICHE 6-T8 — Corrosion cuivre / goût métallique

- **Symptômes** : plaintes, Cu/Fe au robinet, coloration, goût métallique.[file:1]
- **Diagnostic** : vérifier stagnation, LSI, chlore, chlorures et historique matériaux.[file:1]
- **Action** : stabiliser l’eau, limiter les dérives oxydantes, affiner la stratégie de maîtrise de la corrosion.[file:1]

### FICHE 6-T9 — Surentartrage chez abonnés

- **Symptômes** : dépôts blancs, baisse de débit, encrassement d’organes terminaux.[file:1]
- **Diagnostic** : vérifier LSI, RSI, calcium, TAC et température.[file:1]
- **Action** : réduire la sursaturation et confirmer en points hauts et bas du réseau.[file:1]

### FICHE 6-T10 — Changement de ressource ou de traitement

- **Symptômes** : dérive métaux, goût, couleur, dépôts après modification usine.[file:1]
- **Diagnostic** : comparer avant/après sur pH, LSI, Fe, Cu, Pb, chlorures, sulfates, conductivité et chlore.[file:1]
- **Action** : mettre en place un suivi renforcé sur plusieurs semaines et ajuster progressivement.[file:1]

## 6.7 Protocoles terrain

### Protocole 6-P1 — Suivi par coupons de corrosion

1. Choisir un matériau représentatif du réseau.[file:8]
2. Positionner le coupon dans une zone hydraulique représentative.[file:8]
3. Relever date, débit, température, pH, conductivité, chlore ou oxygène.[file:8]
4. Déposer après la durée définie, nettoyer selon le protocole site, peser.[file:8]
5. Calculer la vitesse de corrosion et comparer au seuil interne d’acceptation.[file:8]
6. Corréler aux résultats LSI/RSI et aux observations visuelles.[file:8]

### Protocole 6-P2 — Contrôle de dérive calcocarbonique réseau

1. Prélever en sortie usine, réservoir et extrémité réseau.[file:8]
2. Mesurer pH, TAC, TH, température et conductivité.[file:8]
3. Calculer LSI et RSI à chaque point.[file:8]
4. Rechercher un effet temps de séjour, dégazage ou rééquilibrage.[file:8]
5. Ajuster la correction usine puis recontrôler sous 24 à 72 h.[file:8]

### Protocole 6-P3 — Mesure simplifiée du CO₂ libre

1. Prélever sans agitation excessive.[file:8]
2. Mesurer le pH immédiatement.[file:8]
3. Réaliser le dosage interne du site sans délai prolongé.[file:8]
4. Comparer aux points amont et aval de correction.[file:8]
5. Interpréter avec le TAC et la température.[file:8]
6. Vérifier la cohérence avec la dérive LSI observée.[file:8]

### Protocole 6-P4 — Inspection des dépôts sur organe ou échangeur

1. Identifier la zone de dépôt dominante.[file:8]
2. Photographier, décrire couleur, dureté, adhérence et localisation.[file:8]
3. Comparer aux conditions hydrauliques et thermiques.[file:8]
4. Rechercher si le dépôt est carbonaté, mixte, ferrique ou siliceux.[file:8]
5. Ajuster ensuite la stratégie : purge, acidification, anti-tartre, inspection corrosion sous dépôt.[file:8]

### Protocole 6-P5 — Contrôle rapide boucle ECS

1. Relever température départ, retour et points terminaux.[file:8]
2. Identifier les zones de stagnation et bras morts.[file:8]
3. Vérifier matériaux et remplacements partiels récents.[file:8]
4. Contrôler pH, TAC, dureté et état des dépôts.[file:8]
5. Décider rééquilibrage hydraulique, détartrage, correction chimique ou reprise partielle réseau.[file:8]

### Protocole 6-P6 — Vérification anti-tartre en circuit industriel

1. Vérifier le débit réel de pompe doseuse.[file:8]
2. Contrôler niveau produit, densité et consigne d’injection.[file:8]
3. Comparer dosage réel au débit d’appoint et aux cycles de concentration.[file:8]
4. Examiner les dépôts récents et la dérive de pertes de charge.[file:8]
5. Ajuster la dose et recontrôler après un cycle complet d’exploitation.[file:8]

## 6.8 Outils numériques recommandés

Les outils numériques servent à pré-diagnostiquer rapidement une dérive, à sécuriser les calculs répétitifs et à homogénéiser les pratiques terrain.[file:8] Ils ne remplacent pas un contrôle analytique fiable ni l’expertise d’interprétation du site.[file:8]

### 6.8.1 Templates Excel utiles

| Template | Usage principal | Entrées | Sorties |
|---|---|---|---|
| Calculateur LSI / RSI | Diagnostic rapide AEP / industrie [file:8] | pH, T, Ca, TAC, TDS [file:8] | pHs, LSI, RSI, alerte [file:8] |
| Besoin de neutralisation | Pilotage injection [file:8] | Q, alcalinité cible, alcalinité mesurée [file:8] | Besoin simplifié, écart [file:8] |
| Suivi coupons | Historique corrosion [file:8] | Masse avant/après, surface, durée [file:8] | Vitesse de corrosion [file:8] |
| Circuit chaud | Lecture dérive thermique [file:8] | T aller/retour, ΔP, conductivité [file:8] | Dérive échange, alerte tartre [file:8] |
| Post-OI reminéralisation | Stabilisation aval membranes [file:8] | Perméat, Ca, TAC, CO₂, pH [file:8] | État de stabilité, action [file:8] |

### 6.8.2 Script Python type — Lecture rapide LSI / RSI

```python
import math

def quickread(pH, pHs):
    lsi = round(pH - pHs, 2)
    rsi = round(2 * pHs - pH, 2)
    if lsi < -0.5:
        state = "corrosive"
    elif lsi > 0.5:
        state = "entartrante"
    else:
        state = "stable"
    return {"LSI": lsi, "RSI": rsi, "etat": state}

print(quickread(7.8, 7.4))
```
[file:8]

### 6.8.3 Règles d’usage

- Utiliser ces outils pour pré-diagnostiquer, jamais pour remplacer un contrôle analytique fiable.[file:8]
- Documenter les unités choisies dès la première ligne de calcul.[file:8][file:1]
- Recalculer systématiquement à la température la plus représentative du point sensible.[file:8]

## Annexe A — Réglementation et normes

Cette annexe regroupe les éléments réglementaires et normatifs mobilisés dans la stabilisation des eaux vis-à-vis de la corrosion, de l’entartrage et de la compatibilité matériaux, en priorité pour l’AEP.[file:1]

### A.1 Cadre UE et France

| Référence | Paramètre | Valeur / principe |
|---|---|---|
| Directive (UE) 2020/2184 | Plomb | 5 µg/L au point de mise en distribution, applicable en 2036 [file:1] |
| Directive (UE) 2020/2184 | Cuivre | 2 mg/L [file:1] |
| Directive (UE) 2020/2184 | Nickel | 0,020 mg/L [file:1] |
| Arrêté du 11 janvier 2007 modifié | Plomb | 10 µg/L au robinet du consommateur jusqu’en 2036 [file:1] |
| Arrêté du 11 janvier 2007 modifié | Cuivre | 2 mg/L [file:1] |
| Arrêté du 11 janvier 2007 modifié | Nickel | 0,020 mg/L [file:1] |
| Arrêté du 11 janvier 2007 modifié | Orthophosphate | ≤ 5 mg/L PO₄ pour inhibiteurs de corrosion [file:1] |

### A.2 Normes techniques à citer dans la publication

| Norme | Objet | Application dans la Partie 6 |
|---|---|---|
| NF EN 12502 | Corrosion des métaux et alliages en contact avec l’eau [file:1] | Lecture matériaux et corrosion réseau |
| NF EN ISO 10523 | Détermination du pH avec prise en compte de la force ionique [file:1] | Correction du pHs lorsque TDS élevés |
| NF EN 206 | Durabilité des bétons [file:1] | Vigilance pH et CO₂ libre vis-à-vis du béton |
| NF DTU 60.1 | Installations de plomberie, cuivre [file:1] | Vigilance sur eaux agressives vis-à-vis du cuivre |

### A.3 Seuils pratiques AEP à retenir

| Paramètre | Normal | Alerte | Critique |
|---|---|---|---|
| LSI sortie usine acier / fonte | -0,2 à +0,2 [file:1] | -0,5 à -0,2 ou +0,2 à +0,5 [file:1] | < -0,5 ou > +0,5 [file:1] |
| LSI réseau cuivre | -0,1 à +0,1 [file:1] | -0,3 à -0,1 ou +0,1 à +0,3 [file:1] | < -0,3 ou > +0,3 [file:1] |
| pH réseau | 7,0–8,2 [file:1] | 6,8–7,0 ou 8,2–8,5 [file:1] | < 6,8 ou > 8,5 [file:1] |
| TAC | 40–120 mg/L CaCO₃ [file:1] | 25–40 ou 120–180 [file:1] | < 25 ou > 180 [file:1] |
| Calcium | 20–80 mg/L [file:1] | 10–20 ou 80–120 [file:1] | < 10 ou > 120 [file:1] |
| CO₂ libre béton | < 10 mg/L souhaitable [file:1] | proche 10 [file:1] | > 10 mg/L [file:1] |

## Annexe B — Sécurité HSE

### B.1 Manipulation des réactifs

| Réactif / situation | Risques | Mesures de prévention |
|---|---|---|
| Chaux | Brûlures chimiques, projections [file:8][file:2] | Gants, lunettes, écran facial, rétention [file:8][file:2] |
| Soude | Corrosive, dilution exothermique [file:8][file:2] | Ajouter la soude à l’eau, jamais l’inverse [file:2] |
| CO₂ | Asphyxie en local confiné [file:8][file:2] | Ventilation, détection gaz, contrôle local [file:8] |
| Acides | Brûlures, dégagements gazeux, réaction violente [file:8][file:2] | Toujours verser l’acide dans l’eau, jamais l’inverse [file:2] |
| Solutions phosphatées | Incompatibilités avec oxydants forts [file:1][file:2] | Stockage séparé, contrôle point d’injection [file:1] |

### B.2 Interventions sur réseaux

- Consigner thermiquement et hydrauliquement avant ouverture d’un réseau chaud ou corrodé.[file:8]
- Vérifier l’absence de point chaud résiduel, de gaz piégé et de pression résiduelle.[file:8]
- Identifier les couples galvaniques avant tout remplacement partiel de tronçon.[file:8]
- Tenir compte du risque de rupture mécanique sur réseau déjà aminci par corrosion.[file:8]

## Glossaire

| Terme | Définition |
|---|---|
| AEP | Alimentation en eau potable [file:1] |
| TH | Titre hydrotimétrique, dureté totale [file:2][file:8] |
| TAC | Titre alcalimétrique complet, pouvoir tampon carbonaté [file:2][file:8] |
| pHs | pH de saturation du carbonate de calcium [file:2][file:1] |
| LSI | Indice de Langelier [file:2][file:8] |
| RSI | Indice de Ryznar [file:2][file:8] |
| CO₂ libre | Fraction dissoute participant à l’agressivité [file:2][file:8] |
| Eau agressive | Eau sous-saturée en CaCO₃, tendance corrosive [file:8] |
| Eau entartrante | Eau sursaturée, tendance aux dépôts [file:8] |
| Reminéralisation | Correction par apport d’alcalinité, calcium et/ou CO₂ [file:8][file:1] |
| Orthophosphate | Inhibiteur filmogène utilisé dans certaines stratégies réseau [file:1][file:2] |
| Polyphosphate | Séquestrant, non assimilable à un inhibiteur principal Pb/Cu [file:2] |
| Coupon corrosion | Éprouvette métallique de suivi corrosion [file:8] |
| Cycles de concentration | Rapport concentration recirculée / appoint [file:2][file:8] |
| Scaling | Formation de dépôts minéraux [file:2] |
| Corrosion galvanique | Corrosion liée à l’association de métaux différents [file:2][file:8] |
| Boucle ECS | Circuit d’eau chaude sanitaire recirculé [file:8] |

## Index des formules

| N° | Formule | Objet | Source principale |
|---|---|---|---|
| 6.1 | 1 °f = 10 mg/L CaCO₃ | Conversion dureté | [file:2][file:1] |
| 6.2 | TAC mmol/L = TAC mg/L CaCO₃ / 50 | Conversion TAC | [file:2][file:1] |
| 6.3 | Ca hardness = Ca × 2,497 | Dureté calcique | [file:2][file:1] |
| 6.4 | CaCO₃ + CO₂ + H₂O → Ca²⁺ + 2HCO₃⁻ | Dissolution calcite | [file:1][file:8] |
| 6.5 | LSI = pH − pHs | Tendance entartrage/corrosion | [file:2][file:1] |
| 6.6 | pHs = pH − LSI | Recalcul pHs | [file:2] |
| 6.7 | RSI = 2 × pHs − pH | Stabilité Ryznar | [file:2][file:1] |
| 6.8 | Cycles max = Solubilité silice / Silice appoint | Critère silice | [file:2] |
| 6.9 | Larson-Skold = (Cl + SO₄)/(HCO₃ + CO₃) | Risque chlorures/sulfates | [file:4] |
| 6.10 | Dose = (alc cible − alc initiale)/facteur | Besoin alcalin simplifié | [file:1][file:2] |
| 6.11 | Dose antitartre = Q × C / 10⁶ | Injection antitartre | [file:2] |
| 6.12 | Cycles = C recirc / C appoint | Concentration circuit | [file:2] |
| 6.13 | Ca × SO₄ < 500 000 | Critère gypse simplifié | [file:2] |
| 6.14 | Vcorr = K × m / (A × t × ρ) | Coupon corrosion | [file:8] |

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Perplexity | Création initiale de la Partie 6 [file:8][file:9] |
| REV2 | 21/05/2026 | Perplexity | Ajout fiches terrain, KPI, exemples [file:7] |
| REV2_AEP | 21/05/2026 | Perplexity | Ajout réglementation UE/FR, pHs corrigé, seuils matériaux, arbres AEP [file:1] |
| REV3 | 21/05/2026 | Perplexity | Ajout outils numériques, protocoles, arbres de décision, exemples SAUR, sécurité renforcée [file:8] |
| REV4 | 21/05/2026 | Anthony P. | Ajout formules indexées, Larson-Skold, cycles de concentration [file:4] |
| REV5 | 21/05/2026 | Anthony P. | Structuration opérationnelle orientée exploitation [file:5] |
| REV6 | 24/05/2026 | Anthony P. | Consolidation structure REV6-1 + réglementation AEP + outils REV3 + formules REV4 + harmonisation finale prête à publication [file:2][file:1][file:8][file:4][file:5] |

## Checklist de validation finale

- 10 fiches terrain consolidées intégrées.[file:8][file:1]
- 6 protocoles terrain intégrés depuis REV3.[file:8]
- Outils numériques Excel et Python intégrés.[file:8]
- Réglementation UE/FR et seuils AEP intégrés en Annexe A.[file:1]
- Encadrés HSE consolidés en Annexe B.[file:8][file:2]
- Formules harmonisées et indexées.[file:2][file:4][file:1]
- Seuils LSI/RSI et KPI stabilisés pour publication.[file:2][file:1]
