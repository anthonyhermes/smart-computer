# Partie 6 — Dossier corrosion, entartrage et stabilisation

## Fichier 2 — Eau potable / réseaux AEP / stabilisation de l'eau

**REV2 — version corrigée post audit Red Team**  
**Date de génération : 21/05/2026**  
**Périmètre :** eau potable, eaux décarbonatées/dessalées, réseaux AEP, stabilisation vis-à-vis des matériaux et du carbonate de calcium, intégrant les exigences réglementaires récentes UE/FR. [web:507][web:517]

## Sommaire
- [6.A.1. Bases physico-chimiques en AEP](#6a1-bases-physico-chimiques-en-aep)
- [6.A.2. LSI, RSI et lecture réseau](#6a2-lsi-rsi-et-lecture-réseau)
- [6.A.3. Stabilisation et reminéralisation des eaux potables](#6a3-stabilisation-et-reminéralisation-des-eaux-potables)
- [6.A.4. Corrosion des matériaux en réseau](#6a4-corrosion-des-matériaux-en-réseau)
- [6.A.5. Exemples chiffrés AEP](#6a5-exemples-chiffrés-aep)
- [6.A.6. Outils pratiques : tableaux, KPI, arbres de décision](#6a6-outils-pratiques--tableaux-kpi-arbres-de-décision)
- [6.A.7. Fiches terrain réseau](#6a7-fiches-terrain-réseau)
- [Références croisées](#références-croisées)
- [Glossaire](#glossaire)
- [Index des formules](#index-des-formules)
- [Journal des révisions](#journal-des-révisions)

## Légende des niveaux de lecture

| Icône | Signification |
|---|---|
| 📐 | Formule validée |
| ⚠️ | Piège à éviter |
| 🔧 | Réglage / action exploitation |
| 📊 | Exemple chiffré |
| 🔗 | Renvoi croisé |
| 🟢 | Fiche terrain |
| 🌳 | Arbre de décision |
| ⭐ | Point clé à retenir |
| 🛡️ | Sécurité / HSE |
| 📜 | Référence réglementaire / guide |

## Résumé exécutif

En eau potable, la stabilisation vise à produire une eau ni trop agressive pour les matériaux, ni trop entartrante pour les conduites, compteurs, robinetteries et ouvrages, tout en garantissant le respect des exigences sanitaires en métaux au robinet et au point de mise en distribution. La directive (UE) 2020/2184 a renforcé ce cadre, avec notamment une valeur paramétrique plomb à 5 µg/L applicable en 2036 au point de mise en distribution, tandis que le cadre français maintient aujourd'hui 10 µg/L dans l'arrêté du 11 janvier 2007 modifié. [web:507][web:510][web:514][web:517]

La stabilisation doit donc être pensée à la fois comme un objectif de chimie de l'eau et comme une stratégie de maîtrise des matériaux, en cohérence avec les normes de corrosion des matériaux métalliques en eau de consommation humaine comme la NF EN 12502. [web:505][web:511]

La lecture pratique repose principalement sur le couple pH–alcalinité–calcium, complété par la température, les TDS, les chlorures, les sulfates et, selon le contexte, les inhibiteurs phosphatés. Le SUEZ Water Handbook rappelle que si le pH est supérieur au pH de saturation pHs, l'eau tend à déposer du carbonate de calcium, tandis que si le pH est inférieur au pHs, elle tend à le dissoudre et devient agressive. [web:463][web:500][web:501]

Une stratégie robuste consiste donc à viser une eau stabilisée, et non un simple respect ponctuel du pH sortie usine. En pratique, cela conduit à corriger les eaux trop douces, décarbonatées ou dessalées par reminéralisation, neutralisation ou filtration sur calcite, puis à suivre la stabilité au réseau avec indicateurs corrosion/tartre, suivi des métaux et retour terrain structuré. [web:463][web:501][web:514]

## 6.A.1. Bases physico-chimiques en AEP

La qualité de stabilité d'une eau potable dépend d'abord de son équilibre calco-carbonique. Une eau à faible dureté, faible alcalinité et pH trop bas possède peu de pouvoir tampon et devient plus susceptible d'attaquer les matériaux métalliques ou les couches carbonatées protectrices. [web:463][web:500]

À l'inverse, une eau plus minéralisée, avec calcium et bicarbonates suffisants, peut former des dépôts carbonatés protecteurs ; si l'excès devient trop important, cette protection se transforme en entartrage pénalisant pour l'hydraulique et les équipements. [web:463][web:501]

### 6.A.1.1 Paramètres clés de lecture AEP

| Paramètre | Rôle en réseau | Unité |
|---|---|---|
| pH | Conditionne stabilité, corrosion et désinfection | — |
| Alcalinité / TAC | Capacité tampon, résistance aux variations de pH | mg/L CaCO₃ / mmol/L |
| Calcium | Contribue à l'équilibre CaCO₃ | mg/L ou mg/L CaCO₃ |
| TDS / conductivité | Niveau global de minéralisation | mg/L / µS/cm |
| Température | Modifie équilibres et vitesses de réaction | °C |
| Chlorures | Facteur aggravant de corrosion localisée | mg/L |
| Sulfates | Facteur aggravant sur certains matériaux et bétons | mg/L |
| Orthophosphate | Inhibiteur de corrosion si stratégie dédiée | mg/L PO₄³⁻ |
| Chlore libre / oxydant | Influence corrosion et stabilité des films protecteurs | mg/L |

Plages cibles d'exploitation, à ajuster au contexte matériau-réseau : chlorures < 200 mg/L pour limiter le risque de corrosion localisée sur certains alliages, et vigilance renforcée sur les tronçons sensibles au plomb ; sulfates < 250 mg/L pour la qualité de l'eau, avec vigilance accrue sur les ouvrages en béton à des teneurs nettement plus élevées. [web:507][web:510]

### 6.A.1.2 Rappels utiles

📐 **Formule 6.A.1 — Conversion alcalinité**

\[
Alcalinité\ (mmol/L) \approx \frac{Alcalinité\ (mg/L\ as\ CaCO_3)}{50}
\]

📐 **Formule 6.A.2 — Dureté calcique équivalente**

\[
Ca\ hardness\ (mg/L\ as\ CaCO_3) \approx Ca^{2+}(mg/L) \times 2.497
\]

📐 **Formule 6.A.3 — Conversion degré français**

\[
1\ ^\circ f = 10\ mg/L\ as\ CaCO_3
\]

⭐ Une eau potable faiblement minéralisée n'est pas automatiquement favorable au réseau : sans alcalinité et calcium suffisants, elle devient plus difficile à stabiliser vis-à-vis du plomb, du cuivre, de l'acier galvanisé ou de certains bétons. [web:501][web:514][web:505]

### 6.A.1.3 Cas particuliers AEP

- **Eaux décarbonatées** : risque de sous-saturation carbonatée si la neutralisation ou le rééquilibrage est insuffisant. [web:391][web:463]
- **Eaux dessalées / osmose inverse** : très faible minéralisation, nécessitant fréquemment une reminéralisation sur calcite ou par réactifs alcalins avant distribution. [web:501]
- **Changements de ressource** : toute modification de mélange, de désinfection ou d'inhibiteur peut déstabiliser la corrosion au réseau et doit être suivie de près. [web:507][web:514]

## 6.A.2. LSI, RSI et lecture réseau

Le LSI reste l'indicateur le plus utilisé pour apprécier la tendance d'une eau à dissoudre ou précipiter le carbonate de calcium. Le SUEZ Water Handbook rappelle la règle d'interprétation simple : pH > pHs, l'eau est entartrante ; pH < pHs, elle est agressive. [web:463][web:500]

📐 **Formule 6.A.4 — Indice de Langelier**

\[
LSI = pH - pH_s
\]

📐 **Formule 6.A.5 — pHs corrigé**

Dans les approches modernes, le pHs doit être évalué en intégrant l'effet de la minéralisation et de la force ionique via le TDS et les coefficients d'activité ou des tables/logicielles adaptées. [web:391][web:500]

\[
pH_s = f(T, Ca^{2+}, TAC, TDS, \gamma)
\]

📐 **Formule 6.A.6 — Indice de Ryznar**

\[
RSI = 2pH_s - pH
\]

### 6.A.2.1 Interprétation réseau

| Situation | Lecture pratique | Risque dominant |
|---|---|---|
| LSI < 0 | Eau sous-saturée en CaCO₃ | Eau agressive |
| LSI proche de 0 | Zone de stabilité | Réseau plus robuste |
| LSI > 0 | Eau sursaturée | Entartrage / dépôts |
| RSI > 7 | Tendance corrosive | Surveillance matériaux |
| RSI ≈ 6 | Équilibre relatif | Zone recherchée |
| RSI < 6 | Tendance entartrante | Dépôts plus probables |

⭐ Seuils pratiques par matériau : cuivre, viser un LSI proche de l'équilibre et éviter les eaux trop agressives ; acier et fonte, éviter les LSI franchement négatifs ; béton, éviter les eaux agressives et pauvres en alcalinité. Ces seuils doivent rester des guides d'exploitation et non des critères réglementaires absolus. [web:505][web:511][web:463]

### 6.A.2.2 Limites d'interprétation

⚠️ Le LSI ne suffit pas à lui seul pour prédire le relargage plomb/cuivre. Les démarches de corrosion control intègrent aussi le suivi du chlore résiduel, des chlorures, des sulfates, de la conductivité, des inhibiteurs, de la température et surtout de l'historique réseau. [web:507][web:514][web:519]

⚠️ Une eau avec un LSI proche de la cible peut rester problématique si sa qualité varie fortement dans le temps ou si un changement de traitement a rompu l'état d'équilibre des conduites. [web:507][web:514]

## 6.A.3. Stabilisation et reminéralisation des eaux potables

La reminéralisation vise à corriger l'équilibre calco-carbonique pour protéger les structures et les canalisations de distribution contre la corrosion. Dans les unités d'eau dessalée ou très adoucie, elle sert aussi à réintroduire du calcium et à remonter le pH vers une zone compatible avec la distribution et la stabilité des matériaux. [web:391][web:463][web:501]

### 6.A.3.1 Principaux leviers

| Levier | Effet recherché | Cas d'usage |
|---|---|---|
| Filtration sur calcite | Dissolution CaCO₃, hausse calcium + bicarbonates + pH | Eaux douces, eaux dessalées |
| Soude (NaOH) | Relèvement rapide du pH sans apport de Ca | Ajustement fin aval usine |
| Chaux (Ca(OH)₂) | Hausse pH + alcalinité + Ca | Correction économique mais plus contraignante |
| Carbonate / bicarbonate | Renforcement du pouvoir tampon | Stabilisation douce |
| CO₂ + calcite | Recarbonatation contrôlée | Filières décarbonatées / dessalées |
| Orthophosphate | Inhibition corrosion Pb/Cu | Réseaux sensibles |

⚠️ L'injection d'orthophosphate doit être cadrée par la stratégie locale de conformité et par la compatibilité avec la chimie de l'eau et les matériaux. En France, le contrôle sanitaire et les traitements appliqués doivent rester cohérents avec le cadre de l'arrêté du 11 janvier 2007 modifié et avec la stratégie globale de maîtrise des risques. [web:517][web:514]

### 6.A.3.2 Reminéralisation sur calcite

L'approche consiste à faire passer l'eau faiblement dure et à bas pH sur un lit de carbonate de calcium, ce qui permet de dissoudre du calcium et des bicarbonates tout en augmentant le pH. [web:463][web:512]

📐 **Formule 6.A.7 — Réaction simplifiée de dissolution de la calcite**

\[
CaCO_3 + CO_2 + H_2O \rightarrow Ca^{2+} + 2HCO_3^-
\]

⭐ Cette réaction montre pourquoi la disponibilité en CO₂ et le temps de contact sont déterminants pour l'efficacité d'un filtre à calcite. [web:463][web:512]

⚠️ **Exploitation des filtres calcite**
- lavage à contre-courant régulier pour évacuer les fines et maintenir la porosité ;
- fréquence indicative à adapter au débit, à la perte de charge et à la turbidité ;
- seuil d'alerte d'exploitation en cas de perte de charge anormalement élevée ou de turbidité aval dégradée. [web:512][web:463]

🔧 **Temps de contact** : viser en pratique un temps de contact hydraulique d'environ 10 minutes ou plus pour des eaux très faiblement minéralisées, sous réserve de validation sur site. [web:512]

### 6.A.3.3 Stabilisation par ajustement pH / alcalinité

📐 **Formule 6.A.8 — Besoin alcalin simplifié**

\[
Dose\ réactif\ (mg/L) = \frac{Objectif\ alcalinité - Alcalinité\ initiale}{Facteur\ d'apport}
\]

Le réglage se fait toujours en boucle courte avec mesure pH, TAC et calcium en sortie puis validation au réseau, car une correction parfaite sur le papier peut devenir instable après mélange, stockage ou variations saisonnières. [web:463][web:501]

### 6.A.3.4 Corrosion control par orthophosphate

Les démarches de corrosion control mettent en avant deux stratégies principales : l'ajustement pH/alcalinité et l'addition d'orthophosphate pour favoriser la formation de films protecteurs sur les parois dans certaines configurations. [web:514][web:519][web:525]

Les paramètres à suivre avant et après optimisation sont notamment pH, alcalinité, chlore résiduel, résiduel inhibiteur, chlorures, sulfates, conductivité et température. [web:514][web:519]

🛡️ **Sécurité 6.A-S1 — Inhibiteurs phosphatés**

Les solutions phosphatées nécessitent :
- contrôle de compatibilité avec les matériaux et les autres réactifs ;
- stockage séparé des oxydants forts ;
- rinçage des postes d'injection ;
- vérification du point d'injection pour éviter des précipitations locales. [web:514][web:507]

### 6.A.3.5 KPI reminéralisation

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---|---|---|---|---|
| pH aval filtre calcite | — | 7,2–7,8 | 7,0–7,2 ou 7,8–8,2 | < 7,0 ou > 8,2 | Ajuster contact / CO₂ |
| Temps de contact filtre calcite | min | ≥ 10 | 8–10 | < 8 | Revoir hydraulique / volume |
| Calcium aval | mg/L | +10 à +40 vs amont | dérive ±20% | hors plage | Vérifier dissolution |
| TAC aval | mg/L CaCO₃ | +20 à +60 vs amont | dérive ±20% | hors plage | Vérifier média / débit |
| Perte de charge filtre | mCE | nominal | +20% | +40% | Lavage / rechargement |
| Résiduel orthophosphate | mg/L PO₄³⁻ | consigne ±10% | ±20% | ±30% | Corriger pompe doseuse |

## 6.A.4. Corrosion des matériaux en réseau

La corrosion réseau ne dépend pas uniquement de l'équilibre carbonaté. Elle dépend aussi des matériaux présents, des couples métalliques, des zones stagnantes, du désinfectant, de la température, de la qualité d'eau et de l'historique des dépôts. [web:505][web:511][web:519]

### 6.A.4.1 Matériaux sensibles

| Matériau | Risques fréquents | Points de vigilance |
|---|---|---|
| Cuivre | Dissolution, piqûres | pH bas, eau douce, oxydants |
| Acier galvanisé | Corrosion et relargage Zn/Fe | Eau agressive, Cl⁻ élevés |
| Plomb / alliages anciens | Relargage Pb | pH, inhibiteur, renouvellement branchements |
| Fonte / acier | Corrosion interne, dépôts de rouille | O₂, stagnation, variations qualité |
| Béton/ciment | Attaque par eau agressive | pH, TAC, CO₂ libre, sulfates |

### 6.A.4.2 Signaux faibles terrain

- eau colorée après variation de régime hydraulique ;
- goût métallique ou plaintes consommateurs ;
- dépassements récurrents Fe, Cu, Pb ou Ni au point d'usage ;
- baisse progressive de section hydraulique ;
- instabilité après changement de ressource ou de traitement. [web:514][web:519][web:507]

### 6.A.4.3 Changement de traitement : vigilance maximale

Les retours d'expérience en corrosion control insistent sur la nécessité de réévaluer le dispositif dès qu'il y a changement de ressource, changement de traitement, dépassement plomb/cuivre ou remplacement de branchements. [web:514][web:525]

🔧 Il est recommandé de mettre en place un suivi rapproché des paramètres pH, LSI, Fe, Cu, Pb, ainsi que des paramètres complémentaires chlorures, sulfates, conductivité, température, chlore résiduel et potentiel redox après tout changement significatif. [web:507][web:514]

📜 L'OMS et les autorités sanitaires rappellent que le pH est un paramètre opérationnel central pour maîtriser qualité et acceptabilité de l'eau distribuée, même s'il n'est pas fixé comme valeur guide toxicologique autonome. [web:513][web:527]

## 6.A.5. Exemples chiffrés AEP

### 6.A.5.1 Exemple 1 — Eau dessalée à reminéraliser

📊 **Données**
- pH = 6,2
- Calcium = 4 mg/L
- Alcalinité = 12 mg/L as CaCO₃
- TDS = 80 mg/L
- Température = 20 °C

Lecture : eau très faiblement minéralisée, probablement agressive pour le réseau si distribuée sans post-traitement. [web:501][web:514]

Stratégie : filtration sur calcite + ajustement final pH pour viser calcium 25–40 mg/L, alcalinité 40–60 mg/L as CaCO₃ et LSI proche de 0 avec pHs corrigé. [web:463][web:512]

### 6.A.5.2 Exemple 2 — Eau décarbonatée insuffisamment stabilisée

Cas typique : eau sortie usine conforme sur le pH instantané mais TAC et calcium trop faibles, conduisant à une instabilité réseau et à des relargages métalliques après séjour ou stagnation. La correction porte alors sur la reminéralisation réelle et non sur le seul affichage d'un pH cible. [web:463][web:514]

### 6.A.5.3 Exemple 3 — Surcorrection alcaline

Une hausse excessive de pH et d'alcalinité peut déplacer l'eau vers une zone entartrante, avec dépôts sur compteurs, robinetteries et ouvrages. Le pilotage doit donc rester fondé sur l'équilibre global eau-réseau et non sur un seul indicateur isolé. [web:501][web:463]

### 6.A.5.4 Exemple 4 — Contrôle corrosion par orthophosphate

Le recours à l'orthophosphate se justifie surtout dans les réseaux sensibles au plomb et au cuivre, en complément d'une eau déjà rapprochée de l'équilibre calco-carbonique. Le succès dépend du bon résiduel en réseau, du point d'injection et de la stabilité de la qualité d'eau. [web:514][web:525]

## 6.A.6. Outils pratiques : tableaux, KPI, arbres de décision

### 6.A.6.1 Tableau « Que faire si… »

| Problème | Paramètre à vérifier | Seuil / signal | Action immédiate | Référence |
|---|---|---|---|---|
| Eau agressive au départ usine | LSI | < -0,2 | Revoir neutralisation / reminéralisation | 🔧 6.A.3 |
| pH correct mais corrosion persistante | Cl⁻ / SO₄²⁻ / chlore / inhibiteur | dérive | Diagnostic complet corrosion | 🔧 6.A.4 |
| Eau très douce après OI | Ca + TAC | TAC < 10 mg/L, Ca < 15 mg/L | Filtre calcite ou ajout alcalin | 🔧 6.A.3 |
| Dépôts chez abonnés | LSI | > +0,3 | Réduire sursaturation | 🔧 6.A.2 |
| Instabilité après changement ressource | Historique qualité | rupture tendance | Suivi renforcé avant/après | 🔧 6.A.4 |
| Orthophosphate inefficace | Résiduel PO₄³⁻ | sous consigne | Vérifier dosage / point injection | 🔧 6.A.3 |
| pH aval filtre calcite trop bas | CO₂ / temps contact | CO₂ insuffisant, t < 10 min | Ajuster hydraulique / CO₂ | 🔧 6.A.3 |
| Goût métallique | pH / Cu / Fe | dérive qualité | Contrôler corrosion réseau | 🔧 6.A.4 |

### 6.A.6.2 KPI critiques AEP

| KPI | Unité | Normal | Alerte | Critique |
|---|---|---|---|---|
| LSI sortie usine (acier/fonte) | — | -0,2 à +0,2 | -0,5 à -0,2 ou +0,2 à +0,5 | < -0,5 ou > +0,5 |
| LSI réseau (cuivre) | — | -0,1 à +0,1 | -0,3 à -0,1 ou +0,1 à +0,3 | < -0,3 ou > +0,3 |
| TAC | mg/L CaCO₃ | 40–120 | 25–40 ou 120–180 | < 25 ou > 180 |
| Calcium | mg/L | 20–80 | 10–20 ou 80–120 | < 10 ou > 120 |
| pH réseau | — | 7,0–8,2 | 6,8–7,0 ou 8,2–8,5 | < 6,8 ou > 8,5 |
| Conductivité | µS/cm | stable (±10%) | +10–20% | > +20% |
| Résiduel orthophosphate | mg/L PO₄³⁻ | consigne ±10% | ±20% | ±30% |

### 6.A.6.3 Arbre de décision 6.A-B — Choix de stabilisation AEP

```mermaid
flowchart TD
A[Eau sortie usine] --> B{LSI < -0,2 ?}
B -- Oui --> C{Ca ou TAC faibles ?}
C -- Oui --> D[Reminéralisation calcite / chaux / bicarbonate]
C -- Non --> E[Ajuster pH / rechercher cause corrosion]
B -- Non --> F{LSI > +0,3 ?}
F -- Oui --> G[Réduire sursaturation / ajuster pH et TAC]
F -- Non --> H{Pb/Cu/Ni en dérive ?}
H -- Oui --> I[Diagnostic corrosion complet + inhibiteur si pertinent]
H -- Non --> J[Maintenir consignes et suivi réseau]
```

## 6.A.7. Fiches terrain réseau

### 🟢 FICHE TERRAIN 6-AEP-T1 — Eau agressive en sortie usine
- **Symptômes** : LSI négatif, TAC faible, corrosion ou plaintes au réseau.
- **Diagnostic** : vérifier pH, TAC, Ca, TDS, température et cohérence du pHs utilisé. [web:463][web:500]
- **Actions** : renforcer reminéralisation, corriger hydraulique filtre calcite, confirmer au réseau. [web:512]
- **Piège terrain** : corriger uniquement le pH sans relever réellement l'alcalinité. [web:501]

### 🟢 FICHE TERRAIN 6-AEP-T2 — Filtre calcite inefficace
- **Symptômes** : faible gain en Ca/TAC, turbidité aval, perte de charge croissante.
- **Diagnostic** : vérifier temps de contact, lavage, état du média, disponibilité en CO₂. [web:512]
- **Actions** : recharger média, corriger débit, revoir lavage et recarbonatation. [web:512][web:463]
- **Piège terrain** : considérer le filtre efficace uniquement parce que le pH monte légèrement. [web:463]

### 🟢 FICHE TERRAIN 6-AEP-T3 — Corrosion cuivre / goût métallique
- **Symptômes** : plaintes, Cu/Fe au robinet, coloration ou goût métallique.
- **Diagnostic** : vérifier stagnation, LSI, chlore, chlorures, historique matériau. [web:519][web:514]
- **Actions** : stabiliser l'eau, limiter dérives oxydantes, affiner stratégie corrosion control. [web:514][web:525]
- **Piège terrain** : se limiter à un prélèvement ponctuel sans tenir compte du temps de stagnation.

### 🟢 FICHE TERRAIN 6-AEP-T4 — Surentartrage chez abonnés
- **Symptômes** : dépôts blancs, baisse de débit, encrassement compteurs et organes terminaux.
- **Diagnostic** : vérifier LSI, RSI, calcium, TAC et température. [web:463][web:500]
- **Actions** : réduire sursaturation, réviser consignes de reminéralisation, confirmer en points hauts et bas. [web:501]
- **Piège terrain** : corriger trop brutalement et basculer d'une eau entartrante à une eau agressive.

### 🟢 FICHE TERRAIN 6-AEP-T5 — Changement de ressource ou de traitement
- **Symptômes** : dérive métaux, goût, couleur, dépôts après modification usine.
- **Diagnostic** : comparer avant/après sur pH, LSI, Fe, Cu, Pb, Cl⁻, SO₄²⁻, conductivité, chlore. [web:507][web:514]
- **Actions** : suivi renforcé sur plusieurs semaines, ajustement progressif, information exploitation. [web:507]
- **Piège terrain** : sous-estimer l'inertie chimique du réseau existant.

## Références croisées

- 🔗 Partie 1.4 — Rappels de base : unités, conversions, notations.
- 🔗 Partie 2.4 — Paramètres indicateurs et organoleptiques.
- 🔗 Partie 2.5 — Lecture opérationnelle TH, TAC, silice, gaz dissous.
- 🔗 Partie 3.4 — Indices LSI, RSI et critères d'interprétation.
- 🔗 Partie 3.5 — Outils numériques et calculateurs.
- 🔗 Partie 10.3 — KPI exploitation et dérives réseaux.

## Glossaire

| Terme | Définition courte |
|---|---|
| AEP | Alimentation en eau potable |
| TAC | Titre alcalimétrique complet |
| TH | Titre hydrotimétrique |
| LSI | Indice de saturation de Langelier |
| RSI | Indice de Ryznar |
| pHs | pH de saturation calcocarbonique |
| TDS | Total Dissolved Solids |
| CO₂ libre | Fraction dissoute acidifiante du système carbonaté |
| Recarbonatation | Ajustement par CO₂ pour retrouver l'équilibre carbonaté |
| Corrosion control | Maîtrise de la corrosion par ajustement chimique et/ou inhibiteur |
| Orthophosphate | Inhibiteur filmogène utilisé dans certaines stratégies réseau |

## Index des formules

| N° Formule | Objet |
|---|---|
| 6.A.1 | Alcalinité mmol/L ≈ mg/L as CaCO₃ / 50 |
| 6.A.2 | Ca hardness ≈ Ca × 2,497 |
| 6.A.3 | 1 °f = 10 mg/L as CaCO₃ |
| 6.A.4 | LSI = pH − pHs |
| 6.A.5 | pHs = f(T, Ca²⁺, TAC, TDS, γ) |
| 6.A.6 | RSI = 2pHs − pH |
| 6.A.7 | CaCO₃ + CO₂ + H₂O → Ca²⁺ + 2HCO₃⁻ |
| 6.A.8 | Dose = (objectif alcalinité − alcalinité initiale) / facteur |

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Perplexity | Création du Fichier 2 AEP : stabilisation, LSI/RSI réseau, reminéralisation, corrosion matériaux, KPI, arbres, fiches terrain |
| REV2 | 21/05/2026 | Perplexity | Intégration audit Red Team : contraintes réglementaires UE/FR, pHs corrigé TDS, filtres calcite, seuils pratiques par matériau, suivi post-changement, mise à jour KPI et tableau « Que faire si… » |
