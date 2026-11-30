# Partie 6 — Dossier corrosion, entartrage et stabilisation
## Fichier 2 — Eau potable / réseaux AEP / stabilisation de l'eau

**REV1 — version complète enrichie**  
**Date de génération : 21/05/2026**  
**Périmètre : eau potable, eaux décarbonatées/dessalées, réseaux AEP, stabilisation vis-à-vis des matériaux et du carbonate de calcium**

## Sommaire

- [6.A.1. Bases physico-chimiques en AEP](#6a1-bases-physico-chimiques-en-aep)
- [6.A.2. LSI, RSI et lecture réseau](#6a2-lsi-rsi-et-lecture-réseau)
- [6.A.3. Stabilisation et reminéralisation des eaux potables](#6a3-stabilisation-et-reminéralisation-des-eaux-potables)
- [6.A.4. Corrosion des matériaux en réseau](#6a4-corrosion-des-matériaux-en-réseau)
- [6.A.5. Exemples chiffrés AEP](#6a5-exemples-chiffrés-aep)
- [6.A.6. Outils pratiques : tableaux, KPI, arbres de décision](#6a6-outils-pratiques--tableaux-kpi-arbres-de-décision)
- [6.A.7. Fiches terrain réseau](#6a7-fiches-terrain-réseau)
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

En eau potable, la stabilisation vise à produire une eau ni trop agressive pour les matériaux, ni trop entartrante pour les conduites, compteurs, robinetteries et ouvrages. La lecture pratique repose principalement sur le couple **pH–alcalinité–calcium**, complété par la température, les TDS, les chlorures, les sulfates et, selon le contexte, les inhibiteurs phosphatés [web:489][web:490][web:493].

Le SUEZ Water Handbook rappelle que si le pH de l’eau est supérieur au pH de saturation pHs, l’eau tend à déposer du carbonate de calcium ; s’il est inférieur, l’eau tend au contraire à le dissoudre, et elle est alors dite agressive [web:489].

Dans les réseaux AEP, la stratégie robuste consiste à viser une eau **stabilisée** plutôt qu’un simple respect ponctuel du pH. Cela conduit en pratique à corriger les eaux trop douces, décarbonatées ou dessalées par reminéralisation, neutralisation ou filtration sur calcite, puis à suivre la stabilité au réseau avec indicateurs corrosion/tartre et retour terrain [web:490][web:492][web:493].

---

## 6.A.1. Bases physico-chimiques en AEP

La qualité de stabilité d’une eau potable dépend d’abord de son équilibre calco-carbonique. Une eau à faible dureté, faible alcalinité et pH trop bas possède peu de pouvoir tampon et devient plus susceptible d’attaquer les matériaux métalliques ou les couches carbonatées protectrices [web:490][web:492].

À l’inverse, une eau plus minéralisée, avec calcium et bicarbonates suffisants, peut former des dépôts carbonatés protecteurs ; si l’excès devient trop important, cette protection se transforme en entartrage pénalisant pour l’hydraulique et les équipements [web:489][web:490].

### 6.A.1.1 Paramètres clés de lecture AEP

| Paramètre | Rôle en réseau | Unité |
|---|---|---|
| pH | Conditionne stabilité, corrosion et désinfection | — |
| Alcalinité / TAC | Capacité tampon, résistance aux variations de pH | mg/L CaCO₃ / mmol/L |
| Calcium | Contribue à l’équilibre CaCO₃ | mg/L ou mg/L CaCO₃ |
| TDS / conductivité | Niveau global de minéralisation | mg/L / µS/cm |
| Température | Modifie équilibres et vitesses de réaction | °C |
| Chlorures | Facteur aggravant de corrosion localisée | mg/L |
| Sulfates | Facteur aggravant sur certains matériaux | mg/L |
| Orthophosphate | Inhibiteur de corrosion si stratégie dédiée | mg/L PO₄ |
| Chlore libre / oxydant | Peut influer sur la stabilité des matériaux | mg/L |

### 6.A.1.2 Rappels utiles

📐 **Formule 6.A.1 — Conversion alcalinité**

\[
Alcalinite\ (mmol/L) \approx \frac{Alcalinite\ (mg/L\ as\ CaCO_3)}{50}
\]

📐 **Formule 6.A.2 — Dureté calcique équivalente**

\[
Ca\ hardness\ (mg/L\ as\ CaCO_3) \approx Ca^{2+}(mg/L) \times 2.497
\]

📐 **Formule 6.A.3 — Conversion degré français**

\[
1\ ^\circ f = 10\ mg/L\ as\ CaCO_3
\]

⭐ Une eau potable faiblement minéralisée n’est pas automatiquement “bonne” pour un réseau : sans alcalinité et calcium suffisants, elle devient plus difficile à stabiliser vis-à-vis du plomb, du cuivre, de l’acier galvanisé ou de certains bétons [web:490][web:493][web:497].

### 6.A.1.3 Cas particuliers AEP

- **Eaux décarbonatées** : risque de sous-saturation carbonatée si la neutralisation/rééquilibrage est insuffisante [web:490].
- **Eaux dessalées / osmose inverse** : très faible minéralisation, nécessité fréquente de reminéralisation sur calcite ou réactifs alcalins [web:490][web:491].
- **Changements de ressource** : toute modification de mélange, de désinfection ou d’inhibiteur peut déstabiliser la corrosion au réseau et doit être suivie de près [web:493].

---

## 6.A.2. LSI, RSI et lecture réseau

Le LSI reste l’indicateur le plus utilisé pour apprécier la tendance d’une eau à dissoudre ou précipiter le carbonate de calcium. Le SUEZ Water Handbook rappelle la règle d’interprétation simple : pH > pHs, l’eau est entartrante ; pH < pHs, elle est agressive [web:489].

📐 **Formule 6.A.4 — Indice de Langelier**

\[
LSI = pH - pH_s
\]

📐 **Formule 6.A.5 — Recalcul du pHs**

\[
pH_s = pH - LSI
\]

Le RSI complète le LSI par une lecture empirique de la stabilité. Il reste utile comme indicateur secondaire, surtout pour comparer plusieurs scénarios de stabilisation [web:493].

📐 **Formule 6.A.6 — Indice de Ryznar**

\[
RSI = 2pH_s - pH
\]

### 6.A.2.1 Interprétation réseau

| Situation | Lecture pratique | Risque dominant |
|---|---|---|
| LSI < 0 | Eau sous-saturée en CaCO₃ | Eau agressive [web:489] |
| LSI proche de 0 | Zone de stabilité | Réseau plus robuste |
| LSI > 0 | Eau sursaturée | Entartrage / dépôts [web:489] |
| RSI > 7 | Tendance corrosive | Surveillance matériaux |
| RSI ≈ 6 | Équilibre relatif | Zone recherchée |
| RSI < 6 | Tendance entartrante | Dépôts plus probables |

### 6.A.2.2 Limites d’interprétation

⚠️ Le LSI ne suffit pas à lui seul pour prédire le relargage plomb/cuivre. Les pratiques de corrosion control insistent aussi sur le suivi du chlore, des chlorures, sulfates, de la conductivité, des inhibiteurs résiduels, de la température et de l’historique réseau [web:493].

⚠️ Une eau “à LSI correct” peut rester problématique si la qualité varie fortement dans le temps ou si un changement de traitement a rompu l’état d’équilibre des conduites [web:493][web:497].

### 6.A.2.3 Fenêtres de pilotage AEP

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---:|---:|---:|---:|---|
| pH sortie usine | — | 7,2–8,0 | 7,0–7,2 ou 8,0–8,3 | < 7,0 ou > 8,3 | Revoir neutralisation [web:489][web:490] |
| LSI | — | -0,2 à +0,2 | -0,5 à -0,2 ou +0,2 à +0,5 | < -0,5 ou > +0,5 | Ajuster pH/TAC/Ca |
| RSI | — | 6,2–7,0 | 5,8–6,2 ou 7,0–7,5 | < 5,8 ou > 7,5 | Revoir stratégie stabilité |
| Alcalinité | mg/L CaCO₃ | 40–120 | 25–40 ou 120–180 | < 25 ou > 180 | Contrôler pouvoir tampon [web:496] |
| Calcium | mg/L | 20–80 | 10–20 ou 80–120 | < 10 ou > 120 | Ajuster reminéralisation |
| Orthophosphate résiduel | mg/L PO₄ | selon consigne | -20% consigne | -40% consigne | Corriger dosage [web:493] |

🌳 **Arbre de décision 6.A-A — Eau agressive ou entartrante ?**

```mermaid
flowchart TD
A[Mesurer pH TAC calcium TDS temperature] --> B[Calculer LSI et RSI]
B --> C{LSI < -0.2 ?}
C -->|Oui| D[Eau agressive]
D --> E[Verifier faible alcalinite / faible calcium / eau dessalee]
E --> F[Neutralisation ou remineralisation]
C -->|Non| G{LSI > 0.2 ?}
G -->|Oui| H[Risque entartrage]
H --> I[Verifier surdosage alcalin ou calcium trop eleve]
I --> J[Reajuster consignes]
G -->|Non| K[Zone stable]
K --> L[Confirmer par retour terrain et materiaux]
```

---

## 6.A.3. Stabilisation et reminéralisation des eaux potables

La reminéralisation vise à corriger l’équilibre calco-carbonique pour protéger les structures et les canalisations de distribution contre la corrosion [web:490]. Dans les unités d’eau dessalée ou très adoucie, elle sert aussi à réintroduire du calcium et à remonter le pH vers une zone compatible avec la distribution [web:491].

### 6.A.3.1 Principaux leviers

| Levier | Effet recherché | Cas d’usage |
|---|---|---|
| Filtration sur calcite | Dissolution CaCO₃, hausse calcium + bicarbonates + pH | Eaux douces, eaux dessalées [web:492] |
| Soude | Relèvement pH rapide | Ajustement fin aval |
| Chaux | Hausse pH + alcalinité | Correction économique mais plus contraignante |
| Carbonate / bicarbonate | Renforcement tampon | Stabilisation douce |
| CO₂ + calcite | Recarbonatation contrôlée | Filières décarbonatées / dessalées |
| Orthophosphate | Réduction corrosion matériaux | Réseaux sensibles Pb/Cu [web:493][web:497] |

### 6.A.3.2 Reminéralisation sur calcite

L’approche décrite dans les supports de conditionnement de l’eau potable consiste à faire passer l’eau faiblement dure et à bas pH sur un lit de carbonate de calcium, ce qui permet de dissoudre du calcium et des bicarbonates tout en augmentant le pH [web:492].

📐 **Formule 6.A.7 — Réaction simplifiée de dissolution de la calcite**

\[
CaCO_3 + CO_2 + H_2O \rightarrow Ca^{2+} + 2HCO_3^-
\]

⭐ Cette réaction montre pourquoi la disponibilité en CO₂ et le temps de contact sont déterminants pour l’efficacité d’un filtre à calcite.

### 6.A.3.3 Stabilisation par ajustement pH / alcalinité

📐 **Formule 6.A.8 — Besoin alcalin simplifié**

\[
Dose\ reactif\ (mg/L) = \frac{Objectif\ alcalinite - Alcalinite\ initiale}{Facteur\ d'apport}
\]

En pratique, le réglage se fait en boucle courte avec mesure pH/TAC/calcium en sortie et validation réseau, car une correction “en usine” théoriquement parfaite peut devenir instable après mélange, stockage ou variations saisonnières.

### 6.A.3.4 Corrosion control par orthophosphate

Les démarches de contrôle corrosion aux États-Unis mettent en avant deux stratégies principales : l’ajustement pH/alcalinité et l’addition d’orthophosphate [web:493]. Les paramètres à suivre avant et après toute optimisation sont notamment pH, alcalinité ou DIC, chlore, résiduel inhibiteur, chlorures, sulfates, conductivité et température [web:493].

🛡️ **Sécurité 6.A-S1 — Inhibiteurs phosphatés**

Les solutions phosphatées nécessitent contrôle de compatibilité, rinçage des postes, stockage séparé des oxydants forts et vérification du point d’injection pour éviter précipitations locales, dépôts ou sous-dosage aval.

### 6.A.3.5 KPI reminéralisation

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---:|---:|---:|---:|---|
| pH aval filtre calcite | — | 7,2–7,8 | 7,0–7,2 ou 7,8–8,2 | < 7,0 ou > 8,2 | Ajuster contact / CO₂ |
| Calcium aval | mg/L | +10 à +40 vs amont | dérive ±20% | hors plage | Vérifier dissolution |
| TAC aval | mg/L CaCO₃ | +20 à +60 vs amont | dérive ±20% | hors plage | Vérifier média / débit |
| Perte de charge filtre | mCE | nominal | +20% | +40% | Lavage / rechargement |
| Résiduel orthophosphate | mg/L PO₄ | consigne ±10% | ±20% | ±30% | Corriger pompe doseuse |

---

## 6.A.4. Corrosion des matériaux en réseau

La corrosion réseau ne dépend pas uniquement de l’équilibre carbonaté. Elle dépend aussi des matériaux présents, des couples métalliques, des zones stagnantes, du désinfectant, de la température et de l’historique des dépôts [web:493][web:497].

### 6.A.4.1 Matériaux sensibles

| Matériau | Risques fréquents | Points de vigilance |
|---|---|---|
| Cuivre | Dissolution, piqûres | pH bas, eau douce, oxydants |
| Acier galvanisé | Corrosion et relargage Zn/Fe | Eau agressive, déséquilibre pH |
| Plomb / alliages anciens | Relargage | Stabilité chimique, orthophosphate [web:493] |
| Fonte / acier | Corrosion interne, dépôts rouille | O₂, stagnation, variations qualité |
| Béton/ciment | Attaque par eau agressive | Faible alcalinité, CO₂ libre |

### 6.A.4.2 Signaux faibles terrain

- eau colorée après variation de régime hydraulique ;
- goût métallique ou plaintes consommateurs ;
- dépassements récurrents Fe/Cu/Pb au point d’usage ;
- baisse progressive de section hydraulique ;
- instabilité après changement de ressource ou de traitement [web:493].

### 6.A.4.3 Changement de traitement : vigilance maximale

Les retours d’expérience en corrosion control insistent sur la nécessité de réévaluer le dispositif dès qu’il y a changement de ressource, changement de traitement, dépassement plomb/cuivre ou remplacement de branchements [web:493]. Un suivi renforcé avant/après changement permet d’identifier rapidement les effets non souhaités [web:493].

📜 **Référence pratique**

L’OMS souligne que le pH fait partie des paramètres opérationnels suivis pour maîtriser qualité et acceptabilité de l’eau distribuée, sans fixer de valeur-guide sanitaire fondée sur la toxicologie pour le pH lui-même [web:485].

---

## 6.A.5. Exemples chiffrés AEP

### 6.A.5.1 Exemple 1 — Eau dessalée à reminéraliser

📊 **Données**

- pH = 6,2
- Calcium = 4 mg/L
- Alcalinité = 12 mg/L as CaCO₃
- TDS = 80 mg/L
- Température = 20 °C

**Lecture** : eau très faiblement minéralisée, très probablement agressive pour le réseau si distribuée sans post-traitement [web:490][web:491].

**Stratégie** : filtration sur calcite + ajustement final pH pour viser calcium 25–40 mg/L, alcalinité 40–60 mg/L as CaCO₃ et LSI proche de l’équilibre.

### 6.A.5.2 Exemple 2 — Eau décarbonatée insuffisamment stabilisée

📊 **Données**

- pH sortie = 7,0
- Calcium = 18 mg/L
- TAC = 22 mg/L as CaCO₃
- LSI = -0,45

**Lecture** : zone d’alerte corrosion ; le pH seul peut sembler acceptable mais le faible TAC rend l’eau instable.

**Action** : renforcer pouvoir tampon puis recalculer LSI/RSI après stockage.

### 6.A.5.3 Exemple 3 — Surcorrection alcaline

📊 **Données**

- pH = 8,25
- Calcium = 75 mg/L
- TAC = 155 mg/L as CaCO₃
- LSI = +0,55

**Lecture** : eau plutôt entartrante, risque de dépôts sur compteurs, robinets et zones chaudes.

**Action** : réduire consigne alcaline et lisser dosage.

### 6.A.5.4 Exemple 4 — Contrôle corrosion par orthophosphate

📊 **Situation**

Un réseau ancien présente une hausse du cuivre et du plomb après changement de mélange de ressources. La revue des paramètres montre une baisse d’alcalinité, une modification du résiduel chlore et l’absence de résiduel orthophosphate stable.

**Approche** : réoptimisation pH/alcalinité + programme orthophosphate avec suivi renforcé pH, DIC/alcalinité, chlore, chlorures, sulfates, conductivité, température et résiduel inhibiteur [web:493].

---

## 6.A.6. Outils pratiques : tableaux, KPI, arbres de décision

### 6.A.6.1 Tableau “Que faire si…”

| Problème | Paramètre à vérifier | Seuil / signal | Action immédiate | Référence |
|---|---|---|---|---|
| Eau agressive au départ usine | LSI | < -0,2 | Revoir neutralisation / reminéralisation | 🔧 6.A.3 |
| pH correct mais corrosion persistante | Cl⁻ / SO₄²⁻ / chlore / inhibiteur | dérive | Diagnostic complet corrosion | 🔧 6.A.4 |
| Eau très douce après OI | Ca + TAC | trop faibles | Filtre calcite ou ajout alcalin | 🔧 6.A.3 |
| Dépôts chez abonnés | LSI | > +0,3 | Réduire sursaturation | 🔧 6.A.2 |
| Instabilité après changement ressource | Historique qualité | rupture tendance | Suivi renforcé avant/après | 🔧 6.A.4 |
| Orthophosphate inefficace | Résiduel PO₄ | sous consigne | Vérifier dosage / point injection | 🔧 6.A.3 |
| pH aval filtre calcite trop bas | CO₂ / temps contact | insuffisant | Ajuster hydraulique / CO₂ | 🔧 6.A.7 |
| Goût métallique | pH / Cu / Fe | plaintes | Contrôler corrosion réseau | 🔧 6.A.7 |

### 6.A.6.2 KPI critiques AEP

| KPI | Unité | Normal | Alerte | Critique |
|---|---:|---:|---:|---:|
| LSI sortie usine | — | -0,2 à +0,2 | -0,5 à -0,2 ou +0,2 à +0,5 | < -0,5 ou > +0,5 |
| TAC | mg/L CaCO₃ | 40–120 | 25–40 ou 120–180 | < 25 ou > 180 |
| Calcium | mg/L | 20–80 | 10–20 ou 80–120 | < 10 ou > 120 |
| pH réseau | — | 7,0–8,2 | 6,8–7,0 ou 8,2–8,5 | < 6,8 ou > 8,5 |
| Conductivité | µS/cm | stable | +10% | +20% |
| Résiduel orthophosphate | mg/L PO₄ | consigne ±10% | ±20% | ±30% |

🌳 **Arbre de décision 6.A-B — Choix de stabilisation AEP**

```mermaid
flowchart TD
A[Eau AEP a stabiliser] --> B{Eau tres douce / dessalee ?}
B -->|Oui| C[Filtre calcite ou remineralisation chimique]
B -->|Non| D{LSI negatif ?}
D -->|Oui| E[Augmenter pH et/ou alcalinite]
D -->|Non| F{LSI positif ?}
F -->|Oui| G[Reduire sursaturation ou durete]
F -->|Non| H[Verifier corrosion materiaux et historique]
H --> I{Pb/Cu ou reseau sensible ?}
I -->|Oui| J[Etudier orthophosphate + monitoring]
I -->|Non| K[Suivi normalise]
```

---

## 6.A.7. Fiches terrain réseau

### 🟢 FICHE TERRAIN 6-AEP-T1 — Eau agressive en sortie usine

**🔴 Symptômes**

- LSI négatif répété
- pH correct mais TAC faible
- dérives corrosion au réseau

**🔍 Diagnostic**

1. Mesurer pH, TAC, calcium, conductivité, température.
2. Calculer LSI et RSI.
3. Vérifier stabilité sur 3 jours et non sur un seul point.
4. Contrôler mélange de ressources.

**✅ Actions**

- Augmenter alcalinité et/ou calcium.
- Ajuster pH final.
- Vérifier effet après stockage et reprise hydraulique.

**⚠️ Piège terrain**

Ne pas conclure sur le seul pH ; une eau à pH 7 peut rester agressive si TAC et calcium sont trop faibles.

---

### 🟢 FICHE TERRAIN 6-AEP-T2 — Filtre calcite inefficace

**🔴 Symptômes**

- pH aval trop bas
- gain calcium insuffisant
- TAC aval insuffisant

**🔍 Diagnostic**

1. Vérifier granulométrie et hauteur de lit.
2. Mesurer CO₂ disponible.
3. Contrôler vitesse de filtration et temps de contact.
4. Vérifier colmatage ou canalisation préférentielle.

**✅ Actions**

- Recharger média.
- Corriger hydraulique.
- Ajuster éventuellement recarbonatation.

**📊 Donnée de référence**

Le passage sur un filtre calcaire permet d’augmenter calcium, bicarbonates et pH pour les eaux trop douces [web:492].

---

### 🟢 FICHE TERRAIN 6-AEP-T3 — Corrosion cuivre / goût métallique

**🔴 Symptômes**

- plainte goût métallique
- coloration légère bleutée
- analyse cuivre en hausse

**🔍 Diagnostic**

1. Contrôler pH, alcalinité, température et temps de stagnation.
2. Vérifier changements de traitement récents.
3. Contrôler chlore libre et conductivité.

**✅ Actions**

- Revoir stabilité eau distribuée.
- Évaluer stratégie inhibiteur si réseau sensible.
- Renforcer purge et information exploitation.

---

### 🟢 FICHE TERRAIN 6-AEP-T4 — Surentartrage chez abonnés

**🔴 Symptômes**

- dépôts sur mousseurs
- compteurs ralentis
- plaintes eau dure / chauffe-eau encrassés

**🔍 Diagnostic**

1. Contrôler LSI, TAC, calcium, température ECS.
2. Vérifier surcorrection alcaline.
3. Comparer zones réseau.

**✅ Actions**

- Réduire consigne si sursaturation confirmée.
- Lisser dosage correcteur.
- Vérifier variabilité journalière.

---

### 🟢 FICHE TERRAIN 6-AEP-T5 — Changement de ressource ou de traitement

**🔴 Symptômes**

- dérive plomb/cuivre/fer après modification usine
- plaintes nouvelles
- instabilité KPI réseau

**🔍 Diagnostic**

1. Comparer historique avant/après changement.
2. Suivre pH, alcalinité/DIC, chlore, inhibiteur, chlorures, sulfates, conductivité, température.
3. Identifier zones les plus sensibles.

**✅ Actions**

- Mettre en place suivi renforcé 4 à 12 semaines.
- Ajuster progressivement.
- Ne pas multiplier les changements simultanés.

**📊 Donnée de référence**

Les études de corrosion control recommandent une surveillance renforcée avant et après tout changement de ressource, de traitement ou de dispositif réseau [web:493].

---

## Références croisées

- 🔗 Partie 2.4 — Paramètres indicateurs et organoleptiques.
- 🔗 Partie 2.5 — Lecture opérationnelle TH, TAC, silice, gaz dissous.
- 🔗 Partie 3.4 — Indices LSI, RSI et critères d’interprétation.
- 🔗 Partie 3.5 — Outils numériques et calculateurs.
- 🔗 Partie 10.3 — KPI exploitation et dérives réseaux.

## Glossaire

| Terme | Définition courte |
|---|---|
| AEP | Alimentation en eau potable |
| Aggressive water | Eau sous-saturée vis-à-vis du CaCO₃ |
| Alcalinité | Pouvoir tampon de l’eau |
| Calcite | Forme cristalline du carbonate de calcium |
| Corrosion control | Ensemble des mesures de maîtrise du relargage matériaux |
| DIC | Carbone inorganique dissous |
| LSI | Langelier Saturation Index |
| pHs | pH de saturation CaCO₃ |
| Orthophosphate | Inhibiteur de corrosion basé phosphate |
| Recarbonatation | Réintroduction contrôlée de CO₂ |
| Reminéralisation | Réintroduction calcium/alcalinité pour stabiliser l’eau |
| RSI | Ryznar Stability Index |
| TAC | Titre alcalimétrique complet |
| TH | Dureté totale |
| TDS | Solides dissous totaux |

## Index des formules

| N° | Formule | Objet |
|---|---|---|
| 6.A.1 | Alcalinité mmol/L ≈ mg/L as CaCO₃ / 50 | Conversion TAC |
| 6.A.2 | Ca hardness ≈ Ca × 2,497 | Dureté calcique |
| 6.A.3 | 1 °f = 10 mg/L as CaCO₃ | Conversion degré français |
| 6.A.4 | LSI = pH − pHs | Tendance agressive / entartrante |
| 6.A.5 | pHs = pH − LSI | Recalcul pHs |
| 6.A.6 | RSI = 2pHs − pH | Indice Ryznar |
| 6.A.7 | CaCO₃ + CO₂ + H₂O → Ca²⁺ + 2HCO₃⁻ | Dissolution calcite |
| 6.A.8 | Dose = besoin alcalinité / facteur | Correction chimique |

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Perplexity | Création du Fichier 2 AEP : stabilisation, LSI/RSI réseau, reminéralisation, corrosion matériaux, KPI, arbres, fiches terrain |
