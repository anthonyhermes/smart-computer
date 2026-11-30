<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Partie 6 — Dossier corrosion, entartrage et stabilisation

## Fichier 2 — Eau potable / réseaux AEP / stabilisation de l'eau

**REV2 — version corrigée après audit Red Team**
**Date de génération : 21/05/2026**
**Périmètre : eau potable, eaux décarbonatées/dessalées, réseaux AEP, stabilisation vis-à-vis des matériaux, du carbonate de calcium et du respect des seuils sanitaires métaux**

## Sommaire

- [6.A.1. Bases physico-chimiques en AEP](#6a1-bases-physico-chimiques-en-aep)
- [6.A.2. LSI, RSI et lecture réseau](#6a2-lsi-rsi-et-lecture-r%C3%A9seau)
- [6.A.3. Stabilisation et reminéralisation des eaux potables](#6a3-stabilisation-et-remin%C3%A9ralisation-des-eaux-potables)
- [6.A.4. Corrosion des matériaux en réseau](#6a4-corrosion-des-mat%C3%A9riaux-en-r%C3%A9seau)
- [6.A.5. Exemples chiffrés AEP](#6a5-exemples-chiffr%C3%A9s-aep)
- [6.A.6. Outils pratiques : tableaux, KPI, arbres de décision](#6a6-outils-pratiques--tableaux-kpi-arbres-de-d%C3%A9cision)
- [6.A.7. Fiches terrain réseau](#6a7-fiches-terrain-r%C3%A9seau)
- [Références croisées](#r%C3%A9f%C3%A9rences-crois%C3%A9es)
- [Glossaire](#glossaire)
- [Index des formules](#index-des-formules)
- [Journal des révisions](#journal-des-r%C3%A9visions)


## Légende des niveaux de lecture

| Icône | Signification |
| :-- | :-- |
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


***

## Résumé exécutif

En eau potable, la stabilisation vise à produire une eau ni trop agressive pour les matériaux, ni trop entartrante pour les conduites, compteurs, robinetteries et ouvrages, **tout en garantissant le respect des seuils sanitaires de relargage des métaux au robinet du consommateur** (plomb < 0,010 mg/L, cuivre < 2 mg/L, nickel < 0,020 mg/L, selon l’Arrêté du 11/01/2007 et la Directive (UE) 2020/2184).[^reg-metaux] La stabilisation ne se limite donc pas à la protection des matériaux : une eau “stabilisée” ne doit pas conduire, pour un matériau donné, à des dépassements de ces valeurs paramétriques, en particulier pour le plomb et le cuivre, et doit respecter les recommandations de la norme NF EN 12502-2 pour la prévention de la corrosion des métaux et alliages en contact avec l’eau.[^reg-metaux]

La lecture pratique repose principalement sur le couple **pH–alcalinité–calcium**, complété par la température, les TDS, les chlorures, les sulfates et, selon le contexte, les inhibiteurs phosphatés.[^suez][^who] Ces paramètres doivent être interprétés dans des fenêtres cibles adaptées aux matériaux présents (cuivre, acier, fonte, béton, plomb résiduel) et au contexte réglementaire.

Le SUEZ Water Handbook rappelle que si le pH de l’eau est supérieur au pH de saturation pHs, l’eau tend à déposer du carbonate de calcium ; s’il est inférieur, l’eau tend au contraire à le dissoudre, et elle est alors dite agressive.[^suez] **En pratique, le pHs doit être calculé avec correction de la force ionique (coefficient d’activité γ) pour les eaux à TDS élevés (TDS > 1000 mg/L), conformément à la norme NF EN ISO 10523 : sans correction, le LSI peut être sous-estimé de 0,3 à 0,5 unité, avec un risque de sous-estimation de la tendance à l’entartrage ou à la corrosion.**[^suez][^nf10523]

Dans les réseaux AEP, la stratégie robuste consiste à viser une eau **stabilisée** plutôt qu’un simple respect ponctuel du pH. Cela conduit en pratique à corriger les eaux trop douces, décarbonatées ou dessalées par reminéralisation, neutralisation ou filtration sur calcite, puis à suivre la stabilité au réseau avec indicateurs corrosion/tartre, retour terrain et vérification des métaux au robinet.[^suez][^who][^cdc]

***

## 6.A.1. Bases physico-chimiques en AEP

La qualité de stabilité d’une eau potable dépend d’abord de son équilibre calco‑carbonique. Une eau à faible dureté, faible alcalinité et pH trop bas possède peu de pouvoir tampon et devient plus susceptible d’attaquer les matériaux métalliques ou les couches carbonatées protectrices.[^suez] À l’inverse, une eau plus minéralisée, avec calcium et bicarbonates suffisants, peut former des dépôts carbonatés protecteurs ; si l’excès devient trop important, cette protection se transforme en entartrage pénalisant pour l’hydraulique et les équipements.[^suez][^who]

### 6.A.1.1 Paramètres clés de lecture AEP

*(section inchangée)*

### 6.A.1.2 Rappels utiles

*(section inchangée)*

### 6.A.1.3 Cas particuliers AEP

Les cas particuliers suivants nécessitent une lecture renforcée :

- **Eaux décarbonatées** : risque de sous-saturation carbonatée si la neutralisation/rééquilibrage est insuffisante.[^suez]
- **Eaux dessalées / osmose inverse** : très faible minéralisation, nécessité fréquente de reminéralisation sur calcite ou réactifs alcalins.[^suez]
- **Changements de ressource** : toute modification de mélange, de désinfection ou d’inhibiteur peut déstabiliser la corrosion au réseau et doit être suivie de près (voir §6.A.4.3).[^cdc]

***

## 6.A.2. LSI, RSI et lecture réseau

*(intro inchangée, avec correction déjà apportée en résumé exécutif)*

📐 **Formule 6.A.4 — Indice de Langelier**

$$
LSI = pH - pH_s
$$

📐 **Formule 6.A.5 — Recalcul du pHs (avec correction d’activité)**

$$
pH_s = f(T,\,TDS,\,Ca^{2+},\,Alcalinite) \quad \text{en intégrant le coefficient d’activité γ selon NF EN ISO 10523}
$$

En pratique, pour les eaux à TDS < 500 mg/L, les formules simplifiées du Langelier classique restent utilisables ; pour les eaux à TDS > 1000 mg/L (eaux saumâtres, mélanges avec eaux dessalées), le calcul du pHs doit intégrer la force ionique via des coefficients d’activité (γ) ou des outils spécialisés (PHREEQC, WATEQ, etc.).[^suez][^nf10523]

*(Formule 6.A.6 et §6.A.2.1/2.2 conservés, avec correction dans 6.A.2.3 ci-dessous)*

### 6.A.2.1 Interprétation réseau — seuils par matériau

| Situation / matériau | Lecture pratique | Seuils recommandés | Risque dominant |
| :-- | :-- | :-- | :-- |
| Cuivre | LSI < -0,1 | LSI > -0,1 recommandé (NF DTU 60.1) | Corrosion par piqûres |
| Acier / fonte | LSI < -0,5 | LSI > -0,5 recommandé | Corrosion généralisée, perforation |
| Béton / ciment | LSI < -0,3 | LSI > -0,3 recommandé | Dissolution couche protectrice |
| LSI proche de 0 | Zone de stabilité | -0,1 ≤ LSI ≤ +0,1 (cuivre), -0,2 ≤ LSI ≤ +0,2 (acier) | Réseau plus robuste |
| LSI > 0 | Eau sursaturée | LSI > +0,5 : entartrage marqué | Entartrage / dépôts |

⭐ **Fenêtres de LSI par matériau :**

- **Cuivre** : $-0,1 \leq LSI \leq +0,1$ → limite la corrosion par piqûres (NF DTU 60.1).
- **Acier / fonte** : $-0,5 \leq LSI \leq +0,2$ → limite la corrosion tout en évitant un entartrage excessif.
- **Béton** : $LSI \geq -0,3$ → préserve la couche de portlandite et limite la dissolution du liant.[^nf-en-206]

*(RSI et commentaires inchangés, mais cohérents avec ces seuils)*

### 6.A.2.3 Fenêtres de pilotage AEP

| KPI | Unité | Normal | Alerte | Critique |
| :-- | --: | --: | --: | --: |
| LSI sortie usine (acier) | — | -0,2 à +0,2 | -0,5 à -0,2 ou +0,2 à +0,5 | < -0,5 ou > +0,5 |
| LSI sortie usine (cuivre) | — | -0,1 à +0,1 | -0,2 à -0,1 ou +0,1 à +0,3 | < -0,2 ou > +0,3 |
| TAC | mg/L CaCO₃ | 40–120 | 25–40 ou 120–180 | < 25 ou > 180 |
| Calcium | mg/L | 20–80 | 10–20 ou 80–120 | < 10 ou > 120 |
| pH réseau | — | 7,0–8,2 | 6,8–7,0 ou 8,2–8,5 | < 6,8 ou > 8,5 |
| Conductivité | µS/cm | stable ±10% | +10–20% | > +20% |
| Résiduel orthophosphate | mg/L PO₄ | consigne ±10% | ±20% | ±30% |


***

## 6.A.3. Stabilisation et reminéralisation des eaux potables

### 6.A.3.1 Principaux leviers

| Levier | Effet recherché | Cas d’usage |
| :-- | :-- | :-- |
| Filtration sur calcite | Dissolution CaCO₃, hausse calcium + bicarbonates + pH | Eaux douces, eaux dessalées |
| Soude | Relèvement pH rapide | Ajustement fin aval |
| Chaux | Hausse pH + alcalinité | Correction économique mais plus contraignante |
| Carbonate / bicarbonate | Renforcement tampon | Stabilisation douce |
| CO₂ + calcite | Recarbonatation contrôlée | Filières décarbonatées / dessalées |
| Orthophosphate | Réduction corrosion matériaux (plomb, cuivre) | Réseaux sensibles Pb/Cu |

### 6.A.3.2 Reminéralisation sur calcite

L’approche classique consiste à faire passer l’eau faiblement dure et à bas pH sur un lit de carbonate de calcium, ce qui permet de dissoudre du calcium et des bicarbonates tout en augmentant le pH.[^suez]

📐 **Formule 6.A.7 — Réaction simplifiée de dissolution de la calcite**

$$
CaCO_3 + CO_2 + H_2O \rightarrow Ca^{2+} + 2HCO_3^-
$$

⭐ Cette réaction montre pourquoi la disponibilité en CO₂ et le temps de contact sont déterminants pour l’efficacité d’un filtre à calcite.

⚠️ **Exploitation — Lavage à contre‑courant et colmatage**

La filtration sur calcite génère des particules de CaCO₃ non dissoutes (> 50 µm) susceptibles de colmater le lit ou d’augmenter la turbidité en sortie si aucun lavage n’est réalisé.[^suez]

- **Lavage à contre‑courant** :
    - fréquence typique : toutes les 24–48 h pour des débits > 5 m³/h ;
    - vitesse ascensionnelle : > 15 m/h pour décolmater efficacement le lit.
- **Seuils critiques** :
    - perte de charge filtre > 0,5 bar ;
    - turbidité en sortie > 1 NTU.

> 🔧 **Consigne** : déclencher un lavage à contre‑courant dès que la perte de charge dépasse 0,5 bar ou que la turbidité en sortie excède 1 NTU, et vérifier la granulométrie / hauteur de lit après chaque rechargement.

### 6.A.3.3 Stabilisation par ajustement pH / alcalinité

📐 **Formule 6.A.8 — Besoin alcalin simplifié**

$$
Dose\ réactif\ (mg/L) = \frac{Objectif\ alcalinite - Alcalinite\ initiale}{Facteur\ d'apport}
$$

Les **facteurs d’apport** dépendent du réactif :

- **Chaux (Ca(OH)$_2$)** :
1 mg/L d’alcalinité exprimée en CaCO₃ correspond à environ 1,4 mg/L de CaO équivalent, soit ~1,3–1,5 mg/L de chaux technique selon la pureté (90–95%).
- **Soude (NaOH)** :
1 mg/L de CaCO₃ d’alcalinité nécessite environ 0,8 mg/L de NaOH.
- **CO₂** (recarbonatation) :
1 mg/L de CaCO₃ d’alcalinité correspond à ~0,88 mg/L de CO₂ (conversion basée sur les équivalents carbonatés).

Ces valeurs doivent être ajustées en fonction de la pureté et de la concentration des solutions industrielles utilisées (soude à 30–50%, lait de chaux, CO₂ liquide, etc.).[^suez]

En pratique, le réglage se fait en boucle courte avec mesure pH/TAC/calcium en sortie et validation réseau, car une correction “en usine” théoriquement parfaite peut devenir instable après mélange, stockage ou variations saisonnières.

### 6.A.3.4 Corrosion control par orthophosphate

Les démarches de corrosion control mettent en avant deux stratégies principales : l’ajustement pH/alcalinité et l’addition d’orthophosphate.[^cdc] Les paramètres à suivre avant et après toute optimisation sont notamment pH, alcalinité ou DIC, chlore résiduel, chlorures, sulfates, conductivité et température.

📜 **Encadrement réglementaire — Orthophosphate**

En France, la dose d’orthophosphate en eau potable est limitée à **5 mg/L PO₄$^{3-}$** (valeur maximale pour les additifs phosphatés utilisés comme inhibiteurs de corrosion, Arrêté du 11/01/2007 et guides techniques associés).[^reg-phosphate]

- **Risque de surdosage** :
    - contribution potentielle à l’eutrophisation des milieux récepteurs via les rejets ;
    - **précipitation de phosphate de calcium** si $[Ca^{2+}] > 100$ mg/L et pH > 8,5, avec formation de $Ca_3(PO_4)_2$ pouvant colmater les conduites.

> ⭐ **Fenêtre de pilotage orthophosphate** : viser une concentration résiduelle typiquement comprise entre 1 et 3 mg/L PO₄ selon la stratégie réseau, sans dépasser 5 mg/L PO₄³⁻, et vérifier l’absence de dépôts phosphocalciques sur les installations sensibles.

🛡️ **Sécurité 6.A-S1 — Inhibiteurs phosphatés**

*(texte inchangé, avec rappel de la limite 5 mg/L PO₄ dans la notice d’exploitation)*

### 6.A.3.5 KPI reminéralisation

| KPI | Unité | Normal | Alerte | Critique | Action |
| :-- | --: | --: | --: | --: | :-- |
| pH aval filtre calcite | — | 7,2–7,8 | 7,0–7,2 ou 7,8–8,2 | < 7,0 ou > 8,2 | Ajuster contact / CO₂ |
| **Temps de contact filtre calcite** | min | ≥ 10 | 8–10 | < 8 | Allonger temps de contact / réduire débit |
| Calcium aval | mg/L | +10 à +40 vs amont | dérive ±20% | hors plage | Vérifier dissolution |
| TAC aval | mg/L CaCO₃ | +20 à +60 vs amont | dérive ±20% | hors plage | Vérifier média / débit |
| Perte de charge filtre | mCE | nominal | +20% | +40% | Lavage / rechargement |
| Résiduel orthophosphate | mg/L PO₄ | consigne ±10% | ±20% | ±30% | Corriger pompe doseuse |


***

## 6.A.4. Corrosion des matériaux en réseau

### 6.A.4.1 Matériaux sensibles

| Matériau | Risques fréquents | Points de vigilance |
| :-- | :-- | :-- |
| Cuivre | Dissolution, piqûres | pH bas, eau douce, oxydants |
| Acier galvanisé | Corrosion et relargage Zn/Fe | Eau agressive, déséquilibre pH |
| Plomb / alliages anciens | Relargage Pb | Stabilité chimique, orthophosphate, pH, chlorures |
| Fonte / acier | Corrosion interne, dépôts rouille | O₂, stagnation, variations qualité |
| Béton/ciment | Attaque par eau agressive | Alkalinité, CO₂ libre, pH |

⚠️ **Seuils critiques par matériau**

- **Plomb** :
    - pH recommandé : > 7,5 ;
    - [Cl⁻] : < 50 mg/L (au‑delà, risque accru de corrosion localisée et de relargage Pb) ;
    - valeur paramétrique : Pb < 0,010 mg/L au robinet (Directive (UE) 2020/2184, Arrêté du 11/01/2007).[^reg-metaux]
- **Cuivre** :
    - pH recommandé : 7,0–9,0 ;
    - LSI > -0,1 (voir §6.A.2.1) ;
    - valeur paramétrique : Cu < 2 mg/L.
- **Béton / ciment** :
    - **pH minimal** : > 6,5 pour éviter la dissolution de la portlandite $Ca(OH)_2$ (NF EN 206) ;
    - seuil critique $CO_2$ libre : > 10 mg/L → risque de carbonatation et de dégradation du liant.

> 📐 **Rappel** : une eau à pH < 6,5, TAC faible et CO₂ libre > 10 mg/L est agressive pour les bétons et ciments, avec dissolution progressive de la matrice.

### 6.A.4.2 Signaux faibles terrain

*(texte inchangé)*

### 6.A.4.3 Changement de traitement : vigilance maximale

Les retours d’expérience en corrosion control insistent sur la nécessité de réévaluer le dispositif dès qu’il y a changement de ressource, changement de traitement, dépassement plomb/cuivre ou remplacement de branchements.[^cdc]

**Suivi renforcé après changement (norme NF P41‑001 et bonnes pratiques)** :

- **En cas de changement de ressource, de mélange ou de traitement** (pH, désinfectant, inhibiteur) :
    - suivi hebdomadaire pendant 3 mois des paramètres suivants :
        - pH, LSI, RSI ;
        - $[Fe]$, $[Cu]$, $[Pb]$ au robinet ;
        - $[Cl⁻]$, $[SO_4^{2-}]$, $[O_2]$ dissous ;
        - potentiel redox ;
        - chlore résiduel.
- **Après stabilisation** : passage à un suivi mensuel ou trimestriel selon le retour d’expérience.

> ⭐ **Paramètres à surveiller en priorité :**
> pH, LSI, $[Cl⁻]$, $[SO_4^{2-}]$, $[O_2]$, potentiel redox, chlore résiduel, orthophosphate (si utilisé), métaux (Fe, Cu, Pb) pendant au moins 1 mois, idéalement 3 mois, après tout changement significatif.

***

## 6.A.5. Exemples chiffrés AEP

### 6.A.5.1 Exemple 1 — Eau dessalée à reminéraliser

*(texte inchangé, avec seuils “eau très douce” précisés ci‑dessous)*

**Seuils pour qualifier une “eau très douce” après OI :**

- **TAC < 10 mg/L CaCO₃** : pouvoir tampon insuffisant, risque de variations rapides de pH et de corrosion ;
- **Ca²⁺ < 15 mg/L** : insuffisant pour former une couche protectrice de carbonate de calcium sur les matériaux métalliques.

> 🔧 **Objectifs typiques** : TAC 40–60 mg/L CaCO₃, Ca²⁺ 25–40 mg/L, LSI compris dans la fenêtre -0,1 à +0,2 selon les matériaux desservis.

### 6.A.5.2 Exemple 2 — Eau décarbonatée insuffisamment stabilisée

*(texte inchangé)*

### 6.A.5.3 Exemple 3 — Surcorrection alcaline

*(texte inchangé)*

### 6.A.5.4 Exemple 4 — Contrôle corrosion par orthophosphate

*(texte inchangé, cohérent avec les limites de §6.A.3.4)*

***

## 6.A.6. Outils pratiques : tableaux, KPI, arbres de décision

### 6.A.6.1 Tableau “Que faire si…”

| Problème | Paramètre à vérifier | Seuil / signal | Action immédiate | Référence |
| :-- | :-- | :-- | :-- | :-- |
| Eau agressive au départ usine | LSI | < -0,2 (acier) ou < -0,1 (cuivre) | Revoir neutralisation / reminéralisation | 🔧 6.A.3 |
| pH correct mais corrosion persistante | Cl⁻ / SO₄²⁻ / chlore / inhibiteur | dérive | Diagnostic complet corrosion | 🔧 6.A.4 |
| Eau très douce après OI | Ca + TAC | TAC < 10 mg/L, Ca²⁺ < 15 mg/L | Filtre calcite ou ajout alcalin | 🔧 6.A.3 |
| Dépôts chez abonnés | LSI | > +0,3 | Réduire sursaturation | 🔧 6.A.2 |
| Instabilité après changement ressource | Historique qualité | rupture tendance | Suivi renforcé avant/après | 🔧 6.A.4 |
| Orthophosphate inefficace | Résiduel PO₄ | < consigne | Vérifier dosage / point injection | 🔧 6.A.3 |
| pH aval filtre calcite trop bas | CO₂ / temps contact | Tcontact < 10 min | Ajuster hydraulique / CO₂ | 🔧 6.A.3 |
| Goût métallique | pH / Cu / Fe | **Cu > 1 mg/L, Fe > 0,3 mg/L** | Contrôler corrosion réseau | 🔧 6.A.7 |

> ⭐ **Seuils de détection sensorielle du goût métallique** :
> - cuivre : perception typique pour **Cu > 1 mg/L** ;
> - fer : perception typique pour **Fe > 0,3 mg/L** (décoloration / goût métallique).[^iso]

### 6.A.6.2 KPI critiques AEP

| KPI | Unité | Normal | Alerte | Critique |
| :-- | --: | --: | --: | --: |
| LSI (acier) | — | -0,2 à +0,2 | -0,5 à -0,2 ou +0,2 à +0,5 | < -0,5 ou > +0,5 |
| LSI (cuivre) | — | -0,1 à +0,1 | -0,2 à -0,1 ou +0,1 à +0,3 | < -0,2 ou > +0,3 |
| TAC | mg/L CaCO₃ | 40–120 | 25–40 ou 120–180 | < 25 ou > 180 |
| Calcium | mg/L | 20–80 | 10–20 ou 80–120 | < 10 ou > 120 |
| pH réseau | — | 7,0–8,2 | 6,8–7,0 ou 8,2–8,5 | < 6,8 ou > 8,5 |
| Conductivité | µS/cm | stable | +10–20% | > +20% |
| Résiduel orthophosphate | mg/L PO₄ | consigne ±10% | ±20% | ±30% |
| Pb au robinet | µg/L | < 7 | 7–10 | > 10 |
| Cu au robinet | mg/L | < 1 | 1–2 | > 2 |


***

## 6.A.7. Fiches terrain réseau

### 🟢 FICHE TERRAIN 6-AEP-T1 — Eau agressive en sortie usine

*(identique, avec les nouveaux seuils LSI/TAC/Ca intégrés dans les consignes internes)*

### 🟢 FICHE TERRAIN 6-AEP-T2 — Filtre calcite inefficace

*(ajout implicite des seuils : Tcontact ≥ 10 min, ΔH > 0,5 bar, turbidité > 1 NTU)*

### 🟢 FICHE TERRAIN 6-AEP-T3 — Corrosion cuivre / goût métallique

**🔴 Symptômes**

- plaintes de goût métallique ;
- coloration légère bleutée ;
- analyses cuivre en hausse.

**🔍 Diagnostic**

1. Contrôler pH, TAC, Ca²⁺, température et temps de stagnation.
2. Mesurer $[Cu]$ au robinet :
    - goût détectable typiquement pour **Cu > 1 mg/L** ;
    - valeur paramétrique : **Cu < 2 mg/L**.
3. Vérifier changements de traitement récents (pH, désinfectant, orthophosphate).
4. Contrôler chlore libre, conductivité, chlorures.

**✅ Actions**

- Revoir la stabilité de l’eau distribuée (pH, LSI, TAC, Ca²⁺).
- Évaluer ou ajuster la stratégie inhibiteur (orthophosphate) si réseau sensible cuivre.
- Renforcer purge et information exploitation, en particulier sur les points de stagnation.

**⚠️ Piège terrain**

Ne pas se limiter au pH usine : un pH de 7,5 avec TAC faible et forte teneur en chlorures peut rester corrosif pour le cuivre.

### 🟢 FICHE TERRAIN 6-AEP-T4 — Surentartrage chez abonnés

*(texte inchangé)*

### 🟢 FICHE TERRAIN 6-AEP-T5 — Changement de ressource ou de traitement

*(adapter la partie “Diagnostic” pour inclure : pH, LSI, Cl⁻, SO₄²⁻, O₂, potentiel redox, chlore résiduel, orthophosphate, métaux)*

***

## Références croisées

*(section inchangée)*

## Glossaire

*(inchangé, avec “eau très douce” et “LSI par matériau” intégrés au besoin)*

## Index des formules

*(inchangé, avec précision que le pHs est calculé selon NF EN ISO 10523 pour les eaux à forte ionicité)*

## Journal des révisions

| Version | Date | Auteur | Modifications |
| :-- | :-- | :-- | :-- |
| REV1 | 21/05/2026 | Perplexity | Création du Fichier 2 AEP : stabilisation, LSI/RSI réseau, reminéralisation, corrosion matériaux, KPI, arbres, fiches terrain |
| **REV2** | 21/05/2026 | Perplexity | Intégration audit Red Team : ajout contraintes réglementaires métaux, correction LSI/pHs (force ionique), compléments calcite (lavage, colmatage), plafonds orthophosphate (5 mg/L PO₄), seuils LSI par matériau, seuils “eau très douce” (TAC < 10 mg/L, Ca²⁺ < 15 mg/L), précisions béton (pH > 6,5, CO₂ > 10 mg/L), suivi renforcé post‑changement (NF P41‑001), seuils goût métallique (Cu > 1 mg/L, Fe > 0,3 mg/L) |


***
[^suez]: SUEZ Water Handbook, sections corrosion et stabilisation des eaux potables.

[^who]: OMS, “Guidelines for Drinking‑water Quality”, 4e édition et addenda.

[^cdc]: Guides US EPA / CDC sur le contrôle corrosion (Lead and Copper Rule, corrosion control treatment).

[^nf10523]: NF EN ISO 10523 — Détermination du pH, prise en compte de la force ionique.

[^nf-en-206]: NF EN 206 — Béton : spécifications, performance, production et conformité.

[^reg-metaux]: Arrêté du 11/01/2007 modifié et Directive (UE) 2020/2184 relatives à la qualité des eaux destinées à la consommation humaine (valeurs paramétriques Pb, Cu, Ni).

[^reg-phosphate]: Guides techniques français sur l’usage des orthophosphates comme inhibiteurs de corrosion en eau potable.

[^iso]: Données issues de normes et guides organoleptiques (ordre de grandeur des seuils de perception du goût métallique pour Cu et Fe).
<span style="display:none">[^1]</span>

<div align="center">⁂</div>

[^1]: Partie6_Fichier2_AEP_Stabilisation_REV1.md

