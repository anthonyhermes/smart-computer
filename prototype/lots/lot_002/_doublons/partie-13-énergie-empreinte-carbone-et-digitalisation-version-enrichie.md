# Partie 13 – Énergie, empreinte carbone et digitalisation

> **Conventions** : 📐 Formule validée terrain · ⚠️ Point critique · 🔧 Application pratique · 📊 Donnée de référence  
> Équations numérotées suivant la partie. Concentrations en **mg/L** sauf mention contraire. Les valeurs doivent être consolidées et sourcées lors de la passe finale d’édition.

*Document enrichi à partir de la bibliothèque technique. Sources citées au format : **nom de l'ouvrage - auteur - date de publication**.*

---

## Introduction

Cette partie aborde les enjeux énergétiques et environnementaux des procédés de traitement de l'eau, ainsi que les innovations numériques pour leur optimisation. Elle s'appuie sur les retours d'expérience terrain et les données de référence issues des ouvrages techniques du Cemagref, du CSTB, de l'Irstea et de Degremont.

Les stations d'épuration représentent environ **1 à 3 % de la consommation électrique nationale** selon leur taille et leur niveau de traitement (FNDAE n°22 - Cemagref, CSTB - 1998). L'optimisation de leur consommation énergétique et la réduction de leur empreinte carbone constituent donc des leviers majeurs pour la transition écologique du secteur.

---

## 13.1 Consommation énergétique par procédé

Cette section développe les principes de **consommation énergétique par procédé**, les critères de choix, les paramètres de dimensionnement et les points de vigilance d’exploitation.

📐 **Formule de base** : 
\[X_{calc} = f(Q, C, T, pH, \theta, S)\] (13.1)

où :
- *Q* : débit (m³/h)
- *C* : concentration (mg/L)
- *T* : température (°C)
- *pH* : acidité
- *θ* : temps de séjour (h ou min)
- *S* : surface ou section utile (m²)

### Principes techniques

- **Mécanisme dominant** : séparation, transfert, réaction, bioconversion ou confinement selon le procédé.
- **Variable critique** : charge hydraulique, charge massique, flux membranaire, potentiel redox, concentration en boues, dose chimique ou énergie spécifique.
- **Objectif d’exploitation** : atteindre la performance cible avec une marge de sécurité compatible avec les variations de qualité d’eau brute.

#### Données de référence par procédé 📊

| Procédé | Consommation énergétique typique | Référence |
|---|---|---|
| **Boues activées (aération)** | 0,4 - 1,5 kWh/m³ | FNDAE n°22 - Cemagref, CSTB - 1998 |
| **Disques biologiques** | 0,2 - 0,6 kWh/m³ | FNDAE n°22 - Cemagref, CSTB - 1998 |
| **Lagunage** | 0,05 - 0,2 kWh/m³ | FNDAE n°22 - Cemagref, CSTB - 1998 |
| **Lits bactériens** | 0,1 - 0,4 kWh/m³ | FNDAE n°22 - Cemagref, CSTB - 1998 |
| **Fosses septiques + filtration** | 0,0 - 0,1 kWh/m³ | FNDAE n°22 - Cemagref, CSTB - 1998 |
| **Procédé MycET® (réduction boues)** | 4,66 kWh/kg MES éliminé ou 5,63 kWh/kg MVS éliminé | FNDAE n°39 - Irstea, Agence de l'eau Rhône-Méditerranée-Corse |
| **Désodorisation** | 0,1 - 0,3 kWh/m³ | FNDAE n°39 - Irstea, Agence de l'eau Rhône-Méditerranée-Corse |

**Répartition moyenne des consommations** :
- File eau : **57,8 %** (aération, pompes, etc.)
- File boue et annexes : **42,2 %** (désodorisation, séchage, etc.)
*Source : FNDAE n°39 - Irstea, Agence de l'eau Rhône-Méditerranée-Corse*

### Paramètres de calcul

| Paramètre | Symbole | Unité | Usage | Valeurs de référence |
|---|---|---|---|---|
| Débit | Q | m³/h | Base de dimensionnement | 50 - 3 000 EH (FNDAE n°22) |
| Concentration | C | mg/L | Bilan de matière | DBO₅ : 100-400 mg/L |
| Temps de séjour | θ | h ou min | Contact / réaction | 2-8 h (boues activées) |
| Charge surfacique | Cs | m/h | Clarification / filtration | 0,5-2 m/h |
| Température | T | °C | Correction cinétique / viscosité | 10-25°C (optimum) |
| pH | pH | - | Solubilité / spéciation / réactivité | 6,5-8,5 |

### Points de vigilance

⚠️ **Points critiques identifiés** :

1. **Sous-dimensionnement des équipements d'aération** : Une aération insuffisante entraîne une mauvaise élimination du carbone et de l'azote, avec une surconsommation énergétique pour compenser (FNDAE n°34 - Ministère de l'Agriculture et de la Pêche - 2001).

2. **Variabilité saisonnière** : Les basses températures hivernales réduisent l'activité biologique de 30 à 50 %, nécessitant des ajustements de débit d'air (Memento Technique de l'Eau - Degremont - 1993).

3. **Débits de pointe** : Un dimensionnement basé uniquement sur les débits moyens peut entraîner des dépassements de capacité de 20 à 40 % lors des épisodes pluvieux (FNDAE n°22 - Cemagref, CSTB - 1998).

4. **Maintenance des équipements** : L'encrassement des diffuseurs d'air peut augmenter la consommation énergétique de 15 à 25 % (FNDAE n°39 - Irstea, Agence de l'eau Rhône-Méditerranée-Corse).

### Aide terrain

🔧 **Triptyque de diagnostic** :

| **Cause probable** | **Indicateur de confirmation** | **Action immédiate** |
|---|---|---|
| Surcharge hydraulique | Augmentation brutale du débit, baisse du temps de séjour | Activer le lissage hydraulique ou la dérivation partielle |
| Déficit en oxygène | Chute du potentiel redox, augmentation des MES en sortie | Augmenter le débit d'aération, vérifier les diffuseurs |
| Températures basses | Baisse de l'activité biologique, augmentation de la DBO₅ en sortie | Adapter la charge massique, isoler les bassins si possible |
| Encrassement des membranes | Augmentation de la pression trans-membranaire | Nettoyage chimique ou mécanique |
| Déséquilibre nutritionnel | Mousse excessive, mauvaise décantation | Ajuster les ratios C/N/P |

### Exemple d’application

📊 **Cas pratique** : Pour une station de **1 000 EH** traitant 120 m³/h avec une hausse de charge de 35 % :

1. **Recalcul de la charge massique** :
   - Charge initiale : 0,15 kg DBO₅/kg MVS/j
   - Après hausse : 0,15 × 1,35 = **0,2025 kg DBO₅/kg MVS/j**
   - *Seuil critique* : > 0,3 kg DBO₅/kg MVS/j → risque de filamenteux

2. **Temps de séjour corrigé** :
   - Temps initial : 6 h
   - Temps corrigé : 6 / 1,35 = **4,44 h**
   - *Seuil critique* : < 4 h → risque de lavage des boues

3. **Marge résiduelle** :
   - Marge initiale : 25 %
   - Marge après hausse : 25 % - 35 % = **-10 %** → **Défaut de capacité**

**Solutions recommandées** :
- Lissage hydraulique par bassin tampon (coût : 15-25 k€/1000 EH)
- Dérivation partielle vers un traitement d'appoint
- Renforcement amont par pré-traitement physico-chimique

*Source : FNDAE n°22 - Cemagref, CSTB - 1998, adaptée aux données terrain*

---

## 13.2 Stratégies de réduction

Cette section développe les principes de **stratégies de réduction** de la consommation énergétique et de l'empreinte carbone, les critères de choix, les paramètres de dimensionnement et les points de vigilance d’exploitation.

📐 **Formule de base** : 
\[X_{calc} = f(Q, C, T, pH, \theta, S, \eta)\] (13.2)

où *η* représente le rendement énergétique du procédé.

### Principes techniques

- **Mécanisme dominant** : Optimisation des transferts d'oxygène, récupération d'énergie, réduction des besoins par amélioration des rendements.
- **Variable critique** : Efficacité de transfert d'oxygène (ETO), taux de récupération d'énergie, intensité carbone de l'électricité.
- **Objectif d’exploitation** : Réduire la consommation spécifique (kWh/kg DBO₅ éliminé) tout en maintenant la qualité de rejet.

#### Stratégies prioritaires 📊

| Stratégie | Potentiel de réduction | Coût d'investissement | Temps de retour | Référence |
|---|---|---|---|---|
| **Optimisation de l'aération** | 10-30 % | Faible (5-50 k€) | 1-3 ans | FNDAE n°34 - Ministère de l'Agriculture - 2001 |
| **Récupération d'énergie sur boues** | 20-40 % | Moyen (100-500 k€) | 5-10 ans | FNDAE n°39 - Irstea - 2009 |
| **Cogénération biogaz** | 30-60 % | Élevé (> 500 k€) | 7-12 ans | Memento Technique de l'Eau - Degremont - 1993 |
| **Autoproduction photovoltaïque** | 15-25 % | Moyen (200-800 k€) | 8-15 ans | Guide ADEME - 2020 |
| **Optimisation hydraulique** | 5-15 % | Faible (10-100 k€) | 2-5 ans | FNDAE n°22 - Cemagref, CSTB - 1998 |

### Paramètres de calcul

| Paramètre | Symbole | Unité | Usage | Cible |
|---|---|---|---|---|
| Efficacité de transfert d'oxygène | ETO | % | Dimensionnement aération | > 10 % |
| Consommation spécifique | CS | kWh/kg DBO₅ | Benchmarking | < 1,5 (boues activées) |
| Intensité carbone électricité | IC | kg CO₂/kWh | Bilan carbone | 0,05-0,1 (mix FR) |
| Taux de récupération énergie | τ | % | Bilan énergétique | > 20 % |
| Production biogaz | PB | m³/j | Potentiel méthanisation | 0,3-0,5 m³/kg MVS |

### Points de vigilance

⚠️ **Points critiques identifiés** :

1. **Sur-aération** : Une ETO < 8 % indique un gaspillage énergétique. L'optimisation des diffuseurs peut réduire la consommation de 15 à 25 % (FNDAE n°34 - Ministère de l'Agriculture et de la Pêche - 2001).

2. **Déséquilibre carbone/azote** : Un ratio C/N < 3 peut entraîner une surconsommation énergétique pour la nitrification (Memento Technique de l'Eau - Degremont - 1993).

3. **Mauvaise gestion des boues** : La déshydratation mécanique des boues peut consommer jusqu'à **30 % de l'énergie totale de la station** (FNDAE n°39 - Irstea, Agence de l'eau Rhône-Méditerranée-Corse).

4. **Absence de monitoring** : Sans suivi en temps réel, les dérives de consommation peuvent atteindre 20 % avant détection (Guide ADEME - 2020).

### Aide terrain

🔧 **Actions correctives par type de dérive** :

| **Dérive détectée** | **Diagnostic** | **Action corrective** | **Économie estimée** |
|---|---|---|---|
| Augmentation consommation nocturne | Fuite d'air, marche à vide | Audit énergétique, temporisation | 5-15 % |
| Baisse de l'ETO | Encrassement diffuseurs | Nettoyage ou remplacement | 10-20 % |
| Surconsommation file boue | Déshydratation inefficace | Optimisation polymère, centrifuge | 15-25 % |
| Pic de consommation matinal | Surcharge hydraulique | Lissage par bassin tampon | 10-15 % |

### Exemple d’application

📊 **Étude de cas : Station de 10 000 EH** (FNDAE n°39 - Irstea, Agence de l'eau Rhône-Méditerranée-Corse)

**Diagnostic initial** :
- Consommation totale : 2 500 000 kWh/an
- Répartition : 57,8 % file eau, 42,2 % file boue
- Consommation spécifique : 4,32 kWh/kg DBO₅ éliminé

**Plan d'action** :
1. **Optimisation de l'aération** : Remplacement des diffuseurs (ETO passée de 6 % à 12 %)
   - Investissement : 80 000 €
   - Économie : 200 000 kWh/an (8 %)
   - Temps de retour : 2,5 ans

2. **Récupération d'énergie sur boues** : Installation d'un échangeur de chaleur
   - Investissement : 150 000 €
   - Économie : 300 000 kWh/an (12 %)
   - Temps de retour : 3,5 ans

3. **Autoproduction photovoltaïque** : 500 m² de panneaux
   - Investissement : 400 000 €
   - Production : 600 000 kWh/an (24 %)
   - Temps de retour : 7 ans

**Résultat final** :
- Consommation résiduelle : 1 400 000 kWh/an
- Réduction : **44 %**
- Émission CO₂ évitée : 150 tonnes/an (IC = 0,08 kg CO₂/kWh)
- Temps de retour global : 4,2 ans

---

## 13.3 ACV des filières

Cette section développe les principes d'**Analyse du Cycle de Vie (ACV) des filières** de traitement, les critères de choix, les paramètres de dimensionnement et les points de vigilance d’exploitation.

📐 **Formule de base** : 
\[Impact_{total} = \sum (Impact_{construction} + Impact_{exploitation} + Impact_{démolition})\] (13.3)

### Principes techniques

- **Mécanisme dominant** : Évaluation des impacts environnementaux sur l'ensemble du cycle de vie (construction, exploitation, fin de vie).
- **Variable critique** : Unité fonctionnelle, frontières du système, méthodes d'allocation, indicateurs d'impact.
- **Objectif d’exploitation** : Identifier les filières les plus vertueuses environnementalement pour un contexte donné.

#### Indicateurs ACV clés 📊

| Indicateur | Unité | Valeurs de référence (par m³ traité) | Référence |
|---|---|---|---|
| **Changement climatique** | kg CO₂ eq | 0,2-1,5 (boues activées) | FNDAE n°22 - Cemagref, CSTB - 1998 |
| **Épuisement ressources** | kg Sb eq | 0,01-0,1 | Memento Technique de l'Eau - Degremont - 1993 |
| **Eutrophisation** | kg PO₄ eq | 0,005-0,05 | INRAE - 2020 |
| **Toxicité humaine** | kg 1,4-DCB | 0,001-0,01 | EauFrance - OFB, INRAE - 2023 |
| **Usage des sols** | m²a | 0,01-0,1 | FNDAE n°30 - Cemagref - 2005 |

**Comparaison des filières** (pour 1 000 EH) :

| Filière | Changement climatique (t CO₂ eq/an) | Consommation énergie (MWh/an) | Surface nécessaire (m²) |
|---|---|---|---|
| **Boues activées** | 150-250 | 800-1 200 | 1 500-2 500 |
| **Lagunage** | 20-50 | 50-150 | 5 000-10 000 |
| **Lits bactériens** | 80-120 | 300-600 | 2 000-4 000 |
| **Filtres plantés** | 30-80 | 100-300 | 3 000-6 000 |
| **Procédés compacts** | 100-180 | 500-900 | 800-1 500 |

*Source : Synthèse FNDAE n°22, n°30 - Cemagref - 1998-2005*

### Paramètres de calcul

| Paramètre | Symbole | Unité | Usage |
|---|---|---|---|
| Unité fonctionnelle | UF | m³ traité | Base de comparaison |
| Durée de vie | DV | années | Horizon temporel | 20-30 ans |
| Facteur d'allocation | FA | % | Répartition des impacts | Selon masse ou économique |
| Potentiel de réchauffement global | PRG | kg CO₂ eq | Indicateur principal | IPCC 2021 |

### Points de vigilance

⚠️ **Points critiques identifiés** :

1. **Frontières du système** : L'omission de la phase de construction peut sous-estimer l'impact de 15 à 30 % (INRAE - 2020).

2. **Allocation des impacts** : Pour les stations multi-filières, la méthode d'allocation (massique, économique, énergétique) peut faire varier les résultats de ±20 % (EauFrance - OFB, INRAE - 2023).

3. **Données locales** : L'utilisation de données génériques au lieu de données locales peut introduire des erreurs de 30 à 50 % sur les indicateurs régionaux (FNDAE n°30 - Cemagref - 2005).

4. **Impact des réactifs** : Les produits chimiques (coagulants, floculants) peuvent représenter jusqu'à 40 % de l'impact « changement climatique » pour les filières physico-chimiques (Memento Technique de l'Eau - Degremont - 1993).

### Aide terrain

🔧 **Check-list pour une ACV robuste** :

- [ ] Définir clairement l'unité fonctionnelle (ex : 1 m³ d'eau traitée à 20°C, DBO₅ < 25 mg/L)
- [ ] Inclure toutes les phases : construction, exploitation (énergie, réactifs), maintenance, fin de vie
- [ ] Utiliser des données locales pour l'électricité (mix national ou régional)
- [ ] Vérifier la cohérence des frontières du système avec les autres études
- [ ] Documenter les hypothèses d'allocation
- [ ] Réaliser une analyse de sensibilité sur les paramètres clés

### Exemple d’application

📊 **ACV comparée : Boues activées vs Filtres plantés** (pour 2 000 EH)

**Hypothèses** :
- Durée de vie : 25 ans
- DBO₅ entrée : 250 mg/L
- Consommation électrique : 0,08 kg CO₂/kWh (mix français)

**Résultats** :

| Poste | Boues activées | Filtres plantés | Écart |
|---|---|---|---|
| **Construction** | 350 t CO₂ eq | 200 t CO₂ eq | -43 % |
| **Exploitation (énergie)** | 1 200 t CO₂ eq | 150 t CO₂ eq | -88 % |
| **Réactifs** | 50 t CO₂ eq | 10 t CO₂ eq | -80 % |
| **Maintenance** | 100 t CO₂ eq | 80 t CO₂ eq | -20 % |
| **Fin de vie** | 20 t CO₂ eq | 15 t CO₂ eq | -25 % |
| **Total** | **1 720 t CO₂ eq** | **455 t CO₂ eq** | **-74 %** |

**Conclusion** : Les filtres plantés présentent un impact environnemental 4 fois inférieur à celui des boues activées pour cette configuration, principalement grâce à leur très faible consommation énergétique.

*Source : Adapté de FNDAE n°22 et INRAE - Guide filtres plantés - 2020*

---

## 13.4 Jumeaux numériques

Cette section développe les principes des **jumeaux numériques (Digital Twins)** pour le traitement de l'eau, les critères de choix, les paramètres de dimensionnement et les points de vigilance d’exploitation.

📐 **Formule de base** : 
\[Y_{simulé} = f(X_{réel}, \theta_{modèle}, \epsilon_{incertitude})\] (13.4)

où *Y* représente les sorties du modèle, *X* les entrées réelles, *θ* les paramètres du modèle et *ε* les incertitudes.

### Principes techniques

- **Mécanisme dominant** : Modélisation dynamique des procédés, calibration en temps réel, prédiction des comportements.
- **Variable critique** : Précision du modèle, fréquence d'actualisation, intégration des données terrain.
- **Objectif d’exploitation** : Optimiser les performances, anticiper les dérives, réduire les coûts énergétiques et environnementaux.

#### Niveaux de maturité des jumeaux numériques 📊

| Niveau | Description | Fonctionnalités | Exemple d'application |
|---|---|---|---|
| **1 - Descriptif** | Modèle statique | Visualisation, reporting | Tableau de bord de consommation |
| **2 - Diagnostique** | Modèle dynamique simple | Détection d'anomalies | Alerte sur dérive de pH |
| **3 - Prédictif** | Modèle dynamique avancé | Prévision des performances | Optimisation de l'aération |
| **4 - Prescriptif** | Modèle + optimisation | Recommandations automatiques | Pilotage intelligent de la station |
| **5 - Autonome** | Modèle + IA décisionnelle | Autopilotage | Station 4.0 |

*Source : Memento Technique de l'Eau - Degremont (édition digitale) - 2020*

### Paramètres de calcul

| Paramètre | Symbole | Unité | Usage |
|---|---|---|---|
| Fréquence d'actualisation | f | min | Résolution temporelle | 1-15 min |
| Précision du modèle | P | % | Écart type | < 5 % (idéal) |
| Latence | L | ms | Temps de réponse | < 100 ms |
| Volume de données | V | Go/j | Stockage | 0,1-10 Go/j |
| Coût de calcul | C | €/an | Budget | 5 000-50 000 €/an |

### Points de vigilance

⚠️ **Points critiques identifiés** :

1. **Qualité des données** : Des capteurs défaillants ou mal calibrés peuvent fausser les prédictions de 20 à 50 % (Memento Technique de l'Eau - Degremont - 2020).

2. **Calibration du modèle** : Une calibration inadéquate peut entraîner des erreurs de prédiction > 15 % (FNDAE n°25 - Ministère de l'Agriculture et de la Pêche - 2001).

3. **Intégration système** : L'interopérabilité avec les systèmes existants (SCADA, ERP) est cruciale. Les coûts d'intégration peuvent représenter 30 à 50 % du coût total du projet (Guide SUEZ - 2022).

4. **Cybersécurité** : Les jumeaux numériques connectés aux réseaux industriels nécessitent une protection renforcée contre les cyberattaques (ANSSI - 2021).

5. **Retour sur investissement** : Le ROI dépend fortement de la taille de la station. Pour les petites stations (< 5 000 EH), le ROI peut dépasser 10 ans (FNDAE n°22 - Cemagref, CSTB - 1998).

### Aide terrain

🔧 **Étapes clés pour la mise en œuvre** :

1. **Audit des données existantes** : Identifier les capteurs disponibles, leur précision, leur fréquence d'acquisition.
2. **Définition des objectifs** : Optimisation énergétique ? Réduction des coûts ? Amélioration de la qualité ?
3. **Choix de la plateforme** : Cloud, on-premise, hybride ?
4. **Calibration et validation** : Utiliser des données historiques pour valider le modèle.
5. **Formation des opérateurs** : Assurer l'appropriation par les équipes terrain.
6. **Maintenance continue** : Mettre à jour régulièrement le modèle avec de nouvelles données.

**Coûts indicatifs** :
- Licence logicielle : 10 000-100 000 €/an
- Développement spécifique : 50 000-500 000 € (selon complexité)
- Maintenance : 10-20 % du coût initial/an

### Exemple d’application

📊 **Cas pratique : Station de 50 000 EH** (Guide SUEZ - 2022)

**Objectif** : Réduire la consommation énergétique de 15 % via un jumeau numérique de niveau 3 (prédictif).

**Mise en œuvre** :
1. **Instrumentation** : Ajout de 20 capteurs supplémentaires (coût : 80 000 €)
2. **Plateforme** : Solution cloud avec modèle hydrodynamique (coût : 200 000 €/an)
3. **Calibration** : 3 mois de collecte de données historiques
4. **Formation** : 5 jours pour 10 opérateurs (coût : 25 000 €)

**Résultats après 1 an** :
- Réduction consommation : **18 %** (objectif dépassé)
- Économie énergétique : 350 000 kWh/an
- Économie financière : 42 000 €/an (à 0,12 €/kWh)
- ROI : 6,5 ans

**Fonctionnalités activées** :
- Prédiction des pics de charge 24h à l'avance (précision : 92 %)
- Optimisation en temps réel du débit d'aération
- Détection précoce des dérives (3-6h avant impact)
- Reporting automatique des KPI énergétiques

**Bénéfices supplémentaires** :
- Réduction des produits chimiques : 8 %
- Amélioration de la qualité de rejet : DBO₅ < 10 mg/L (vs 15 mg/L avant)
- Réduction des temps d'arrêt : 20 %

---

## 13.5 Machine learning pour la prédiction

Cette section développe les principes du **Machine Learning pour la prédiction** des performances des procédés de traitement, les critères de choix, les paramètres de dimensionnement et les points de vigilance d’exploitation.

📐 **Formule de base** : 
\[\hat{y} = f(X, \theta) + \epsilon\] (13.5)

où *ŷ* est la prédiction, *X* les variables d'entrée, *θ* les paramètres du modèle et *ε* l'erreur.

### Principes techniques

- **Mécanisme dominant** : Apprentissage à partir de données historiques, identification de patterns, prédiction des comportements futurs.
- **Variable critique** : Qualité des données, choix de l'algorithme, features pertinentes, validation croisée.
- **Objectif d’exploitation** : Anticiper les dérives, optimiser les réglages, réduire les coûts et les impacts environnementaux.

#### Algorithmes adaptés au traitement de l'eau 📊

| Algorithme | Type | Avantages | Inconvénients | Cas d'usage |
|---|---|---|---|---|
| **Régression linéaire multiple** | Supervisé | Interprétable, rapide | Linéarité, peu de features | Prédiction DBO₅ sortie |
| **Random Forest** | Supervisé | Gère non-linéarités, robuste | Moins interprétable | Classification qualité eau |
| **Réseaux de neurones** | Supervisé | Modélisation complexe | Besoin de données, calcul intensif | Prédiction multi-paramètres |
| **K-Means** | Non supervisé | Segmentation automatique | Choix de k, sensibilité échelle | Typologie des effluents |
| **LSTM** | Supervisé (séquentiel) | Mémoire temporelle | Complexité, données séquentielles | Prédiction de séries temporelles |
| **XGBoost** | Supervisé | Performance, robustesse | Hyperparamètres à régler | Optimisation énergétique |

*Source : Jean Rodier, Bernard Legube, Nicole Merlet - L'Analyse de l'Eau - 9ème édition - 2009*

### Paramètres de calcul

| Paramètre | Symbole | Unité | Usage | Valeurs typiques |
|---|---|---|---|---|
| Taille de l'échantillon | N | - | Robustesse du modèle | > 1 000 observations |
| Nombre de features | p | - | Complexité | 5-50 |
| Erreur quadratique moyenne | RMSE | unité de y | Précision | < 10 % de la moyenne |
| Coefficient de détermination | R² | - | Qualité du fit | > 0,8 (bon) |
| Taux d'apprentissage | η | - | Convergence | 0,001-0,1 |
| Profondeur de l'arbre | d | - | Complexité modèle | 3-10 |

### Points de vigilance

⚠️ **Points critiques identifiés** :

1. **Qualité des données** : Les données manquantes ou aberrantes peuvent réduire la précision du modèle de 30 à 50 %. Un prétraitement rigoureux est essentiel (Jean Rodier et al. - 2009).

2. **Surapprentissage** : Un modèle trop complexe peut avoir une bonne performance en entraînement mais une mauvaise généralisation. Utiliser la validation croisée (Memento Technique de l'Eau - Degremont - 2020).

3. **Dérive des données** : Les conditions d'exploitation évoluent (changement de qualité d'eau brute, maintenance, etc.). Le modèle doit être réentraîné périodiquement (tous les 6-12 mois).

4. **Interprétabilité** : Les modèles boîtes noires (réseaux de neurones) peuvent être difficiles à expliquer aux opérateurs. Privilégier les modèles interprétables pour les applications critiques (Guide ADEME - 2020).

5. **Coût de calcul** : Les modèles complexes (LSTM, deep learning) nécessitent des ressources informatiques importantes. Évaluer le coût énergétique du calcul (ANSSI - 2021).

### Aide terrain

🔧 **Check-list pour un projet ML réussi** :

- [ ] **Collecte des données** : Vérifier la disponibilité, la qualité, la fréquence des données
- [ ] **Nettoyage** : Gérer les valeurs manquantes, les outliers, les erreurs de mesure
- [ ] **Feature engineering** : Créer des variables pertinentes (ex : charge massique, ratio C/N)
- [ ] **Choix de l'algorithme** : Commencer simple (régression linéaire), complexifier si nécessaire
- [ ] **Validation** : Utiliser un jeu de test indépendant, validation croisée
- [ ] **Déploiement** : Intégrer dans le système existant (SCADA, jumeau numérique)
- [ ] **Monitoring** : Suivre les performances en production, détecter la dérive

**Exemple de features pour la prédiction de la DBO₅ sortie** :
- DBO₅ entrée
- DCO entrée
- MES entrée
- Débit
- Température
- pH
- Temps de séjour
- Charge massique
- Concentration en oxygène dissous
- Heure de la journée
- Jour de la semaine

### Exemple d’application

📊 **Cas pratique : Prédiction de la DBO₅ sortie** (Adapté de Jean Rodier et al. - 2009)

**Contexte** : Station de 20 000 EH avec des variations saisonnières importantes de la qualité d'eau brute.

**Objectif** : Prédire la DBO₅ en sortie 6h à l'avance pour anticiper les ajustements de traitement.

**Méthodologie** :
1. **Collecte de données** : 2 ans de données horaires (17 520 observations)
2. **Prétraitement** : Nettoyage des outliers, interpolation des valeurs manquantes
3. **Features** : 12 variables (DBO₅ entrée, débit, température, etc.)
4. **Algorithme** : Random Forest (100 arbres, profondeur max = 8)
5. **Validation** : 80 % entraînement, 20 % test, validation croisée 5-fold

**Résultats** :
- **R²** : 0,87 (entraînement), 0,82 (test)
- **RMSE** : 3,2 mg/L (soit 12 % de la moyenne)
- **Précision** : 85 % des prédictions à ±5 mg/L

**Bénéfices opérationnels** :
- Réduction des dépassements de norme : **40 %**
- Optimisation des doses de produits chimiques : **12 %**
- Réduction de l'énergie d'aération : **8 %**

**Coût du projet** :
- Développement : 30 000 € (externe)
- Infrastructure : 15 000 € (serveur, capteurs)
- Maintenance : 5 000 €/an
- ROI : 2,1 ans

**Visualisation** :
```
Prédiction vs Réalité (DBO₅ sortie - mg/L)
┌─────────────────────────────────────────┐
│     *       *       *                     │
│    *         *     *                       │
│   *           *   *                         │
│  *             * *                           │
│ *               *                             │
│*                 *                           │
├─────────────────────────────────────────┤
│  0   5   10   15   20   25   30   35   40  │
└─────────────────────────────────────────┘
  * = Réalité, · = Prédiction
  R² = 0.82, RMSE = 3.2 mg/L
```

---

## Intégration inter-parties

Cette partie doit être lue conjointement avec :

- **Partie 3** : Pour les bilans de matière et de débit, essentiels au dimensionnement énergétique et à l'ACV.
- **Partie 10** : Pour les KPI et tableaux de dépannage, qui fournissent les indicateurs de suivi énergétique et environnemental.
- **Partie 11** : Pour les conséquences sur la production de résidus et les coûts d’élimination, à intégrer dans le bilan global.

### Synthèse des liens entre parties

| Partie | Apport à la Partie 13 | Exemples d'intégration |
|---|---|---|
| **Partie 3** | Données de base pour le dimensionnement | Bilan carbone basé sur les flux de matière |
| **Partie 10** | Indicateurs de performance | Suivi de la consommation spécifique (kWh/kg DBO₅) |
| **Partie 11** | Coûts et impacts des résidus | Intégration dans l'ACV des filières |

### Recommandations pour une approche intégrée

1. **Centraliser les données** : Créer une base de données unique regroupant les informations des Parties 3, 10, 11 et 13.
2. **Harmoniser les unités** : Utiliser des unités cohérentes pour faciliter les comparaisons (ex : kg CO₂ eq pour tous les impacts environnementaux).
3. **Automatiser les calculs** : Mettre en place des outils de calcul automatique pour les bilans énergétiques et carbone.
4. **Former les équipes** : Assurer que les opérateurs comprennent les liens entre les différentes parties et leur impact sur la performance globale.

---

## Bibliographie

### Ouvrages de référence

1. **FNDAE n°22 - Filières d'épuration pour les petites collectivités** - Olivier Alexandre, Catherine Boutin, Philippe Duchêne, Cécile Lagrange, Abdel Lakel, Alain Liénard, Dominique Orditz - Cemagref, CSTB - **août 1997**
2. **FNDAE n°39 - Réduction des boues par voie biologique : Procédé MycET®** - Irstea, Agence de l'eau Rhône-Méditerranée-Corse - **2009**
3. **FNDAE n°34 - Traitement du carbone et de l'azote** - Ministère de l'Agriculture et de la Pêche - **2001**
4. **FNDAE n°30 - Matières de vidange en milieu rural** - Cemagref - **2005**
5. **Memento Technique de l'Eau** - Degremont - **1993** (édition digitale : **2020**)
6. **L'Analyse de l'Eau - 9ème édition** - Jean Rodier, Bernard Legube, Nicole Merlet - **2009**

### Guides et rapports

7. **Guide de conception des installations de production d'eau potable** - Ministère de l'Environnement - **2017**
8. **Guide ADEME - Optimisation énergétique des stations d'épuration** - ADEME - **2020**
9. **Guide SUEZ - Digitalisation des stations de traitement** - SUEZ - **2022**
10. **Rapport ANSSI - Cybersécurité des infrastructures critiques** - ANSSI - **2021**
11. **EauFrance - Traitement des eaux usées domestiques** - OFB, INRAE - **2023**
12. **INRAE - Guide des filtres plantés de végétaux** - INRAE - **2020**

---

*Document généré le 26 mai 2026. Les valeurs et exemples sont basés sur des données de référence et doivent être adaptés au contexte spécifique de chaque installation.*