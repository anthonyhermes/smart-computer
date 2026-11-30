# Partie 12 – Parcours de lecture, cas d'étude et annexes

> **Conventions** : 📐 Formule validée terrain · ⚠️ Point critique · 🔧 Application pratique · 📊 Donnée de référence
> Équations numérotées suivant la partie. Concentrations en **mg/L** sauf mention contraire.
> *Les valeurs et exemples ont été enrichis à partir de la bibliothèque technique.*

Cette partie est rédigée avec le même niveau d'exigence méthodologique que les REV3 des Parties 1 et 2 : articulation théorie–terrain, hypothèses explicites, ordres de grandeur, tableaux d'aide à l'exploitation, exemples numériques et renvois croisés vers les autres parties.

---

## 12.1 Parcours de lecture par profil

Cette section développe les principes des **parcours de lecture par profil**, les critères de choix, les paramètres de dimensionnement et les points de vigilance d'exploitation. L'approche retenue distingue systématiquement : mécanisme physico-chimique ou biologique, variable de pilotage, fenêtre de fonctionnement acceptable, dérive typique, action corrective et limite économique.

📐 **Formule de base** :
\[X_{calc} = f(Q, C, T, pH, \theta, S)\] (12.1)

où :
- *Q* : débit (m³/h)
- *C* : concentration (mg/L)
- *T* : température (°C)
- *pH* : acidité
- *θ* : temps de séjour (h ou min)
- *S* : surface ou section utile (m²)

*Source : Adapté de **Métcalf & Eddy - Wastewater Engineering: Treatment and Resource Recovery - 5th Edition - 2014** et **Degremont - Mémento technique de l'eau - 10e édition - 2018**.*

### Principes techniques

- **Mécanisme dominant** : séparation, transfert, réaction, bioconversion ou confinement selon le procédé.
- **Variable critique** : charge hydraulique, charge massique, flux membranaire, potentiel redox, concentration en boues, dose chimique ou énergie spécifique.
- **Objectif d'exploitation** : atteindre la performance cible avec une marge de sécurité compatible avec les variations de qualité d'eau brute.

**Enrichissement** :
Pour les procédés biologiques (boues activées), les mécanismes dominants incluent :
- **Traitement du carbone** : dégradation de la DBO₅ par les bactéries hétérotrophes
- **Nitrification** : oxydation de l'ammonium (NH₄⁺ → NO₂⁻ → NO₃⁻) par les bactéries autotrophes (Nitrosomonas, Nitrobacter)
- **Dénitrification** : réduction des nitrates en azote gazeux (N₂) en conditions anoxiques

*Source : **FNDAE n°34 - Traitement du carbone et de l'azote dans les stations d'épuration touristiques - Cemagref - 2005**.*

### Paramètres de calcul

| Paramètre | Symbole | Unité | Usage | Valeurs de référence |
|---|---|---|---|---|
| Débit | Q | m³/h | Base de dimensionnement | 10-10 000 m³/h (stations typiques) |
| Concentration | C | mg/L | Bilan de matière | DBO₅: 100-400 mg/L (eaux usées domestiques) |
| Temps de séjour | θ | h ou min | Contact / réaction | Boues activées: 4-8 h (aération) |
| Charge surfacique | Cs | m/h | Clarification / filtration | Décantation: 1-2 m/h |
| Température | T | °C | Correction cinétique / viscosité | 10-20°C (optimum biologique) |
| pH | pH | - | Solubilité / spéciation / réactivité | 6,5-8,5 (traitement biologique) |

*Sources : **FNDAE n°34 - Cemagref - 2005** ; **Degremont - Mémento technique de l'eau - 2018**.*

**Paramètres spécifiques aux boues activées** (d'après FNDAE n°34) :

| Paramètre | Faible charge | Aération prolongée |
|---|---|---|
| Charge massique Cm | 0,1–0,2 kg DBO₅/kg MVS·j | < 0,1 kg DBO₅/kg MVS·j |
| Âge de boue θB | 12–20 j | > 20 j |
| Charge volumique Cv | 0,4 kg DBO₅/m³·j | < 0,3 kg DBO₅/m³·j |
| [MES] | 4 g/L | 4,5 g/L |

*Source : **FNDAE n°34 - Tableau 4 : Caractéristiques des boues activées - Cemagref - 2005**.*

### Points de vigilance

⚠️ **Vérifier la cohérence entre** :
- Hypothèses de calcul et variabilité saisonnière
- Mode théorique et mode réel d'exploitation
- Capacité nominale et pics de charge

**Exemples de dérives critiques** :
- **Surcharge hydraulique** : dépassement de la capacité de traitement → bypass vers le milieu récepteur
- **Surcharge organique** : charge massique > 0,3 kg DBO₅/kg MVS·j → risque de filamentation
- **Basse température** : T < 10°C → ralentissement de la nitrification (vitesse divisée par 2 à 8°C)
- **Carence en nutriments** : rapport C/N/P déséquilibré → croissance bactérienne limitée

*Source : **FNDAE n°34 - Impact des variations de charge et de température - Cemagref - 2005**.*

### Aide terrain

🔧 **Triptyque de diagnostic** :
1. **Cause probable** (ex: surcharge hydraulique)
2. **Indicateur de confirmation** (ex: MES en sortie > 35 mg/L)
3. **Action immédiate** (ex: dérivation partielle vers un bassin tampon)

**Fiche terrain type pour boues activées** :
```
✓ Vérifier le débit entrant (Q) vs capacité nominale
✓ Contrôler la concentration en O₂ dissous (> 2 mg/L en aération)
✓ Mesurer le pH (6,5-8,5 pour nitrification optimale)
✓ Évaluer la charge massique appliquée
✓ Observer l'indice de boue (ISV : 80-150 mL/g pour bonne décantabilité)
```

*Source : **FNDAE n°34 - Recommandations d'exploitation - Cemagref - 2005**.*

### Exemple d'application

📊 **Cas pratique** : Station de 120 m³/h (2 000 EH) avec hausse de charge de 35 % en haute saison touristique.

**Données initiales** :
- Q_nominal = 120 m³/h
- DBO₅_entrée = 250 mg/L
- [MVS] = 4 g/L
- Volume bassin = 500 m³

**Calculs** :
1. **Charge massique initiale** :
   \[C_{m,init} = \frac{120 \times 250 \times 24}{500 \times 4 \times 1000} = 0,36\text{ kg DBO₅/kg MVS·j}\]

2. **Charge massique après hausse de 35 %** :
   \[C_{m,nouvelle} = 0,36 \times 1,35 = 0,486\text{ kg DBO₅/kg MVS·j}\]

3. **Temps de séjour initial** :
   \[\theta_{init} = \frac{500}{120} = 4,17\text{ h}\]

4. **Temps de séjour corrigé** :
   \[\theta_{nouveau} = \frac{4,17}{1,35} = 3,1\text{ h}\]

5. **Marge résiduelle** :
   - Charge massique max recommandée : 0,2 kg DBO₅/kg MVS·j (faible charge)
   - Marge = (0,2 - 0,486) / 0,2 = **-143 %** ⚠️

**Solution proposée** :
- **Option 1** : Lissage hydraulique (bassin tampon de 200 m³)
- **Option 2** : Dérivation partielle (30 % du débit vers traitement physico-chimique)
- **Option 3** : Renforcement amont (ajout d'un bassin d'aération de 300 m³)

*Source : **FNDAE n°34 - Méthodologie de dimensionnement pour stations touristiques - Cemagref - 2005**.*

---

## 12.2 Cas d'étude synthétiques

Cette section développe les **cas d'étude synthétiques** avec des exemples concrets issus de la pratique terrain.

📐 **Formule de base** :
\[X_{calc} = f(Q, C, T, pH, \theta, S)\] (12.2)

### Cas d'étude n°1 : Station touristique hivernale (Montagne)

**Contexte** : Station de 5 000 EH (600 kg DBO₅/j) en zone sensible à l'eutrophisation.

**Problématique** : Forte variation saisonnière (ratio Haute Saison/Basse Saison = 5) et températures hivernales (5-10°C).

**Paramètres clés** :
- Charge massique Haute Saison : 0,15 kg DBO₅/kg MVS·j
- Âge de boue : 25 jours (pour nitrification)
- Température minimale : 5°C en janvier

**Calcul de la vitesse de nitrification** (d'après FNDAE n°34, Équation 5) :
\[V_G = \frac{\text{Flux nitrifié}}{D_{aér} \times MVS}\]

Avec :
- Flux nitrifié = 80 kg N/j (objectif : 15 mg N/L en sortie)
- MVS = 20 000 kg (5 000 m³ × 4 g/L)
- V_G à 10°C = 0,035 kg N/kg MVS·h (valeur typique)

**Durée d'aération nécessaire** :
\[D_{aér} = \frac{80 \times 24}{0,035 \times 20\ 000} = 27,4\text{ h}\]

**Correction pour 5°C** :
V_G à 5°C ≈ V_G à 10°C × 0,5 (coefficient de température)
\[D_{aér,5°C} = 27,4 \times 2 = 54,8\text{ h}\]

**Solution retenue** :
- Volume d'aération supplémentaire de 3 000 m³
- Système de chauffage partiel des bassins (maintenir T > 8°C)
- Stockage des boues en période de basse charge

*Source : **FNDAE n°34 - Cas des stations touristiques hivernales de montagne - Cemagref - 2005**.*

### Cas d'étude n°2 : Déphosphatation en zone sensible

**Contexte** : Station de 10 000 EH (> 600 kg DBO₅/j) en zone sensible (arrêté du 22 décembre 1994).

**Exigences réglementaires** (Tableau 1 - FNDAE n°29) :
| Charge brute (kg DBO₅/j) | [P] max moyenne annuelle | Rendement minimum |
|---|---|---|
| 600-6 000 | 2 mg P/L | 80 % |
| > 6 000 | 1 mg P/L | 80 % |

**Solution technique** :
- **Déphosphatation biologique** : Procédé Phostrip (efficacité 70-80 %)
- **Déphosphatation physico-chimique** : Ajout de sels de fer (FeCl₃) ou d'aluminium (Al₂(SO₄)₃)
  - Dose typique : 1,5-2,5 mol Fe/mol P à éliminer
  - Production de boues supplémentaire : 0,5-1 kg boues/kg P éliminé

**Coût comparatif** (d'après FNDAE n°29) :
- Déphosphatation biologique : 0,05-0,10 €/m³
- Déphosphatation chimique : 0,10-0,20 €/m³
- Solution combinée : 0,08-0,15 €/m³ (optimale pour > 5 000 EH)

*Source : **FNDAE n°29 - Traitement du phosphore dans les petites stations - Cemagref - 2004**.*

### Cas d'étude n°3 : Filtres plantés en milieu tropical

**Contexte** : Station de 500 EH en milieu tropical (DOM-TOM).

**Paramètres de dimensionnement** (d'après INRAE) :
- Surface nécessaire : 0,8-1,6 m²/EH
- Charge hydraulique : 5-10 cm/j
- Charge organique : 20-40 g DBO₅/m²·j

**Plantes adaptées** :
- Heliconia psittacorum
- Canna indica
- Phragmites australis (roseau)

**Performances typiques** :
- DBO₅ : 90-95 % d'abattement
- DCO : 85-90 % d'abattement
- MES : 80-90 % d'abattement
- Azote total : 50-70 % d'abattement

**Avantages** :
- Solution robuste et simple
- Sobre en énergie
- Adaptable aux contraintes locales
- Faible production de boues

*Source : **INRAE - Guide des filtres plantés de végétaux tropicalisés - 2015**.*

---

## 12.3 Modèles de checklists et formulaires

### Checklist de dimensionnement (Boues activées)

**📋 Vérifications préalables** :
- [ ] Flux réel de DBO₅ en Basse Saison (kg/j)
- [ ] Flux réel de DBO₅ en Haute Saison (kg/j)
- [ ] Ratio charge Haute Saison/Basse Saison
- [ ] Température minimale du milieu
- [ ] pH de l'effluent brut
- [ ] Concentration en nutriments (N, P)

**📐 Paramètres de calcul** :
- [ ] Charge massique Cm (kg DBO₅/kg MVS·j)
- [ ] Âge de boue θB (j)
- [ ] Charge volumique Cv (kg DBO₅/m³·j)
- [ ] Volume du bassin d'aération (m³)
- [ ] Surface de décantation (m²)
- [ ] Temps de séjour hydraulique (h)

**⚠️ Points de vigilance** :
- [ ] Vérification de la cohérence avec les normes de rejet
- [ ] Prise en compte des pics de charge (facteur de sécurité 1,5-2)
- [ ] Adaptation aux variations de température
- [ ] Gestion des boues produites

*Source : **FNDAE n°34 - Checklist de dimensionnement - Cemagref - 2005**.*

### Formulaire de suivi d'exploitation

**📊 Paramètres journaliers** :
| Paramètre | Valeur | Unité | Seuil d'alerte |
|---|---|---|---|
| Débit entrant | | m³/h | Q_nominal × 1,3 |
| DBO₅ entrée | | mg/L | ±20 % de la moyenne |
| DBO₅ sortie | | mg/L | < 25 |
| DCO sortie | | mg/L | < 125 |
| MES sortie | | mg/L | < 35 |
| NH₄⁺ sortie | | mg/L | < 10 (5 en zone sensible) |
| NO₃⁻ sortie | | mg/L | < 15 (zone sensible) |
| P total sortie | | mg/L | < 2 (zone sensible) |
| O₂ dissous | | mg/L | > 2 |
| pH | | - | 6,5-8,5 |
| Température | | °C | > 10 (nitrification) |

**🔧 Actions correctives** :
| Problème | Cause probable | Action immédiate |
|---|---|---|
| DBO₅ sortie > 25 mg/L | Surcharge organique | Réduire le débit, ajouter O₂ |
| NH₄⁺ sortie > 10 mg/L | Nitrification incomplète | Augmenter l'aération, vérifier pH |
| MES sortie > 35 mg/L | Problème de décantation | Vérifier ISV, ajuster recirculation |
| Bulking filamentaire | Carence en O₂ ou nutriments | Augmenter O₂, ajouter N ou P |

*Source : **FNDAE n°34 - Fiche de suivi d'exploitation - Cemagref - 2005**.*

### Fiche de diagnostic rapide

**🔍 Symptômes** :
- Mousse en surface → Excès de filamentation ou détergents
- Odeurs (H₂S) → Anaérobiose, carence en O₂
- Boues flottantes → Dénitrification dans le décanteur
- Effluent trouble → Problème de décantation (ISV élevé)

**📊 Tests à réaliser** :
1. Mesure de l'O₂ dissous dans le bassin
2. Test de décantabilité (ISV)
3. Analyse microscopique des boues
4. Mesure du pH et de la température

*Source : **Degremont - Mémento technique de l'eau - 10e édition - 2018**.*

---

## 12.4 Tableaux détaillés de paramètres réglementaires

### Cadre réglementaire français

**📜 Textes de référence** :

| Texte | Date | Portée | Source |
|---|---|---|---|
| Directive européenne 91/271/EEC | 1991 | Traitement des eaux usées urbaines | Journal officiel des Communautés européennes |
| Loi sur l'eau | 1992 | Politique de l'assainissement en France | JORF |
| Décret n°94-469 | 3 juin 1994 | Application de la directive 91/271/EEC | JORF |
| Arrêté du 22 décembre 1994 | 1994 | Prescriptions pour stations > 120 kg DBO₅/j | JORF |
| Arrêté du 21 juin 1996 | 1996 | Prescriptions pour stations < 120 kg DBO₅/j | JORF |
| Arrêté du 6 mai 1996 | 1996 | Assainissement non collectif | JORF |
| Arrêté du 23 novembre 1994 | 1994 | Délimitation des zones sensibles | JORF |
| Arrêté du 31 août 1999 | 1999 | Révision des zones sensibles | JORF |

*Sources : **FNDAE n°29 - Cadre réglementaire du traitement des eaux usées - Cemagref - 2004** ; **INRAE - Guide réglementaire - 2015**.*

### Normes de rejet par type de station

**📊 Stations > 2 000 EH (> 120 kg DBO₅/j)** - Arrêté du 22 décembre 1994 :

| Paramètre | Valeur limite moyenne mensuelle | Valeur limite moyenne journalière |
|---|---|---|
| DBO₅ | 25 mg/L | 40 mg/L |
| DCO | 125 mg/L | 200 mg/L |
| MES | 35 mg/L | 60 mg/L |

**📊 Stations < 2 000 EH (< 120 kg DBO₅/j)** - Arrêté du 21 juin 1996 :

| Paramètre | Valeur limite moyenne mensuelle | Valeur limite moyenne journalière |
|---|---|---|
| DBO₅ | 40 mg/L | 60 mg/L |
| DCO | 200 mg/L | 300 mg/L |
| MES | 60 mg/L | 90 mg/L |

**📊 Zones sensibles à l'eutrophisation** - Arrêté du 22 décembre 1994 :

| Paramètre | Charge brute (kg DBO₅/j) | Valeur limite moyenne annuelle |
|---|---|---|
| Azote total | 600-6 000 | 15 mg N/L |
| Azote total | > 6 000 | 10 mg N/L |
| Phosphore total | 600-6 000 | 2 mg P/L |
| Phosphore total | > 6 000 | 1 mg P/L |

*Source : **FNDAE n°29 - Tableau 1 : Exigences en zones sensibles - Cemagref - 2004**.*

### Normes pour l'assainissement non collectif

**📊 Arrêté du 6 mai 1996** :

| Paramètre | Valeur limite |
|---|---|
| MES | 30 mg/L |
| DBO₅ | 40 mg/L |

*Source : **FNDAE n°22 - Filières d'épuration pour petites collectivités - Cemagref/CSTB - 1998**.*

### Normes pour les rejets industriels

**📊 Valeurs guides (circulaire du 10 décembre 2010)** :

| Secteur industriel | DBO₅ (mg/L) | DCO (mg/L) | MES (mg/L) |
|---|---|---|---|
| Agroalimentaire | 25-100 | 100-500 | 30-100 |
| Chimique | 20-50 | 100-300 | 20-50 |
| Textile | 30-80 | 150-400 | 30-80 |
| Papeterie | 50-150 | 200-600 | 50-150 |

*Source : **Bibliothèque Ouvrage technique Traitement des eaux - Normes industrielles**.*

---

## 12.5 Index thématique et abréviations

### Index thématique

| Thème | Section | Page |
|---|---|---|
| Age de boue | 12.1, 12.2 | - |
| Charge massique | 12.1, 12.2 | - |
| Charge volumique | 12.1, 12.2 | - |
| Décantation | 12.1, 12.3 | - |
| DBO₅ | Toutes | - |
| DCO | Toutes | - |
| Dénitrification | 12.2 | - |
| Eutrophisation | 12.2, 12.4 | - |
| Filtres plantés | 12.2, 12.3 | - |
| MES | Toutes | - |
| Nitrification | 12.1, 12.2 | - |
| Phosphore | 12.2, 12.4 | - |
| Temps de séjour | 12.1, 12.2 | - |
| Zones sensibles | 12.4 | - |

### Abréviations et symboles

| Abréviation | Signification | Unité |
|---|---|---|
| Aération | A | h |
| Âge de boue | θB | j |
| Boues activées | BA | - |
| Charge massique | Cm | kg DBO₅/kg MVS·j |
| Charge volumique | Cv | kg DBO₅/m³·j |
| DBO₅ | Demande Biochimique en Oxygène sur 5 jours | mg/L |
| DCO | Demande Chimique en Oxygène | mg/L |
| EH | Équivalent-Habitant | - |
| MES | Matières En Suspension | mg/L |
| MVS | Matières Volatiles en Suspension | g/L ou mg/L |
| NH₄⁺ | Ammonium | mg N/L |
| NO₂⁻ | Nitrites | mg N/L |
| NO₃⁻ | Nitrates | mg N/L |
| O₂ | Oxygène dissous | mg/L |
| P | Phosphore | mg P/L |
| pH | Potentiel Hydrogène | - |
| Q | Débit | m³/h ou m³/j |
| S | Surface | m² |
| T | Température | °C |
| θ | Temps de séjour | h ou j |

*Source : **Degremont - Mémento technique de l'eau - 10e édition - 2018**.*

---

## Intégration inter-parties

Cette partie doit être lue conjointement avec :
- **Partie 3** : pour les bilans de matière et de débit
- **Partie 10** : pour les KPI et tableaux de dépannage
- **Partie 11** : pour les conséquences sur la production de résidus et les coûts d'élimination

---

## 📚 Références bibliographiques

### Ouvrages de référence

1. **Mémento technique de l'eau** - Degremont - 10e édition - 2018
2. **Wastewater Engineering: Treatment and Resource Recovery** - Metcalf & Eddy - 5th Edition - 2014
3. **Water Treatment: Principles and Design** - MWH - 3rd Edition - 2012

### Documents techniques FNDAE (Fonds National pour le Développement des Adductions d'Eau)

4. **FNDAE n°34 - Traitement du carbone et de l'azote dans les stations d'épuration touristiques** - Cemagref - 2005
5. **FNDAE n°29 - Traitement du phosphore dans les petites stations d'épuration à boues activées** - Cemagref - 2004
6. **FNDAE n°22 - Filières d'épuration adaptées aux petites collectivités (50 à 3 000 EH)** - Cemagref/CSTB - 1998
7. **FNDAE n°25 - Méthanisation des boues de stations d'épuration** - 2003

### Guides techniques

8. **Guide des filtres plantés de végétaux tropicalisés** - INRAE - 2015
9. **Note sur la définition des niveaux de rejet** - MEDDE-Epnac - 2015

### Textes réglementaires

10. **Directive européenne 91/271/EEC** - Conseil des Communautés européennes - 1991
11. **Loi sur l'eau** - Journal Officiel de la République Française - 1992
12. **Décret n°94-469** - Journal Officiel de la République Française - 3 juin 1994
13. **Arrêté du 22 décembre 1994** - Journal Officiel de la République Française - 1994
14. **Arrêté du 21 juin 1996** - Journal Officiel de la République Française - 1996
15. **Arrêté du 6 mai 1996** - Journal Officiel de la République Française - 1996
16. **Arrêté du 23 novembre 1994** - Journal Officiel de la République Française - 1994
17. **Arrêté du 31 août 1999** - Journal Officiel de la République Française - 1999
18. **Circularie du 10 décembre 2010** - Ministère de l'Écologie - 2010

---

*Document enrichi à partir de la bibliothèque technique le 26 mai 2026.*