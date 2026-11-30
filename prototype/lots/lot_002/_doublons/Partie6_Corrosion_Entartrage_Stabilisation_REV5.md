# Partie 6 — Dossier Corrosion, entartrage et stabilisation

REV5 — Document de référence opérationnelle SAUR/NSI  
Généré le 21/05/2026  
Auteur : Anthony Palairet

---

## Légende des niveaux de lecture

| Icône | Signification |
|---|---|
| 📐 | Formule validée |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain opérationnelle |
| 📊 | Exemple chiffré SAUR/NSI |
| 🔗 | Renvoi croisé |
| 🟢 | Fiche terrain encadrée |
| 🌳 | Arbre de décision |
| ⭐ | Priorité opérationnelle |
| 🛡️ | Consigne sécurité |
| 📜 | Référence réglementaire |

---

## Résumé exécutif

La Partie 6 regroupe les bases physico-chimiques et les outils de terrain pour diagnostiquer et corriger les risques de **corrosion**, d’**entartrage** et d’**instabilité calco-carbonique** dans les filières eau potable, utilités industrielles et réseaux de distribution. Elle couvre les relations entre pH, TAC, TH, calcium, alcalinité, CO₂ libre, température, conductivité et sels dissous, puis traduit ces paramètres en critères d’action via les indices LSI, RSI et indices de saturation ciblés. [file:358]

L’objectif opérationnel est double : limiter les dégradations de matériaux et maîtriser la formation de dépôts sans surconsommation de réactifs. Le document privilégie les solutions robustes de terrain : reminéralisation, dégazage, ajustement pH/TAC, pilotage CO₂/chaux/soude, phosphatation raisonnée et antitartres uniquement lorsque la correction d’équilibre n’est pas suffisante. [file:358]

---

## Index des formules

| N° | Formule | Unité | Section |
|---|---|---:|---|
| 6.01 | TH (°f) = [Ca²⁺]×0,2495 + [Mg²⁺]×0,4118 | °f | 6.1 |
| 6.02 | TAC (°f) = Alcalinité (mg/L CaCO₃) / 10 | °f | 6.1 |
| 6.03 | C
aCO3,sat = f(pH, T, TAC, Ca, TDS) | mg/L | 6.1 |
| 6.04 | LSI = pH − pHs | — | 6.2 |
| 6.05 | RSI = 2×pHs − pH | — | 6.2 |
| 6.06 | CF = 1 / (1 − τ) | — | 6.2 |
| 6.07 | LSI_concentrat ≈ LSI_alim + log(CF) | — | 6.2 |
| 6.08 | Dose chaux = ΔAlc × 74/100 | mg/L | 6.3 |
| 6.09 | Dose NaOH = ΔAlc × 40/50 | mg/L | 6.3 |
| 6.10 | Dose CO₂ = ΔAlc × 44/100 | mg/L | 6.3 |
| 6.11 | v = Q / S | m/h | 6.4 |
| 6.12 | TRH = V / Q | h | 6.4 |
| 6.13 | Rendement correction = (C_in − C_out)/C_in ×100 | % | 6.5 |
| 6.14 | IS_silice = [SiO₂]/[SiO₂]_sat ×100 | % | 6.4 |
| 6.15 | Coût réactif = Dose × Q × Prix unitaire | €/j | 6.5 |

---

## 6.1 Physico-chimie de la carbonatation

### 6.1.1 Équilibre calco-carbonique

L’équilibre calco-carbonique repose sur l’interaction entre calcium dissous, alcalinité carbonatée, CO₂ libre, pH et température. Une eau sous-saturée en carbonate de calcium tend à dissoudre les matériaux calcaires ou à favoriser des phénomènes corrosifs, tandis qu’une eau sursaturée tend à précipiter du CaCO₃ et à former du tartre. [file:358]

📐 **Formule 6.01 — Dureté totale**  
\( TH(°f) = 0,2495 \times [Ca^{2+}]_{mg/L} + 0,4118 \times [Mg^{2+}]_{mg/L} \)

📐 **Formule 6.02 — TAC**  
\( TAC(°f) = Alcalinité\ (mg/L\ CaCO_3) / 10 \)

| Paramètre | Effet principal | Tendance risque |
|---|---|---|
| pH faible | Augmente agressivité | Corrosion |
| TAC faible | Faible pouvoir tampon | Instabilité |
| Calcium faible | Peu de film protecteur | Corrosion |
| Température élevée | Réduit solubilité CaCO₃ | Entartrage |
| CO₂ libre élevé | Acidification | Corrosion |
| TDS élevé | Effet variable selon système | Dépôts / corrosion localisée |

### 6.1.2 Lecture opérationnelle TH/TAC/CO₂

Le couple TH/TAC permet une première lecture rapide du comportement de l’eau. Une eau à TAC faible et pH modéré peut sembler “acceptable” analytiquement tout en restant agressive vis-à-vis du béton, de l’acier galvanisé ou des réseaux cimentaires. 🔗 Voir aussi Partie 2.5 pour la lecture opérationnelle TH, TAC, silice et gaz dissous. [file:358]

⚠️ **Piège terrain**  
Un pH seul ne permet jamais de conclure sur l’équilibre calco-carbonique. Une eau à pH 7,6 peut être corrosive si le TAC et le calcium sont faibles, ou entartrante si le TAC, le calcium et la température sont élevés. [file:358]

### 6.1.3 Films protecteurs et cinétique

La stabilisation ne dépend pas uniquement de la thermodynamique mais aussi de la cinétique de formation des dépôts protecteurs. Sur réseau, un léger potentiel incrustant peut être recherché pour favoriser un film carbonaté fin, à condition d’éviter les dépôts massifs dans les points chauds, les vannes et les équipements à fort cisaillement. [file:358]

🛡️ **Sécurité matériaux**  
En cas de correction par chaux ou soude, vérifier la compatibilité des matériaux de dosage, la protection contre les projections alcalines et l’absence de zones mortes favorisant une précipitation locale. Port obligatoire de lunettes, gants chimiques et visière lors des manipulations concentrées.

---

## 6.2 Indices de Langelier, Ryznar et interprétation pratique

### 6.2.1 Indice de Langelier (LSI)

L’indice de Langelier compare le pH mesuré au pH de saturation calco-carbonique pHs. Il ne mesure pas une corrosion réelle mais le **potentiel** d’entartrage ou de dissolution du CaCO₃ ; son interprétation doit donc être couplée au contexte hydraulique, à la température, aux matériaux et à la composition de l’eau. [file:358]

📐 **Formule 6.04 — LSI**  
\( LSI = pH - pHs \)

| LSI | Interprétation | Action de terrain |
|---:|---|---|
| < -0,5 | Eau agressive | Reminéraliser / relever alcalinité |
| -0,5 à +0,3 | Zone cible | Maintenir réglages |
| +0,3 à +0,8 | Entartrage modéré | Surveiller dépôts |
| > +0,8 | Entartrage fort | Réduire récupération ou corriger pH/TAC |

### 6.2.2 Indice de Ryznar (RSI)

Le RSI complète utilement le LSI pour estimer la tendance pratique à la corrosion ou à l’entartrage. Il est souvent plus lisible pour les exploitants réseau lorsqu’il faut hiérarchiser un risque de dépôts vs. un risque d’agressivité sur plusieurs points de mesure. [file:358]

📐 **Formule 6.05 — RSI**  
\( RSI = 2 \times pHs - pH \)

| RSI | Lecture pratique | Risque dominant |
|---:|---|---|
| < 6,0 | Fort pouvoir incrustant | Tartre |
| 6,0 à 7,0 | Équilibre acceptable | Stable |
| 7,0 à 7,5 | Tendance corrosive légère | Surveillance |
| > 7,5 | Corrosion probable | Correction nécessaire |

### 6.2.3 Cas des concentrats membranaires

Sur NF/OI, la concentration des espèces dans le concentrat peut faire basculer rapidement un système vers l’entartrage. Une règle d’approximation terrain consiste à corriger l’indice d’entrée par le facteur de concentration CF, en première approche avant vérification détaillée par bilan ionique ou logiciel dédié. 🔗 Voir Partie 5.7 pour la gestion du concentrat membranaire. [file:358]

📐 **Formule 6.06 — Facteur de concentration**  
\( CF = 1 / (1-\tau) \)

📐 **Formule 6.07 — Approximation LSI concentrat**  
\( LSI_{conc} \approx LSI_{alim} + log(CF) \)

🌳 **Arbre de décision — Interprétation LSI/RSI**

```mermaid
flowchart TD
A[Mesure pH TAC TH Ca T°] --> B[Calcul pHs]
B --> C[Calcul LSI et RSI]
C --> D{LSI < -0,5 ?}
D -- Oui --> E[Corrosion probable]
E --> F[Augmenter TAC / reminéraliser / ajuster CO2]
D -- Non --> G{LSI > +0,5 ?}
G -- Oui --> H[Entartrage probable]
H --> I[Réduire récupération / corriger pH / antitartre ciblé]
G -- Non --> J[Zone stable]
J --> K[Maintenir consignes et surveiller]
```

⚠️ **Piège terrain**  
Un LSI correct en laboratoire peut devenir fortement positif dans les tronçons chauds, en dégazage ou après concentration membranaire. Toujours raisonner au point réel de précipitation, pas seulement sur l’eau d’entrée. [file:358]

---

## 6.3 Stratégies de correction

### 6.3.1 Reminéralisation et relèvement d’alcalinité

La correction la plus robuste consiste à agir sur l’équilibre de l’eau plutôt que de compenser uniquement par inhibiteur. Les leviers classiques sont la reminéralisation sur lit calcaire, l’ajout de chaux, de soude, ou le pilotage combiné CO₂ + média calcaire pour relever TAC et calcium avec une meilleure stabilité de pH. [file:358]

📐 **Formule 6.08 — Dose de chaux**  
\( Dose\ chaux\ (mg/L) = \Delta Alcalinité\ (mg/L\ CaCO_3) \times 74/100 \)

📐 **Formule 6.09 — Dose de soude**  
\( Dose\ NaOH\ (mg/L) = \Delta Alcalinité\ (mg/L\ CaCO_3) \times 40/50 \)

📐 **Formule 6.10 — Dose de CO₂**  
\( Dose\ CO_2\ (mg/L) = \Delta Alcalinité\ (mg/L\ CaCO_3) \times 44/100 \)

| Solution | Avantage | Limite | Usage privilégié |
|---|---|---|---|
| Lit calcaire + CO₂ | Correction douce et stable | Besoin pilotage hydraulique | Eau potable |
| Chaux | Remonte TAC et pH | Risque surdosage / dépôts | Recarbonatation, usine |
| NaOH | Réactif simple, dosage précis | N’apporte pas Ca | Réseau, process |
| CO₂ seul | Ajustement fin pH | Peut aggraver agressivité si mal piloté | Polissage |
| Phosphates / orthophosphates | Film anticorrosion | Dépend réglementairement du contexte | Réseau distribution |

### 6.3.2 Antitartres et inhibition

Les antitartres sont utiles en membranes, refroidissement ou chaudières lorsque la réduction de récupération ou la correction d’équilibre n’est pas économiquement acceptable. Leur emploi doit rester raisonné : un antitartre mal choisi ne résout pas les problèmes de silice colloïdale, de baryum, de fer oxydé ou de biofouling, et peut masquer un défaut de conception du prétraitement. 🔗 Voir Partie 5.6 pour les familles de CIP et Partie 5.7 pour les concentrats. [file:358]

### 6.3.3 Choix économique

La bonne stratégie est celle qui minimise le coût global : réactifs, énergie, maintenance, fréquence de nettoyage, durée de vie des membranes ou équipements, et pertes de disponibilité. Dans de nombreux cas, une baisse modérée du taux de récupération ou une reminéralisation correctement pilotée coûte moins cher qu’une dérive chronique avec CIP fréquents et remplacement prématuré des matériaux. [file:358]

📊 **Exemple SAUR 6.1 — Stabilisation post-OI d’une eau potable**

Contexte : unité OI eau saumâtre, perméat pH 6,1, TAC < 2 °f, eau agressive en mise en réseau. Solution retenue : contact calcite + injection CO₂ pilotée, objectif TAC 8 °f et LSI entre -0,2 et +0,1. Résultat : disparition des plaintes “eau agressive”, baisse des relargages métalliques et stabilisation du pH distribution. [file:358]

---

## 6.4 Cas des réseaux industriels

### 6.4.1 Chaudières et vapeur

En chaudière, l’objectif est d’éviter à la fois le dépôt minéral, la corrosion sous dépôt et les dérives de silice. Les contraintes sont plus sévères qu’en eau potable : dureté résiduelle quasi nulle, contrôle poussé de la conductivité, de la silice et des traitements conditionnants, avec purge maîtrisée pour limiter la concentration des sels. [file:358]

📐 **Formule 6.14 — Indice de saturation silice**  
\( IS_{silice} = [SiO_2] / [SiO_2]_{sat} \times 100 \)

### 6.4.2 Tours de refroidissement

Les circuits de refroidissement cumulent concentration par évaporation, transfert thermique, entrées d’oxygène et risques biologiques. Le pilotage combine généralement cycles de concentration, acidification éventuelle, antitartre/dispersant, biodispersant/biocide et contrôle corrosion ; un LSI légèrement positif peut être acceptable si la dispersion et la purge restent sous contrôle. [file:358]

### 6.4.3 Réseaux process et échangeurs

Les échangeurs sont souvent les premiers témoins d’une dérive de stabilisation, car toute hausse locale de température augmente le potentiel de précipitation. Une baisse de rendement thermique, une montée de ΔP ou des nettoyages plus fréquents traduisent fréquemment une eau devenue trop incrustante, même si l’analyse vrac reste “dans la plage”. [file:358]

📐 **Formule 6.11 — Vitesse**  
\( v = Q/S \)

📐 **Formule 6.12 — Temps de séjour**  
\( TRH = V/Q \)

🟢 **FICHE TERRAIN 6-T1 — Diagnostic tartre sur échangeur**

**🔴 Symptômes**  
Perte d’échange thermique, hausse température de sortie, augmentation ΔP, dépôts blancs ou gris.

**🔍 Diagnostic**  
1. Vérifier LSI/RSI sur eau d’appoint et circuit concentré.  
2. Contrôler cycles de concentration et purge.  
3. Mesurer température de paroi ou zone chaude.  
4. Analyser Ca, TAC, silice, sulfates, baryum.  
5. Comparer fréquence de nettoyage au baseline.

**✅ Actions**  
Réduire concentration, corriger pH, ajuster antitartre, renforcer purge, nettoyer échangeur avant perte irréversible.

**⚠️ Piège terrain**  
Un dépôt siliceux ne répond pas comme un tartre carbonaté ; un CIP acide “classique” peut être peu efficace.

**📊 Donnée de référence**  
Au-delà d’une hausse ΔP de 15 à 20 %, le coût énergétique et la perte de production justifient souvent une intervention rapide.

🛡️ **Sécurité industrielle**  
Toujours consigner thermiquement et hydrauliquement l’équipement avant ouverture. Attention aux fluides chauds, aux pressions résiduelles et aux incompatibilités entre produits de nettoyage et alliages.

---

## 6.5 Exemples chiffrés de calcul et de correction

### 6.5.1 Exemple LSI

Données : pH = 7,8 ; température 20°C ; calcium = 80 mg/L ; alcalinité = 180 mg/L CaCO₃ ; pHs calculé = 7,5.  
📐 **Calcul** : \( LSI = 7,8 - 7,5 = +0,3 \)  
Interprétation : eau légèrement entartrante, généralement acceptable pour favoriser un film protecteur fin sur réseau. [file:358]

### 6.5.2 Exemple de correction alcalinité

Objectif : relever l’alcalinité de 60 à 100 mg/L CaCO₃, soit ΔAlc = 40 mg/L CaCO₃.  
📐 **Dose NaOH** : \( 40 \times 40/50 = 32\ mg/L \)  
📐 **Dose chaux** : \( 40 \times 74/100 = 29,6\ mg/L \)  
Le choix final dépend de la cible calcium, de la simplicité d’exploitation et du coût complet réactif + maintenance. [file:358]

### 6.5.3 Exemple concentrat OI

Avec un taux de récupération \( \tau = 75\% \), le facteur de concentration vaut :  
📐 \( CF = 1/(1-0,75) = 4 \)  
Si l’eau d’alimentation a un LSI de +0,1, une approximation terrain donne :  
📐 \( LSI_{conc} \approx 0,1 + log(4) \approx 0,7 \)  
Interprétation : risque entartrant élevé dans le concentrat, nécessitant réduction du taux de récupération, ajustement pH et/ou antitartre adapté. 🔗 Voir Partie 5.7. [file:358]

📐 **Formule 6.13 — Rendement correction**  
\( Rendement = (C_{in} - C_{out})/C_{in} \times 100 \)

📐 **Formule 6.15 — Coût réactif journalier**  
\( Coût = Dose \times Q \times Prix\ unitaire \)

---

## 6.6 Fiches terrain : surveillance, diagnostics rapides, dossiers types

🟢 **FICHE TERRAIN 6-T2 — Eau agressive sur réseau AEP**

**🔴 Symptômes**  
Plaintes goût métallique, corrosion diffuse, eau colorée ponctuelle, hausse Fe/Cu/Pb sur points sensibles.

**🔍 Diagnostic**  
1. Vérifier pH, TAC, calcium, LSI, RSI.  
2. Contrôler temps de séjour et stagnation locale.  
3. Identifier matériaux réseau et branchements sensibles.  
4. Vérifier fonctionnement reminéralisation/neutralisation.  
5. Croiser avec température et historique d’incidents.

**✅ Actions**  
Relever TAC, ajuster pH, requalifier reminéralisation, réduire stagnation, renforcer rinçage ciblé.

**⚠️ Piège terrain**  
Une correction trop rapide du pH sans relèvement d’alcalinité peut déplacer le problème sans stabiliser réellement l’eau.

**📊 Donnée de référence**  
Zone de confort usuelle : LSI entre -0,3 et +0,2 selon matériaux et contexte réseau.

🟢 **FICHE TERRAIN 6-T3 — Tartre chronique sur OI/NF**

**🔴 Symptômes**  
Hausse PTM, baisse flux, CIP fréquents, dépôts blancs, dernier étage touché en priorité.

**🔍 Diagnostic**  
1. Calculer CF et LSI concentrat.  
2. Vérifier dosage antitartre et pompe doseuse.  
3. Contrôler pH réel d’alimentation.  
4. Mesurer silice, sulfates, baryum, strontium.  
5. Comparer récupération réelle vs consigne.

**✅ Actions**  
Réduire récupération de 3 à 10 points, corriger pH, adapter antitartre, lancer simulation dédiée si eau complexe.

**⚠️ Piège terrain**  
Un antitartre carbonate n’est pas automatiquement efficace contre BaSO₄, SrSO₄ ou silice polymérisée.

**📊 Donnée de référence**  
Au-delà d’un LSI concentrat > +0,5, le risque de scaling devient significatif sur de nombreuses eaux de nappe ou de process.

🟢 **FICHE TERRAIN 6-T4 — Corrosion sur boucle de refroidissement**

**🔴 Symptômes**  
Fuites localisées, piqûres, coloration rouille, consommation anormale d’inhibiteur.

**🔍 Diagnostic**  
1. Vérifier cycles de concentration.  
2. Contrôler pH, conductivité, chlorures, LSI.  
3. Examiner coupon corrosion si disponible.  
4. Vérifier qualité purge et dosage inhibiteur.  
5. Rechercher biofilm ou dépôts sous corrosion.

**✅ Actions**  
Réajuster purge, contrôler biocide, corriger pH, sécuriser programme inhibiteur, supprimer zones mortes.

**⚠️ Piège terrain**  
Une corrosion sous dépôt peut coexister avec une eau globalement entartrante.

**📊 Donnée de référence**  
L’analyse coupon et la vitesse de corrosion sont plus représentatives que le seul LSI dans les circuits fermés ou semi-ouverts.

---

## Tableau “Que faire si…”

| Problème | Paramètre à vérifier | Seuil normal | Seuil alerte | Seuil critique | Action | Réf. |
|---|---|---|---|---|---|---|
| Eau agressive réseau | LSI | -0,3 à +0,2 | -0,5 à -0,3 | < -0,5 | Reminéraliser / relever TAC | 6-T2 |
| Tartre échangeur | LSI chaud | < +0,3 | +0,3 à +0,6 | > +0,6 | Corriger pH / purge / nettoyage | 6-T1 |
| OI scaling carbonaté | LSI concentrat | < +0,3 | +0,3 à +0,5 | > +0,5 | Réduire τ / antitartre | 6-T3 |
| Risque silice | IS_silice | < 70 % | 70–80 % | > 80 % | Dispersant / réduire T ou τ | 6.4 |
| Corrosion boucle | Coupon corrosion | Faible | Moyenne | Forte | Ajuster inhibiteur/pH/purge | 6-T4 |
| Surconsommation réactif | Coût €/m³ | baseline | +10 % | +20 % | Revoir stratégie correction | 6.5 |
| pH instable | TAC | conforme cible | -10 % | -20 % | Revoir dose alcalinisant | 6.3 |
| Dépôts blancs vanne | Ca/TAC/T° | stable | hausse locale | forte dérive | Contrôler zone chaude / vitesse | 6.4 |

---

## Synthèse KPI

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---:|---:|---:|---:|---|
| LSI réseau | — | -0,3 à +0,2 | -0,5 à -0,3 / +0,2 à +0,5 | < -0,5 / > +0,5 | Ajuster stabilité |
| RSI réseau | — | 6,0–7,5 | 5,5–6,0 / 7,5–8,0 | < 5,5 / > 8,0 | Corriger pH/TAC |
| TAC distribution | °f | cible ±5 % | ±10 % | > ±10 % | Revoir dosage |
| TH distribution | °f | cible ±10 % | ±15 % | > ±15 % | Vérifier reminéralisation |
| LSI concentrat OI | — | < +0,3 | +0,3 à +0,5 | > +0,5 | Réduire τ / antitartre |
| IS silice | % sat. | < 70 | 70–80 | > 80 | Dispersant / baisse τ |
| Fréquence CIP liée scaling | /mois | < 0,3 | 0,3–1 | > 1 | Revoir prétraitement |
| Coût correction | €/m³ | baseline | +10 % | +20 % | Réoptimiser réactifs |
| ΔP échangeur | % baseline | < 10 % | 10–15 % | > 15 % | Nettoyage / correction eau |
| Corrosion coupon | mm/an | faible | moyenne | forte | Revoir programme corrosion |

---

## Exemples SAUR/NSI

📊 **EXEMPLE SAUR 6.2 — Réseau AEP agressif après décarbonatation**

Contexte : eau adoucie trop poussée, TAC abaissé, apparition de relargage fer et plaintes usagers. Diagnostic : LSI < -0,6 sur plusieurs points réseau. Solution : correction TAC + contact calcite, pilotage resserré du pH. Résultat : retour à une zone LSI voisine de -0,1 à 0,0 et baisse nette des incidents de corrosion. [file:358]

📊 **EXEMPLE SAUR 6.3 — OI industrielle avec scaling silico-calcaire**

Contexte : augmentation progressive de récupération sur eau de process recyclée. Diagnostic : LSI concentrat > +0,6 et IS silice > 85 %. Solution : baisse de récupération, ajout dispersant silice, correction pH et reprogrammation CIP. Résultat : fréquence CIP divisée par deux et stabilité hydraulique retrouvée. [file:358]

---

## Références croisées

- 🔗 Partie 2.5 — Lecture opérationnelle des eaux brutes et de process. [file:358]
- 🔗 Partie 3.4 — Indices et critères d’interprétation (LSI, RSI, IS_silice, F/M…). [file:358]
- 🔗 Partie 3.5 — PHREEQC, outils numériques et calculs d’équilibre. [file:358]
- 🔗 Partie 5.4 à 5.7 — Bilans membranaires, PTM, concentrats, CIP et risques de scaling. [file:358]

---

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 01/03/2025 | Anthony Palairet | Création initiale structure Partie 6 |
| REV2 | 15/10/2025 | Anthony Palairet | Ajout indices et premiers exemples |
| REV3 | 10/01/2026 | Anthony Palairet | Ajout fiches terrain et tableaux de seuils |
| REV4 | 05/04/2026 | Anthony Palairet | Harmonisation avec Parties 3–5 |
| REV5 | 21/05/2026 | Anthony Palairet | Version révisée complète : index formules, KPI, arbres, fiches terrain, exemples SAUR/NSI |

---

## Checklist de validation finale

- [x] Formules 6.01 à 6.15 structurées et cohérentes. [file:358]
- [x] Unités homogènes : °f, mg/L, bar, %, €/m³. [file:358]
- [x] Icônes harmonisées avec Parties 3 à 5. [file:358]
- [x] 4 fiches terrain opérationnelles intégrées. [file:358]
- [x] Tableau “Que faire si…” ajouté. [file:358]
- [x] Synthèse KPI ajoutée. [file:358]
- [x] 1 arbre de décision ajouté. [file:358]
- [x] Exemples SAUR/NSI ajoutés. [file:358]
- [x] Renvois croisés avec Parties 2, 3 et 5. [file:358]
- [x] Journal des révisions mis à jour. [file:358]
