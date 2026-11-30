# Partie 6 — Dossier Corrosion, entartrage et stabilisation

## 6.1 Physico-chimie de la carbonatation (TH, TAC, CO2, indices)

La stabilisation d’une eau vise à maîtriser son **équilibre calcocarbonique** afin de limiter à la fois la corrosion des matériaux et l’entartrage des ouvrages. La correction de pH, la neutralisation et la reminéralisation sont utilisées en eau potable et en eau industrielle pour ajuster cet équilibre et favoriser, lorsque c’est recherché, la formation d’une couche protectrice carbonatée sur les conduites. [web:391][page:1]

La neutralisation-reminéralisation concerne directement la protection sanitaire et patrimoniale des réseaux, notamment pour limiter la dissolution du plomb ou du cuivre, réduire les phénomènes d’« eaux rouges », préserver le résiduel de chlore et éviter l’augmentation des pertes de charge liées aux dépôts. [page:1]

### 6.1.1 Paramètres clés

| Paramètre | Unité | Rôle opérationnel |
|---|---:|---|
| pH | — | Indicateur central de l’équilibre acido-basique et de la tendance corrosion/entartrage [web:391][page:1] |
| TH (titre hydrotimétrique) | °f ou mg/L CaCO3 | Traduit la dureté, donc la disponibilité en calcium et magnésium pour les équilibres de précipitation [web:391] |
| TAC (alcalinité) | °f ou mg/L CaCO3 | Représente le pouvoir tampon carbonaté et intervient dans le calcul du pHs [web:391] |
| CO2 libre / agressif | mg/L | Favorise la dissolution du carbonate de calcium et donc l’agressivité de l’eau [page:1] |
| Température | °C | Modifie la solubilité du CaCO3 et donc les indices de stabilité [web:391] |
| TDS / salinité | mg/L | Influence le calcul du pHs et les phénomènes électrochimiques [web:391] |

### 6.1.2 Rappels de conversion utiles

- 1 °f = 10 mg/L CaCO3. [web:391]
- Calcium exprimé en CaCO3 : 
  \[
  Ca_{(mg/L\ en\ CaCO_3)} = Ca^{2+}_{(mg/L)} \times \frac{100}{40.08}
  \]
- Alcalinité exprimée en CaCO3 : conversion nécessaire pour l’usage des abaques et méthodes classiques de Langelier. [web:391]

### 6.1.3 Réactions utiles

La reminéralisation classique par chaux et CO2 repose sur la mise à l’équilibre du système carbonaté afin de former une eau stable et non agressive. Le gaz carbonique est utilisé en reminéralisation d’eau potable en combinaison avec la chaux, mais aussi en neutralisation de différents effluents et en acidification avant membrane. [web:408][page:1]

Réactions de principe :

\[
CO_2 + H_2O \rightleftharpoons H_2CO_3 \rightleftharpoons HCO_3^- + H^+ \rightleftharpoons CO_3^{2-} + 2H^+
\]

\[
CaCO_3 + CO_2 + H_2O \rightleftharpoons Ca^{2+} + 2HCO_3^-
\]

### 6.1.4 Objectif d’exploitation

En pratique, l’objectif n’est pas d’obtenir une eau strictement à saturation théorique dans tous les cas, mais une eau suffisamment stabilisée pour limiter la corrosion sans générer un entartrage excessif des réseaux, des échangeurs ou des organes hydrauliques. [page:1][web:410]

🔧 **FICHE TERRAIN 6-T1 — Lecture rapide TH/TAC/CO2**

**🔴 Symptômes**  
pH instable, eaux rouges, dépôts blancs sur vannes, consommation inhabituelle de chlore résiduel.

**🔍 Diagnostic**  
1. Mesurer pH, TH, TAC, température et conductivité.  
2. Vérifier si l’eau sort d’un procédé de décarbonatation, d’osmose inverse ou de reminéralisation.  
3. Calculer LSI et RSI avant et après correction.  
4. Contrôler les points singuliers : réservoirs, zones de stagnation, extrémités de réseau.

**✅ Actions**  
Ajuster la dose de chaux/CO2 ou de neutralisant, vérifier la cohérence analytique TH/TAC/pH, contrôler les injections et le mélange.

**⚠️ Piège terrain**  
Un LSI correct à l’usine n’exclut pas une dérive en réseau si le dégazage, la température ou les temps de séjour évoluent.

**📊 Référence**  
La correction de l’équilibre calcocarbonique fait partie des étapes majeures du traitement d’eau potable pour protéger ouvrages et conduites. [page:1]

## 6.2 Indices de Langelier, Ryznar et interprétation pratique

L’indice de Langelier compare le pH mesuré au pH de saturation théorique pHs. La méthode de détermination du pHs s’appuie sur l’alcalinité, le calcium exprimé en CaCO3, la température et la salinité. [web:391]

### 6.2.1 Indice de Langelier (LSI)

\[
LSI = pH - pH_s
\]

Interprétation pratique :

| Valeur LSI | Lecture terrain | Risque dominant |
|---|---|---|
| < -0.5 | Eau agressive | Corrosion, dissolution des matériaux, absence de couche protectrice [web:420][web:423] |
| -0.5 à +0.5 | Zone de stabilité visée | Compromis acceptable entre corrosion et entartrage [web:420][page:1] |
| > +0.5 | Eau incrustante | Dépôts carbonatés, pertes de charge, blocages [web:420][page:1] |

### 6.2.2 Indice de Ryznar (RSI)

\[
RSI = 2pH_s - pH
\]

Lecture opérationnelle simplifiée :

| RSI | Interprétation |
|---|---|
| < 6 | Tendance à l’entartrage |
| 6 à 7.5 | Zone modérée / stable |
| > 7.5 | Tendance corrosive |

Le LSI reste un indicateur de **stabilité chimique** et non un prédicteur absolu de corrosion. L’interprétation doit toujours être croisée avec les matériaux, l’oxygène dissous, la vitesse d’écoulement, la salinité, la température et l’historique réseau. [web:420][web:410]

### 6.2.3 Limites des indices

- Ils décrivent surtout l’équilibre calco-carbonique et non toutes les formes de corrosion. [web:420]
- Ils sont moins prédictifs en eau industrielle complexe, en présence de sels non carbonatés, d’inhibiteurs, de chélatants ou de fortes salinités. [page:1][web:410]
- Ils ne remplacent pas le suivi réel des vitesses de corrosion par coupons ou méthodes électrochimiques. [web:411]

### 6.2.4 Exemple chiffré

Données : pH = 7,8 ; pHs = 7,4.

\[
LSI = 7.8 - 7.4 = +0.4
\]

Lecture : eau proche de la stabilité, légèrement incrustante, généralement compatible avec un objectif de protection réseau si l’exploitation ne montre pas de dépôts excessifs. [web:420][page:1]

🔧 **FICHE TERRAIN 6-T2 — Interprétation LSI/RSI**

**🔴 Symptômes**  
Dépôts blancs, baisse de débit, vannes dures, ou au contraire corrosion interne et coloration.

**🔍 Diagnostic**  
1. Mesurer pH, TAC, calcium, température, TDS.  
2. Calculer pHs puis LSI/RSI.  
3. Comparer aux observations physiques du réseau ou de l’équipement.  
4. Vérifier si les matériaux sont homogènes ou s’il existe des couples galvaniques.

**✅ Actions**  
- Si LSI très négatif : reminéraliser ou corriger pH.  
- Si LSI très positif : réduire sursaturation, optimiser dilution ou acidification.  
- Si résultats contradictoires : lancer contrôle par coupons ou inspection ciblée.

**⚠️ Piège terrain**  
Le même LSI n’a pas le même effet sur une conduite fonte, inox, cuivre ou un circuit chaud fortement oxygéné.

**📊 Donnée de référence**  
Zone pratique souvent visée : LSI entre -0,5 et +0,5 selon les objectifs d’exploitation. [web:420]

## 6.3 Stratégies de correction (reminéralisation, anti-tartres, anticorrosion)

Les moyens de lutte contre la corrosion comprennent les revêtements, le maintien des caractéristiques chimiques de l’eau dans une zone favorable, l’ajout d’inhibiteurs de corrosion et la protection cathodique. [page:0]

### 6.3.1 Correction par équilibre de l’eau

La première stratégie consiste à ajuster la chimie de l’eau pour réduire les vitesses de corrosion ou l’entartrage. Cela passe par la neutralisation, la reminéralisation, l’injection de CO2, la chaux, les filtres neutralisants à base de CaCO3, ou l’acidification dans certains circuits industriels et membranaires. [page:1][web:424]

### 6.3.2 Inhibiteurs et traitements filmogènes

Lorsque la formation d’une couche carbonatée protectrice n’est pas suffisante, la protection peut être assurée par des traitements filmogènes à base d’inhibiteurs de corrosion. Cette solution est surtout rencontrée en circuits industriels ou en situations où la seule correction calcocarbonique ne suffit pas. [page:1][page:0]

### 6.3.3 Protection physique et électrochimique

Les revêtements organiques, métalliques ou minéraux, ainsi que la protection cathodique par anodes sacrificielles ou courant imposé, font partie des moyens de référence pour limiter la corrosion sur les équipements et réseaux. [page:0]

### 6.3.4 Anti-tartres et conditionnement chimique

Dans les circuits industriels, l’entartrage peut aussi provenir d’autres sels que le carbonate de calcium. Le conditionnement chimique et les anti-tartres sont alors utilisés pour limiter les dépôts lorsque les contraintes sanitaires sont moins fortes que sur l’eau destinée à la consommation. [page:1]

### 6.3.5 Tableau de choix opérationnel

| Situation | Action prioritaire | Alternative | Référence |
|---|---|---|---|
| Eau agressive post-OI | Reminéralisation chaux + CO2 | Filtre neutralisant | [page:1][web:424] |
| Réseau fonte avec eaux rouges | Correction calcocarbonique + contrôle corrosion | Revêtement / réhabilitation | [page:1][page:0] |
| Circuit refroidissement entartrant | Abaissement sursaturation + anti-tartre | Purges / adoucissement | [page:1] |
| Corrosion localisée persistante | Analyse matériaux + protection cathodique | Inhibiteur ciblé | [page:0] |

🔧 **FICHE TERRAIN 6-T3 — Choix de stratégie de correction**

**🔴 Symptômes**  
Fuites, coloration, dépôts, plaintes usagers, surconsommation énergétique.

**🔍 Diagnostic**  
1. Identifier si le problème dominant est corrosion, entartrage ou alternance des deux.  
2. Vérifier la nature des matériaux.  
3. Calculer LSI/RSI et analyser le CO2 libre.  
4. Relever température, vitesses et zones de stagnation.

**✅ Actions**  
Hiérarchiser : d’abord la chimie de l’eau, puis les protections physiques, puis les solutions spécifiques matériaux.

**⚠️ Piège terrain**  
Traiter un problème de corrosion uniquement par revêtement sans corriger l’eau peut déplacer le problème vers les zones non protégées.

**📊 Référence**  
Les moyens de lutte reconnus incluent revêtements, ajustement de la chimie, inhibiteurs et protection cathodique. [page:0]

## 6.4 Cas des réseaux industriels (chaudières, refroidissement, process)

Les circuits industriels sont particulièrement sensibles à la combinaison chimie de l’eau / température / hydrodynamique. Les eaux de refroidissement et de process exigent une étude spécifique pour choisir le traitement, car les risques de corrosion, de dépôts et d’encrassement dépendent fortement des conditions d’exploitation. [web:389]

### 6.4.1 Paramètres aggravants

D’après les principes de corrosion en traitement de l’eau, la vitesse de circulation, les écarts d’aération, la présence de dépôts, la température et les couples de matériaux peuvent accélérer fortement la corrosion ou la rendre localisée. [web:412][web:415]

### 6.4.2 Cas typiques

| Système | Risque principal | Paramètres dominants |
|---|---|---|
| Réseau eau potable fonte/acier | Corrosion interne, eaux rouges | pH, alcalinité, oxygène, temps de séjour [page:1] |
| Circuit de refroidissement | Entartrage + corrosion + biofilm | cycles de concentration, température, inhibiteurs [web:389][page:0] |
| Chaudière / eau chaude | Dépôts, corrosion sous dépôt | dureté résiduelle, dégazage, température [web:389] |
| Circuit process inox/métaux mixtes | Corrosion localisée / galvanique | chlorures, redox, matériaux, stagnation [web:410][web:415] |

### 6.4.3 Suivi des vitesses de corrosion

Les coupons sont décrits comme la méthode la plus utilisée pour mesurer la vitesse de corrosion sur site, à partir d’éprouvettes de métal de surface et de masse connues. Ils permettent un retour terrain concret, complémentaire des analyses chimiques et des sondes. [web:411]

Autres outils à intégrer dans le suivi :
- coupons massiques ; [web:411]
- analyses chimiques ciblées ; [web:417]
- inspection des dépôts et zones mortes ;
- suivi des conditions hydrauliques et des purges.

🔧 **FICHE TERRAIN 6-T4 — Suivi par coupons de corrosion**

**🔴 Symptômes**  
Fuites récurrentes, perte d’épaisseur, corrosion localisée non expliquée par les seuls indices.

**🔍 Diagnostic**  
1. Installer un porte-coupons dans une zone représentative.  
2. Mesurer débit, température, pH, conductivité pendant l’exposition.  
3. Peser avant/après nettoyage normalisé.  
4. Comparer la vitesse de corrosion aux objectifs de maintenance.

**✅ Actions**  
Utiliser les résultats pour ajuster la chimie d’eau, le programme inhibiteur ou les matériaux.

**⚠️ Piège terrain**  
Un coupon mal positionné dans une zone non représentative sous-estime ou surestime la corrosion réelle.

**📊 Référence**  
Les coupons sont indiqués par SUEZ comme méthode la plus utilisée pour mesurer la vitesse de corrosion. [web:411]

## 6.5 Exemples chiffrés de calcul et de correction

### 6.5.1 Eau post-osmose inverse agressive

Données : pH 6,2 ; TAC 1,5 °f ; calcium 8 mg/L ; T 20 °C.  
Diagnostic : eau très déminéralisée, faiblement tamponnée, forte probabilité d’agressivité vis-à-vis des réseaux aval.  
Action : reminéralisation par lit calcaire ou chaux + CO2 jusqu’à retour dans une zone de stabilité contrôlée. [page:1][web:424]

### 6.5.2 Réseau eau potable avec eaux rouges

Données : plaintes usagers, fer dissous, baisse du chlore résiduel.  
Diagnostic : corrosion des conduites fonte ou acier, cohérente avec les risques cités par SUEZ lorsque l’équilibre calcocarbonique n’est pas corrigé. [page:1]

Action prioritaire : vérifier pH, TAC, calcium, LSI/RSI, temps de séjour, état du réseau et besoin éventuel de réhabilitation ou d’inhibiteur.

### 6.5.3 Circuit de refroidissement entartrant

Données : hausse des pertes de charge, baisse d’échange thermique, dépôts carbonatés.  
Diagnostic : eau sursaturée, probablement aggravée par les cycles de concentration et la température.  
Action : ajuster le programme chimique, les purges et la surveillance de la sursaturation. [web:389][page:1]

📊 **Tableau “Que faire si…” — Corrosion / entartrage**

| Problème observé | Paramètre à vérifier | Zone normale | Alerte | Action immédiate |
|---|---|---|---|---|
| Eau rouge au robinet | Fer, pH, LSI | LSI proche 0 | LSI < -0.5 | Corriger équilibre, inspecter fonte/acier [page:1][web:420] |
| Dépôts blancs sur organes | LSI, TAC, T° | -0.5 à +0.5 | LSI > +0.5 | Réduire sursaturation, contrôler neutralisation [web:420] |
| Baisse chlore résiduel | Corrosion réseau | faible demande parasite | dérive | Vérifier intégrité du réseau [page:1] |
| Fuites localisées | Matériaux, couples galvaniques | pas de couple critique | hétérogénéité forte | Audit matériaux + protection ciblée [web:410][web:415] |
| Perte échange thermique | Dépôts / cycles concentration | stable | dérive | Augmenter purges / anti-tartre [web:389] |
| Corrosion non expliquée par LSI | Vitesse, O2, dépôts | conforme | anomalie | Poser coupons, analyses complémentaires [web:411][web:412] |

## 6.6 Fiches terrain : surveillance, diagnostics rapides, dossiers types

### 6.6.1 KPI recommandés

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---:|---:|---:|---:|---|
| LSI sortie usine | — | -0.3 à +0.3 | ±0.3 à 0.5 | > ±0.5 | Ajuster reminéralisation |
| RSI | — | 6.0–7.5 | 5.0–6.0 / 7.5–8.0 | < 5 / > 8.0 | Diagnostic corrosion / tartre |
| pH distribution | — | consigne ±0.2 | ±0.3 | > ±0.5 | Vérifier injection et mélange |
| TAC | °f | stable | dérive 10 % | dérive > 20 % | Contrôle réactifs |
| Vitesse corrosion coupon | mm/an | selon matériau | hausse modérée | hausse forte | Modifier traitement |
| Perte de charge échangeur | kPa | stable | +10 % | +20 % | Détartrage / purge |
| Fer dissous réseau | mg/L | faible | dérive | dépassement | Contrôle corrosion interne |
| Consommation chlore résiduel | mg/L | stable | dérive | chute forte | Vérifier corrosion / biofilm |

### 6.6.2 Arbre de décision Mermaid — diagnostic rapide

```mermaid
flowchart TD
A[Symptôme réseau ou ouvrage] --> B{Dépôts visibles ?}
B -->|Oui| C[Mesurer pH TAC Ca T°]
C --> D{LSI > +0.5 ?}
D -->|Oui| E[Entartrage probable]
D -->|Non| F[Dépôts non carbonatés ou mixtes]
B -->|Non| G[Rechercher corrosion]
G --> H{LSI < -0.5 ?}
H -->|Oui| I[Eau agressive]
H -->|Non| J[Analyser O2 vitesse couples galvaniques]
J --> K[Poser coupons / inspection ciblée]
```

### 6.6.3 Encadré sécurité 🛡️

🛡️ **Sécurité — correction chimique et interventions réseau**

- Manipuler chaux, acides, CO2 et inhibiteurs selon FDS et plan de prévention.  
- Le CO2 en local confiné impose ventilation et détection adaptée.  
- Toute intervention sur réseau corrodé doit intégrer le risque de rupture mécanique.  
- Ne jamais modifier fortement le pH sans vérifier la compatibilité aval avec membranes, chloration et matériaux.

### 6.6.4 Références croisées

- 🔗 Partie 2.5 — lecture opérationnelle TH, TAC, silice, gaz dissous.  
- 🔗 Partie 3.4.1 — indice de Langelier.  
- 🔗 Partie 3.4.2 — indice de Ryznar.  
- 🔗 Partie 5.5 — colmatage et scaling membranaire.  
- 🔗 Partie 9 — réutilisation, ZLD et maîtrise des saumures.

## Exemples terrain

📊 **EXEMPLE SAUR 6.1 — Reminéralisation après OI (AEP, 2025)**  
Contexte : eau perméat très agressive en sortie d’osmose inverse, corrosion observée sur réseau aval.  
Diagnostic : déficit de calcium et d’alcalinité, absence de couche protectrice carbonatée.  
Solution : correction par reminéralisation et réajustement du pH.  
Résultat : stabilisation du LSI dans la zone cible, baisse des plaintes et amélioration de la tenue du résiduel désinfectant. [page:1]

📊 **EXEMPLE SAUR 6.2 — Circuit de refroidissement entartrant (industrie, 2024)**  
Contexte : baisse de performance thermique et surconsommation énergétique.  
Diagnostic : dépôts carbonatés favorisés par la température et les cycles de concentration.  
Solution : optimisation purges + conditionnement chimique + contrôle analytique renforcé.  
Résultat : récupération des performances et baisse des pertes de charge. [web:389][page:1]

## Glossaire

| Terme | Définition courte |
|---|---|
| TH | Titre hydrotimétrique, mesure de la dureté calcique et magnésienne |
| TAC | Titre alcalimétrique complet, pouvoir tampon carbonaté |
| pHs | pH de saturation du carbonate de calcium |
| LSI | Indice de Langelier |
| RSI | Indice de Ryznar |
| Eau agressive | Eau sous-saturée en CaCO3, tendance corrosive |
| Eau incrustante | Eau sursaturée, tendance aux dépôts |
| Reminéralisation | Correction de l’eau par apport alcalinité/calcium/CO2 |
| Inhibiteur | Réactif limitant la vitesse de corrosion |
| Protection cathodique | Protection électrochimique par anode sacrificielle ou courant imposé |
| Coupon | Éprouvette métallique de suivi corrosion |
| Eaux rouges | Coloration liée à la corrosion des conduites ferreuses |

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 2026-05-21 | Perplexity | Création complète de la Partie 6 selon le plan demandé |
