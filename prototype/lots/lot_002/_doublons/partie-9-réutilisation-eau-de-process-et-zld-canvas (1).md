# 📋 Partie 9 – Réutilisation, eau de process et ZLD
## Canvas du Document Final

---

## 🎯 **Objectifs et Portée**

**Objectif principal** : Fournir une méthodologie complète pour la conception, le dimensionnement et l'exploitation des systèmes de réutilisation des eaux, avec un focus sur les eaux de process industrielles et les stratégies Zero Liquid Discharge (ZLD).

**Public cible** :
- Ingénieurs en traitement des eaux
- Responsables environnement en industrie
- Consultants en gestion de l'eau
- Exploitants de stations de traitement

**Niveau d'exigence** : REV3 (Revue Technique Approfondie)
- Articulation théorie-terrain
- Hypothèses explicites
- Ordres de grandeur validés
- Tableaux d'aide à l'exploitation
- Exemples numériques concrets

---

## 📖 **Structure du Document**

```mermaid
graph TD
    A[Partie 9 – Réutilisation, eau de process et ZLD] --> B[9.1 Typologie des réutilisations]
    A --> C[9.2 Exigences de qualité]
    A --> D[9.3 Architectures de filières typiques]
    A --> E[9.4 Cas des eaux de process]
    A --> F[9.5 Stratégies vers ZLD/near-ZLD]
    A --> G[9.6 Exemples de chaînes complètes]
    A --> H[Intégration inter-parties]
    
    B --> B1[Classification par usage]
    B --> B2[Classification par niveau de traitement]
    B --> B3[Mécanismes dominants]
    B --> B4[Variables critiques]
    B --> B5[Exemple numérique]
    
    C --> C1[Cadres réglementaires]
    C --> C2[Paramètres clés par usage]
    C --> C3[Méthodes d'analyse]
    C --> C4[Indices de qualité]
    C --> C5[Points de vigilance]
    
    D --> D1[Principes de conception]
    D --> D2[Schéma type par application]
    D --> D3[Exemples détaillés]
    D --> D4[Critères de choix]
    D --> D5[Intégration énergies renouvelables]
    
    E --> E1[Caractérisation]
    E --> E2[Typologie des effluents]
    E --> E3[Stratégies de traitement]
    E --> E4[Exemple concret]
    E --> E5[Points de vigilance]
    
    F --> F1[Définitions et enjeux]
    F --> F2[Technologies clés]
    F --> F3[Architectures ZLD]
    F --> F4[Gestion des saumures]
    F --> F5[Étude de cas]
    F --> F6[Facteurs clés de succès]
    
    G --> G1[Chaîne agriculture]
    G --> G2[Chaîne industrie chimie]
    G --> G3[Chaîne métallurgie]
    G --> G4[Chaîne centrale thermique]
    
    H --> H1[Liens avec Partie 3]
    H --> H2[Liens avec Partie 10]
    H --> H3[Liens avec Partie 11]
```

---

## 📊 **Synthèse des Typologies de Réutilisation**

### Tableau 1 : Classification par Secteur et Niveau de Traitement

| **Secteur** | **Usage** | **Niveau Traitement** | **Qualité Requise** | **Taux Réutilisation** | **Coût (€/m³)** |
|------------|----------|----------------------|-------------------|----------------------|----------------|
| **Agricole** | Irrigation | Secondaire | DCO < 100 mg/L | 60-80% | 0,20-0,40 |
| **Industrielle** | Eau de process | Tertiaire | Spécifique | 70-95% | 0,50-3,00 |
| **Industrielle** | Eau de service | Secondaire-Tertiaire | Turbidité < 5 NTU | 60-80% | 0,30-0,80 |
| **Urbaine** | Espaces verts | Secondaire | DCO < 150 mg/L | 50-70% | 0,15-0,30 |
| **Environnementale** | Recharge nappes | Tertiaire avancé | DCO < 10 mg/L | 40-60% | 0,80-1,50 |
| **Potable** | DPR/IPR | Tertiaire avancé | Norme eau potable | 20-40% | 2,00-4,00 |

### 🔍 **Points Clés**
- **Réutilisation agricole** : Solution la plus répandue (Espagne, Israël : 14-84%)
- **Réutilisation industrielle** : Potentiel économique élevé mais investissement important
- **Réutilisation potable** : Technologie mature mais acceptabilité sociale variable

---

## 🎯 **Exigences de Qualité par Usage**

### Tableau 2 : Critères de Qualité Essentiels

| **Paramètre** | **Irrigation** | **Refroidissement** | **Eau de Process** | **Recharge Nappes** | **Réutilisation Potable** |
|--------------|---------------|-------------------|------------------|-------------------|------------------------|
| **pH** | 6-9 | 6-9 | 5-10 | 6,5-8,5 | 6,5-8,5 |
| **DCO (mg/L)** | < 100 | < 50 | < 10-50 | < 10 | < 5 |
| **DBO5 (mg/L)** | < 25 | < 10 | < 5-10 | < 5 | < 1 |
| **MES (mg/L)** | < 30 | < 10 | < 5 | < 2 | < 1 |
| **Turbidité (NTU)** | < 5 | < 2 | < 1 | < 0,5 | < 0,1 |
| **E. coli (UFC/100mL)** | < 1000 | < 100 | < 10 | Absents | Absents |
| **Conductivité (μS/cm)** | < 2000 | < 1000 | < 50-500 | < 500 | < 50 |

### 📐 **Formules de Base**

1. **Indice de Réutilisabilité (RI)** :
   \[ RI = \frac{Q_{réutilisable}}{Q_{total}} \times 100 \]

2. **Efficacité de Traitement (η)** :
   \[ \eta = \frac{C_{entrée} - C_{sortie}}{C_{entrée}} \times 100 \]

3. **Indice de Conformité (IC)** :
   \[ IC = \frac{N_{conformes}}{N_{total}} \times 100 \]

---

## 🏗️ **Architectures de Filières Typiques**

### Schéma 1 : Filière pour Irrigation Agricole

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Dégrillage  │───▶│ Dessableur  │───▶│  Décantation │───▶│Aération     │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
                                                           │
                                                           ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ Décantation │◀───│   Filtre    │◀───│   Désinfection (UV/Chlore) │
│ secondaire  │    │   sable     │    └─────────────┘
└─────────────┘    └─────────────┘              │
                                                  ▼
                                             ┌─────────────┐
                                             │  Stockage   │
                                             └─────────────┘
                                                  │
                                                  ▼
                                             ┌─────────────┐
                                             │ Irrigation  │
                                             └─────────────┘
```

**Performances** :
- Coût : 0,25-0,40 €/m³
- Taux de réutilisation : 80-90%
- Qualité : DCO < 50 mg/L, DBO5 < 10 mg/L

### Schéma 2 : Filière ZLD pour Industrie

```
┌─────────────────────────────────────────────────────────────────┐
│                        EFFLUENT INDUSTRIEL                         │
│                     (DCO 5000 mg/L, TDS 10000 mg/L)               │
└───────────────────────────────┬─────────────────────────────────┘
                                        │
                                        ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────────────────────────┐
│ Prétraitement│───▶│  Filtration  │───▶│        Osmose Inverse 1          │
│ (neutralisation,│    │   (sable +   │    │   (Récupération : 75% eau)      │
│  dégrillage)  │    │  charbon)    │    └───────────────┬───────────────┘
└─────────────┘    └─────────────┘                │
                                                    │
              ┌─────────────────────────────────┐   │
              │      Osmose Inverse 2            │   │
              │   (Récupération : 80% eau)        │◀──┘
              └───────────────┬───────────────┘
                          │
                          ▼
┌─────────────────────────────────┐
│         Évaporation MEE          │
│     (Récupération : 95% eau)      │
└──────────────────┬──────────────┘
                   │
         ┌─────────┴─────────┐
         │                   │
         ▼                   ▼
┌─────────────┐    ┌─────────────┐
│   Distillat  │    │  Saumure    │
│ (Réutilisation)│    │             │
└─────────────┘    └──────┬──────┘
                        │
                        ▼
                ┌─────────────┐
                │ Cristallisation│
                │ (Sels solides)│
                └─────────────┘
```

**Performances** :
- Taux de récupération : 95-98%
- Coût : 2,50-3,50 €/m³
- Produits : Eau réutilisable + sels valorisables

---

## 🏭 **Cas des Eaux de Process Industrielles**

### Tableau 3 : Typologie par Secteur Industriel

| **Secteur** | **Type Effluent** | **Charge Typique** | **Traitement Spécifique** | **Taux Réutilisation** |
|------------|------------------|-------------------|--------------------------|----------------------|
| **Agroalimentaire** | Lavage, nettoyage | DCO 5000-20000 mg/L | Décantation, flottation, biologique | 60-80% |
| **Chimie** | Réaction, rinçage | Variable, métaux, solvants | Physico-chimique, oxydation | 40-60% |
| **Pharmacie** | Production, nettoyage | Faible DCO, micropolluants | Filtration membranaire, désinfection | 80-90% |
| **Métallurgie** | Trempe, lavage | Métaux lourds, huiles | Précipitation, filtration | 50-70% |
| **Textile** | Teinture, lavage | Couleur, DCO élevée | Coagulation, oxydation | 50-70% |
| **Électronique** | Rinçage | Faible DCO, métaux traces | Osmose inverse, électrodialyse | 85-95% |

### 💡 **Stratégies de Traitement**

1. **Boucle Fermée** :
   - Réutilisation maximale dans le process
   - Technologies : Évaporation, cristallisation, distillation
   - Avantages : Réduction 90% consommation eau fraîche
   - Inconvénients : Investissement élevé

2. **Traitement Centralisé** :
   - Traitement commun de plusieurs flux
   - Avantages : Économies d'échelle, flexibilité
   - Inconvénients : Compatibilité des effluents

3. **Traitement par Flux Séparés** :
   - Chaque flux traité séparément
   - Avantages : Optimisation par flux, meilleure qualité
   - Inconvénients : Complexité de gestion

---

## ♻️ **Stratégies ZLD/near-ZLD**

### Tableau 4 : Comparaison des Technologies ZLD

| **Technologie** | **Taux Récupération** | **Coût (€/m³)** | **Avantages** | **Inconvénients** | **Applications** |
|----------------|----------------------|----------------|--------------|------------------|-----------------|
| **Évaporation MEE** | 90-95% | 1,50-3,00 | Faible énergie spécifique | Investissement élevé | Chimie, pharma |
| **Évaporation MVR** | 90-98% | 1,00-2,00 | Énergie optimisée | Maintenance complexe | Laiterie, agro |
| **Osmose Inverse** | 75-90% | 0,50-1,50 | Faible énergie | Concentrat à traiter | Prétraitement |
| **Cristallisation** | 95-99% | 2,00-4,00 | Récupération sels purs | Coût énergétique | Industries avec sels valorisables |
| **Séchage Pulvérisation** | 99% | 3,00-6,00 | Élimination totale | Très énergivore | Saumures faible volume |

### 📈 **Architectures ZLD par Niveau de Salinité**

| **Salinité (TDS)** | **Architecture Recommandée** | **Taux Récupération** | **Coût Estimé** |
|-------------------|-----------------------------|----------------------|----------------|
| **< 5 000 mg/L** | near-ZLD (RO + Évaporation solaire) | 90-95% | 1,00-2,00 €/m³ |
| **5 000-20 000 mg/L** | ZLD (RO 2 passes + MEE + Cristallisation) | 95-98% | 2,50-3,50 €/m³ |
| **> 20 000 mg/L** | ZLD (MEE direct + Cristallisation) | 90-95% | 3,00-5,00 €/m³ |

### 🎯 **Facteurs Clés de Succès ZLD**

✅ **Étude de faisabilité technique** :
- Caractérisation complète des effluents
- Essais pilotes
- Bilan matière et énergie

✅ **Étude économique** :
- CAPEX et OPEX détaillés
- Revenus (eau, sels)
- Analyse de sensibilité

✅ **Étude environnementale** :
- Bilan carbone
- Impact ressources en eau
- Gestion résidus solides

✅ **Étude sociale** :
- Acceptabilité parties prenantes
- Formation personnel
- Intégration RSE

---

## 📌 **Exemples de Chaînes Complètes**

### 🌾 **Exemple 1 : Réutilisation Agricole (Espagne)**
- **Débit** : 15 000 m³/jour
- **Filière** : Secondaire + Filtration + Désinfection
- **Usage** : Irrigation de 500 ha
- **Taux réutilisation** : 100% (8 mois/an)
- **Coût** : 0,25 €/m³
- **Bénéfice net** : 8 250 €/jour
- **ROI** : < 3 ans

### 🏭 **Exemple 2 : Réutilisation Industrielle (Chimie Fine, France)**
- **Débit** : 2 500 m³/jour
- **Filière** : Séparation flux + RO + Évaporation
- **Taux récupération** : 98%
- **Coût** : 1,80 €/m³
- **Coût net** : 0,69 €/m³ (après économies)
- **ROI** : < 4 ans

### ⚙️ **Exemple 3 : near-ZLD Métallurgie (Allemagne)**
- **Débit** : 1 000 m³/jour
- **Filière** : Prétraitement + Biologique + RO + Évaporation
- **Taux récupération** : 90%
- **Rejet liquide** : 100 m³/jour
- **Coût** : 2,20 €/m³
- **Coût net** : 0,30 €/m³
- **ROI** : < 5 ans

### ⚡ **Exemple 4 : ZLD Centrale Thermique (Inde)**
- **Débit** : 20 000 m³/jour
- **Filière** : Prétraitement + RO 2 passes + MEE + Cristallisation
- **Taux récupération** : 98%
- **Sels produits** : 15 t/jour (Na₂SO₄, CaSO₄)
- **Coût** : 3,50 €/m³
- **Coût net** : 2,93 €/m³
- **ZLD atteint** : 0 m³/jour rejet liquide

---

## 🔗 **Intégration Inter-Parties**

### Tableau 5 : Liens avec les Autres Parties

| **Élément** | **Partie 3** | **Partie 10** | **Partie 11** |
|-------------|-------------|--------------|--------------|
| **Bilans hydrauliques** | ✓✓✓ | | |
| **Bilans de matière** | ✓✓✓ | | ✓✓ |
| **Dimensionnement ouvrages** | ✓✓✓ | | ✓ |
| **KPI de performance** | | ✓✓✓ | |
| **Tableaux de dépannage** | | ✓✓✓ | |
| **Gestion des résidus** | | | ✓✓✓ |
| **Analyse économique** | ✓ | ✓ | ✓✓✓ |
| **Procédures exploitation** | ✓ | ✓✓✓ | ✓ |

**Légende** : ✓✓✓ = Lien fort, ✓✓ = Lien moyen, ✓ = Lien faible

### 📋 **Recommandations d'Intégration**

1. **Consolidation des données** :
   - Harmoniser les hypothèses entre parties
   - Vérifier cohérence des bilans matière/énergie
   - Intégrer variations saisonnières

2. **Optimisation globale** :
   - Évaluer synergies entre filières
   - Mutualiser équipements quand possible
   - Optimiser flux entre étapes

3. **Gestion des risques** :
   - Identifier risques transversaux
   - Définir plans de contingence
   - Monitoring global

4. **Analyse économique** :
   - Calculer coût global du cycle de l'eau
   - Évaluer ROI global
   - Identifier leviers d'optimisation

---

## 📚 **Annexes et Ressources**

### 📖 **Glossaire**
- **DBO5** : Demande Biochimique en Oxygène sur 5 jours
- **DCO** : Demande Chimique en Oxygène
- **EDI** : Électrodésionisation
- **F/M** : Food/Microorganisms ratio
- **MEE** : Évaporation Multi-Effets
- **MF** : Microfiltration
- **MVR** : Mechanical Vapor Recompression
- **RO** : Reverse Osmosis (Osmose Inverse)
- **TDS** : Total Dissolved Solids
- **UF** : Ultrafiltration
- **ZLD** : Zero Liquid Discharge

### 📏 **Ordre de Grandeur pour Dimensionnement**

| **Paramètre** | **Valeur Typique** | **Unité** |
|---------------|-------------------|----------|
| Charge hydraulique (clarificateur) | 1-2 | m/h |
| Charge massique (boues activées) | 0,1-0,4 | kg DBO/kg MV/j |
| Concentration boues (aération) | 3-5 | g/L |
| Âge des boues | 5-20 | jours |
| Temps de séjour (aération) | 4-24 | h |
| Flux membranaire (MF/UF) | 50-200 | L/m²/h |
| Pression (RO) | 10-80 | bar |
| Récupération (RO) | 70-90 | % |

### 📄 **Références Réglementaires**
- **France** : Arrêté du 2 août 2010 (REUT)
- **UE** : Directive 2020/741 (réutilisation eaux usées)
- **USA** : EPA Guidelines for Water Reuse
- **Singapour** : NEWater Standards
- **Israël** : Standards 5768 (irrigation)

### 📚 **Ouvrages de Référence**
- Memento Technique de l'Eau - Degremont
- Water Treatment Handbook - Degremont
- Standard Methods for the Examination of Water and Wastewater
- The MBR Book - Simon Judd
- Zero Liquid Discharge - Pete Wade

---

## 🎯 **Synthèse et Conclusion**

### 📌 **Points Clés à Retenir**

1. **La réutilisation des eaux est une solution durable** pour répondre aux enjeux de rareté de la ressource et de conformité réglementaire.

2. **Le choix de la filière dépend** :
   - De la **source d'eau** (eaux usées, effluents industriels)
   - De l'**usage final** (irrigation, process, potable)
   - Des **contraintes locales** (réglementation, climat, espace)
   - Des **objectifs économiques**

3. **Les technologies clés** :
   - **Traitement biologique** : Boues activées, SBR (pour charges organiques)
   - **Traitement physico-chimique** : Coagulation, précipitation (pour métaux, phosphore)
   - **Traitement membranaire** : MF, UF, RO (pour qualité élevée)
   - **Évaporation/Cristallisation** : Pour ZLD et récupération de sels

4. **Les facteurs de succès** :
   - Étude de faisabilité complète
- Dimensionnement avec marges de sécurité
   - Monitoring et maintenance rigoureux
   - Formation du personnel
   - Intégration dans la stratégie globale de l'entreprise

5. **Les défis majeurs** :
   - **Technique** : Encrassement, corrosion, variabilité des effluents
   - **Économique** : Investissement initial élevé, coût d'exploitation
   - **Réglementaire** : Conformité aux normes de plus en plus strictes
   - **Social** : Acceptabilité de la réutilisation (surtout potable)

### 📈 **Perspectives d'Évolution**

- **Innovations technologiques** :
  - Membranes plus performantes et moins chères
  - Procédés d'oxydation avancée plus efficaces
  - Récupération d'énergie intégrée

- **Évolutions réglementaires** :
  - Normes plus strictes sur les rejets
  - Incitations à la réutilisation
  - Harmonisation internationale

- **Tendances économiques** :
  - Augmentation du prix de l'eau
  - Baisse des coûts des technologies
  - Valorisation accrue des sous-produits

### 💡 **Recommandations Finales**

✅ **Pour les nouveaux projets** :
- Intégrer la réutilisation dès la conception
- Prévoir des marges de flexibilité
- Évaluer plusieurs options technologiques

✅ **Pour les installations existantes** :
- Réaliser un audit des flux d'eau
- Identifier les opportunités de réutilisation
- Mettre en œuvre des solutions progressives

✅ **Pour tous** :
- Former le personnel aux bonnes pratiques
- Mettre en place un système de monitoring
- Participer aux réseaux professionnels
- Veiller aux évolutions technologiques et réglementaires

---

## 📅 **Feuille de Route pour la Mise en Œuvre**

```mermaid
gantt
    title Feuille de route pour un projet de réutilisation
    dateFormat  YYYY-MM
    section Phase 1 - Étude Préliminaire
    Audit des flux d'eau       :a1, 2026-06, 2m
    Caractérisation effluents  :a2, after a1, 1m
    Analyse réglementaire     :a3, after a1, 1m
    
    section Phase 2 - Étude de Faisabilité
    Essais pilotes            :b1, 2026-09, 3m
    Bilan matière/énergie      :b2, after b1, 1m
    Analyse économique        :b3, after b2, 1m
    
    section Phase 3 - Conception
    Dimensionnement ouvrages  :c1, 2026-12, 2m
    Choix technologies         :c2, after c1, 1m
    Plan d'implantation        :c3, after c2, 1m
    
    section Phase 4 - Réalisation
    Appel d'offres            :d1, 2027-03, 2m
    Construction               :d2, after d1, 6m
    Mise en service            :d3, after d2, 1m
    
    section Phase 5 - Exploitation
    Formation personnel        :e1, after d3, 1m
    Monitoring et optimisation :e2, after e1, 12m
    Audit annuel               :e3, after e2, 1m
```

---

## 📞 **Contacts et Ressources Utiles**

### 🏢 **Organisations Professionnelles**
- **France** : ASTEE, FNDAE, FP2E
- **Europe** : EWA (European Water Association), EurEau
- **International** : IWA (International Water Association), WEF (Water Environment Federation)

### 🌍 **Événements et Salons**
- **Pollutec** (France, tous les 2 ans)
- **IFAT** (Allemagne, tous les 2 ans)
- **WEFTEC** (USA, annuel)
- **Singapore International Water Week** (annuel)

### 📚 **Formations**
- **Écoles d'ingénieurs** : ENSEEIHT, INSA, Polytech
- **Formations continues** : CNFPT, AFNOR, Bureau Veritas
- **Certifications** : Certifications en traitement des eaux

---

*Canvas généré le 26 mai 2026 - Version REV3*
*Document complet disponible : [partie9_reutilisation_eau_process_zld_completee.md]*