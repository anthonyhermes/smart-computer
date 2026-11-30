# Partie 9 – Réutilisation, eau de process et ZLD

## Objectifs et portée

Cette partie présente une méthodologie de conception, de dimensionnement et d’exploitation des systèmes de réutilisation des eaux, avec un focus sur les eaux de process industrielles et les stratégies **Zero Liquid Discharge** (ZLD).

L’approche retenue repose sur une logique d’ingénierie « fit for purpose » : la qualité d’eau visée doit être définie à partir de l’usage final, des contaminants limitants, de la variabilité du flux et des contraintes d’exploitation.

## 9.1 Typologie des réutilisations

### 9.1.1 Vue d’ensemble des usages

La réutilisation des eaux peut être structurée selon quatre familles principales :

- irrigation et usages agricoles ;
- usages urbains non potables ;
- usages industriels de service ou de process ;
- réutilisation avancée pour recharge de nappe ou usages à très haute exigence.

```mermaid
flowchart LR
    A[Effluents bruts\nurbains / industriels] --> B[Prétraitements\n(dégrillage, dessablage, déshuilage)]
    B --> C[Traitement principal\n(biologique / physico-chimique)]
    C --> D[Clarification / séparation solide-liquide]
    D --> E[Affinage\n(filtration, charbon, membranes)]
    E --> F[Désinfection\n(UV, chlore, ozone)]
    F --> G{Affectation par usage}
    G --> H1[Irrigation / urbain\nqualité intermédiaire]
    G --> H2[Refroidissement / services\nqualité contrôlée]
    G --> H3[Eau de process\nqualité élevée]
    G --> H4[Recharge nappe / potable\nmulti-barrières]
```

### 9.1.2 Classification par usage

| Usage | Sensibilité dominante | Paramètres limitants fréquents | Niveau de traitement usuel |
|---|---|---|---|
| Irrigation | Sanitaire, colmatage, salinité | MES, turbidité, E. coli, conductivité, sodium | Secondaire + affinage + désinfection |
| Usages urbains | Sanitaire, esthétique | MES, turbidité, odeur, germes | Secondaire ou tertiaire + désinfection |
| Refroidissement | Tartre, corrosion, biofouling | dureté, alcalinité, silice, MES, MO | Tertiaire à avancé |
| Eau de service | Dépôts, qualité visuelle | MES, DCO, dureté, conductivité | Secondaire renforcé à tertiaire |
| Eau de process | Dépend du procédé | TOC, sels, silice, métaux, germes | Tertiaire avancé à membranaire |
| Recharge nappe | Sanitaire, micropolluants | TOC, azote, pathogènes, micropolluants | Tertiaire avancé |

## 9.2 Exigences de qualité par usage

### 9.2.1 Paramètres à piloter

Les paramètres sont classiquement répartis en cinq familles :

- particulaires : MES, turbidité, SDI ;
- organiques : DBO5, DCO, TOC, UV254 ;
- minéraux dissous : conductivité, TDS, dureté, alcalinité, silice ;
- microbiologiques : E. coli, entérocoques, virus, ATP ;
- spécifiques : bore, ammonium, nitrates, solvants, métaux, micropolluants.

### 9.2.2 Ordres de grandeur de qualité

| Paramètre | Irrigation | Refroidissement | Eau de service | Eau de process sensible | Recharge nappe |
|---|---|---|---|---|---|
| MES | < 10–30 mg/L | < 5–10 mg/L | < 5–10 mg/L | < 1–5 mg/L | < 1–2 mg/L |
| Turbidité | < 2–5 NTU | < 1–2 NTU | < 1–2 NTU | < 0,2–1 NTU | < 0,1–0,5 NTU |
| DBO5 | < 10–25 mg/L | < 5–10 mg/L | < 5–10 mg/L | < 1–5 mg/L | très faible |
| Conductivité | dépend culture/sol | dépend cycles | dépend usage | souvent faible | maîtrisée |
| Germes indicateurs | exigence modérée à forte | faible | faible | très faible | très forte |

### 9.2.3 Indicateurs de suivi

Indice de réutilisation :

\[
RI = \frac{Q_{réutilisée}}{Q_{totale\ disponible}} \times 100
\]

Rendement d’abattement :

\[
\eta = \frac{C_{entrée} - C_{sortie}}{C_{entrée}} \times 100
\]

Indice de conformité :

\[
IC = \frac{N_{conformes}}{N_{analyses}} \times 100
\]

## 9.3 Architectures de filières typiques

### 9.3.1 Filière irrigation / usage urbain non potable

```mermaid
flowchart LR
    A[Entrée eaux traitées] --> B[Clarification]
    B --> C[Filtration de finition\n(sable / disques)]
    C --> D[Désinfection\n(UV ou chlore)]
    D --> E[Stockage tampon]
    E --> F[Distribution\nirrigation / arrosage]
```

Cette architecture répond à une logique de réduction des MES, de sécurisation sanitaire et de maîtrise du stockage.

### 9.3.2 Filière refroidissement industriel

```mermaid
flowchart LR
    A[Égalisation] --> B[Séparation huiles / MES]
    B --> C[Traitement principal]
    C --> D[UF ou filtration fine]
    D --> E[Réduction dureté / alcalinité\nsi nécessaire]
    E --> F[Désinfection / contrôle biologique]
    F --> G[Boucle de refroidissement]
```

Le point critique n’est pas uniquement la qualité en entrée, mais la stabilité de l’eau dans les cycles de concentration.

### 9.3.3 Filière eau de process à qualité élevée

```mermaid
flowchart LR
    subgraph Amont
        A1[Flux process séparés] --> A2[Prétraitements ciblés\n(neutralisation, déshuilage, métaux)]
        A2 --> A3[Clarification / filtration]
    end

    subgraph Membranes
        A3 --> B1[MF / UF]
        B1 --> B2[RO 1ère passe]
        B2 --> B3[RO 2e passe\nsi nécessaire]
    end

    subgraph Polissage
        B3 --> C1[EDI / résines / UV / charbon]
        C1 --> C2[Réservoir eau de process]
        C2 --> C3[Boucle de distribution]
    end
```

### 9.3.4 Filière near-ZLD / ZLD

```mermaid
flowchart LR
    A[Flux triés] --> B[Prétraitements]
    B --> C[Clarification / filtration]
    C --> D[Concentration membranaire\n(NF / RO)]
    D --> E{Séparation}
    E -->|Perméat| F[Réutilisation interne]
    E -->|Concentrat| G[Évaporation\n(MEE / MVR)]
    G --> H1[Condensats recyclés]
    G --> H2[Saumures épaisses]
    H2 --> I[Cristallisation / séchage]
    I --> J[Résidus solides\n(valorisation / élimination)]
```

## 9.4 Cas des eaux de process industrielles

### 9.4.1 Typologie simplifiée

| Secteur | Pollutions dominantes | Risques majeurs | Traitements fréquents |
|---|---|---|---|
| Agroalimentaire | MO biodégradable, graisses, MES | fermentation, colmatage | flottation, biologique, membranes |
| Chimie | solvants, sels, pH extrêmes | toxicité, corrosion | neutralisation, oxydation, membranes |
| Pharmacie | composés spécifiques | inhibition biologique | charbon actif, membranes, désinfection |
| Métallurgie | métaux, huiles, fluorures | précipitations parasites | précipitation, filtration, RO |
| Textile | couleur, tensioactifs, sels | variabilité, colmatage | coagulation, oxydation, membranes |
| Électronique | traces ioniques, particules | ultra-sensibilité produit | RO, EDI, résines |

### 9.4.2 Cascade d’usages en industrie

```mermaid
flowchart TB
    A[Eau de qualité élevée\n(perméat RO)] --> B[Rinçage final]
    B --> C[Rinçage intermédiaire]
    C --> D[Lavage technique]
    D --> E[Collecte eaux faiblement chargées]
    E --> F[Traitement global\npuis réutilisation ou rejet]
```

Cette logique de cascade permet de réduire les volumes d’eau fraîche et de limiter le recours aux traitements les plus coûteux.

## 9.5 Stratégies vers near-ZLD et ZLD

### 9.5.1 Technologies clés

| Technologie | Fonction principale | Avantage | Limite |
|---|---|---|---|
| UF / MF | Protection aval, réduction colloïdes | sécurise la RO | nettoyage périodique |
| RO | Récupération d’eau et concentration | faible énergie relative | concentrat à gérer |
| MEE | Concentration thermique | robustesse | CAPEX élevé |
| MVR | Concentration thermique optimisée | baisse énergie spécifique | maintenance plus spécialisée |
| Cristallisation | Passage au solide | permet le ZLD | coût élevé |
| Séchage final | Stabilisation ultime | réduction maximale du liquide | très énergivore |

### 9.5.2 Aide à la décision

```mermaid
flowchart TD
    A[Contrainte sur le rejet liquide ?] -->|Faible| B[Réutilisation partielle\n+ traitement classique]
    A -->|Forte| C[Étude near-ZLD]
    C --> D[Tri des flux + RO poussée]
    D --> E{Concentrat résiduel acceptable ?}
    E -->|Oui| F[near-ZLD\n+ évaporation limitée]
    E -->|Non| G[ZLD complet\n+ cristallisation]
    G --> H[Analyse matière-énergie-résidus]
```

## 9.6 Exemples de chaînes complètes

### 9.6.1 Réutilisation agricole

```text
Prétraitements
→ Biologique
→ Clarification
→ Filtration
→ Désinfection
→ Stockage
→ Irrigation
```

### 9.6.2 Réutilisation industrielle

```text
Séparation des flux
→ Traitement principal
→ Ligne eau de service
→ Ligne eau de process UF + RO + polissage
```

### 9.6.3 near-ZLD industriel

```text
Tri des flux
→ Prétraitement
→ UF / RO
→ Réutilisation perméats
→ Évaporation du concentrat
→ Gestion des résidus
```

### 9.6.4 ZLD complet

```text
Prétraitements poussés
→ Concentration membranaire maximale
→ MEE / MVR
→ Cristallisation
→ Valorisation ou élimination des solides
```

## 9.7 Exploitation et maintenance

Les performances réelles dépendent du suivi des variables critiques : débit, pression, conductivité, turbidité, pH, température, pression transmembranaire, récupération, énergie spécifique et stabilité microbiologique.

Les dérives les plus fréquentes restent le colmatage, l’entartrage, la corrosion, les pertes de performance sanitaire au stockage et les dérives de coût liées à la concentration finale.

## 9.8 Conclusion opérationnelle

La meilleure filière n’est pas la plus complexe, mais celle qui atteint durablement la qualité requise au coût global maîtrisé.

Pour les eaux de process, la séparation des flux et la logique de cascade apportent souvent plus de valeur qu’une surenchère technologique.

Pour les projets near-ZLD et ZLD, la réussite repose sur un pilotage rigoureux des bilans matière-énergie, de la chimie de concentration et de la gestion des résidus solides.
