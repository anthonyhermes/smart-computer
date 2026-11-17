# Ouvrage technique sur le traitement des eaux potables, industrielles et de process

**Version intégralement révisée — mai 2026**  
**Périmètre** : eau potable, eaux industrielles, eaux de process, eaux usées industrielles, réutilisation, polluants émergents, exploitation et gestion des résidus.  
**Angle technique** : l’ouvrage combine une approche scientifique rigoureuse et une dimension pratique destinée aux professionnels de l’eau. Il couvre toute la chaîne du traitement, depuis la caractérisation de l’eau brute jusqu’à la conformité, à l’exploitation, à la gestion des boues et concentrats, et aux arbitrages technico-économiques.

## Mode d’emploi

Ce guide technique aborde le traitement des eaux potables, industrielles et de process en maintenant la structure originale de l’ouvrage : aucune section n’est déplacée ni supprimée, les apports nouveaux étant intégrés comme compléments, encadrés, tableaux, formules ou recommandations opérationnelles. La première partie rassemble les bases scientifiques transversales du traitement de l’eau, avec un approfondissement physico-chimique intégré. La deuxième partie traite les polluants émergents et les technologies avancées. La troisième partie cartographie les chaînes de traitement par secteur industriel, en distinguant grands industriels et petites installations. La quatrième partie ajoute les compléments opérationnels : coûts, réglementation récente, retours d’expérience, outils de modélisation, bibliographie métier et plan d’audit. La cinquième partie consolide les apports issus des handbooks d’exploitation et de conception fournis par l’utilisateur.

Les formules sont données en notation LaTeX lorsque cela clarifie les calculs, et les valeurs numériques doivent être confirmées par essais pilotes, analyses de laboratoire et contraintes réglementaires locales avant dimensionnement final. Chaque section vise à combiner les principes fondamentaux, les techniques applicables, des exemples chiffrés ou des formules utiles au dimensionnement, ainsi que les précautions d’exploitation critiques.

## Principes de conception

- **Approche réaliste** : partir des caractéristiques réelles des eaux à traiter, notamment analyses physico-chimiques, variabilité temporelle, enquêtes de terrain, ségrégation des flux, essais jar-test et essais pilotes, avant de sélectionner une filière.
- **Filière complète** : considérer la chaîne dans sa globalité, depuis la ressource brute ou l’effluent process jusqu’à la gestion des sous-produits, boues, concentrats, charbons usés, résines, saumures et déchets dangereux.
- **Dimension opérationnelle** : intégrer les retours d’expérience terrain, les risques de colmatage, les pathologies biologiques, la maintenance, la sécurité chimique, l’instrumentation et les seuils d’alerte.
- **Échelles d’application** : différencier les solutions adaptées aux grands sites industriels, qui peuvent justifier des chaînes multi-barrières et du pilotage en ligne, et celles adaptées aux petites installations, qui privilégient des modules robustes, simples, contractualisés et faciles à exploiter.
- **Résidus dès la conception** : traiter les boues, concentrats PFAS, saumures de NF/OI, régénérants, médias adsorbants et refus de prétraitement comme des éléments dimensionnants, et non comme de simples conséquences du procédé.

## Partie I — Fondements, procédés et calculs de dimensionnement

### DOSSIER DE RECHERCHE : FONDEMENTS DU TRAITEMENT DES EAUX POTABLES, INDUSTRIELLES ET DE PROCESS
#### Bases théoriques, paramètres, formules de calcul et exemples numériques

**Date de fraîcheur : Mai 2026**  
**Langue : Français**  
**Usage : Ouvrage technique de référence**

#### TABLE DES MATIÈRES

##### PARTIE I — VUE GLOBALE COMPLÈTE

1. Qualité de l'eau : paramètres physico-chimiques et microbiologiques
2. Prétraitements (dégrillage, dessablage, déshuilage, égalisation)
3. Coagulation / Floculation
4. Décantation / Flottation
5. Filtration granulaire et membranaire (MF/UF/NF/OI)
6. Adsorption sur charbon actif
7. Échange d'ions et déminéralisation
8. Traitement biologique (boues activées, nitrification/dénitrification, MBR, MBBR)
9. Désinfection (Chlore / UV / Ozone)
10. Reminéralisation et correction du pH
11. Corrosion et entartrage — Indices de Langelier et Ryznar
12. Traitement des boues et résidus
13. Réutilisation de l'eau et monitoring/exploitation
14. Formules transversales : débit, temps de séjour, dilution, bilan matière

##### PARTIE II — APPROFONDISSEMENT PHYSICO-CHIMIQUE

15. Précipitation et neutralisation : fondements thermodynamiques
16. Produits de solubilité (Ks) des hydroxydes et sulfures métalliques
17. Hydroxydes amphotères : Al, Zn, Cr et fenêtres de pH
18. Diagrammes de prédominance et spéciation
19. Alcalinité, tampon carbonate et capacité de neutralisation (TAC)
20. Complexation et chélation — Constantes de stabilité
21. Co-précipitation et adsorption sur flocs hydroxyde
22. Silice : chimie, formes et traitements
23. Tableau récapitulatif : métaux classiques (Al, Zn, Cr, Cu, Ni, Fe, Mn, Ca/Mg)
24. Jar-test : protocole et calculs
25. Séparation solide/liquide après précipitation

26. Sources utilisées

### PARTIE I — VUE GLOBALE COMPLÈTE

#### 1. QUALITÉ DE L'EAU : PARAMÈTRES PHYSICO-CHIMIQUES ET MICROBIOLOGIQUES

##### 1.1 Cadre réglementaire international

La qualité de l'eau potable est encadrée par trois textes majeurs :

- **OMS / WHO** — *Guidelines for Drinking-water Quality* (4ᵉ édition incluant les 1ᵉʳ et 2ᵉ addenda, 2022) : référence mondiale pour les valeurs guides ([WHO, 2022](https://www.who.int/publications/i/item/9789240045064)).
- **EPA USA** — *National Primary Drinking Water Regulations (NPDWR)* : normes MCL (Maximum Contaminant Level) juridiquement contraignantes ([US EPA](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations)).
- **Union européenne** — Directive (UE) 2020/2184 relative à la qualité des eaux destinées à la consommation humaine, en vigueur depuis janvier 2021, transposition requise avant le 12 janvier 2023 ([EUR-Lex, 2020](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184)).

##### 1.2 Paramètres microbiologiques

| Paramètre | Valeur UE 2020/2184 | Valeur EPA MCL | Remarque |
|-----------|---------------------|----------------|----------|
| *E. coli* | 0 /100 mL | TT (traitement requis) | Indicateur de contamination fécale |
| Entérocoques intestinaux | 0 /100 mL | — | |
| Bactéries coliformes totales | 0 /100 mL | TT | |
| *Cryptosporidium* | — | TT (réduction 2-log) | Résistant à la chloration |
| *Giardia lamblia* | — | TT (réduction 3-log) | |
| Turbidité | Acceptable | TT (≤ 1 NTU en sortie filtre) | Indicateur indirect d'efficacité |
| *Legionella* | < 1 000 UFC/L (installations internes) | TT | |

Sources : [Directive UE 2020/2184, Annexe I](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184) ; [EPA NPDWR](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations).

##### 1.3 Paramètres chimiques — Valeurs limites sélectionnées

| Paramètre | Valeur UE (μg/L sauf ind.) | Valeur EPA MCL | Notes |
|-----------|----------------------------|----------------|-------|
| Arsenic | 10 μg/L | 10 μg/L | |
| Plomb | 10 μg/L (→ 5 μg/L en 2036) | AL = 10 μg/L | Corrosion réseaux |
| Nitrates | 50 mg/L | 10 mg/L (en N) | ≈ 50 mg/L en NO₃⁻ |
| Nitrites | 0,50 mg/L | 1 mg/L (en N) | |
| Fluorures | 1,5 mg/L | 4 mg/L | |
| Bromates | 10 μg/L | 10 μg/L | Sous-produit ozonation |
| THM totaux | 100 μg/L | 80 μg/L | Sous-produits chloration |
| AHA (5 acides haloacétiques) | 60 μg/L | 60 μg/L | |
| PFAS totaux | 0,5 μg/L | — | Nouveauté 2026 UE |
| Somme PFAS (20 substances) | 0,1 μg/L | 4 ppt (PFOA/PFOS) | Depuis 12 janv. 2026 (UE) |
| Pesticides (individuel) | 0,1 μg/L | Variable | |
| Chrome | 25 μg/L (→ 2036) | 100 μg/L | |
| Cuivre | 2,0 mg/L | AL = 1,3 mg/L | |
| Microcystine-LR | 1,0 μg/L | — | Cyanotoxine |

Sources : [Directive UE 2020/2184, Annexe I](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184) ; [EPA NPDWR](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations).

##### 1.4 Paramètres indicateurs / organoleptiques

| Paramètre | Valeur UE | Valeur EPA secondaire |
|-----------|-----------|----------------------|
| pH | 6,5 – 9,5 | 6,5 – 8,5 |
| Conductivité | 2 500 μS/cm à 20 °C | — |
| Turbidité | Acceptable | — |
| Couleur | Acceptable | 15 UC (unités couleur) |
| Fer | 200 μg/L | 300 μg/L |
| Manganèse | 50 μg/L | 50 μg/L |
| Aluminium | 200 μg/L | 50–200 μg/L |
| Chlorures | 250 mg/L | 250 mg/L |
| Sulfates | 250 mg/L | 250 mg/L |
| TDS | — | 500 mg/L |
| Sodium | 200 mg/L | — |
| Ammonium | 0,50 mg/L | — |

##### 1.5 Paramètres physico-chimiques caractéristiques

**Dureté (TH)** — mesure des ions Ca²⁺ et Mg²⁺, exprimée en mg/L de CaCO₃ :

\[ \text{TH} = [\text{Ca}^{2+}] \times \frac{50}{20} + [\text{Mg}^{2+}] \times \frac{50}{12{,}15} \quad (\text{mg/L en CaCO}_3) \]

Classification empirique :
- Eau douce : TH < 100 mg/L CaCO₃
- Eau moyennement dure : 100–200 mg/L
- Eau dure : 200–400 mg/L
- Eau très dure : > 400 mg/L

**Alcalinité (TAC)** — pouvoir tampon, surtout HCO₃⁻, CO₃²⁻, OH⁻ :

\[ \text{TAC} = 2[\text{CO}_3^{2-}] + [\text{HCO}_3^-] + [\text{OH}^-] - [\text{H}^+] \quad \text{en meq/L ou mg/L CaCO}_3 \]

Conversions : 1 meq/L TAC ≈ 50 mg/L CaCO₃ ≈ 5 °F (degrés français).

**Carbone inorganique dissous (CID / DIC)** :

\[ \text{CID} = [\text{CO}_2] + [\text{H}_2\text{CO}_3] + [\text{CO}_3^{2-}] + [\text{HCO}_3^-] \]

Source : [EPA OCCT 2016](https://www.epa.gov/sites/default/files/2016-03/documents/occtmarch2016.pdf).

##### 1.6 Lecture opérationnelle des eaux brutes et de process

Au-delà des valeurs réglementaires, la conception d’une filière commence par une lecture complète de l’eau réelle. Une eau brute ou un effluent peut combiner des impuretés minérales particulaires (argiles, limons, sables), des impuretés organiques particulaires ou dissoutes (débris végétaux, acides humiques, matière organique naturelle, nutriments, composés de synthèse), des micro-organismes, des polluants industriels spécifiques et des gaz dissous comme CO₂, H₂S ou O₂. Cette diversité explique pourquoi un procédé isolé est rarement suffisant : les particules déterminent les prétraitements et la séparation solide/liquide, la matière organique naturelle conditionne coagulation, adsorption et sous-produits de désinfection, les sels dissous pilotent entartrage et membranes, et les gaz dissous influencent corrosion, odeurs et biologie.

Pour les eaux naturelles, la dureté et l’alcalinité doivent être interprétées ensemble. Le TH représente principalement calcium et magnésium, donc le potentiel d’entartrage ; le TAC représente la capacité tampon bicarbonate/carbonate, donc la stabilité du pH et la consommation d’acide ou de coagulant. Une eau dure mais faiblement alcaline, une eau alcaline mais pauvre en calcium, ou une eau très chargée en CO₂ ne se comportent pas de la même façon lors de la coagulation, de la reminéralisation, de l’adoucissement ou de l’osmose inverse. Le carbone inorganique dissous doit donc être intégré dans les calculs de stabilité calco-carbonique, de correction du pH et de protection anticorrosion.

La caractérisation minimale recommandée avant choix de filière comprend : pH, température, conductivité, turbidité, MES, DCO/DBO selon contexte, COT/UV254 pour la matière organique naturelle, TH, TAC, calcium, magnésium, silice, fer, manganèse, ammonium, nitrates, chlorures, sulfates, phosphates, alcalinité, oxydants/réducteurs, microbiologie et polluants spécifiques au site. Pour les effluents industriels, cette base doit être complétée par l’analyse des séquences de production, lavages, CIP, rejets accidentels possibles, chélatants, tensioactifs, solvants, métaux, huiles/graisses, sulfures et composés toxiques pour la biologie.

#### 2. PRÉTRAITEMENTS

Les prétraitements constituent la première ligne de défense d'une station de traitement. Ils protègent les équipements mécaniques et optimisent l'efficacité des traitements ultérieurs ([EPA Wastewater Technology Fact Sheet — Screening and Grit Removal](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P1000S7N.TXT)).

##### 2.1 Dégrillage (Screening)

Le dégrillage intercepte les solides grossiers (plastiques, branches, textiles, sables) qui pourraient endommager les pompes et colmater les équipements aval.

| Type d'écran | Classification | Ouverture (mm) | Angle / Nettoyage |
|---|---|---|---|
| Grille grossière manuelle | Grossier | 25–50 mm | 30–45° / manuel |
| Grille mécanisée | Grossier | 6–38 mm | 0–30° / automatique |
| Fine grille / tamis | Fin | 3–12,5 mm | Rotatif ou statique |
| Micro-tamis | Très fin | 0,15–0,38 mm | Rotatif |

**Performances des fines grilles :** élimination de 20 à 35 % des MES et de la DCO₅ ([EPA Screening and Grit Removal](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P1000S7N.TXT)).

**Critère de dimensionnement :**
- Vitesse d'approche recommandée : 0,6–1,0 m/s
- Perte de charge admissible : 150 mm (grilles mécanisées)

**Quantité de refus (grilles automatiques) :**
- Grille 13 mm : ≈ 60 m³/10⁶ m³ d'eau traitée
- Grille 38 mm : ≈ 11,2 m³/10⁶ m³

##### 2.2 Dessablage (Grit Removal)

Cible les particules inertes denses (sable, gravier, cendres) de diamètre > 0,21 mm et densité > 2,65. Critère de dimensionnement : élimination de 95 % des particules ≥ 0,21 mm (210 μm).

| Type de dessableur | Temps de rétention | Vitesse horizontale | Efficacité |
|---|---|---|---|
| Couloir horizontal (flow-through) | 45–90 s | 0,24–0,40 m/s | 95 % des ≥ 0,21 mm |
| Chambre aérée | 2–5 min (débit de pointe) | — | Proche de 100 % |
| Vortex / cyclone | < 1 min | 0,6–0,9 m/s à l'entrée | 73 % des ≥ 0,11 mm |

**Chambre aérée :** débit d'air 0,3–0,7 m³/(m·min) de longueur, rapport L/l = 2,5:1 à 5:1.

**Quantité de sables produits :** 0,004–0,21 m³/10³ m³ d'eau traitée.

##### 2.3 Déshuilage / dégraissage

Sépare les huiles légères, graisses et flottants par gravité (dégraisseur par flottation naturelle) ou flotation par air dissous (DAF). La DAF est particulièrement adaptée aux eaux industrielles chargées en huiles émulsifiées ([EPA Physical-Chemical Treatment Technology](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=91004IPZ.TXT)).

**Temps de séjour typique pour dégraisseur gravitaire :** 5–30 min.  
**Charge hydraulique surfacique :** 3–10 m/h.  
**Efficacité sur huiles libres :** 70–95 % selon la nature des huiles.

##### 2.4 Bassin d'égalisation (Flow Equalization)

Amortit les variations de débit et de charge (diurnes, saisonnières, industrielles) afin d'alimenter les traitements aval à débit constant. Il ne constitue pas en lui-même un traitement mais optimise fortement les étapes suivantes ([EPA Flow Equalization](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=2000QTKP.TXT)).

**Dimensionnement simplifié :**

\[ V_{égal}[\text{m}^3] = Q_{moy}[\text{m}^3/\text{h}] \times HRT[\text{h}] \]

HRT typique : 4–8 h (eau usée domestique), jusqu'à 24 h (effluents industriels à fortes variations).

**Aération de maintien :** 0,02 m³ d'air/(min · m³ de bassin) pour éviter la sédimentation et les odeurs.

**Exemple :** Débit journalier 50 m³/j = 2,1 m³/h ; HRT = 6 h :
\[ V = 2{,}1 \times 6 = 12{,}6 \text{ m}^3 \quad \text{(dimensions : 3 m × 2,5 m × 2 m de profondeur utile)} \]

##### 2.5 Synthèse — rôle critique des prétraitements

Les prétraitements sont indispensables pour la sécurité mécanique, la stabilité hydraulique et la performance globale de la filière. Leur sous-dimensionnement provoque fréquemment des dysfonctionnements en chaîne : colmatage précoce des filtres et membranes, dépôts de sédiments dans les décanteurs, abrasion des pompes, accumulation de graisses, moussage biologique, surcharge des flottateurs ou perte de robustesse des traitements aval. Le dimensionnement doit donc être fait sur les débits de pointe, la variabilité de production et la nature réelle des solides, et non seulement sur le débit moyen journalier.

Les déchets issus du dégrillage, les sables, les flottants, les huiles et les graisses doivent être considérés comme des flux de déchets à part entière. Leur stockage, leur égouttage, leur désodorisation, leur transport et leur filière d’élimination doivent être prévus dès la conception, car ils conditionnent l’hygiène, la conformité réglementaire et l’acceptabilité d’exploitation du site.

#### 3. COAGULATION / FLOCULATION

##### 3.1 Principes

La coagulation déstabilise les colloïdes chargés négativement par neutralisation de charge ; la floculation agrège les microflocs en flocs décantables. Les coagulants classiques sont le sulfate d'aluminium (alun Al₂(SO₄)₃·18H₂O), le chlorure ferrique (FeCl₃) et le chlorure d'aluminium polymérique (PAC).

Réaction de l'alun :
\[ \text{Al}_2(\text{SO}_4)_3 + 6\text{H}_2\text{O} \rightarrow 2\text{Al(OH)}_3 \downarrow + 3\text{H}_2\text{SO}_4 \]

Réaction du chlorure ferrique :
\[ \text{FeCl}_3 + 3\text{H}_2\text{O} \rightarrow \text{Fe(OH)}_3 \downarrow + 3\text{HCl} \]

##### 3.2 Gradient de vitesse G — Formule de Camp et Stein

\[ G = \sqrt{\frac{P}{\mu \cdot V}} \]

où :
- \(P\) = puissance dissipée dans le bassin (W)
- \(\mu\) = viscosité dynamique de l'eau (Pa·s ; ≈ 1,002 × 10⁻³ Pa·s à 20 °C)
- \(V\) = volume du bassin (m³)

**Pour un bassin avec perte de charge (chicanes)** :

\[ G = \sqrt{\frac{\rho \cdot g \cdot h_L}{\mu \cdot t_s}} \]

où \(h_L\) = perte de charge (m), \(t_s\) = temps de séjour (s).

Source : [EPA Physical-Chemical Treatment Technology Training Manual](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=91004IPZ.TXT).

##### 3.3 Critère Gt

\[ Gt = G \times t \]

| Étape | G typique (s⁻¹) | Temps de séjour | Gt |
|-------|-----------------|-----------------|-----|
| Mélange rapide | 300–1 000 | 30–60 s | 10 000–30 000 |
| Floculation | 10–75 | 10–30 min | 20 000–200 000 |
| Valeur courante floculation | 20–30 | 20 min | ~ 54 000 |

##### 3.4 Calcul de la dose de coagulant

**Exemple numérique — Alun liquide :**

Données : Q = 10 000 m³/j ; MES = 30 mg/L ; dose d'alun = 30 mg/L.

\[ M = Q \times C = 10\,000 \times 30 \times 10^{-3} = 300 \text{ kg/j d'alun} \]

Production de boues (formule EPA, alun) :
\[ S[\text{kg/j}] = Q[\text{m}^3/\text{j}] \times (0{,}44 \cdot \text{Al} + \text{MES}) \times 10^{-3} \]
\[ S = 10\,000 \times (0{,}44 \times 30 + 30) \times 10^{-3} = 10\,000 \times 43{,}2 \times 10^{-3} = 432 \text{ kg/j} \]

Source : [EPA Technology Transfer Handbook — Management of Water Treatment Plant Residuals](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=30004PI0.TXT).

##### 3.5 Fenêtres de pH, jar-test et dérive terrain

Le jar-test reste la méthode de référence pour convertir la théorie de coagulation en dose exploitable. Les doses indicatives doivent toujours être vérifiées sur l’eau réelle, car la turbidité, la matière organique naturelle, l’alcalinité, la température, les chélatants, les tensioactifs et les variations de process peuvent modifier fortement la demande en coagulant. À titre de cadrage, l’alun est généralement exploité dans une zone pH 5,5–7,5, le chlorure ferrique dans une zone plus large pH 5–9, et les polymères organiques à des doses faibles, souvent de l’ordre de 0,1–2 mg/L, en appoint de floculation.

La consommation d’alcalinité est un point critique. L’hydrolyse de l’alun ou du chlorure ferrique libère de l’acidité et peut faire chuter le pH, en particulier sur les eaux faiblement tamponnées. En exploitation, une chute de pH, des flocs fins, une turbidité résiduelle élevée ou une augmentation d’aluminium/fer dissous peuvent signaler une fenêtre de pH mal réglée, un surdosage, une sous-dose, une rupture de flocs par cisaillement, ou la présence de complexants comme EDTA, citrates ou phosphonates.

**Encadré pratique — protocole minimal de jar-test** :

1. Prélever une eau représentative, homogénéisée, à température proche du site.
2. Préparer 6 béchers avec une gamme logarithmique ou semi-logarithmique de dose, par exemple 5, 10, 20, 40, 80 et 160 mg/L.
3. Ajuster le pH si nécessaire avant ou pendant coagulation selon le coagulant choisi.
4. Mélange rapide : 30–60 s à \(G\) élevé pour disperser le coagulant.
5. Floculation lente : 10–30 min à \(G\) modéré sans casser les flocs.
6. Décantation : 20–30 min, puis mesure turbidité, couleur, UV254/COT si disponible, pH, conductivité et volume de boues.
7. Sélectionner non seulement la dose donnant la meilleure eau clarifiée, mais aussi la dose la plus robuste vis-à-vis du pH, de la production de boues et de la variabilité attendue.

#### 4. DÉCANTATION / FLOTTATION

##### 4.1 Décantation — Vitesse de Stokes et charge hydraulique surfacique

\[ v_s = \frac{g \cdot d_p^2 \cdot (\rho_p - \rho_L)}{18 \cdot \mu} \]

**Exemple :** Floc d'alun, \(d_p\) = 50 μm, \(\rho_p\) = 1 050 kg/m³, eau à 20 °C :

\[ v_s = \frac{9{,}81 \times (50 \times 10^{-6})^2 \times (1050 - 998)}{18 \times 1{,}002 \times 10^{-3}} \approx 7{,}1 \times 10^{-5} \text{ m/s} \approx 0{,}26 \text{ m/h} \]

**Charge hydraulique surfacique (CHS)** :

\[ CHS = \frac{Q}{A_s} \quad (\text{m/h}) \]

Critère de clarification : \(v_s > CHS\).

Valeurs typiques :
- Bassin horizontal : CHS = 1–3 m/h ; TSH = 2–4 h
- Décanteur à flux ascendant : 0,5–1,5 m/h
- Décanteur lamellaire : CHS apparent 5–20 m/h

##### 4.2 Flottation par air dissous (DAF)

**Rapport air/solides (A/S)** :

\[ \frac{A}{S} = \frac{1{,}3 \cdot s_a \cdot (f \cdot P - 1) \cdot R}{SS_0} \]

où \(s_a\) ≈ 18,7 mL/L à 20 °C, \(f\) = fraction saturation (0,5–0,9), \(P\) = pression absolue (atm), \(R\) = taux de recyclage (fraction), \(SS_0\) = MES entrée (mg/L).

Taux de recyclage typique : 20–30 % ; pression : 3–5 bar ; CHS DAF : 3–7 m/h.

Source : [EPA Physical-Chemical Treatment Technology Training Manual](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=91004IPZ.TXT).

#### 5. FILTRATION GRANULAIRE ET MEMBRANES

##### 5.1 Filtration granulaire — Équation de Kozeny-Carman

\[ \frac{\Delta P}{L} = \frac{180 \cdot \mu \cdot v_f \cdot (1 - \varepsilon)^2}{d_g^2 \cdot \varepsilon^3} \]

Vitesse de filtration et taux :

\[ v_f = \frac{Q}{A_f} \quad (\text{m/h}) \]

Valeurs typiques :
- Filtration lente : 0,1–0,4 m/h
- Filtration rapide : 5–15 m/h

**Exemple :** Filtre bi-couche, Q = 500 m³/h, surface = 50 m² → \(v_f\) = 10 m/h.

##### 5.2 Membranes — Terminologie et tailles de coupure

| Procédé | Seuil de coupure | Pression | Rétention principale |
|---------|-----------------|----------|---------------------|
| MF (Microfiltration) | 0,1–10 μm | < 2 bar | Bactéries, particules, MES |
| UF (Ultrafiltration) | 1–100 kDa / 0,01–0,1 μm | 1–5 bar | Virus, colloïdes, macromolécules |
| NF (Nanofiltration) | 100–1 000 Da | 5–20 bar | Sels divalents, pesticides, COD |
| OI (Osmose inverse) | < 100 Da | 5–80 bar | Sels monovalents, ions, micro-polluants |

Source : [EPA Membrane Filtration Guidance Manual](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=901T0100.TXT).

##### 5.3 Flux membranaire et pression transmembranaire (PTM)

\[ J = \frac{Q_p}{A_m} \quad (\text{LMH}) \]

\[ PTM = \frac{P_f + P_c}{2} - P_p - \pi \]

Taux de récupération (R) et facteur de concentration (CF) :

\[ R = \frac{Q_p}{Q_f} \times 100 \quad (\%) \]

\[ CF = \frac{1}{1 - R} \quad (\text{rejet total}) \]

Exemples : R = 75 % → CF = 4 ; R = 80 % → CF = 5 ; R = 90 % → CF = 10.

**Taux de rejet sélectif :**

\[ R_{sel} = \left(1 - \frac{C_p}{C_f}\right) \times 100 \quad (\%) \]

Flux typiques OI eau potable : 15–25 LMH ; eau de mer : 10–18 LMH.

Source : [EPA Membrane Filtration Guidance Manual](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=901T0100.TXT).

#### 6. ADSORPTION SUR CHARBON ACTIF

##### 6.1 Isothermes d'adsorption

**Freundlich :**
\[ q_e = K_F \cdot C_e^{1/n} \]

**Langmuir :**
\[ q_e = \frac{q_m \cdot K_L \cdot C_e}{1 + K_L \cdot C_e} \]

**EBCT (Empty Bed Contact Time) :**
\[ EBCT = \frac{V_{lit}}{Q} \quad (\text{min}) \]

Valeurs EPA : GAC10 = 10 min (régénération tous les 180 j) ; GAC20 = 20 min.
EBCT pour PFAS : 7,5–20 min ([EPA PFAS Treatment Models, 2020](https://www.epa.gov/sites/default/files/2020-08/documents/epa_drinking_water_treatment_models_training_508_compliant_0.pdf)).

**Exemple :** Charbon F400, chloroforme ; \(K_F\) = 3, 1/n = 0,6, \(C_e\) = 0,05 mg/L :
\[ q_e = 3 \times (0{,}05)^{0{,}6} \approx 0{,}37 \text{ mg/g} \]

Source : [EPA Control of Organic Substances in Water and Wastewater](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=20007S8Y.TXT).

#### 7. ÉCHANGE D'IONS ET DÉMINÉRALISATION

##### 7.1 Adoucissement calcaro-magnésien

Résines cationiques fortes (forme Na⁺) :
\[ 2\text{Na-R} + \text{Ca}^{2+} \rightarrow \text{Ca-R}_2 + 2\text{Na}^+ \]

##### 7.2 Capacité d'échange et dimensionnement

Capacité de résine à 15 lbs/ft³ de sel : 30 000 grains/ft³.

**Exemple :** Eau à 118 mg/L TH (6,9 gpg), résine 6 ft³ :
- Capacité = 6 × 30 000 = 180 000 grains
- Volume traitable = 180 000 / 6,9 ≈ 26 087 gallons ≈ 98 700 L

Source : [Chem-Aqua Technical Bulletin TB4-019](https://www.chemaqua.com/en-ca/wp-content/uploads/sites/4/2024/07/TB4-019.pdf).

##### 7.3 Déminéralisation complète

Résines mixtes (cationique H⁺ + anionique OH⁻) → conductivité < 1 μS/cm (eau déminéralisée) ou < 0,1 μS/cm (eau ultra-pure).

#### 8. TRAITEMENT BIOLOGIQUE

##### 8.1 Boues activées — Principes

Le procédé à boues activées est le cœur du traitement biologique secondaire des eaux usées. Des microorganismes en suspension (MLSS = Mixed Liquor Suspended Solids) oxydent la matière organique en présence d'oxygène dissous (DO > 2 mg/L).

**Paramètres fondamentaux :**

| Paramètre | Définition | Valeur typique |
|-----------|-----------|----------------|
| SRT (âge des boues) | Temps de séjour moyen des boues dans le système | 5–15 j (carbone) ; 10–20 j (nitrification) |
| HRT (temps de séjour hydraulique) | V/Q | 4–8 h |
| MLSS | Concentration en boues dans le bassin d'aération | 2 000–4 000 mg/L |
| MLVSS | Fraction volatile (active) du MLSS | ≈ 75–80 % de MLSS |
| F/M | Rapport alimentation/microorganismes | 0,05–0,25 kg DCO/(kg MLVSS·j) |
| DO | Oxygène dissous dans le bassin | ≥ 2 mg/L |

**Formule SRT (Solids Retention Time) :**

\[ SRT [\text{j}] = \frac{V \cdot X}{Q_w \cdot X_w + Q_e \cdot X_e} \]

où :
- \(V\) = volume du bassin d'aération (m³)
- \(X\) = MLSS (mg/L ou kg/m³)
- \(Q_w\) = débit de purge (m³/j), \(X_w\) = concentration en boues purgées (mg/L)
- \(Q_e\) = débit effluent (m³/j), \(X_e\) = MLSS en sortie clarificateur (mg/L)

**Formule F/M :**

\[ F/M = \frac{Q \cdot S_0}{V \cdot X_{VSS}} \quad [\text{kg DCO/(kg MLVSS·j)}] \]

**Production de boues (rendement en boues observé) :**

\[ Y_{obs} = \frac{Y}{1 + K_d \cdot SRT} \]

\[ P_x = Y_{obs} \cdot Q \cdot (S_0 - S_e) \times 10^{-3} \quad [\text{kg/j}] \]

où \(Y\) = rendement de synthèse (≈ 0,4–0,8 kg VSS/kg DCO), \(K_d\) = coefficient de déclin endogène (≈ 0,05–0,10 j⁻¹), \(S_0\) et \(S_e\) = DCO entrée et sortie (mg/L).

**Demande en oxygène :**

\[ O_2 [\text{kg/j}] = Q \cdot (S_0 - S_e) \times 10^{-3} - 1{,}42 \cdot P_x \]

Sources : [EPA Nutrient Control Design Manual, 2010](https://www.epa.gov/sites/default/files/2019-02/documents/nutrient-control-design-manual.pdf) ; [YSI — Solids Retention Time Control](https://www.ysi.com/ysi-blog/water-blogged-blog/2018/10/implementation-of-solids-retention-time-control-in-wastewater-treatment).

**Exemple numérique :** Station de 10 000 m³/j, DCO entrée \(S_0\) = 300 mg/L, DCO cible \(S_e\) = 30 mg/L, SRT = 10 j, Y = 0,6, Kd = 0,06 j⁻¹, MLSS = 3 000 mg/L :

\[ Y_{obs} = \frac{0{,}6}{1 + 0{,}06 \times 10} = \frac{0{,}6}{1{,}6} = 0{,}375 \text{ kg VSS/kg DCO} \]
\[ P_x = 0{,}375 \times 10\,000 \times (300 - 30) \times 10^{-3} = 0{,}375 \times 10\,000 \times 0{,}270 = 1\,012 \text{ kg VSS/j} \]

##### 8.2 Nitrification biologique

La nitrification est un processus aérobie en deux étapes, réalisé par des bactéries autotrophes (Nitrosomonas, Nitrobacter) :

**Étape 1 (ammoniaque → nitrite, bactéries AOB) :**
\[ \text{NH}_4^+ + \frac{3}{2}\text{O}_2 \rightarrow \text{NO}_2^- + \text{H}_2\text{O} + 2\text{H}^+ \]

**Étape 2 (nitrite → nitrate, bactéries NOB) :**
\[ 2\text{NO}_2^- + \text{O}_2 \rightarrow 2\text{NO}_3^- \]

**Bilan global :**
\[ \text{NH}_4^+ + 2\text{O}_2 \rightarrow \text{NO}_3^- + 2\text{H}^+ + \text{H}_2\text{O} \]

**Consommation stœchiométrique :**
- O₂ : 4,33 g O₂ par g NH₄⁺-N oxydé
- Alcalinité consommée : 7,14 g CaCO₃ par g NH₄⁺-N oxydé

**SRT minimal pour nitrification :** typiquement 10–20 j (selon température) ; à 10 °C, SRT_min ≈ 12 j ; à 20 °C, SRT_min ≈ 5 j.

**Conditions opératoires :** DO ≥ 1,5 mg/L ; pH 7,0–8,0 ; T > 10 °C (optimum 30–35 °C).

Source : [Iowa State University — Biological Nutrient Removal](https://www.engineering.iastate.edu/~jea/w3-class/456/article/daigger-nutrients/daigger.html).

##### 8.3 Dénitrification biologique

La dénitrification réduit les nitrates en azote gazeux (N₂) par des bactéries hétérotrophes en conditions anoxiques :

\[ \text{NO}_3^- + \text{Matière organique (C source)} \rightarrow \text{N}_2 + \text{CO}_2 + \text{H}_2\text{O} \]

Stœchiométrie approchée (avec méthanol comme source de carbone) :
\[ 6\text{NO}_3^- + 5\text{CH}_3\text{OH} \rightarrow 5\text{CO}_2 + 3\text{N}_2 + 7\text{H}_2\text{O} + 6\text{OH}^- \]

**Alcalinité restituée :** 3,57 g CaCO₃ par g NO₃⁻-N réduit.

**Rapport DCO/N nécessaire pour dénitrification complète :** 5–8 g DCO/g NO₃⁻-N (selon la source de carbone).

**Configurations courantes de traitement biologique de l'azote :**
- **MLE (Modified Ludzack-Ettinger)** : zone anoxique en tête + aération, recirculation interne
- **Bardenpho 4 étapes** : anoxique-aérobie-anoxique-aérobie
- **SBR (Séquencing Batch Reactor)** : cycles programmés dans un seul bassin

Source : [EPA Nutrient Control Design Manual, 2010](https://www.epa.gov/sites/default/files/2019-02/documents/nutrient-control-design-manual.pdf).

##### 8.4 Réacteurs à biofilm : MBBR et MBR

**MBBR (Moving Bed Biofilm Reactor)** : biofilm fixé sur des supports mobiles flottants (taux de remplissage 20–70 %). Capacité de traitement élevée par unité de volume. Application : abattement de DCO, DBO, nitrification.

**MBR (Membrane Bioreactor)** : couplage de boues activées et d'une membrane UF (externe ou immergée). Avantages : effluent de haute qualité (turbidité ≈ 0 NTU), empreinte réduite. Conditions : MLSS 8 000–15 000 mg/L, SRT 15–30 j.

Performances typiques MBR ([Sigmadaf, 2025](https://sigmadafclarifiers.com/en/sistema-mbr-vs-reactor-mbbr/)) :
- Abattement DCO : 85–95 % ; DBO : 90–98 %
- Azote total : 80–85 % (si configuration avec dénitrification)
- MES effluent : < 1–3 mg/L

##### 8.5 Données d’entrée indispensables pour dimensionner une biologie

Le dimensionnement biologique ne doit jamais partir uniquement d’un débit moyen et d’une DCO globale. Il faut établir un profil de charge sur plusieurs jours, incluant débit moyen, débit de pointe, température minimale et maximale, pH, alcalinité, DBO₅, DCO totale, DCO soluble, DCO rapidement biodégradable, MES, MVS, azote Kjeldahl, NH₄-N, NO₂-N, NO₃-N, phosphore total, orthophosphates, graisses, sulfures, salinité, métaux, biocides, solvants, tensioactifs et toxicité éventuelle. Le Suez Water Handbook rappelle que les boues activées combinent bassin d’aération, clarificateur, recirculation des boues, purge des boues en excès, fourniture d’oxygène et brassage ; la performance dépend donc à la fois de la biologie, de l’hydraulique et de la séparation solide-liquide ([Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees)).

**Charges journalières à calculer systématiquement** :

\[
L_{\text{DBO}} = Q \cdot S_{\text{DBO}} \cdot 10^{-3}
\]

\[
L_{\text{DCO}} = Q \cdot S_{\text{DCO}} \cdot 10^{-3}
\]

\[
L_{N} = Q \cdot S_{NH4-N} \cdot 10^{-3}
\]

\[
L_{P} = Q \cdot S_{P} \cdot 10^{-3}
\]

avec \(Q\) en m³/j, les concentrations en mg/L, et les charges en kg/j. Les retours internes de traitement des boues, filtrats de déshydratation, surnageants d’épaississeur et jus de digestion doivent être ajoutés à la charge entrante, car ils peuvent apporter NH₄-N, DCO soluble, phosphore et AGV en quantité significative.

##### 8.6 Choix de filière biologique selon la biodégradabilité

Le ratio \(DBO_5/DCO\) donne un premier indicateur de biodégradabilité, mais il doit être confirmé par essais respirométriques ou tests pilotes lorsque l’effluent est industriel.

| Ratio \(DBO_5/DCO\) | Interprétation | Filière biologique probable | Précaution |
|---:|---|---|---|
| \> 0,5 | DCO facilement biodégradable | Boues activées, MBBR, SBR, UASB si DCO élevée | Vérifier nutriments N/P et graisses |
| 0,3–0,5 | Biodégradabilité moyenne | Biologie possible avec HRT/SRT plus élevés | Essai respirométrique recommandé |
| 0,1–0,3 | DCO partiellement réfractaire | Prétraitement physico-chimique ou AOP + biologie | Risque de sous-performance |
| \< 0,1 | Faible biodégradabilité | Adsorption, AOP, séparation, évaporation ou externalisation | Biologie seule déconseillée |

**Règle N/P pour la croissance biomasse** : pour une dégradation carbone classique, la relation de départ est souvent \(DBO_5:N:P \approx 100:5:1\). En DCO, on utilise couramment \(DCO:N:P \approx 250:5:1\) à ajuster selon rendement cellulaire, âge des boues et type d’effluent. Un déficit en azote ou phosphore se traduit par flocs faibles, mauvaise décantation, mousse, DCO résiduelle et instabilité de rendement.

##### 8.7 Dimensionnement d’un bassin boues activées par charge massique

La méthode la plus opérationnelle pour un avant-projet consiste à dimensionner par charge massique \(F/M\), puis à vérifier SRT, HRT, oxygène, clarification et production de boues.

\[
F/M = \frac{Q \cdot S_0 \cdot 10^{-3}}{V \cdot X_{VSS}}
\]

d’où :

\[
V = \frac{Q \cdot S_0 \cdot 10^{-3}}{(F/M) \cdot X_{VSS}}
\]

où \(V\) est le volume du bassin en m³, \(S_0\) la DBO₅ ou DCO biodégradable en mg/L, et \(X_{VSS}\) la concentration MVS dans le bassin en kg/m³.

| Régime | \(F/M\) indicatif | SRT indicatif | Usage |
|---|---:|---:|---|
| Forte charge | 0,4–1,0 kg DBO/kg MVS·j | 1–4 j | Abattement carbone partiel, peu de nitrification |
| Charge moyenne | 0,2–0,4 | 4–8 j | Carbone, effluent industriel biodégradable |
| Faible charge | 0,05–0,20 | 8–20 j | Carbone + nitrification |
| Aération prolongée | 0,03–0,10 | 20–40 j | Petites stations, stabilité, moins de boues |
| MBR | 0,03–0,15 | 15–40 j | Forte qualité effluent, MLSS élevé |

**Exemple** : \(Q = 2 000\) m³/j, \(DBO_5 = 600\) mg/L, \(X_{VSS} = 3\) kg/m³, cible \(F/M = 0,15\).

\[
V = \frac{2\,000 \times 600 \times 10^{-3}}{0{,}15 \times 3} = 2\,667 \text{ m}^3
\]

\[
HRT = \frac{V}{Q/24} = \frac{2\,667}{83{,}3} = 32 \text{ h}
\]

La valeur élevée de HRT signale qu’une filière anaérobie amont, un MBBR intensif ou un MBR peut être plus économique si l’emprise ou l’énergie deviennent limitantes.

##### 8.8 Âge des boues, purge et masse de biomasse

L’âge des boues \(SRT\) est le paramètre le plus important pour stabiliser nitrification, production de boues et résilience aux toxiques. Le Suez Water Handbook indique que l’âge des boues doit être supérieur à une durée minimale dépendante de la température pour garantir la nitrification ([Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees)).

\[
SRT = \frac{V \cdot X}{Q_w \cdot X_w + Q_e \cdot X_e}
\]

Si les MES de sortie sont faibles devant les boues purgées :

\[
Q_w \approx \frac{V \cdot X}{SRT \cdot X_w}
\]

**Exemple** : \(V = 2 500\) m³, \(X = 3,5\) kg/m³, \(SRT = 12\) j, \(X_w = 8\) kg/m³.

\[
Q_w = \frac{2\,500 \times 3{,}5}{12 \times 8} = 91 \text{ m}^3/\text{j}
\]

**Règles d’exploitation** :
- Si NH₄-N sort en hausse : vérifier SRT, température, DO, pH, alcalinité et toxiques avant d’augmenter l’aération seule.
- Si les boues décantent mal : ne pas augmenter uniquement la recirculation ; vérifier SVI, filaments, charge massique, septicité, graisses, carence N/P et oxygène.
- Si les boues sont trop vieilles : respiration endogène élevée, nitrification stable mais risque de boues fines, dénitrification secondaire en clarificateur et mousse.

##### 8.9 Production de boues biologiques

La production observée de boues diminue lorsque le SRT augmente, car une fraction plus importante de biomasse est oxydée en respiration endogène.

\[
Y_{obs} = \frac{Y}{1 + k_d \cdot SRT}
\]

\[
P_{VSS} = Y_{obs} \cdot Q \cdot (S_0 - S_e) \cdot 10^{-3}
\]

\[
P_{TSS} = \frac{P_{VSS}}{f_{VSS}} + P_{\text{inertes}} + P_{\text{chimie}}
\]

où \(f_{VSS}\) est la fraction volatile des boues, souvent 0,70–0,80 pour une boue activée municipale, plus variable en industrie. En présence de précipitation chimique du phosphore, de coagulants en amont ou d’eaux très minérales, les boues totales peuvent dépasser largement la biomasse calculée.

**Siccité et volume de boues** :

\[
Q_{\text{boues}} = \frac{P_{TSS}}{C_{\text{boues}}}
\]

avec \(P_{TSS}\) en kg/j et \(C_{\text{boues}}\) en kg/m³. Une boue à 8 g/L correspond à 8 kg/m³ ; 800 kg/j de MS donnent donc 100 m³/j de purge avant épaississement.

##### 8.10 Besoins en oxygène et puissance d’aération

Le besoin total en oxygène combine oxydation carbone, nitrification et respiration endogène, moins l’oxygène récupéré indirectement par dénitrification. Pour un calcul d’avant-projet :

\[
O_{2,C} = a \cdot Q \cdot (DBO_{in} - DBO_{out}) \cdot 10^{-3}
\]

\[
O_{2,N} = 4{,}57 \cdot Q \cdot (NH4\text{-}N_{in} - NH4\text{-}N_{out}) \cdot 10^{-3}
\]

\[
O_{2,\text{crédit DN}} = 2{,}86 \cdot Q \cdot NO3\text{-}N_{\text{dénitrifié}} \cdot 10^{-3}
\]

\[
O_{2,\text{net}} = O_{2,C} + O_{2,N} - O_{2,\text{crédit DN}}
\]

La valeur théorique de nitrification est couramment prise à 4,57 kg O₂/kg NH₄-N oxydé ; les documents de calcul de stations utilisent également cet ordre de grandeur ([Irish EPA calculation sheet](https://leap.epa.ie/docs/5d4e1b66-917a-48ab-ad64-51623eee7234.pdf)).

**Conversion en puissance soufflantes** :

\[
P_{\text{kW}} = \frac{O_{2,\text{net}}}{24 \cdot SAE}
\]

où \(SAE\) est l’efficacité réelle de transfert en kg O₂/kWh. En conditions terrain, \(SAE\) peut varier d’environ 1 à 2,5 kg O₂/kWh selon profondeur, diffuseurs, encrassement, température, salinité et alpha-factor.

**Exemple** : \(Q = 5 000\) m³/j, DBO éliminée = 250 mg/L, NH₄-N nitrifié = 35 mg/L, NO₃-N dénitrifié = 25 mg/L, \(a = 1{,}2\), \(SAE = 1{,}6\) kg O₂/kWh.

\[
O_{2,C} = 1{,}2 \times 5\,000 \times 250 \times 10^{-3} = 1\,500 \text{ kg/j}
\]

\[
O_{2,N} = 4{,}57 \times 5\,000 \times 35 \times 10^{-3} = 800 \text{ kg/j}
\]

\[
O_{2,\text{crédit DN}} = 2{,}86 \times 5\,000 \times 25 \times 10^{-3} = 358 \text{ kg/j}
\]

\[
O_{2,\text{net}} = 1\,500 + 800 - 358 = 1\,942 \text{ kg/j}
\]

\[
P = \frac{1\,942}{24 \times 1{,}6} = 50{,}6 \text{ kW}
\]

On ajoute ensuite une marge de pointe et de vieillissement diffuseurs, souvent 15–30 %, puis on vérifie le brassage minimal.

##### 8.11 Nitrification : règles de calcul et limites

La nitrification exige une biomasse autotrophe lente, sensible à la température, au pH, à l’alcalinité, au manque d’oxygène et aux toxiques. Les conditions usuelles sont DO 1,5–2,5 mg/L, pH 7,0–8,2, alcalinité suffisante, température idéalement > 12 °C, absence de sulfures, solvants, métaux libres et biocides.

**Alcalinité consommée** :

\[
Alk_{\text{cons}} = 7{,}14 \cdot Q \cdot NH4\text{-}N_{\text{oxydé}} \cdot 10^{-3}
\]

en kg CaCO₃/j.

**Correction par base** :

\[
NaOH_{\text{pur}} = Alk_{\text{manquant}} \cdot \frac{40}{50}
\]

\[
Ca(OH)_2{}_{\text{pur}} = Alk_{\text{manquant}} \cdot \frac{37}{50}
\]

où \(Alk_{\text{manquant}}\) est exprimé en kg CaCO₃/j. Le choix entre soude, chaux, bicarbonate ou magnésie dépend de la sécurité, du pH cible, de la formation de tartre, des boues et du coût.

**Correction température** :

\[
\mu_T = \mu_{20} \cdot \theta^{(T-20)}
\]

avec \(\theta\) souvent compris entre 1,07 et 1,12 pour les nitrifiants. Si la température diminue, le SRT de sécurité doit augmenter :

\[
SRT_{\text{design}} \geq SF \cdot \frac{1}{\mu_T - b_T}
\]

avec \(SF\) facteur de sécurité, souvent 1,5–2,5 selon stabilité demandée.

##### 8.12 Dénitrification : carbone, recirculation et rendement maximal

En anoxie, les bactéries utilisent les nitrates comme accepteur d’électrons. La dénitrification restitue une partie de l’alcalinité et réduit le besoin net d’oxygène. Elle exige peu ou pas d’oxygène dissous, du carbone facilement biodégradable et un mélange sans aération.

**Besoin en carbone externe** :

\[
DCO_{\text{nécessaire}} = r_{DCO/N} \cdot NO3\text{-}N_{\text{à réduire}}
\]

avec \(r_{DCO/N}\) typiquement 5–8 g DCO/g NO₃-N en exploitation. Pour du méthanol :

\[
MeOH \approx 2{,}47 \cdot NO3\text{-}N
\]

en kg méthanol pur par kg NO₃-N réduit, à majorer en pratique selon rendement et pertes.

**Équivalent nitrate en présence d’oxygène dissous** :

\[
NO3\text{-}N_{\text{eq}} = NO3\text{-}N + 0{,}35 \cdot DO
\]

Cette notion, reprise dans les biofiltres dénitrifiants Suez, rappelle que l’oxygène recirculé consomme du carbone avant la réduction des nitrates ([Suez Water Handbook — biofiltres](https://www.suezwaterhandbook.fr/procedes-et-technologies/procedes-biologiques/procedes-a-cultures-fixees/filtres-biologiques)).

**Rendement théorique d’un schéma pré-anoxie** :

\[
\rho_{DN,\max} = \frac{R_{int} + RAS}{1 + R_{int} + RAS}
\]

où \(R_{int}\) est la recirculation interne nitrates exprimée en multiple de \(Q\), et \(RAS\) le retour boues en multiple de \(Q\). Exemple : \(R_{int}=2\) et \(RAS=1\) donnent :

\[
\rho_{DN,\max} = \frac{2+1}{1+2+1} = 75\%
\]

Ce résultat correspond à l’ordre de grandeur cité par le Suez Water Handbook pour une configuration anoxie-aération avec \(R_{LM}=200\%\) et retour boues 100 % ([Suez Water Handbook — boues activées](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees)).

##### 8.13 Déphosphatation biologique et chimique combinée

La déphosphatation biologique repose sur des organismes accumulateurs de phosphore (PAO). En zone anaérobie stricte, ils relarguent du phosphate et stockent des PHA à partir d’acides gras volatils ; en zone aérobie ou anoxique, ils réabsorbent le phosphate et l’évacuent avec les boues excédentaires. Le Suez Water Handbook souligne que le maintien de conditions anaérobies strictes est obligatoire : il faut éviter oxygène dissous et nitrates dans la zone anaérobie ([Suez Water Handbook — boues activées page 3](https://www.suezwaterhandbook.fr/eau-et-generalites/processus-elementaires-du-genie-biologique-en-traitement-de-l-eau/cultures-bacteriennes-aerobies/cultures-libres-boues-activees/page-3)).

**Règles pratiques** :
- Zone anaérobie en tête : éviter tout retour de nitrates.
- DCO rapidement biodégradable suffisante : privilégier AGV, acétate, fermentation primaire si nécessaire.
- SRT compatible : trop faible, perte de PAO ; trop élevé, compétition accrue et relargage secondaire.
- Si objectif P très bas : compléter par FeCl₃, sels d’aluminium ou chaux, mais recalculer boues et alcalinité.

**Précipitation chimique du phosphore** :

\[
Fe^{3+} + PO_4^{3-} \rightarrow FePO_4(s)
\]

Le dosage stœchiométrique molaire \(Fe/P\) est 1, mais les doses réelles sont souvent 1,5–3 mol Fe/mol P selon objectif, compétition alcalinité, MES et forme du phosphore.

##### 8.14 Clarificateur secondaire, SVI et recirculation des boues

La biologie ne fonctionne durablement que si la séparation secondaire tient la charge hydraulique et la charge solide. Les critères essentiels sont la charge hydraulique superficielle, la charge massique solide, la hauteur de voile de boues, le SVI et la capacité de recirculation.

\[
SOR = \frac{Q}{A}
\]

\[
SLR = \frac{(Q + Q_R) \cdot X}{A}
\]

où \(SOR\) est la charge hydraulique en m³/m²·j, \(SLR\) la charge solide en kg/m²·j, \(Q_R\) le débit de recirculation et \(A\) la surface du clarificateur.

**Indice de volume des boues** :

\[
SVI = \frac{V_{30}[\text{mL/L}]}{X[\text{g/L}]}
\]

Interprétation indicative :

| SVI | Lecture opérationnelle |
|---:|---|
| \< 80 mL/g | Boue dense, risque de floc fin ou minéralisation forte |
| 80–150 mL/g | Décantation généralement correcte |
| 150–200 mL/g | Début de foisonnement, clarificateur à surveiller |
| \> 200 mL/g | Bulking probable, risque MES en sortie |

**Recirculation des boues** :

\[
R = \frac{Q_R}{Q} = \frac{X}{X_R - X}
\]

Exemple : bassin \(X = 3\) g/L, boues retour \(X_R = 8\) g/L.

\[
R = \frac{3}{8-3} = 0{,}60
\]

donc \(Q_R \approx 60\%\) du débit d’entrée. Si \(X_R\) baisse par mauvaise décantation, le retour nécessaire augmente et peut saturer hydraulique et clarificateur.

##### 8.15 MBR : dimensionnement biologique et membranaire

Un MBR ne supprime pas les règles biologiques ; il remplace le clarificateur par une membrane et permet de travailler à MLSS plus élevé. Il faut donc dimensionner simultanément le bassin, l’aération biologique, l’aération de décolmatage, la surface membranaire et la stratégie de lavage.

\[
A_m = \frac{Q_p}{J}
\]

où \(A_m\) est la surface membrane en m², \(Q_p\) le débit de perméat en L/h et \(J\) le flux en L/m²·h.

**Exemple** : \(Q = 2 000\) m³/j = 83 333 L/h, flux net \(J = 18\) LMH.

\[
A_m = \frac{83\,333}{18} = 4\,630 \text{ m}^2
\]

**Règles MBR** :
- MLSS usuel : 8–15 g/L selon membrane, effluent, viscosité et stratégie d’aération.
- SRT : 15–40 j selon nitrification, boues et micropolluants.
- Prétraitement : tamisage fin obligatoire, souvent 1–3 mm, pour protéger les fibres.
- Déclencheurs CIP : flux normalisé en baisse de 10–15 %, PTM en hausse de 10–20 %, ou perte de perméabilité persistante.
- Limite : l’énergie d’aération anti-colmatage peut dominer l’OPEX ; vérifier \(kWh/m^3\) et disponibilité membranes.

L’EPA décrit les MBR comme une combinaison de traitement biologique et séparation membranaire produisant un perméat faible en MES, DBO, bactéries et nutriments, utile pour désinfection et réutilisation ([US EPA MBR](https://www.epa.gov/sustainable-water-infrastructure/membrane-bioreactors-wastewater-management-fact-sheet)).

##### 8.16 MBBR, IFAS et biofiltres : charges surfaciques

Les procédés à biofilm se dimensionnent par surface spécifique de support et charge surfacique plutôt que par MLSS seul.

\[
A_{\text{biofilm}} = V \cdot f_{\text{remplissage}} \cdot SSA
\]

\[
SALR = \frac{L}{A_{\text{biofilm}}}
\]

où \(SSA\) est la surface spécifique du média en m²/m³, \(f_{\text{remplissage}}\) le taux de remplissage et \(SALR\) la charge surfacique appliquée. Pour la nitrification, il faut limiter la DBO soluble en amont, car les hétérotrophes concurrencent les nitrifiants sur l’oxygène et la surface. Le Suez Water Handbook indique que, en biofiltration, une charge en DBO peut fortement diminuer la capacité nitrifiante ; une nitrification poussée gagne donc à être précédée d’un étage carbone ou d’un traitement primaire performant ([Suez Water Handbook — biofiltres](https://www.suezwaterhandbook.fr/procedes-et-technologies/procedes-biologiques/procedes-a-cultures-fixees/filtres-biologiques)).

**Règles de choix** :
- MBBR : robuste aux variations, pas de recirculation de boues obligatoire, mais clarification aval nécessaire.
- IFAS : intensifie une boue activée existante sans construire un bassin complet.
- Biofiltre nitrifiant : compact, performant, mais sensible au colmatage et exige lavages.
- Biofiltre dénitrifiant : nécessite carbone externe si placé en post-DN ; le dosage doit être asservi pour éviter DCO résiduelle.

##### 8.17 Traitement anaérobie UASB/EGSB et méthanisation d’effluents

L’anaérobie est pertinente pour les effluents industriels chauds et concentrés en DCO biodégradable, typiquement agroalimentaire, boissons, sucreries, papeterie et chimie organique compatible. Elle réduit fortement l’énergie d’aération et produit du biogaz, mais ne traite pas complètement l’azote et laisse souvent une DCO résiduelle nécessitant une finition aérobie.

\[
L_{\text{DCO}} = Q \cdot DCO \cdot 10^{-3}
\]

\[
V_{\text{réacteur}} = \frac{L_{\text{DCO}}}{OLR}
\]

\[
CH_4 = 0{,}35 \cdot DCO_{\text{éliminée}}
\]

avec \(CH_4\) en Nm³/j si la DCO éliminée est en kg/j. L’énergie brute du méthane vaut environ 9,97 kWh/Nm³, mais l’énergie électrique récupérable en cogénération est plutôt 30–40 % de cette valeur.

| Procédé | Charge volumique indicative | Conditions |
|---|---:|---|
| Lagune anaérobie | 0,2–1 kg DCO/m³·j | Très simple, grande emprise |
| Digesteur CSTR | 1–5 kg DCO/m³·j | Boues/liquides chargés |
| UASB | 5–15 kg DCO/m³·j | Granules, MES limitées |
| EGSB/IC | 10–30 kg DCO/m³·j | Effluents solubles, vitesse ascensionnelle élevée |

**Contrôles anaérobies** :
- pH : 6,8–7,4.
- AGV/TAC : alerte si augmentation rapide ou ratio excessif.
- Température : mésophile 30–37 °C ou thermophile selon cas.
- Nutriments : DCO:N:P et oligoéléments Ni, Co, Mo, Fe à vérifier.
- Inhibiteurs : sulfures, ammoniac libre, solvants, biocides, métaux.

**Exemple** : \(Q = 300\) m³/j, DCO = 8 000 mg/L, abattement 75 %, \(OLR = 10\) kg DCO/m³·j.

\[
L_{\text{DCO}} = 300 \times 8\,000 \times 10^{-3} = 2\,400 \text{ kg/j}
\]

\[
V = \frac{2\,400}{10} = 240 \text{ m}^3
\]

\[
DCO_{\text{éliminée}} = 2\,400 \times 0{,}75 = 1\,800 \text{ kg/j}
\]

\[
CH_4 = 0{,}35 \times 1\,800 = 630 \text{ Nm}^3/\text{j}
\]

##### 8.18 Diagnostic biologique : symptômes, causes, actions

Le Suez Water Handbook insiste sur le fait que les dysfonctionnements biologiques doivent être traités à court terme par correction des symptômes, puis à long terme par suppression des causes : septicité, dépôts, graisses, manque d’oxygène, carence nutriments, surcharge, mauvais âge des boues ou défaut de recirculation ([Suez Water Handbook — dysfonctionnements boues activées](https://www.suezwaterhandbook.fr/procedes-et-technologies/procedes-biologiques/procedes-a-cultures-libres/aide-a-l-analyse-des-dysfonctionnements)).

| Symptôme | Causes probables | Mesures immédiates | Correction durable |
|---|---|---|---|
| NH₄-N élevé en sortie | SRT trop faible, froid, DO bas, pH bas, alcalinité insuffisante, toxique | Augmenter SRT, DO, alcalinité ; vérifier toxicité | Revoir volume, âge des boues, prétraitement toxiques |
| NO₃-N élevé | Manque carbone, recirculation insuffisante, DO en anoxie | Augmenter carbone ou recirculation, réduire DO anoxie | Optimiser MLE/Bardenpho/SBR, récupérer carbone amont |
| MES sortie élevées | SVI élevé, bulking, surcharge clarificateur | Ajuster RAS, réduire charge, polymère secours | Corriger F/M, septicité, filaments, graisses |
| Mousse stable | Nocardia/Microthrix, graisses, SRT élevé | Évacuer mousse, réduire SRT, contrôler graisses | Dégraissage amont, contrôle FOG, selector anoxique/anaérobie |
| Boues flottantes clarificateur | Dénitrification en clarificateur, temps séjour boues trop long | Augmenter RAS, extraire boues, réduire nitrates | Installer/optimiser dénitrification amont |
| Flocs dispersés | Toxicité, pH choc, faible F/M, carence nutriments | Identifier choc, corriger pH/N/P | Ségrégation flux toxiques, bassin tampon |
| Odeurs H₂S | Septicité réseau, anaérobie non maîtrisée | Aération, nitrate/FeCl₃ si nécessaire | Curage, temps de séjour réseau, prétraitement sulfures |

**Contrôles hebdomadaires recommandés** :
- Microscopie boues : flocs, filaments, protozoaires, métazoaires.
- SVI et test décantation 30 min.
- Profil NH₄/NO₂/NO₃ sur les zones.
- OUR/SOUR : activité respiratoire et toxicité.
- Bilan boues : production théorique vs purge réelle.
- Bilan oxygène : kWh/kg O₂, DO résiduel, pression soufflantes, colmatage diffuseurs.

#### 9. DÉSINFECTION (CHLORE / UV / OZONE)

##### 9.1 Concept CT

\[ CT = C \times T_{10} \quad (\text{mg·min/L}) \]

où \(T_{10}\) = temps de contact effectif (90e percentile) = facteur de chicane × HRT.

##### 9.2 Valeurs CT pour le chlore libre — 3-log inactivation de *Giardia*

| Température | pH 6,0 | pH 7,0 | pH 7,5 | pH 8,0 | pH 8,5 |
|-------------|--------|--------|--------|--------|--------|
| 0,5 °C | 137 | 172 | 198 | 231 | 274 |
| 5 °C | 97 | 122 | 140 | 163 | 192 |
| 10 °C | 73 | 91 | 105 | 122 | 144 |
| 15 °C | 49 | 61 | 70 | 81 | 96 |
| 20 °C | 36 | 46 | 52 | 61 | 72 |
| 25 °C | 24 | 30 | 35 | 41 | 48 |

CT virus 4-log (chlore libre) :

| Température | CT 4-log viruses |
|-------------|-----------------|
| 0,5 °C | 12 mg·min/L |
| 10 °C | 6 |
| 20 °C | 3 |
| 25 °C | 2 |

##### 9.3 Valeurs CT pour l'ozone — 3-log inactivation de *Giardia*

| Température | CT ozone (mg·min/L) |
|-------------|---------------------|
| 0,5 °C | 2,9 |
| 5 °C | 1,9 |
| 10 °C | 1,43 |
| 15 °C | 0,95 |
| 20 °C | 0,72 |
| 25 °C | 0,48 |

Source : [EPA Guidance Manual for Compliance with Filtration and Disinfection Requirements](https://www.epa.gov/sites/default/files/2015-10/documents/guidance_manual_for_compliance_with_the_filtration_and_disinfection_requirements.pdf).

##### 9.4 Doses UV — Tableau réglementaire EPA LT2ESWTR

| Log inactivation | *Cryptosporidium* | *Giardia* | Virus |
|-----------------|-------------------|-----------|-------|
| 0,5 log | 1,6 | 1,5 | 39 |
| 1,0 log | 2,5 | 2,1 | 58 |
| 2,0 log | 5,8 | 5,2 | 100 |
| 3,0 log | 12 | 11 | 143 |
| 4,0 log | 22 | 22 | 186 |

*(Doses en mJ/cm²)*

Source : [EPA UV Disinfection Guidance Manual 2006](https://www.epa.gov/system/files/documents/2022-10/ultraviolet-disinfection-guidance-manual-2006.pdf).

##### 9.5 Dosage du chlore

\[ Q_{NaOCl}[\text{L/h}] = \frac{D[\text{mg/L}] \times Q[\text{m}^3/\text{h}] \times 1000}{\text{titre NaOCl}[\text{g/L}]} \]

Exemple : D = 2 mg/L, Q = 500 m³/h, solution NaOCl à 150 g/L actif :
\[ Q_{NaOCl} = \frac{2 \times 500 \times 1000}{150\,000} = 6{,}67 \text{ L/h} \]

#### 10. REMINÉRALISATION ET CORRECTION DU pH

##### 10.1 Passage sur lit calcaire

Réaction : \(\text{CaCO}_3 + \text{CO}_2 + \text{H}_2\text{O} \rightarrow \text{Ca}^{2+} + 2\text{HCO}_3^-\)

Pour une cible d'alcalinité ΔAlc (mg/L CaCO₃) :

\[ \text{CO}_2 \text{ requis}[\text{mg/L}] = \Delta\text{Alc} \times \frac{44}{100} \]
\[ \Delta[\text{Ca}^{2+}][\text{mg/L}] = \Delta\text{Alc} \times \frac{40}{100} \]

**Exemple :** Eau OI, alcalinité cible = 80 mg/L CaCO₃ :
- CO₂ requis = 80 × 0,44 = 35 mg/L
- Apport Ca²⁺ = 80 × 0,40 = 32 mg/L

Source : [WHO Calcium and Magnesium in Drinking-water](https://iris.who.int/bitstream/handle/10665/340479/9789241563550_eng.pdf).

##### 10.2 Chaulage — Dose de chaux rapide (CaO)

\[ D_{CaO}[\text{mg/L}] = 0{,}75 \cdot [\text{CO}_2] + 1{,}27 \cdot [\text{HCO}_3^- \text{ en mg/L CaCO}_3] + 1{,}54 \cdot [\text{Mg}^{2+} \text{ en mg/L CaCO}_3] \]

#### 11. CORROSION ET ENTARTRAGE — INDICES DE LANGELIER ET RYZNAR

##### 11.1 Indice de Saturation de Langelier (ISL)

\[ ISL = \text{pH} - \text{pH}_s \]

\[ \text{pH}_s = (9{,}3 + A + B) - (C + D) \]

avec :
- \( A = \frac{\log_{10}(\text{TDS}) - 1}{10} \)
- \( B = -13{,}12 \times \log_{10}(T + 273) + 34{,}55 \)
- \( C = \log_{10}([\text{Ca}^{2+}]_{\text{CaCO}_3}) - 0{,}4 \)
- \( D = \log_{10}(\text{TAC en mg/L CaCO}_3) \)

**Interprétation :** ISL < −0,5 : eau corrosive ; ISL > +0,5 : eau entartrante.

**Exemple :** pH = 7,8 ; Ca²⁺ = 200 mg/L CaCO₃ ; TAC = 150 mg/L CaCO₃ ; TDS = 400 mg/L ; T = 15 °C → pH_s = 7,67 → ISL = +0,13 (légèrement entartrant, équilibre satisfaisant).

##### 11.2 Indice de Ryznar (IR)

\[ IR = 2 \times \text{pH}_s - \text{pH} \]

IR < 6 : entartrant ; IR > 7 : corrosif. (Pour l'exemple ci-dessus : IR = 2 × 7,67 − 7,8 = 7,54 → légèrement corrosif.)

Sources : [USGS SIR 2016-5092](https://pubs.usgs.gov/sir/2016/5092/sir20165092.pdf) ; [USGS SIR 2024-5035](https://pubs.usgs.gov/publication/sir20245035/full).

#### 12. TRAITEMENT DES BOUES ET RÉSIDUS

##### 12.1 Production de boues de coagulation

Boues alun :
\[ S[\text{kg/j}] = Q \times (0{,}44 \cdot \text{Al} + \text{MES} + A) \times 10^{-3} \]

Boues FeCl₃ :
\[ S[\text{kg/j}] = Q \times (2{,}9 \cdot \text{Fe} + \text{MES} + A) \times 10^{-3} \]

Source : [EPA Technology Transfer Handbook — Management of WTP Residuals, 1996](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=30004PI0.TXT).

##### 12.2 Déshydratation des boues — Performances typiques

| Procédé | Boues chaux (% DS) | Boues alun (% DS) |
|---------|-------------------|--------------------|
| Épaississement gravitaire | 15–30 | 3–4 |
| Centrifugation (scroll) | 55–65 | 20–30 |
| Filtre-presse à bande | 10–15 | 20–25 |
| Filtre-presse à plateaux | 55–70 | 35–45 |
| Lits de séchage sur sable | 50 | 20–25 |

**Formule siccité / teneur en eau :**

\[ \text{Siccité (% MS)} = \frac{m_{sec}}{m_{brut}} \times 100 \]

#### 13. RÉUTILISATION DE L'EAU ET MONITORING / EXPLOITATION

##### 13.1 Réutilisation de l'eau (Water Reuse)

La réutilisation planifiée des eaux traitées est encadrée aux États-Unis par l'EPA ([EPA Water Reuse](https://www.epa.gov/waterreuse)), avec un cadre fondé sur des objectifs de réduction microbienne par filière ([EPA Risk-Based Framework for Water Reuse, 2025](https://www.epa.gov/system/files/documents/2025-01/risk-basedframeworkfordevelopingmicrobialtreatmenttargetsforwaterreuse-1.pdf)).

Niveaux de réutilisation :
- **Agricole / paysager** : effluent secondaire filtré + désinfection
- **Industriel (refroidissement)** : traitement tertiaire + surveillance conductivité/silice
- **Potable indirect augmenté (IPR)** : OI + UV + désinfection, avec mélange ou percolation
- **Potable direct (DPR)** : filières avancées (MF/OI/UV-H₂O₂), très strictement réglementé

Récupération globale typique ([EPA Potable Reuse Compendium, 2018](https://www.epa.gov/sites/default/files/2018-01/documents/potablereusecompendium_1.pdf)) :
- Station conventionnelle : η ≈ 94–98 %
- OI eau saumâtre : η ≈ 70–85 %
- OI eau de mer : η ≈ 35–50 %

##### 13.2 Monitoring en ligne et instrumentation

Les capteurs en ligne permettent un suivi continu des procédés et une détection précoce des anomalies. Les paramètres mesurés en ligne standard selon l'EPA sont ([EPA Online Water Quality Monitoring, 2017](https://www.epa.gov/sites/default/files/2017-10/documents/pwd_report_selection_of_owqm_technologies_station_design.pdf)) :

| Paramètre | Capteur | Rôle |
|-----------|---------|------|
| pH | Électrode à verre | Contrôle coagulation, désinfection, corrosion |
| Conductivité | Cellule conductimétrique | Détection contamination, TDS |
| Turbidité | Néphélomètre (NTU) | Contrôle filtration, floculation |
| Chlore libre / total | Amperométrique ou colorimétrique | Contrôle désinfection résiduelle |
| ORP (potentiel rédox) | Électrode Pt/Ag-AgCl | Oxydation, désinfection, nitrification |
| O₂ dissous (DO) | Optique ou polarographique | Contrôle aération (biologique) |
| UV₂₅₄ | Spectrophotométrie UV | Indicateur COT, humus |
| Débit | Électromagnétique, ultrasons, débitmètre Coriolis | Bilan matière, dosage |
| Température | PT100 ou thermocouple | Correction calculs viscosité, CT |

**Stratégie de monitoring :** selon l'EPA, la surveillance simultanée de chlore résiduel, conductivité et COT permet de détecter 10 des 12 classes de contaminants classifiés. L'ajout de pH, ORP et turbidité couvre les 2 classes restantes.

**SCADA (Supervisory Control and Data Acquisition) :** centralise les données des capteurs en temps réel, permet l'alarme, la régulation automatisée des dosages (chloration, pH) et la traçabilité pour la conformité réglementaire.

#### 14. FORMULES TRANSVERSALES

##### 14.1 Conversions de débit

| Unité | Équivalence |
|-------|------------|
| 1 m³/h | 16,67 L/min = 0,2778 L/s |
| 1 MGD (million gallon/jour US) | 3 785 m³/j = 157,7 m³/h |
| 1 gpm | 0,0631 L/s = 0,2271 m³/h |
| 1 L/s | 86,4 m³/j = 3,6 m³/h |

##### 14.2 Temps de séjour hydraulique (TSH / HRT)

\[ TSH = \frac{V[\text{m}^3]}{Q[\text{m}^3/\text{h}]} \quad (\text{en heures}) \]

##### 14.3 Dilution — Mélange deux flux

\[ C_m = \frac{Q_1 \cdot C_1 + Q_2 \cdot C_2}{Q_1 + Q_2} \]

##### 14.4 Dosage chimique

\[ m[\text{kg/j}] = Q[\text{m}^3/\text{j}] \times D[\text{mg/L}] \times 10^{-3} \]

**Exemple :** Q = 50 000 m³/j, dose chlore = 1,5 mg/L :
\[ m = 50\,000 \times 1{,}5 \times 10^{-3} = 75 \text{ kg/j} \]

##### 14.5 Bilan matière global

\[ Q_f = Q_p + Q_c + Q_{boues} \]
\[ Q_f \cdot C_f = Q_p \cdot C_p + Q_c \cdot C_c \]

### PARTIE II — APPROFONDISSEMENT PHYSICO-CHIMIQUE

#### 15. PRÉCIPITATION ET NEUTRALISATION : FONDEMENTS THERMODYNAMIQUES

##### 15.1 Produit de solubilité et condition de précipitation

Pour un sel M_aL_b :
\[ M_aL_b \rightleftharpoons a\text{M}^{n+} + b\text{L}^{m-} \]

\[ K_s = [\text{M}^{n+}]^a \cdot [\text{L}^{m-}]^b \]

La précipitation se produit lorsque le produit ionique \(Q_i > K_s\).

Pour un hydroxyde M(OH)_n :
\[ \text{M(OH)}_n \rightleftharpoons \text{M}^{n+} + n\text{OH}^- \]

\[ K_s = [\text{M}^{n+}] \cdot [\text{OH}^-]^n \]

**Relation avec le pH :**

\[ [\text{M}^{n+}] = \frac{K_s}{[\text{OH}^-]^n} = \frac{K_s}{(K_e / [\text{H}^+])^n} \]

où \(K_e = 10^{-14}\) à 25 °C.

En termes de pK :
\[ \log[\text{M}^{n+}] = \log K_s + n \cdot pOH = \log K_s + n \cdot (14 - \text{pH}) \]

**Exemple — Cu(OH)₂ (pKs = 19,4) à pH 8,5 :**
\[ \log[\text{Cu}^{2+}] = -19{,}4 + 2 \times (14 - 8{,}5) = -19{,}4 + 11 = -8{,}4 \]
\[ [\text{Cu}^{2+}] = 10^{-8{,}4} = 4 \times 10^{-9} \text{ mol/L} \approx 0{,}25 \text{ μg/L} \]

Ceci est bien en dessous de la limite UE (2 mg/L), confirmant que la précipitation alcaline est efficace pour le cuivre.

#### 16. PRODUITS DE SOLUBILITÉ (Ks) DES HYDROXYDES ET SULFURES MÉTALLIQUES

##### 16.1 Tableau des Ks des hydroxydes métalliques à 25 °C

Les valeurs ci-dessous sont compilées à partir des références EPA, NIST et Université du Massachusetts ([EPA Environmental Chemistry of Metals, nepis.epa.gov](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P10145XY.TXT) ; [UMass OWL — Table of Ksp](https://owl.oit.umass.edu/departments/Chemistry/appendix/ksp.html)).

| Hydroxyde | Formule | Ks (à 25 °C) | pKs | pH de solubilité min. |
|-----------|---------|-------------|-----|----------------------|
| Hydroxyde d'aluminium (amorphe) | Al(OH)₃ | 10⁻³¹·² | 31,2 | 6–7 |
| Hydroxyde d'aluminium (gibbsite) | Al(OH)₃ | 10⁻³³·⁹ | 33,9 | 6,5–7 |
| Hydroxyde ferrique | Fe(OH)₃ (amorphe) | 10⁻³⁷·¹ | 37,1 | > 6 |
| Hydroxyde de zinc | Zn(OH)₂ | 4,5 × 10⁻¹⁷ | 16,4 | 9–10 |
| Hydroxyde cuivrique | Cu(OH)₂ | 1,6 × 10⁻¹⁹ | 18,8 | 8–9 |
| Hydroxyde de chrome(III) | Cr(OH)₃ | 6,7 × 10⁻³¹ | 30,2 | 7–8 |
| Hydroxyde de nickel(II) | Ni(OH)₂ | 2,8 × 10⁻¹⁶ | 15,6 | 9–11 |
| Hydroxyde de manganèse(II) | Mn(OH)₂ | 4,6 × 10⁻¹⁴ | 13,3 | 9–11 |
| Hydroxyde ferreux | Fe(OH)₂ | 7,9 × 10⁻¹⁵ | 14,1 | 8–10 |
| Hydroxyde de calcium | Ca(OH)₂ | 7,9 × 10⁻⁶ | 5,1 | — |
| Hydroxyde de magnésium | Mg(OH)₂ | 1,5 × 10⁻¹¹ | 10,8 | > 10 |
| Hydroxyde de plomb | Pb(OH)₂ | 2,8 × 10⁻¹⁶ | 15,6 | 8–9 |

##### 16.2 Autres produits de solubilité importants en traitement de l'eau

| Sel | Formule | Ks | pKs | Contexte de traitement |
|-----|---------|-----|-----|------------------------|
| Carbonate de calcium (calcite) | CaCO₃ | 3,8 × 10⁻⁹ | 8,4 | Entartrage, ISL |
| Fluorure de calcium | CaF₂ | 4 × 10⁻¹¹ | 10,4 | Précipitation fluorures |
| Sulfate de baryum | BaSO₄ | 10⁻¹⁰ | 10 | Précipitation baryum |
| Sulfure de zinc | ZnS | 2 × 10⁻²⁵ | 24,7 | Précipitation sulfure |
| Sulfure de nickel | NiS | 3 × 10⁻²¹ | 20,5 | Précipitation sulfure |
| Phosphate tricalcique | Ca₃(PO₄)₂ | 10⁻²⁵ | 25 | Déphosphatation |
| Phosphate d'aluminium | AlPO₄ | 1,3 × 10⁻²⁰ | 19,9 | Déphosphatation |
| Carbonate de manganèse | MnCO₃ | 1,8 × 10⁻¹¹ | 10,7 | Démanganisation |

Sources : [UMass OWL — Table of Ksp at 25 °C](https://owl.oit.umass.edu/departments/Chemistry/appendix/ksp.html) ; [EPA Environmental Chemistry of Metals](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P10145XY.TXT).

##### 16.3 Précipitation des fluorures (CaF₂)

\[ \text{Ca}^{2+} + 2\text{F}^- \rightarrow \text{CaF}_2 \downarrow \quad K_s = 4 \times 10^{-11} \]

Calcul de la concentration résiduelle de F⁻ en présence de Ca²⁺ = 100 mg/L = 2,5 × 10⁻³ mol/L :

\[ [\text{F}^-] = \sqrt{\frac{K_s}{[\text{Ca}^{2+}]}} = \sqrt{\frac{4 \times 10^{-11}}{2{,}5 \times 10^{-3}}} = \sqrt{1{,}6 \times 10^{-8}} = 1{,}26 \times 10^{-4} \text{ mol/L} = 2{,}4 \text{ mg/L} \]

Conforme à la limite EPA (4 mg/L) ; en dessous de la limite OMS (1,5 mg/L) uniquement avec excès de Ca²⁺.

#### 17. HYDROXYDES AMPHOTÈRES : Al, Zn, Cr ET FENÊTRES DE pH

##### 17.1 Principe de l'amphotérisme

Un hydroxyde est dit **amphotère** s'il se dissout à la fois en milieu acide (par protonation) et en milieu alcalin (par formation d'un hydroxocomplexe anionique). Cette propriété est déterminante pour le traitement des eaux : la précipitation n'est possible que dans une fenêtre de pH précise — en dehors de laquelle le métal se redissout.

##### 17.2 Aluminium Al(III) — Amphotère par excellence

L'aluminium précipite en Al(OH)₃ à pH intermédiaire mais se redissout de part et d'autre :

**En milieu acide (pH < 5) :**
\[ \text{Al(OH)}_3 + 3\text{H}^+ \rightarrow \text{Al}^{3+} + 3\text{H}_2\text{O} \]

**En milieu alcalin (pH > 9) :**
\[ \text{Al(OH)}_3 + \text{OH}^- \rightarrow \text{Al(OH)}_4^- \quad (\text{tétrahydroxoaluminate, ion aluminate}) \]

**Espèces en solution à pH = 8 :** Al³⁺ représente moins de 10⁻⁷ % du total ; l'aluminium est quasi intégralement précipité ou complexé ([EPA Environmental Chemistry of Metals](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P10145XY.TXT)).

**Fenêtre de précipitation optimale pour Al :** pH 6–8 (minimum de solubilité ≈ pH 6,5–7).

**Solubilité d'Al(OH)₃ amorphe en fonction du pH (valeurs calculées, pKs = 31,2) :**
- pH 5,0 : [Al³⁺] ≈ 10⁻³·² mol/L ≈ 16 mg/L (très soluble)
- pH 6,0 : [Al³⁺] ≈ 10⁻⁵·² mol/L ≈ 0,16 mg/L
- pH 6,5 : [Al³⁺] ≈ 10⁻⁶·² mol/L ≈ 0,016 mg/L
- pH 7,0 : [Al³⁺] ≈ 10⁻⁷·² mol/L ≈ 1,6 × 10⁻³ mg/L (minimum)
- pH 9,0 : redissolution partielle comme Al(OH)₄⁻

Implications pratiques : en eau potable, la limite UE de 200 μg/L pour l'aluminium est atteinte dès pH < 6 ; le pH de coagulation doit rester entre 6,5 et 7,5 pour minimiser l'aluminium résiduel.

##### 17.3 Zinc Zn(II) — Amphotère modéré

**En milieu acide :**
\[ \text{Zn(OH)}_2 + 2\text{H}^+ \rightarrow \text{Zn}^{2+} + 2\text{H}_2\text{O} \]

**En milieu fortement alcalin (pH > 12) :**
\[ \text{Zn(OH)}_2 + 2\text{OH}^- \rightarrow \text{Zn(OH)}_4^{2-} \quad (\text{zincate}) \]

**Fenêtre de précipitation optimale pour Zn :** pH 9–11 (pH de minimum de solubilité ≈ 10–10,5).

pH de précipitation optimal selon Water Specialists ET ([waterspecialists.biz](https://waterspecialists.biz/info-bulletins/precipitation-by-ph/)) : **Zn à pH 10,1**.

**Solubilité résiduelle (Ks = 4,5 × 10⁻¹⁷) à pH 10 :**
\[ [\text{Zn}^{2+}] = \frac{K_s}{[\text{OH}^-]^2} = \frac{4{,}5 \times 10^{-17}}{(10^{-4})^2} = \frac{4{,}5 \times 10^{-17}}{10^{-8}} = 4{,}5 \times 10^{-9} \text{ mol/L} \approx 0{,}3 \text{ μg/L} \]

Conforme aux exigences de rejet les plus strictes.

##### 17.4 Chrome Cr(III) — Amphotère et réduction nécessaire

Le chrome existe sous deux états d'oxydation aux comportements opposés :

**Cr(VI) (chromate CrO₄²⁻, dichromate Cr₂O₇²⁻) :**
- Soluble sur toute la gamme de pH — très mobile, cancérigène, doit être réduit en Cr(III) avant précipitation.
- Réducteur usuels : Na₂SO₃, Na₂S₂O₅, FeSO₄, SO₂.
- Réduction efficace à pH < 3 avec réducteurs chimiques.

\[ \text{Cr}_2\text{O}_7^{2-} + 6\text{Fe}^{2+} + 14\text{H}^+ \rightarrow 2\text{Cr}^{3+} + 6\text{Fe}^{3+} + 7\text{H}_2\text{O} \]

**Cr(III) :**
- Précipite comme Cr(OH)₃ (amphotère) :

\[ \text{Cr(OH)}_3 + \text{OH}^- \rightarrow \text{Cr(OH)}_4^- \quad (\text{pH} > 10) \]

**Fenêtre de précipitation optimale Cr(III) :** pH 7–9 (minimum ≈ pH 7,5–8).

pH de précipitation optimal : **Cr à pH 7,5** ([Water Specialists ET](https://waterspecialists.biz/info-bulletins/precipitation-by-ph/)).

**Attention :** à pH > 10, Cr(OH)₃ se redissout en Cr(OH)₄⁻, d'où l'importance de contrôler le pH et d'éviter le surtitrage.

##### 17.5 Tableau récapitulatif des fenêtres de pH de précipitation

| Métal | Forme précipitée | pH minimum recommandé | pH optimal (min. solubilité) | Redissolution alcaline ? |
|-------|-----------------|----------------------|------------------------------|--------------------------|
| Al(III) | Al(OH)₃ | 5,5 | 6,5–7,5 | Oui (Al(OH)₄⁻ > pH 9) |
| Fe(III) | Fe(OH)₃ | 3 | > 6 | Non (non amphotère) |
| Fe(II) | Fe(OH)₂ | 8 | > 9 | Non |
| Cr(III) | Cr(OH)₃ | 6 | 7,5–8 | Oui (Cr(OH)₄⁻ > pH 10) |
| Cu(II) | Cu(OH)₂ | 6 | 8,1 | Partielle à pH > 12 |
| Ni(II) | Ni(OH)₂ | 8 | 10,8 | Négligeable |
| Zn(II) | Zn(OH)₂ | 7 | 10,1 | Oui (Zn(OH)₄²⁻ > pH 12) |
| Mn(II) | Mn(OH)₂ | 9 | 11 | Non |
| Cd(II) | Cd(OH)₂ | 8 | 11 | Non |
| Pb(II) | Pb(OH)₂ | 7 | 8,0–8,5 | Non |

Sources : [Water Specialists Environmental Technologies](https://waterspecialists.biz/info-bulletins/precipitation-by-ph/) ; [University of Maryland — Removing Heavy Metals From Wastewater](https://www.appliedmechtech.com/wp-content/uploads/2016/08/Metal-Precip-Explained-University-of-Maryland.pdf) ; [EPA Environmental Chemistry of Metals](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P10145XY.TXT).

**Implication pratique :** lorsqu'un effluent contient plusieurs métaux, le pH doit être ajusté à la valeur de compromis, typiquement pH 9, qui assure une précipitation simultanée suffisante des métaux ayant des pH optimaux variés ([University of Maryland — Heavy Metals Treatment](https://www.appliedmechtech.com/wp-content/uploads/2016/08/Metal-Precip-Explained-University-of-Maryland.pdf)).

#### 18. DIAGRAMMES DE PRÉDOMINANCE ET SPÉCIATION

##### 18.1 Diagrammes log C – pH

Les diagrammes de prédominance (ou de spéciation) représentent la concentration de chaque espèce chimique d'un métal en fonction du pH, permettant de visualiser les fenêtres de précipitation et de redissolution.

**Construction pour Al(OH)₃ amorphe (pKs = 31,2) :**

Espèces Al considérées : Al³⁺, AlOH²⁺, Al(OH)₂⁺, Al(OH)₃(s), Al(OH)₄⁻.

Pour la dissolution acide :
\[ [\text{Al}^{3+}] = \frac{K_s}{[\text{OH}^-]^3} \Rightarrow \log[\text{Al}^{3+}] = \log K_s + 3(14 - \text{pH}) = -31{,}2 + 3(14 - \text{pH}) \]

- pH 4 : log[Al³⁺] = −31,2 + 30 = −1,2 → [Al³⁺] ≈ 63 mmol/L ≈ 1 700 mg/L
- pH 6 : log[Al³⁺] = −31,2 + 24 = −7,2 → [Al³⁺] ≈ 6 nmol/L ≈ 0,16 μg/L
- pH 8 : log[Al³⁺] = −31,2 + 18 = −13,2 → très faible, précipitation totale

Pour la dissolution alcaline (aluminate) :
\[ \text{Al(OH)}_3 + \text{OH}^- \rightleftharpoons \text{Al(OH)}_4^- \quad K = 10^{-1} \text{ (à 25 °C)} \]
\[ \log[\text{Al(OH)}_4^-] = \log K - (14 - \text{pH}) = -1 + (\text{pH} - 14) \]

- pH 12 : log[Al(OH)₄⁻] = −3 → [Al(OH)₄⁻] ≈ 10⁻³ mol/L ≈ 27 mg/L (redissolution notable)
- pH 13 : log[Al(OH)₄⁻] = −2 → ≈ 270 mg/L

**Conclusion graphique :** Al(OH)₃ est pratiquement insoluble dans la plage pH 5,5–9 ; en dehors de cette plage, la solubilité de l'aluminium augmente rapidement d'un ordre de grandeur par unité de pH.

##### 18.2 Spéciation du chrome : Cr(III) vs Cr(VI)

Le chrome présente un comportement redox inverse aux autres métaux :
- **Cr(VI)** (oxydant, soluble à tout pH) : espèces CrO₄²⁻ (pH > 6,5), HCrO₄⁻ (pH 2–6), Cr₂O₇²⁻ (concentré)
- **Cr(III)** (réducteur) : Cr³⁺ à faible pH, Cr(OH)₃(s) à pH 7–10, Cr(OH)₄⁻ à pH > 10

Le diagramme Eh-pH (diagramme de Pourbaix) du chrome montre que :
- En conditions oxydantes (Eh > 0,5 V) : prédominance de CrO₄²⁻
- En conditions réductrices (Eh < 0,3 V) : prédominance de Cr³⁺/Cr(OH)₃(s)

Source : [EPA Environmental Chemistry of Metals — Speciation Tables](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P10145XY.TXT).

##### 18.3 Spéciation du manganèse

Le manganèse est le métal dont la solubilité à pH neutre est la plus problématique en eau potable :
- **Mn²⁺** : stable en conditions réductrices, pH < 9, soluble, passe les filtres
- **Mn(III/IV)** : précipite en MnO₂ ou Mn₂O₃ en conditions oxydantes (O₂, KMnO₄, chlore)

Traitement typique : pré-oxydation (KMnO₄ ou Cl₂) + filtration sur sable vert (greensand) ou oxydation biologique.

#### 19. ALCALINITÉ, TAMPON CARBONATE ET CAPACITÉ DE NEUTRALISATION

##### 19.1 Système carbonate

Le système H₂CO₃ / HCO₃⁻ / CO₃²⁻ est le principal tampon des eaux naturelles :

\[ \text{H}_2\text{CO}_3 \rightleftharpoons \text{H}^+ + \text{HCO}_3^- \quad K_{a1} = 4{,}3 \times 10^{-7} \quad (pKa_1 = 6{,}36) \]
\[ \text{HCO}_3^- \rightleftharpoons \text{H}^+ + \text{CO}_3^{2-} \quad K_{a2} = 4{,}7 \times 10^{-11} \quad (pKa_2 = 10{,}33) \]

**Distribution des espèces (à 25 °C) :**
- pH < 6,35 : prédominance de CO₂/H₂CO₃
- pH 6,35–10,33 : prédominance de HCO₃⁻ (eau naturelle classique)
- pH > 10,33 : prédominance de CO₃²⁻

##### 19.2 TAC — Titre alcalimétrique complet

\[ \text{TAC} = [\text{HCO}_3^-] + 2[\text{CO}_3^{2-}] + [\text{OH}^-] - [\text{H}^+] \quad (\text{mol/L}) \]

En pratique pour les eaux naturelles (pH 6–9) : TAC ≈ [HCO₃⁻].

**Calcul de la dose d'acide sulfurique pour neutralisation (eau à TAC = 300 mg/L CaCO₃ = 6 meq/L) :**

\[ D[\text{H}_2\text{SO}_4] = \text{TAC} \times \frac{M_{\text{H}_2\text{SO}_4}}{2} = 6 \times 10^{-3} \times 49 = 0{,}294 \text{ g/L} = 294 \text{ mg/L} \]

##### 19.3 Capacité de tampon et chocs de pH

La résistance au changement de pH est liée à la pente de la courbe de titrage, maximale autour des pKa (pH 6,36 et 10,33). Une alcalinité élevée (> 200 mg/L CaCO₃) protège l'eau contre les variations de pH pendant la coagulation, la chloration (acide) et la reminéralisation.

#### 20. COMPLEXATION ET CHÉLATION — CONSTANTES DE STABILITÉ

##### 20.1 Définition et constante de formation

Un complexe est formé par liaison d'un métal (acide de Lewis) avec un ou plusieurs ligands (bases de Lewis). La constante de formation globale (constante de stabilité β) :

\[ \text{M}^{n+} + n\text{L}^{m-} \rightleftharpoons \text{ML}_n \]
\[ \beta_n = \frac{[\text{ML}_n]}{[\text{M}^{n+}] \cdot [\text{L}^{m-}]^n} \]

Plus log β est élevé, plus le complexe est stable.

##### 20.2 Constantes de formation métal-EDTA (log K₁ à 20 °C, μ = 0,1 M)

L'EDTA (acide éthylène diamine tétraacétique, M = 292 g/mol) forme des complexes très stables avec la plupart des métaux, en 1:1 quel que soit le métal :

| Métal | log K₁ (EDTA) | Ordre de complexation préférentiel |
|-------|--------------|-----------------------------------|
| Fe³⁺ | 25,1 | 1er complexé |
| Cr³⁺ | ~23,4 | 2e |
| Hg²⁺ | 21,7 | 3e |
| Cu²⁺ | 18,8 | 4e |
| Pb²⁺ | 18,0 | 5e |
| Ni²⁺ | 18,6 | 6e |
| Zn²⁺ | 16,5 | 7e |
| Al³⁺ | 16,3 | 8e |
| Cd²⁺ | 16,5 | 9e |
| Co²⁺ | 16,3 | 10e |
| Fe²⁺ | 14,3 | 11e |
| Ca²⁺ | 10,7 | 12e (dernier) |
| Mg²⁺ | 8,8 | 13e |

Sources : [Chemistry LibreTexts — Formation Constants](https://chem.libretexts.org/Bookshelves/Analytical_Chemistry/Analytical_Chemistry_2.1_(Harvey)/16:_Appendix/16.12:_Formation_Constants) ; [Beloit College — Chelation Chemistry](https://chemistry.beloit.edu/classes/Chem220/SlideShow/pdf/113-01388-01-chelation-chemistry-general-concepts-of-the-chemistry-of-chelation.pdf).

**Ordre de complexation pratique :** si Fe³⁺, Cu²⁺ et Ca²⁺ sont présents, l'EDTA ajouté complexe d'abord Fe³⁺ intégralement, puis Cu²⁺, et enfin Ca²⁺ seulement s'il y a un excès d'EDTA.

##### 20.3 Implication du pH sur la complexation

Les constantes de stabilité conditionnelles (K') tiennent compte de la protonation du ligand et de la spéciation du métal :

- EDTA complexe Fe³⁺ efficacement à pH < 8 (au-delà, Fe(OH)₃ précipite préférentiellement)
- EDTA complexe Ca²⁺ efficacement pour pH > 6
- EDTA complexe les métaux lourds divalents (Cu²⁺, Zn²⁺, Ni²⁺) pour pH > 3

**Conséquence industrielle :** la présence de chélatants (EDTA, NTA, citrate) dans les eaux industrielles masque les métaux et inhibe leur précipitation par ajustement de pH. Des concentrations stœchiométriques supérieures de réactif de précipitation, ou un traitement préalable (destruction de l'EDTA par UV-H₂O₂, Fenton, ou précipitation haute-pH à pH 12), sont nécessaires ([EPA Control and Treatment Technology — Sulfide Precipitation](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=30004EDD.TXT)).

##### 20.4 Calcul stœchiométrique de la quantité d'EDTA

Masse molaire EDTA (acide libre) = 292 g/mol ; Fe (56 g/mol) :

Quantité d'EDTA pour complexer 1 g de Fe³⁺ :
\[ m_{\text{EDTA}} = \frac{292}{56} = 5{,}2 \text{ g/g Fe}^{3+} \]

En sel tétrasodique Na₄EDTA (M = 380 g/mol) : 380/56 ≈ 6,8 g/g Fe³⁺.

Source : [Waterline — Chelants in Water Treatment](https://www.waterlinepublication.org.uk/articles/chelants-in-water-treatment-an-overview/).

#### 21. CO-PRÉCIPITATION ET ADSORPTION SUR FLOCS HYDROXYDE

##### 21.1 Mécanismes de co-précipitation

La co-précipitation désigne l'entraînement d'un contaminant par un précipité principal (vecteur). Elle intervient par plusieurs mécanismes :

1. **Adsorption de surface** : le contaminant (As, P, SiO₂, métaux traces) s'adsorbe sur les sites de surface du floc hydroxyde (Fe(OH)₃, Al(OH)₃, Mg(OH)₂).
2. **Inclusion** (ou occlusion) : le contaminant est piégé dans la structure cristalline du précipité.
3. **Substitution isomorphe** : le contaminant remplace l'ion principal dans le réseau cristallin (ex. Cr³⁺ dans Al(OH)₃).
4. **Formation de solides mixtes** (double hydroxyde layered, LDH) : ex. (Al,Zn)(OH)₂, (Fe,Cr)(OH)₃.

##### 21.2 Co-précipitation de l'arsenic sur Fe(OH)₃

L'arsenic (As) est particulièrement bien co-précipité par les flocs de fer :

- **As(V)** (arsenate, espèce dominante en eau oxygénée) : très bien adsorbé sur Fe(OH)₃ à pH 4–7 ; s'éloigne à pH > 8 (désorption par concurrence avec OH⁻)
- **As(III)** (arsenite, espèce en conditions réductrices) : moins bien adsorbé ; nécessite une pré-oxydation (Cl₂, KMnO₄)

**Dose de Fe(III) nécessaire** pour réduire [As] de 500 μg/L à < 10 μg/L : > 10–15 mg/L Fe(III) pour As(V) ; > 20–25 mg/L pour As(III) en une seule addition ([ACS — Arsenic Removal with Iron(II) and Iron(III)](https://pubs.acs.org/doi/10.1021/es0343205)).

**Ratio molaire optimal :** Fe/As ≈ 3–10 selon la qualité de l'eau et le pH.

##### 21.3 Co-précipitation du phosphore

Le phosphate (H₂PO₄⁻, HPO₄²⁻) est co-précipité efficacement par les sels d'aluminium et de fer :

\[ \text{Al}^{3+} + \text{PO}_4^{3-} \rightarrow \text{AlPO}_4 \downarrow \quad (K_s = 1{,}3 \times 10^{-20}) \]
\[ \text{Fe}^{3+} + \text{PO}_4^{3-} \rightarrow \text{FePO}_4 \downarrow \]

Dose molaire approximative : rapport Al/P ou Fe/P = 1,5–2,5 mol/mol pour atteindre [P] < 1 mg/L ; rapport = 3–5 pour [P] < 0,1 mg/L.

##### 21.4 Précipitation de la silice par co-précipitation

La silice (SiO₂) existe sous plusieurs formes dans l'eau ([Suez Degrémont Water Handbook](https://www.suezwaterhandbook.com/Water-and-generalities/Fundamental-physical-chemical-engineering-processes-applicable-to-water-treatment/Chemical-precipitations/precipating-silica)) :
- **Silice réactive / dissoute** : acide monosilicique H₄SiO₄, pKa ≈ 9,9 ; ionisation partielle à pH > 9 en H₃SiO₄⁻
- **Silice colloïdale** : particules 0,005–0,2 μm, non ionisée, peu traitée par échange d'ions classique
- **Silice granulaire** : particules > 0,2 μm, éliminée par filtration

**Traitement par co-précipitation :**

| Réactif | Dose | Efficacité | Condition de pH |
|---------|------|-----------|----------------|
| MgO | 1,8–3,2 mg MgO/mg SiO₂ | 60–80 % | pH > 10,5 |
| Aluminate de sodium (NaAlO₂) | 2–2,6 mg Al₂O₃/mg SiO₂ | 70–90 % | pH 8,0–8,5 |
| FeCl₃ + NaAlO₂ | — | 0,2–0,3 mg/L résiduel Al | pH 8–9 |
| Chaux + MgCl₂ | — | 50–75 % | pH > 10,5 |

La silice est adsorbée sur les flocs de Mg(OH)₂ ou Al(OH)₃ précipités ; la combinaison FeCl₃ + aluminate donne les meilleures performances avec le minimum de résiduel d'aluminium ([Suez Degrémont](https://www.suezwaterhandbook.com/Water-and-generalities/Fundamental-physical-chemical-engineering-processes-applicable-to-water-treatment/Chemical-precipitations/precipating-silica)).

#### 22. SILICE : CHIMIE ET TRAITEMENTS

##### 22.1 Chimie de la silice en eau

La silice (SiO₂) est présente dans toutes les eaux naturelles (5–50 mg/L typiquement). Elle se forme par dissolution des silicates minéraux :

\[ \text{SiO}_2 + 2\text{H}_2\text{O} \rightarrow \text{H}_4\text{SiO}_4 \quad (\text{acide monosilicique, silice réactive}) \]

**Problèmes industriels :** précipitation de silice amorphe sur les membranes OI (scaling), les échangeurs, les générateurs de vapeur. La silice amorphe commence à précipiter quand son indice de saturation dépasse 1 (typiquement [SiO₂] > 100–150 mg/L dans le concentrat OI à pH ≤ 8).

**Formes principales :**
- Silice réactive (ionique, monomérique) : traitée par échange d'ions anionique ou précipitation à pH > 9,5
- Silice colloïdale : éliminée par coagulation-floculation ou UF
- Silice granulaire : filtrée mécaniquement

##### 22.2 Traitements de la silice

**Précipitation à la chaux (lime softening) :** efficacité partielle sur silice granulaire et co-précipitation avec Ca/Mg ; efficacité limitée sur silice dissoute sauf à pH > 10,5 avec excès de Mg.

**Osmose inverse :** rejet > 99 % de la silice réactive ; risque de scaling en concentrat si [SiO₂] > 120–200 mg/L → antiscalants spécifiques silice.

**Échange d'ions :** résine anionique forte en forme OH⁻ ; nécessite pH > 9,5 pour ioniser la silice ; régénération à la soude.

**Électrocoagulation :** efficace (> 80 % de réduction) ; décharge d'ions Al³⁺ in situ qui co-précipitent la silice.

Source : [Genesis Water Technologies — How to Remove Silica from Industrial Wastewater](https://genesiswatertech.com/blog-post/how-to-remove-silica-from-industrial-wastewater/) ; [City of Longview — Silica Removal Alternatives Evaluation](https://www.mylongview.com/DocumentCenter/View/776/Silica-Removal-Alternatives-Evaluation-PDF).

#### 23. TABLEAU RÉCAPITULATIF : MÉTAUX CLASSIQUES

##### 23.1 Propriétés physico-chimiques et paramètres de traitement

| Métal | M (g/mol) | Valence principale | pKs hydroxyde | pH opt. précip. | Problèmes particuliers |
|-------|-----------|------------------|--------------|----------------|------------------------|
| Al³⁺ | 26,98 | +3 | 31,2 (amorphe) | 6,5–7,5 | Amphotère, redissout > pH 9 |
| Fe³⁺ | 55,85 | +3 | 37,1 (amorphe) | > 5 | Très insoluble, non amphotère |
| Fe²⁺ | 55,85 | +2 | 14,1 | > 9 | Pré-oxydation nécessaire |
| Cr³⁺ | 52,00 | +3 | 30,2 | 7–9 | Amphotère ; Cr(VI) nécessite réduction préalable |
| Cu²⁺ | 63,55 | +2 | 18,8 | 8,1 | Forme des complexes stables (EDTA) |
| Ni²⁺ | 58,69 | +2 | 15,6 | 10,8 | pH élevé requis, complexes NH₃ |
| Zn²⁺ | 65,38 | +2 | 16,4 | 9–10 | Amphotère (zincate > pH 12) |
| Mn²⁺ | 54,94 | +2 | 13,3 | > 10 | Pré-oxydation (KMnO₄, Cl₂) avant précipitation |
| Ca²⁺ | 40,08 | +2 | 5,1 (Ca(OH)₂) | — | Dureté, entartrage (CaCO₃, pKs = 8,4) |
| Mg²⁺ | 24,31 | +2 | 10,8 | > 10 | Chaulage haute pH, précipite Mg(OH)₂ |

##### 23.2 Normes de rejet et traitements spécifiques

| Métal | Norme EU eau potable | EPA MCL/AL | Traitement préférentiel en eau potable | Traitement effluent industriel |
|-------|---------------------|------------|----------------------------------------|-------------------------------|
| Al | 200 μg/L | 50–200 μg/L (secondaire) | Coagulation bien contrôlée | Neutralisation pH 6–7 |
| Fe | 200 μg/L | 300 μg/L (secondaire) | Aération + filtration | Précipitation Fe(OH)₃ |
| Mn | 50 μg/L | 50 μg/L (secondaire) | Pré-oxydation + filtration greensand | Précipitation MnO₂ |
| Cr | 25 μg/L | 100 μg/L | — (coagulation) | Réduction Cr(VI) → Cr(III) + précipitation |
| Cu | 2 mg/L | AL 1,3 mg/L | Corrosion control (ISL) | Précipitation pH 8 |
| Ni | — | — | — | Précipitation pH 10–11 |
| Zn | — | 5 mg/L (secondaire) | — | Précipitation pH 9–10 |

Sources : [Directive UE 2020/2184](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184) ; [EPA NPDWR](https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations) ; [EPA Sulfide Precipitation](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=30004EDD.TXT).

#### 24. JAR-TEST : PROTOCOLE ET CALCULS

##### 24.1 Objectifs du jar-test

Le jar-test est l'outil de référence pour déterminer la dose optimale de coagulant et les conditions de pH optimales en laboratoire avant transfert à l'échelle industrielle. Il simule en laboratoire les étapes de mélange rapide, floculation et décantation/filtration ([California Water Boards — Jar Testing Made Easy](https://www.waterboards.ca.gov/drinking_water/programs/districts/docs/mendocino/jar_testing_made_easy_aug7_2020.pdf)).

##### 24.2 Protocole standard

**Équipement :** jar tester à 4–6 béchers de 1 L ; agitateurs à palettes calibrés ; turbidimètre ; filtres 1,2 μm ; pipettes.

**Étapes :**

| Étape | Vitesse agitation (RPM) | Durée | Observations |
|-------|------------------------|-------|-------------|
| Préparation | 20–30 | — | Remplir béchers 1 L avec eau brute ; mesurer pH, turbidité, alcalinité |
| Ajout coagulant | — | — | Injection simultanée dans tous les béchers |
| Mélange rapide (flash mix) | 200 | 20–30 s | Formation des microflocs |
| Floculation lente | 20–30 | 5 min (15 min si PAC ajouté) | Croissance des flocs |
| Décantation | 0 (arrêt) | 25 min | Observation qualitative des flocs |
| Prélèvement | — | — | 25–30 mL à 2–3 cm sous la surface |
| Mesures | — | — | Turbidité filtrée (1,2 μm), %UVT, turbidité décantée |

##### 24.3 Préparation des solutions stock et calcul des doses

**Relation de dilution pour solution stock :**

\[ (\%P_1) \times SG_1 \times V_1 = (\%P_2) \times SG_2 \times V_2 \]

où P₁ = concentration produit pur, SG = densité, V = volume.

**Table de conversion dose ↔ volume injecté (béchers 1 L) :**

| Solution stock | Volume injecté → Dose résultante |
|---------------|----------------------------------|
| Solution à 1 % (10 mg/mL) | 1 mL → 10 mg/L ; 0,1 mL → 1 mg/L |
| Solution à 0,1 % (1 mg/mL) | 1 mL → 1 mg/L ; 0,1 mL → 0,1 mg/L |

**Conversion dose labo → dose terrain (facteur de débit) :**

La dose en mg/L est directement transférable ; la quantité totale (kg/j) est calculée par :

\[ m[\text{kg/j}] = D[\text{mg/L}] \times Q[\text{m}^3/\text{j}] \times 10^{-3} \]

##### 24.4 Critères d'évaluation

| Indicateur | Résultat visé | Interprétation |
|-----------|--------------|----------------|
| Turbidité filtrée (1,2 μm) | < 0,3 NTU | Bonne coagulation |
| Turbidité décantée | < 2 NTU | Flocs bien formés |
| %UVT (254 nm) | > 85 % | Bonne élimination matières organiques |
| Apparence floc | Popcorn, bien séparé | Floculation optimale |
| Vitesse de sédimentation | Rapide, floculant visible | Bonne décantabilité |

##### 24.5 Exemple de calcul — Dose optimale d'alun

Résultats jar-test pour une eau de rivière (turbidité = 25 NTU, alcalinité = 80 mg/L CaCO₃, pH 7,5) :

| Jar | Dose alun (mg/L) | Turbidité filtrée (NTU) | UVT (%) |
|-----|-----------------|------------------------|---------|
| 1 | 5 | 2,1 | 72 |
| 2 | 10 | 0,8 | 81 |
| 3 | 15 | 0,15 | 88 |
| 4 | 20 | 0,12 | 90 |
| 5 | 30 | 0,25 | 87 |

**Dose optimale : 15–20 mg/L** (turbidité minimale, meilleur UVT). Masse d'alun pour Q = 5 000 m³/j :
\[ m = 17{,}5 \times 5\,000 \times 10^{-3} = 87{,}5 \text{ kg/j d'alun} \]

Source : [California Water Boards — Jar Testing Made Easy, 2020](https://www.waterboards.ca.gov/drinking_water/programs/districts/docs/mendocino/jar_testing_made_easy_aug7_2020.pdf).

#### 25. SÉPARATION SOLIDE/LIQUIDE APRÈS PRÉCIPITATION

##### 25.1 Technologies de séparation

La séparation solide/liquide après précipitation chimique met en jeu les mêmes principes que la clarification en eau potable, mais les boues (hydroxydes métalliques) ont souvent des propriétés rhéologiques différentes.

| Technologie | Temps de séjour | Efficacité typique | Conditions préférentielles |
|------------|----------------|-------------------|--------------------------|
| Décantation gravitaire | 1,5–3 h | 95–99 % MES | Flocs denses, pas de colloïdes |
| Décantation lamellaire | 0,5–1,5 h (apparent) | 95–99 % | Faible emprise au sol |
| Flottation DAF | 20–40 min | 95–98 % | Flocs légers (Al(OH)₃) |
| Filtration sur sable | 5–15 min EBCT | 99 % MES | Complément à la décantation |
| Ultrafiltration (UF) | — | > 99,9 % | Haute qualité requise (NF/OI) |

##### 25.2 Influence du pH sur les caractéristiques des boues

Les boues d'hydroxydes métalliques sont souvent amorphes et gélatineuses, avec une teneur en eau élevée (95–99 % d'eau pour les boues d'Al(OH)₃). Leur déshydratabilité s'améliore :
- En ajoutant des polymères cationiques (floculants)
- En ajustant le pH vers des valeurs moins amphotères (pH 7,5–8 pour Al)
- En vieillissant les boues (cristallisation progressive)

**Indice de Volume des Boues (IVB / SVI) — boues biologiques :**

\[ SVI [\text{mL/g}] = \frac{\text{Volume boues après 30 min décantation (mL/L)}}{\text{MLSS (g/L)}} \]

SVI < 100 mL/g : bonne décantabilité ; SVI > 200 mL/g : bulking filamenteux.

##### 25.3 Précipitation des sulfures — Comparaison avec les hydroxydes

La précipitation sous forme de sulfures (S²⁻, HS⁻) offre des Ks beaucoup plus faibles que les hydroxydes pour la plupart des métaux, permettant d'atteindre des teneurs résiduelles très basses même en présence de chélatants ([EPA — Sulfide Precipitation Summary](https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=30004EDD.TXT)) :

| Métal | pKs(OH)₂ | pKs(Sulfure) | Ratio de solubilité (Ks(OH)/Ks(S)) |
|-------|----------|-------------|-------------------------------------|
| Zn | 16,4 | 24,7 | ~10⁸ (sulfure ×10⁸ moins soluble) |
| Ni | 15,6 | 20,5 | ~10⁵ |
| Cu | 18,8 | ~30–35 | ~10¹² |
| Pb | 15,6 | ~28 | ~10¹² |
| Mn | 13,3 | > 14 | ~ comparable ou légèrement insoluble |

**Avantage des sulfures :** efficaces même en présence de chélatants (EDTA, NTA) et sur une large plage de pH (5–11).  
**Inconvénients :** H₂S toxique (manipulation dangereuse), excès de sulfure en sortie, odeur, sludge difficile à déshydrater.

Processus ISP (Insoluble Sulfide Precipitation) — ajout de slurry FeS :
\[ \text{FeS}(s) \rightleftharpoons \text{Fe}^{2+} + \text{S}^{2-} \quad K_{sp}(\text{FeS}) \approx 10^{-18} \]

Les métaux dont le pKs(sulfure) > 18 précipitent préférentiellement, laissant Fe²⁺ en solution (puis précipité comme Fe(OH)₂ à pH 8,5–9,5).

#### 26. SOURCES UTILISÉES

##### Organisations internationales

1. **WHO (OMS)** — *Guidelines for drinking-water quality: fourth edition incorporating the first and second addenda* (2022). URL : https://www.who.int/publications/i/item/9789240045064
2. **WHO (OMS)** — *Calcium and Magnesium in Drinking-water: Public Health Significance*. URL : https://iris.who.int/bitstream/handle/10665/340479/9789241563550_eng.pdf
3. **WHO (OMS)** — Drinking-water fact sheet. URL : https://www.who.int/news-room/fact-sheets/detail/drinking-water

##### Réglementation américaine (US EPA)

4. **US EPA** — *National Primary Drinking Water Regulations (NPDWR)*. URL : https://www.epa.gov/ground-water-and-drinking-water/national-primary-drinking-water-regulations
5. **US EPA** — *Secondary Drinking Water Standards: Guidance for Nuisance Chemicals*. URL : https://www.epa.gov/sdwa/secondary-drinking-water-standards-guidance-nuisance-chemicals
6. **US EPA** — *Guidance Manual for Compliance with the Filtration and Disinfection Requirements for Public Water Systems Using Surface Water Sources* (1991/2015). URL : https://www.epa.gov/sites/default/files/2015-10/documents/guidance_manual_for_compliance_with_the_filtration_and_disinfection_requirements.pdf
7. **US EPA** — *Ultraviolet Disinfection Guidance Manual for the Final Long Term 2 Enhanced Surface Water Treatment Rule* (EPA 815-R-06-007, November 2006). URL : https://www.epa.gov/system/files/documents/2022-10/ultraviolet-disinfection-guidance-manual-2006.pdf
8. **US EPA** — *Physical-Chemical Treatment Technology: Training Manual*. URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=91004IPZ.TXT
9. **US EPA** — *Technology Transfer Handbook: Management of Water Treatment Plant Residuals* (1996). URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=30004PI0.TXT
10. **US EPA** — *Wastewater Technology Fact Sheet — Screening and Grit Removal*. URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P1000S7N.TXT
11. **US EPA** — *Flow Equalization* (Technology Transfer). URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=2000QTKP.TXT
12. **US EPA** — *Membrane Filtration Guidance Manual*. URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=901T0100.TXT
13. **US EPA** — *Separation of Hazardous Organics by Low Pressure Reverse Osmosis*. URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=30003U42.TXT
14. **US EPA** — *Issue Paper on the Environmental Chemistry of Metals* (P10145XY). URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P10145XY.TXT
15. **US EPA** — *Control and Treatment Technology for the Metal Finishing Industry — Sulfide Precipitation* (EPA 625/8-80-003). URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=30004EDD.TXT
16. **US EPA** — *Activated Sludge Units* (P1005ITK). URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=P1005ITK.TXT
17. **US EPA** — *Nutrient Control Design Manual* (EPA/600/R-10/100, August 2010). URL : https://www.epa.gov/sites/default/files/2019-02/documents/nutrient-control-design-manual.pdf
18. **US EPA** — *Optimal Corrosion Control Treatment Evaluation Technical Recommendations* (2016). URL : https://www.epa.gov/sites/default/files/2016-03/documents/occtmarch2016.pdf
19. **US EPA** — *PFAS Removal in Drinking Water Treatment Systems — Treatment Models Training* (2020). URL : https://www.epa.gov/sites/default/files/2020-08/documents/epa_drinking_water_treatment_models_training_508_compliant_0.pdf
20. **US EPA** — *Control of Organic Substances in Water and Wastewater*. URL : https://nepis.epa.gov/Exe/ZyPURL.cgi?Dockey=20007S8Y.TXT
21. **US EPA** — *Potable Reuse Compendium: Chapter 6, Treatment Technologies* (2018). URL : https://www.epa.gov/sites/default/files/2018-01/documents/potablereusecompendium_1.pdf
22. **US EPA** — *Selection of Online Water Quality Monitoring Technologies for Water Security Initiatives* (2017). URL : https://www.epa.gov/sites/default/files/2017-10/documents/pwd_report_selection_of_owqm_technologies_station_design.pdf
23. **US EPA** — *Risk-Based Framework for Developing Microbial Treatment Targets for Water Reuse* (2025). URL : https://www.epa.gov/system/files/documents/2025-01/risk-basedframeworkfordevelopingmicrobialtreatmenttargetsforwaterreuse-1.pdf
24. **US EPA** — *Water Reuse and Recycling*. URL : https://www.epa.gov/waterreuse

##### Réglementation européenne

25. **Union européenne** — Directive (UE) 2020/2184 relative à la qualité des eaux destinées à la consommation humaine. URL : https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184
26. **Commission européenne** — *New EU rules limit PFAS in drinking water* (12 janvier 2026). URL : https://environment.ec.europa.eu/news/new-eu-rules-limit-pfas-drinking-water-2026-01-12_en

##### USGS (United States Geological Survey)

27. **USGS** — *Geochemistry of groundwater in six multiaquifer systems* (SIR 2016-5092). URL : https://pubs.usgs.gov/sir/2016/5092/sir20165092.pdf
28. **USGS** — *Potential corrosivity of untreated groundwater in Louisiana* (SIR 2024-5035). URL : https://pubs.usgs.gov/publication/sir20245035/full

##### Sources académiques et professionnelles

29. **University of Massachusetts (OWL)** — *Table of Solubility Product Constants (Ksp at 25°C)*. URL : https://owl.oit.umass.edu/departments/Chemistry/appendix/ksp.html
30. **University of Maryland / Applied Mechanical Technologies** — *Removing Heavy Metals From Wastewater* (Metal Precipitation Explained). URL : https://www.appliedmechtech.com/wp-content/uploads/2016/08/Metal-Precip-Explained-University-of-Maryland.pdf
31. **Chemistry LibreTexts** — *Formation Constants for Metal-Ligand Complexes* (Analytical Chemistry 2.1). URL : https://chem.libretexts.org/Bookshelves/Analytical_Chemistry/Analytical_Chemistry_2.1_(Harvey)/16:_Appendix/16.12:_Formation_Constants
32. **Beloit College** — *General Concepts of the Chemistry of Chelation* (Versene EDTA/DTPA/HEDTA). URL : https://chemistry.beloit.edu/classes/Chem220/SlideShow/pdf/113-01388-01-chelation-chemistry-general-concepts-of-the-chemistry-of-chelation.pdf
33. **Waterline Publication** — *Chelants in Water Treatment: An Overview* (Summer 2023). URL : https://www.waterlinepublication.org.uk/articles/chelants-in-water-treatment-an-overview/
34. **Water Specialists Environmental Technologies** — *Precipitation By pH*. URL : https://waterspecialists.biz/info-bulletins/precipitation-by-ph/
35. **Suez Degrémont Water Handbook** — *Precipitating Silica*. URL : https://www.suezwaterhandbook.com/Water-and-generalities/Fundamental-physical-chemical-engineering-processes-applicable-to-water-treatment/Chemical-precipitations/precipating-silica
36. **California Water Boards — Mendocino** — *Jar Testing Made Easy* (August 2020). URL : https://www.waterboards.ca.gov/drinking_water/programs/districts/docs/mendocino/jar_testing_made_easy_aug7_2020.pdf
37. **City of Longview, WA** — *Evaluation of Silica Removal Alternatives — Mint Farm Regional Water Treatment Plant* (2017). URL : https://www.mylongview.com/DocumentCenter/View/776/Silica-Removal-Alternatives-Evaluation-PDF
38. **Chem-Aqua** — *Technical Bulletin TB4-019: How to Calculate Softener Capacity*. URL : https://www.chemaqua.com/en-ca/wp-content/uploads/sites/4/2024/07/TB4-019.pdf
39. **YSI / Xylem** — *Implementation of Solids Retention Time Control in Wastewater Treatment* (2018). URL : https://www.ysi.com/ysi-blog/water-blogged-blog/2018/10/implementation-of-solids-retention-time-control-in-wastewater-treatment
40. **Iowa State University** — *Biological Nutrient Removal* (Daigger). URL : https://www.engineering.iastate.edu/~jea/w3-class/456/article/daigger-nutrients/daigger.html
41. **Sigmadaf Clarifiers** — *MBR System vs. MBBR Reactor: Comparison Table* (2025). URL : https://sigmadafclarifiers.com/en/sistema-mbr-vs-reactor-mbbr/
42. **Genesis Water Technologies** — *How to Remove Silica from Industrial Wastewater Efficiently* (2025). URL : https://genesiswatertech.com/blog-post/how-to-remove-silica-from-industrial-wastewater/
43. **ACS Publications** — *Arsenic Removal with Iron(II) and Iron(III) in Waters with High Silicate Concentrations* (2003). URL : https://pubs.acs.org/doi/10.1021/es0343205
44. **The MBR Site** — *Pretreatment: Screening and Degritting*. URL : https://www.thembrsite.com/pretreatment-screening-degritting

*Dossier de recherche compilé en mai 2026 à partir de sources publiques, autoritaires et vérifiables. Ce document est destiné à servir de base documentaire pour la rédaction d'un ouvrage technique sur le traitement des eaux potables, industrielles et de process.*

## Partie II — Nouvelles pollutions et technologies émergentes

**DOSSIER DE RECHERCHE TECHNIQUE**

**Traitement des Eaux — Nouvelles Pollutions & Technologies Émergentes**

*Polluants émergents : occurrence, réglementation, comportement dans les filières de traitement et technologies avancées d'élimination*

|             |                                                         |
|-------------|---------------------------------------------------------|
| **Version** | 1.0 — Mai 2026                                          |
| **Domaine** | Traitement eau potable, industrielle, eaux de process   |
| **Sources** | EPA, EEA, OCDE, CE, OMS, revues peer-reviewed 2022–2026 |

**Table des matières**

##### 1. Introduction et cadre réglementaire

##### 1.1 Définition et enjeux des polluants émergents

Le terme « polluants émergents » (contaminants émergents, CE) désigne des substances présentes dans les milieux aquatiques pour lesquelles la connaissance toxicologique et le cadre réglementaire restent incomplets ou en cours d'élaboration. Ils incluent toute molécule nouvellement détectée grâce aux progrès analytiques, mais aussi des substances dont l'impact sur la santé humaine ou l'environnement est reconnu tardivement. Ces composés se caractérisent par des concentrations souvent infra-microgramme par litre (gamme ng/L à µg/L), une polarité variable, une stabilité élevée, et une large distribution géographique. La communauté internationale — EPA, ECHA, OMS, OCDE — s'accorde pour souligner que les filières conventionnelles de traitement (coagulation-floculation, décantation, filtration sur sable, chloration) ne sont pas conçues pour les éliminer efficacement, en raison de leur faible masse molaire (\< 1 000 Da), de leur haute solubilité, et parfois de leur résistance aux processus oxydatifs classiques.([Frontiers in Microbiology](https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2024.1339469/full)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/)) ([OCDE](https://www.oecd.org/content/dam/oecd/en/publications/reports/2023/10/endocrine-disrupting-chemicals-in-freshwater_34f8dd43/5696d960-en.pdf))

##### 1.2 Principales familles réglementaires (UE, USA)

La Directive européenne sur les eaux destinées à la consommation humaine révisée (UE) 2020/2184 constitue le principal référentiel européen. Elle fixe pour la première fois des valeurs paramétriques pour les PFAS (somme de 20 PFAS : 0,1 µg/L ; PFAS totaux : 0,5 µg/L) et impose une liste de surveillance (watch list) dynamique actualisée par la Commission. En mars 2025, une 5e liste de surveillance a été publiée, intégrant douze nouveaux polluants dont des pesticides, des produits pharmaceutiques, un filtre solaire et un antioxydant de pneus.([Commission européenne / Directive (UE) 2020/2184 relative à la qualité d...](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184)) ([Commission européenne / Environment](https://environment.ec.europa.eu/news/new-substances-added-eu-surface-water-watchlist-2025-03-03_en))

Aux États-Unis, l'EPA a finalisé en avril 2024 ses premières MCL (Maximum Contaminant Levels) contraignantes pour l'eau potable : PFOA et PFOS à 4 ng/L (ppt) ; PFNA, PFHxS, PFBS et GenX (HFPO-DA) sous forme d'un indice de danger combiné (Hazard Index ≤ 1,0). Ces valeurs, parmi les plus strictes au monde, requièrent une refonte des filières de traitement pour des milliers de services d'eau publics.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf))

| **Famille de polluants**                                  | **Référentiel UE**                                                    | **Référentiel US/international**                                    | **Date d'application**                           |
|-----------------------------------------------------------|-----------------------------------------------------------------------|---------------------------------------------------------------------|--------------------------------------------------|
| **PFAS (PFOA, PFOS, PFNA, PFHxS…)**                       | DEP 2020/2184 : PFAS totaux 0,5 µg/L ; 20 PFAS individuels 0,1 µg/L   | EPA MCL : PFOA/PFOS 4 ng/L ; Hazard Index pour PFNA/PFHxS/PFBS/GenX | UE : 2026 ; EPA : entrée en vigueur 2029         |
| Micropolluants pharmaceutiques                            | WFD watch list (17/UE/2015/495) ; norme EQS en révision               | EPA – Candidates Contaminant List 5 (CCL5)                          | Watch list en révision permanente                |
| Pesticides & métabolites                                  | DEP 2020/2184 : 0,1 µg/L individuel ; 0,5 µg/L total                  | EPA SDWA Section 1412 : évaluation MCL en cours                     | Paramètres existants ; extension en cours        |
| Perturbateurs endocriniens (PE)                           | Règlement REACH, DEP Eaux de surface, EQS estrogènes (E2 : 0,04 ng/L) | EPA – CCL5, EDSP (Endocrine Disruptor Screening Program)            | Valeurs guides OMS ; EQS UE en révision          |
| Microplastiques / Nanoplastiques                          | DEP 2020/2184 : surveillance obligatoire (Décision délég. 2024/1441)  | Pas de MCL fédéral USA à ce jour ; EPA évalue les méthodes          | Surveillance dès 2026 (UE)                       |
| Résistance aux antimicrobiens (AMR/ARG)                   | Directive 91/271/CEE révisée ; surveillance pilote OMS-UE             | CDC/EPA – One Health Antimicrobial Resistance Action Plan           | Cadre réglementaire en construction              |
| Cyanotoxines                                              | Valeur guide OMS : microcystine-LR 1 µg/L eau potable                 | EPA Health Advisory : microcystines 1,6 µg/L (enfants)              | Valeurs guides OMS 2022                          |
| Solvants & produits de transformation (NDMA, 1,4-dioxane) | NDMA : valeur guide OMS 100 ng/L ; EQS en cours                       | EPA Health Advisory NDMA 10 ng/L ; 1,4-dioxane CCL5                 | Pas de MCL fédéral pour le 1,4-dioxane à ce jour |

Sources : Directive (UE) 2020/2184([Commission européenne / Directive (UE) 2020/2184 relative à la qualité d...](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184))

EPA PFAS Technology and Cost Assessment 2024([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf))

Commission européenne – Watch List 2025([Commission européenne / Environment](https://environment.ec.europa.eu/news/new-substances-added-eu-surface-water-watchlist-2025-03-03_en))

##### 2. Familles de polluants émergents : occurrence et propriétés clés

##### 2.1 PFAS — Substances per- et polyfluoroalkylées

Les PFAS constituent une famille de plus de 10 000 substances identifiées à ce jour, caractérisées par des liaisons C–F extrêmement stables (énergie de liaison ≈ 544 kJ/mol). Leur omniprésence environnementale est documentée sur tous les continents. Des concentrations atteignant 10 µg/L ont été mesurées aux États-Unis à proximité de sites militaires ou industriels utilisant des mousses anti-incendie (AFFF). En Europe, des niveaux supérieurs à 1 µg/L ont été rapportés en Espagne, Belgique et Pays-Bas.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12339656/)) ([Agence européenne pour l'environnement (EEA)](https://www.eea.europa.eu/en/european-zero-pollution-dashboards/indicators/treatment-of-drinking-water-to-remove-pfas-signal))

La dichotomie chaîne longue / chaîne courte est déterminante pour le traitement : les PFAS à longue chaîne (≥ C8 pour les acides carboxyliques, ≥ C6 pour les acides sulfoniques) sont plus hydrophobes et s'adsorbent mieux sur le charbon actif ; les composés à courte chaîne (PFBA, PFBS, GenX/HFPO-DA) sont plus hydrophiles, plus mobiles dans les eaux souterraines, et résistants à l'adsorption sur GAC standard et aux résines conventionnelles.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf)) ([ScienceDirect](https://www.maxapress.com/article/doi/10.48130/een-0026-0002))

##### 2.2 Micropolluants pharmaceutiques et perturbateurs endocriniens

On estime à 100 000 tonnes/an la consommation mondiale de substances pharmaceutiques actives (PhAC). Leur présence dans les eaux de surface et les eaux souterraines est documentée à des concentrations allant de quelques ng/L à plusieurs µg/L. Les principales familles incluent : les antibiotiques (ciprofloxacine, tétracycline, triméthoprime), les AINS (ibuprofène, diclofénac, paracétamol), les hormones stéroïdiennes (estrone E1, 17β-estradiol E2, éthinylestradiol EE2), les antiépileptiques (carbamazépine) et les bêtabloquants (métoprolol). La carbamazépine est souvent utilisée comme molécule traceur de contamination anthropique car elle est très persistante dans l'environnement et peu biodégradable.([Frontiers in Microbiology](https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2024.1339469/full))

Les perturbateurs endocriniens (PE) constituent une sous-catégorie préoccupante en raison de leurs effets biologiques à des concentrations extrêmement faibles (effet non-monotone). L'OCDE documente leur présence généralisée dans les eaux douces mondiales, avec des préoccupations particulières pour les œstrogènes naturels et synthétiques dont les EQS européennes proposées sont de l'ordre du ng/L (E2 : 0,04 ng/L).([OCDE](https://www.oecd.org/content/dam/oecd/en/publications/reports/2023/10/endocrine-disrupting-chemicals-in-freshwater_34f8dd43/5696d960-en.pdf))

##### 2.3 Pesticides et métabolites

Une étude française récente (2025) sur 84 substances a détecté au moins un composé au-dessus de la LQ dans 80 % des eaux souterraines et 83 % des eaux de surface. Les herbicides et leurs produits de transformation (TPs) représentent 77 % des détections. Les métabolites prédominent souvent sur les substances actives : le chlorothalonil-R471811 (métabolite de fongicide interdit depuis 2020) a été quantifié dans 57 % des échantillons d'eau potable positive, avec des concentrations maximales atteignant 2 µg/L. La concentration au 90e percentile pour les substances actives bannies et leurs TPs dépasse 1 µg/L dans les eaux souterraines vulnérables, soit dix fois la valeur paramétrique.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC11850415/))

Les traitements conventionnels (coagulation, chloration) sont peu efficaces sur les TPs polaires. Le GAC, la NF/OI ou l'ozonation sont nécessaires pour réduire significativement ces composés, en particulier pour les TPs dont les propriétés physicochimiques (log Kow faible, haute solubilité) contrarient l'adsorption.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC11850415/)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/))

##### 2.4 Microplastiques et nanoplastiques

Les microplastiques (MP, 1 µm – 5 mm) et nanoplastiques (NP, \< 1 µm) sont omniprésents dans les eaux de surface (Europe : 1–100 MP/m³) et détectés dans l'eau du robinet à des concentrations de 3,6 MP/L en UE et 6,2 MP/L aux États-Unis. Les eaux en bouteille peuvent contenir jusqu'à 240 000 MP/L, dont 90 % mesurent ≤ 20 µm. La Directive (UE) 2020/2184 impose une surveillance obligatoire dès 2026, encadrée par la Décision déléguée 2024/1441 qui fixe la méthodologie de mesure.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12194651/)) ([Commission européenne / Directive (UE) 2020/2184 relative à la qualité d...](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184))

Les nanoplastiques présentent une problématique spécifique car ils peuvent traverser les membranes biologiques et pénétrer dans les tissus. L'OMS estime les données insuffisantes pour conclure sur la toxicité humaine aux concentrations environnementales actuelles, mais signale des effets observés in vitro et chez des modèles animaux à des concentrations plusieurs ordres de magnitude supérieures aux niveaux environnementaux. La méthode analytique reste le principal verrou (absence de méthode normalisée infra-1 µm).([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12194651/))

##### 2.5 Résistance aux antimicrobiens — gènes ARG et bactéries ARB

La résistance aux antimicrobiens (AMR) dans les eaux constitue un enjeu de santé mondiale. Les eaux usées urbaines et hospitalières concentrent des gènes de résistance (ARG) et des bactéries résistantes (ARB). Des études récentes montrent que les filières biologiques conventionnelles éliminent en moyenne 88,4 % des ARG totaux (plage 63–94 %), mais seulement 80,5 % des ARG de rang I (les plus cliniquement préoccupants). La désinfection UV aux doses standard (20 mJ/cm²) est insuffisante ; une dose supérieure à 200 mJ/cm² est nécessaire pour une élimination significative. La chloration à plus de 15 mg/L est efficace mais génère des sous-produits organochlorés.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12735332/))

##### 2.6 Cyanotoxines

Les proliférations de cyanobactéries (blooms) liées à l'eutrophisation et au réchauffement climatique génèrent des cyanotoxines (microcystines, cylindrospermopsine, anatoxine-a, saxitoxine, nodularine) potentiellement mortelles. La microcystine-LR, la plus étudiée, fait l'objet d'une valeur guide OMS de 1 µg/L pour l'eau potable. L'ozonation détruit efficacement les toxines extracellulaires (taux de réaction très élevé), mais l'élimination des cellules intactes doit précéder pour éviter la libération de toxines intracellulaires. Le charbon actif (GAC et PAC) est efficace en post-filtration pour les toxines résiduelles.([ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0048969724002122)) ([US EPA](https://www.epa.gov/ground-water-and-drinking-water/summary-cyanotoxins-treatment-drinking-water))

**Complément de conception** : pour les cyanotoxines, la filière recommandée associe une clarification amont évitant la lyse des cellules, une ozonation correctement dimensionnée pour viser une élimination probablement supérieure à 90 % des microcystines extracellulaires, puis une barrière de sécurité sur charbon actif en grains ou charbon actif biologique. Cette séquence évite de considérer l’ozone comme une barrière unique : la charge en matière organique, la présence de bromures, la turbidité et la fraction intracellulaire des toxines doivent être vérifiées avant toute généralisation.

##### 2.7 Solvants et produits de transformation

La N-nitrosodiméthylamine (NDMA) et le 1,4-dioxane sont deux contaminants traces organiques de préoccupation croissante. Le NDMA peut se former en traitant des eaux contenant des précurseurs aminés par ozonation ou chloramination (valeur guide OMS : 100 ng/L). Le 1,4-dioxane, co-solvant industriel et stabilisant du 1,1,1-trichloroéthane, est très résistant à la biodégradation et à l'adsorption sur charbon actif ; les procédés AOP (UV/H₂O₂, ozone) sont les seules technologies efficaces à ce stade.([ACS EST](https://pubs.acs.org/doi/10.1021/acs.est.3c00538)) ([US EPA](https://www.epa.gov/system/files/documents/2024-08/ppcp-technology-brief.pdf))

##### 2.8 Composés traces organiques (CTO) — synthèse

L'expression « composés traces organiques » (CTO) ou « trace organic compounds » (TrOC) désigne l'ensemble des micropolluants anthropiques organiques présents à des concentrations traces. Leur comportement dans les filières est fortement conditionné par la polarité (log Kow), la charge ionique au pH de traitement, la taille moléculaire et la biodégradabilité. Cette hétérogénéité est au cœur de la problématique d'élimination : un seul procédé ne suffit pas à traiter l'ensemble du spectre.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/))

##### 3. Limites des traitements physico-chimiques classiques face aux polluants émergents

##### 3.1 Coagulation-floculation-décantation

La coagulation-décantation est la première barrière dans la plupart des filières eau potable, mais son efficacité envers les polluants émergents est structurellement limitée. Des données issues de plusieurs filières montrent des taux d'élimination de seulement 2–30 % pour PFOA et PFOS, de 11 % en moyenne pour les antibiotiques (avec une variabilité \> 26 %), et inférieurs à 25 % pour la carbamazépine. Pour les microplastiques, des taux de 50–85 % sont rapportés, mais ces valeurs dépendent fortement de la taille des particules : les fragments \< 10 µm, dont les nanoplastiques, passent largement au travers des procédés conventionnels.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/))

Les mécanismes explicatifs sont multiples. Les composés fortement polaires et hydrophiles (log Kow \< 2) ont une faible affinité pour les flocs d'aluminium ou de fer. Les PFAS à courte chaîne présentent une trop faible tension de surface pour être éliminés par co-précipitation ou flotation. La formation de complexes solubles entre les tetracyclines et les ions Al³⁺ crée des entités chargées positivement qui restent en solution. Enfin, les colloïdes porteurs de micropolluants ou de nanoplastiques peuvent franchir les étapes de séparation si leur stabilisation électrostatique n'est pas déstabilisée efficacement.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/))

##### 3.2 Filtration sur sable et filtration lente biologique

La filtration rapide sur sable offre des abattements variables : \< 25 % pour la carbamazépine, 25–53 % pour le triclosan à pleine échelle. La filtration lente biologique (BSF/SSF) est plus efficace pour l'ibuprofène et le diclofénac (\> 90 %), mais cette performance dépend de la biodégradabilité des composés et des conditions opératoires (température, HRT). Les PFAS et la majorité des CTO résistants à la biodégradation ne sont pas éliminés par ces procédés.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/))

##### 3.3 Chloration et désinfection classique

La chloration conventionnelle n'élimine pas les micropolluants chimiques. Pire, elle peut générer des sous-produits de désinfection (SPD) problématiques : trihalométhanes (THM), acides haloacétiques, et pour certains précurseurs, du NDMA. La chloration de certains TPs de pesticides contenant des fonctions aminées peut conduire à la formation de nouveaux composés organochlorés, augmentant la charge toxique de l'eau traitée. La chloration est inefficace pour les PFAS (liaisons C–F inattaquables à pH neutre) et les hormones persistantes.([ACS EST](https://pubs.acs.org/doi/10.1021/acs.est.3c00538)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC11850415/))

##### 3.4 Pourquoi les filières classiques seules sont insuffisantes

| **Famille de polluant**                            | **Coagulation / décantation**              | **Filtration sable / biofiltration**            | **Chloration**                                             |
|----------------------------------------------------|--------------------------------------------|-------------------------------------------------|------------------------------------------------------------|
| **PFAS longue chaîne (PFOA, PFOS)**                | 2–30 % (faible affinité hydrophobe)        | \< 10 %                                         | Nul (liaisons C–F inattaquables)                           |
| **PFAS courte chaîne (PFBS, PFBA, GenX)**          | \< 5 %                                     | \< 5 %                                          | Nul                                                        |
| **Pharmaceutiques polaires (carbamazépine, DEET)** | \< 10 %                                    | \< 25 %                                         | Variable ; risque de SPD                                   |
| **Hormones (EE2, E2)**                             | 10–40 %                                    | 50–80 % (biodégradation partielle)              | Dégradation partielle mais génère des sous-produits        |
| **Pesticides polaires / TPs**                      | \< 20 %                                    | Faible (dépend biodégradabilité)                | Risque de formation de nouveaux TPs                        |
| **Microplastiques (\> 100 µm)**                    | 60–85 %                                    | 70–80 % supplémentaire avec filtration complète | Aucune action sur la matrice plastique                     |
| **Nanoplastiques (\< 1 µm)**                       | \< 50 % ; colloïdes stables                | Faible                                          | Aucune action                                              |
| **ARG / ARB**                                      | Réduction bactéries \> 90 % ; ARG persiste | Élimination partielle (biofiltre)               | Efficace sur bactéries ; sélection de résistances possible |
| **Cyanotoxines (extracellulaires)**                | Faible (\< 30 %)                           | Variable                                        | Efficace sur microcystines mais génère des SPD             |
| **NDMA / 1,4-dioxane**                             | Nul                                        | Nul                                             | NDMA peut être formé par chloramination                    |

Sources : ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC11850415/)) ([ACS EST](https://pubs.acs.org/doi/10.1021/acs.est.3c00538))

##### 4. Technologies d'adsorption

##### 4.1 Charbon actif en grains (GAC)

Le GAC est la technologie d'adsorption la plus déployée à grande échelle pour les micropolluants organiques. Le rapport EPA 2024 documente des efficacités maximales de 99,5 % pour PFOA et PFOS, 97–99 % pour PFHxS et PFOS à pleine échelle. Le paramètre dimensionnant est le TIVC (Temps de Contact en Lit Vide, EBCT) recommandé à 20 minutes (plage documentée : 7,6–26 min). La configuration standard est deux cuves en série (tête/queue). Le coût d'investissement varie de 2 M USD (1 MGD, 3 785 m³/j) à 10 M USD (10 MGD, 37 850 m³/j) en 2022, avec un coût d'exploitation de 60 000 à 450 000 USD/an selon la taille.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf))

Limites importantes : (1) Les PFAS à courte chaîne (PFBA, PFBS, HFPO-DA) percent le lit 2 à 4 fois plus rapidement que PFOA/PFOS, conduisant au phénomène de « chromatographic peaking » (concentration en sortie dépassant l'entrée quand les PFAS lourds déplacent les légers). (2) La matière organique naturelle (NOM/COD) compète pour les sites d'adsorption, réduisant l'efficacité de jusqu'à 60 % sur certains composés. (3) La réactivation thermique n'est pas totalement caractérisée pour tous les PFAS : certains composés organofluorés peuvent persister ou produire des dérivés dans les effluents gazeux si la température est insuffisante.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf)) ([ScienceDirect](https://www.maxapress.com/article/doi/10.48130/een-0026-0002))

##### 4.2 Charbon actif en poudre (PAC)

Le PAC est injecté directement dans la filière en amont du procédé de séparation (coagulation ou filtration membranaire). Il permet une réponse flexible aux pollutions épisodiques (pics de pesticides, cyanotoxines, goût-odeur). Des taux d'élimination \> 90 % ont été rapportés pour divers produits pharmaceutiques à des doses de 5–20 mg/L. Son principal inconvénient est l'impossibilité de régénération : le PAC chargé part avec les boues, générant un résidu à traiter. Pour les PFAS, les résultats sont plus variables en raison de la compétition avec la NOM.([US EPA](https://www.epa.gov/system/files/documents/2024-08/ppcp-technology-brief.pdf))

##### 4.3 Résines échangeuses d'ions sélectives PFAS (IX/SIX)

Les résines échangeuses d'ions (IX), notamment les résines anioniques fortement basiques (SBA), atteignent des taux d'élimination de \> 99 % pour PFOA, PFOS, PFHxS et PFBS. Contrairement au GAC, la performance des résines est moins sensible à la longueur de chaîne et davantage à la fonctionnalité chimique (groupe tête). L'EBCT recommandé est de 3–6 min. Les résines PFAS-sélectives (SIX), à base de groupes fonctionnels de type ammonium quaternaire avec matrices polystyrène ou acrylique, présentent une spécificité accrue pour les PFAS à courte chaîne par rapport aux résines conventionnelles.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf)) ([ITRC](https://pfas-1.itrcweb.org/12-treatment-technologies/))

Limitation majeure : la régénération conventionnelle est inefficace pour les PFAS. Les résines sont donc utilisées en mode « single-use » (usage unique) puis incinérées (tipping fee : 2,2–3,3 USD/kg). Des résines régénérables existent (régénération au méthanol-brine), produisant un concentré PFAS à gérer. Le coût capital est de 1,5–7 M USD pour 1–10 MGD, avec O&M de 50 000–350 000 USD/an.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12260480/))

##### 4.4 Adsorbants sélectifs polymériques pour PFAS à courte chaîne

Face aux limites du GAC pour les PFAS à courte chaîne, des adsorbants polymériques spécifiquement conçus émergent (cyclodextrines, polymères à empreinte moléculaire MIP, hydrogels, polymères électroactifs). Ces matériaux intègrent plusieurs modes d'interaction complémentaires (électrostatique, hydrophobe, fluorophile, liaisons hydrogène) permettant d'atteindre des rendements \> 90 % même pour les PFAS à courte chaîne en matrice réelle complexe. Leur résistance au déplacement par la NOM et les ions compétiteurs est nettement supérieure à celle du GAC. Ces technologies se situent en TRL 4–6 (laboratoire–pilote).([ScienceDirect](https://www.maxapress.com/article/doi/10.48130/een-0026-0002))

##### 4.5 Biocharbon (biochar)

Le biochar, produit de pyrolyse de la biomasse, constitue un adsorbant à faible coût avec de bonnes capacités pour les métaux lourds, les colorants, les phénols, les composés aromatiques (HAP) et les microplastiques (\> 80 % de réduction pour les nanoplastiques de polystyrène ; efficacité de 99,96 %). Pour les produits pharmaceutiques, des capacités remarquables sont documentées (tétracycline : 1 478 mg/g). Ses performances pour les PFAS restent inférieures au GAC. Le biochar est régénérable et constitue un matériau circulaire (valorisation de déchets agricoles ou de boues). Son déploiement à grande échelle reste limité à quelques pilotes (TRL 5–6).([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12097034/))

##### 5. Procédés membranaires

##### 5.1 Nanofiltration (NF) et osmose inverse (OI)

La nanofiltration et l'osmose inverse constituent des barrières physiques très efficaces pour l'élimination des micropolluants par exclusion de taille, répulsion électrostatique et adsorption sur la membrane. Pour les PFAS, les données EPA 2024 montrent des abattements maximaux de 99,9 % pour PFOA et PFOS par NF et OI, et de 98–99 % pour PFBS (4 carbones), avec des performances légèrement inférieures pour les PFAS à très courte chaîne (PFO2HxA : 80–98 % selon la membrane). Les composés pharmaceutiques et les hormones sont éliminés à \> 90 % par OI et à 70–99 % par NF, en fonction de leur taille et charge.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC8617557/)) ([ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0043135422010764))

Paramètres critiques : flux de 6–44 L/(m².h) pour l'OI à pleine échelle (environ 12 L/(m².h) typique), taux de récupération 78–92 %. La production de concentrat (8–15 % du volume entrant) concentrant les polluants d'un facteur 6–12 est le principal défi opérationnel. Les membranes NF/OI nécessitent un prétraitement (sédiments, antiscalant, ajustement de pH). Le perméat est souvent agressif (corrosif) et requiert une reminéralisation.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf))

##### 5.2 Bioréacteurs à membranes (MBR)

Le MBR couple un bioréacteur biologique (aérobie ou anaérobie) avec une membrane de micro- ou ultrafiltration. Il produit un effluent de haute qualité (MES \< 1 mg/L, turbidité \< 0,2 NTU), supérieur à la filière biologiques classique (CAS). Pour les CTO, le MBR aérobie est plus performant que le MBR anaérobie. Les hormones (E2, EE2) bénéficient d'un SRT (Solid Retention Time) élevé qui favorise la nitrification et la co-métabolisation. Des systèmes couplés MBR+NF et MBR+OI montrent des abattements remarquables : MBR+NF élimine 13 composés sur 27 sous le seuil de détection ; MBR+OI en élimine 20 sur 27.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC9965322/)) ([US EPA](https://www.epa.gov/system/files/documents/2024-08/ppcp-technology-brief.pdf))

Coûts et limites : le MBR consomme plus d'énergie que le CAS (aération anti-colmatage intensive). Le colmatage membranaire reste le principal défi opérationnel, lié aux substances polymériques extracellulaires (EPS) et aux produits microbiens solubles (SMP). Le coût est plus élevé que les filières conventionnelles, mais plus bas que CAS + traitement tertiaire équivalent. TRL 8–9 pour le traitement des eaux urbaines.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC9965322/))

##### 5.3 Membranes céramiques

Les membranes céramiques (alumine α/γ, oxyde de titane, carbure de silicium SiC) offrent des avantages significatifs en milieu industriel agressif : résistance chimique totale aux acides, bases et oxydants forts, durée de vie de 10–20 ans contre 5–7 ans pour les membranes polymériques, et compatibilité avec une désinfection à l'hypochlorite à haute concentration. Elles sont utilisées en MF et UF pour le prétraitement des eaux industrielles, la clarification post-ozone, et le traitement d'effluents à forte charge. Leur coût d'investissement reste significativement plus élevé que les membranes polymériques (facteur 3–5), ce qui limite leur déploiement à des applications à haute valeur ou contraintes chimiques sévères. TRL 7–9 pour applications industrielles.

##### 6. Procédés d'oxydation avancée (AOP)

##### 6.1 Ozonation

L'ozone est l'un des oxidants les plus réactifs en traitement de l'eau (potentiel d'oxydoréduction : 2,07 V). À une dose de 1–9 mg/L avec un temps de contact de 5–15 minutes, il détruit 90–100 % des hormones stéroïdiennes, des antibiotiques riches en cycles aromatiques (anilines, phénols), et des cyanotoxines extracellulaires. Il est moins efficace pour les composés non activés comme le 1,4-dioxane, la carbamazépine et l'ibuprofène.([US EPA](https://www.epa.gov/system/files/documents/2024-08/ppcp-technology-brief.pdf)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC11079112/))

Risque majeur : la formation de bromate (BrO₃⁻) en présence de bromure (Br⁻). Le bromate est un carcinogène probable avec un standard eau potable de 10 µg/L (EPA, OMS). La voie directe O₃/Br⁻ (k = 160 M⁻¹s⁻¹) et la voie radicalaire •OH/Br⁻ (k = 1,1 × 10⁹ M⁻¹s⁻¹) contribuent simultanément à sa formation. Les stratégies de contrôle incluent la réduction du pH, l'ajout de peroxyde d'hydrogène (peroxone), et l'ammoniation. La formation de NDMA est également documentée lors de l'ozonation d'eaux contenant des précurseurs aminés.([ACS EST](https://pubs.acs.org/doi/10.1021/acs.est.3c00538))

##### 6.2 UV/H₂O₂

Le couplage UV/H₂O₂ génère des radicaux hydroxyles (•OH, potentiel redox 2,8 V) par photolyse du peroxyde. C'est la technologie AOP la plus déployée à grande échelle en eau potable, notamment contre le NDMA (abattement \> 4 log à 700 mJ/cm²), les pesticides et certains composés pharmaceutiques. L'efficacité dépend de la transmittance UV de l'eau (COD, turbidité) : une NOM élevée capte les photons et les radicaux •OH (scavenging), réduisant dramatiquement le rendement. La dose typique H₂O₂ est de 5–15 mg/L avec un peroxyde résiduel à contrôler. Le rendement énergétique (EEO en kWh/m³ par ordre de grandeur) est de 0,01–0,1 kWh/m³ pour les composés réactifs et de 1–10 kWh/m³ pour les composés récalcitrants. L'UV/H₂O₂ est inefficace contre les PFAS (les liaisons C–F ne réagissent pas avec •OH).([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC11079112/)) ([US EPA](https://www.epa.gov/system/files/documents/2024-08/ppcp-technology-brief.pdf))

##### 6.3 Combinaison Ozone-BAC (O₃ + Charbon Actif Biologique)

La séquence ozone + filtre à charbon actif biologique (BAC) est un procédé barrière très performant et déployé à grande échelle dans de nombreuses filières potabilisation (TRL 9). L'ozone prébiotique transforme les micropolluants récalcitrants en sous-produits plus biodégradables, que le biofilm du BAC (bactéries hétérotrophes et nitrifiantes) minéralise ensuite. Ce couplage améliore les performances d'élimination des CTO, des hormones, de certains pesticides et de la NOM. La bioreégénération du charbon prolonge la durée de vie du lit, réduisant les coûts de régénération. Limite : n'est pas efficace pour les PFAS (pas d'attaque par •OH ni par la biomasse).([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0043135424015094)) ([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0301479723022223))

##### 6.4 Photocatalyse (TiO₂ UV)

La photocatalyse hétérogène sur TiO₂ génère simultanément des radicaux oxydants (•OH, O₂•⁻, trous h⁺) sous irradiation UV. Elle est efficace pour une large gamme de micropolluants organiques dont les pharmaceutiques et les colorants. Des modificiations du TiO₂ (dopage N, C, métaux nobles) permettent d'étendre l'absorption au domaine visible. Les verrous pour le déploiement industriel restent la faible efficacité quantique à l'échelle (problèmes de transfert de lumière en réacteur volumique), la séparation du catalyseur en suspension, et la formation possible de sous-produits intermédiaires. TRL 4–6 pour l'eau potable.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC11079112/))

##### 6.5 Électro-oxydation (EO)

L'électro-oxydation anodique génère des radicaux •OH directement à la surface de l'anode, sans ajout de réactifs chimiques. Les anodes en diamant dopé au bore (BDD) sont les plus performantes : elles atteignent des potentiels d'évolution de l'oxygène élevés (2,3 V vs SHE) permettant une oxydation complète des polluants organiques. Pour les PFAS, des abattements de 85–99,5 % pour PFOA/PFOS sur BDD et Magnéli Ti₄O₇ sont documentés. L'EO traite une large gamme de matrices (forte teneur en TDS, COV) et opère à température et pression ambiantes.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC10222772/))

Le principal enjeu énergétique est un EEO élevé pour les composés récalcitrants. L'énergie typique est de 132 kWh/m³ pour l'EO seule versus 2–6 kWh/m³ pour les procédés plasma. La génération in situ d'oxidants indirects (chlore actif, persulfate) peut améliorer l'efficacité mais génère des sous-produits organohalogénés si la matrice contient des halogénures. Les systèmes EO sont particulièrement adaptés au traitement des concentrats PFAS issus des filières IX/NF/OI (volumes faibles, concentration élevée).([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC10222772/)) ([Enviro Wiki (ITRC)](https://www.enviro.wiki/index.php?title=PFAS_Treatment_by_Electrical_Discharge_Plasma))

##### 7. Technologies émergentes de traitement

##### 7.1 Plasma non thermique (Cold Plasma)

Le plasma par décharge électrique génère simultanément des UV, des radicaux réactifs (•OH, •O, H•, HO₂•, O₂•⁻, électrons solvatés e⁻aq) et des ondes de choc. Pour les PFAS, des concentrations de PFOA/PFOS ont été réduites sous 70 ng/L (\< 70 ppt) en moins d'une minute de traitement. Les PFAS à longue chaîne (≥ C5–C8) atteignent des réductions de \> 99,7 % en passage unique. Les électrons solvatés, espèces fortement réductrices, sont identifiés comme les agents clés pour la rupture des liaisons C–F. L'énergie consommée (≈ 2–6 kWh/m³) est nettement inférieure aux alternatives électrochimiques (EO : 132 kWh/m³) ou photochimiques-sonolytiques (\> 5 000 kWh/m³).([Enviro Wiki (ITRC)](https://www.enviro.wiki/index.php?title=PFAS_Treatment_by_Electrical_Discharge_Plasma))

Coût estimé : environ 7,30 USD/m³ (1 930 L/m³). Des systèmes mobiles de pilotage sont disponibles. Le plasma traite également les solvants chlorés, les pesticides et les pathogènes. Principale limite : la performance sur les PFAS à courte chaîne est moindre du fait de leur plus faible potentiel d'adsorption à l'interface air/eau. Des surfactants cationiques (CTAB) permettent d'améliorer le transfert. TRL 4–6, approche démo industrielle en cours.([Enviro Wiki (ITRC)](https://www.enviro.wiki/index.php?title=PFAS_Treatment_by_Electrical_Discharge_Plasma))

##### 7.2 Sonolyse (ultrason)

La sonolyse par cavitation acoustique (fréquences 20–1 700 kHz) crée localement des bulles qui implosent, générant des conditions de température (\> 4 000 K) et de pression (\> 500 bar) comparables à une micro-incinération. Les radicaux •OH et H• produits dégradent efficacement les composés hydrophobes qui s'accumulent à l'interface liquide-gaz de la bulle. Pour les PFAS, une dégradation de 99 % de PFOA est documentée en combinaison avec le persulfate, avec minéralisation en F⁻, SO₄²⁻ et CO₂. Le coût énergétique est très élevé : un système pilote à réacteur acoustique de 12 kW nécessite plus de 19 USD/m³. La sonolyse seule reste au stade laboratoire-pilote (TRL 3–5) ; les combinaisons US+AOP (UV, ozone, catalyse) améliorent l'efficacité.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC8387924/)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12339656/))

##### 7.3 Procédés biologiques avancés

Au-delà du MBR classique, plusieurs approches biologiques avancées montrent un potentiel d'élimination des micropolluants. Les réacteurs à lit fluidisé à biofilm (MBBR) en post-traitement d'une ozonation permettent une minéralisation des sous-produits d'oxydation. Les zones humides construites (CW) et les solutions fondées sur la nature (NBS) sont efficaces pour les hormones et certains pesticides biodégradables à faible débit, mais leur empreinte au sol est rédhibitoire à grande échelle. Des souches microbiennes spécialisées (PFAS-degraders, oxydateurs de 1,4-dioxane comme Pseudonocardia dioxanivorans) sont en cours de développement, mais leur intégration dans des systèmes industriels reste au stade TRL 2–4.([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0043135424015094))

##### 7.4 Procédés thermiques et d'incinération

L'incinération à haute température (\> 1 100 °C) est la technologie de destruction des PFAS la plus mature (TRL 9) et la seule actuellement autorisée à grande échelle pour la destruction définitive. Des rendements de destruction \> 99,9999 % sont documentés pour PFOA, PFOS, PFHxS et HFPO-DA. Elle génère cependant des sous-produits d'incinération incomplète (PICs) — fluorure d'hydrogène (HF), CF₄, C₂F₆ — si les conditions ne sont pas rigoureusement maintenues (T \> 1 100 °C, temps de résidence \> 2 s). Les coûts sont de 1 300–1 889 USD/tonne pour les déchets liquides halogenés, et 3,57 USD/lb pour les médias GAC y compris le remplacement.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-interim-guidance-on-pfas-destruction-and-disposal.pdf))

##### 8. Destruction avancée des PFAS

##### 8.1 Oxydation hydrothermale en eau supercritique (SCWO)

La SCWO opère au-delà du point critique de l'eau (374 °C, 22,1 MPa), où les propriétés solvantes et oxydantes de l'eau sont transformées. Le réacteur PFAS Annihilator™ (Battelle) démontre une réduction de 5 log (99,999 %) de tous les PFAS mesurés pour des concentrations d'entrée jusqu'à 50 ppm, avec une température optimale ≥ 600 °C. Les PFCAs requièrent ≥ 450 °C et les PFSAs ≥ 575 °C. L'analyse RMN ¹⁹F confirme la disparition complète des pics organofluorés et l'augmentation du fluorure inorganique. L'énergie de destruction SCWO est remarquablement basse pour le média dépensé : 0,04 kWh/kg, soit 70× moins énergivore que la réactivation thermique du GAC (1,8–3,3 kWh/kg). TRL 7.([ACS EST Water](https://pubs.acs.org/doi/10.1021/acsestwater.2c00548)) ([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-interim-guidance-on-pfas-destruction-and-disposal.pdf))

##### 8.2 Traitement alcalin hydrothermal (HALT)

Le procédé HALT (Hydrothermal Alkaline Treatment) soumet les PFAS à 350 °C en présence de NaOH concentré (5 M) pendant 90 minutes. Des réactions de substitution nucléophile (OH⁻ remplace F⁻) conduisent à une désfluoration quasi-complète de 148 PFAS identifiés (aniioniques, cationiques, zwitterioniques). Les PFCAs et les composés polyfluorés sont rapidement dégradés ; les PFSAs à courte chaîne (C3–C5) sont les plus récalcitrants. Les performances en eau souterraine sont comparables aux eaux de laboratoire ; les matrices solides (sol) sont plus lentes à traiter. TRL 4–5.([ACS ES&T](https://pubs.acs.org/doi/abs/10.1021/acs.est.2c00654))

##### 8.3 Destruction mécanochimique

Le broyage planétaire (ball milling) en présence d'agents co-broyeurs (quartz, puis phosphates de potassium) permet une destruction des PFAS à température ambiante. Avec du sable de quartz seul, des efficacités de destruction (DE) de 99,99 % pour ΣPFAS, 100 % pour PFOS et PFHxS sont atteintes après 1 440 min (24 h) à 425 rpm. La réduction du fluorure organique extractible (EOF) atteint 97,8 %. Une avancée récente de 2025 (Nature) démontre que K₃PO₄ anhydre permet une défluoration quasi-quantitative (84 % F⁻ + 15 % PO₃F²⁻) et la réutilisation du réactif. Cette approche, solvent-free à pression et température ambiantes, présente un potentiel de scalabilité industrielle (TRL 3–5).([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC10462926/)) ([Nature](https://www.nature.com/articles/s41586-025-08698-5))

##### 8.4 Oxydation électrochimique des concentrats (ECO)

L'électro-oxydation sur anodes BDD ou Ti₄O₇ est particulièrement adaptée au traitement des concentrats PFAS issus des filières IX, GAC (régénération solvant) ou OI. Elle opère à température et pression ambiantes sans ajout de réactifs, élimine 85–99,5 % des PFAS avec minéralisation en F⁻ et CO₂. Le couplage Nb/BDD en post-traitement d'OI a été démontré à l'échelle pilote. L'énergie typique est de 132 kWh/m³ de concentrat, mais les concentrats représentent seulement 8–15 % du volume initial, ce qui ramène le coût énergétique global à un niveau plus acceptable.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC10222772/)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12339656/))

##### 9. Gestion des concentrats, saumures et médias usés

##### 9.1 Problématique des concentrats membranaires

Les filières membranaires (NF, OI) produisent un concentrat enrichi en tous les composés rejetés : PFAS (facteur de concentration 6–12×), pharmaceutiques, pesticides, sels. Ce concentrat représente 8–15 % du débit entrant. Sa gestion constitue le principal obstacle réglementaire et économique au déploiement des membranes pour les PFAS. Les options de rejet (rejet en mer, injection souterraine, réseau d'assainissement) sont très contraintes. La concentration supplémentaire par évaporation forcée est coûteuse.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12260480/))

##### 9.2 Gestion des médias usés (GAC, résines IX)

Pour le GAC, les filières de gestion à TRL 9 incluent : la réactivation thermique hors site (frais 2,0–2,9 USD/kg, perte de masse 15–30 %, retraitement des gaz), l'incinération à haute température (2,2–3,3 USD/kg), et la destruction SCWO en phase solide (TRL 7 ; 0,44 USD/kg). Pour les résines IX à usage unique, l'incinération est le standard (2,2–3,3 USD/kg). Les résines régénérables produisent des « still bottoms » aqueux concentrés en PFAS (facteur de concentration \> 10⁶) traités par HALT, plasma ou EO. L'énergie de production des médias vierges est significative : GAC : 29–33 kWh/kg ; résines IX : 18–24 kWh/kg.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12260480/)) ([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-interim-guidance-on-pfas-destruction-and-disposal.pdf))

##### 9.3 Filières de destruction intégrées

L'EPA 2024 recommande une approche par barrières multiples : concentration par IX ou OI, puis destruction des concentrats par SCWO, HALT, EO ou incinération réglementée selon les TRL et les volumes. Aucun procédé unique n'est optimal pour toutes les matrices. Le choix dépend du volume, de la concentration en PFAS, de la présence de co-contaminants et des contraintes réglementaires locales.([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-interim-guidance-on-pfas-destruction-and-disposal.pdf)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12260480/))

##### 10. Tableau comparatif : TRL, efficacité, coûts et résidus

| **Technologie**                          | **TRL** | **Cibles principales**                            | **Efficacité indicative**                                 | **Coût indicatif**                                          | **Limites / Résidus clés**                                                          |
|------------------------------------------|---------|---------------------------------------------------|-----------------------------------------------------------|-------------------------------------------------------------|-------------------------------------------------------------------------------------|
| **GAC (charbon actif grains)**           | 9       | PFAS LC, CTO, pesticides, cyanotoxines            | PFOA/PFOS : \> 99 % ; PFAS CC : 50–90 %                   | 2–10 M USD (1–10 MGD capital) ; 60–450 k USD/an                 | Chromatographic peaking (PFAS CC) ; NOM compétition ; réactivation génère résidus F |
| **PAC (charbon actif poudre)**           | 9       | Pics de pollution, cyanotoxines, goût-odeur       | \> 90 % pharmaceutiques à dose 5–20 mg/L                  | 0,5–2 €/m³ selon dose                                       | Non régénérable ; boues PAC chargées ; variable avec NOM                            |
| **Résines IX sélectives PFAS (SIX)**     | 8–9     | PFAS (toutes chaînes), nitrates, chromate         | \> 99 % PFOA, PFOS, PFBS, PFHxS                           | 1,5–7 M USD capital ; résine 18–33 USD/kg                      | Usage unique ou concentrat à détruire ; sulfate/nitrate compétiteurs                |
| **Polymères sélectifs PFAS CC**          | 4–6     | PFAS courte chaîne (PFBA, GenX, PFBS)             | \> 90 % PFAS CC en matrice réelle                         | Données insuffisantes (stade pilote)                        | Scalabilité ; coût résine ; données long terme manquantes                           |
| **Biochar**                              | 5–6     | Métaux, pharmaceutiques, HAP, microplastiques     | \> 80–99 % (MP) ; 1 477 mg/g tétracycline                 | Faible coût matière première ; régénérable                  | Performances PFAS inférieures au GAC ; variabilité selon biomasse source            |
| **Nanofiltration (NF)**                  | 9       | PFAS, pharmaceutiques, pesticides, CTO            | PFAS : 99–99,9 % ; pharma : 70–99 %                       | 3–15 M USD (1–10 MGD) ; énergie 0,3–0,8 kWh/m³                | Concentrat 8–15 % du débit ; colmatage ; reminéralisation perméat                   |
| **Osmose inverse (OI)**                  | 9       | PFAS, pharma, pesticides, désalage                | \> 99 % pour PFAS LC ; 95–99 % PFAS CC                    | 3–18 M USD ; énergie 0,5–1,5 kWh/m³                           | Concentrat PFAS ×6–12 ; corrosivité perméat                                         |
| **MBR (Bioréacteur à membrane)**         | 8–9     | CTO biodégradables, hormones, ARG/ARB             | Hormones : 50–95 % ; MBR+OI : 20/27 sous LD               | CAPEX élevé ; énergie 0,8–2 kWh/m³                          | Colmatage membranaire ; PFAS non éliminés ; boues chargées                          |
| **Membranes céramiques (MF/UF)**         | 7–9     | MP/NP, prétraitement industriel, post-ozone       | MP \> 1 µm : \> 95 % ; colloïdes                          | Coût 3–5× membranes polymères                               | Nanoplastiques \< 100 nm : performance limitée                                      |
| **Ozonation**                            | 9       | Hormones, antibiotiques aromatiques, cyanotoxines | 90–100 % hormones/antibiotiques ; microcystines souvent \>90 % si fraction extracellulaire | Énergie 0,05–0,3 kWh/m³ ; 0,1–1 €/m³                        | Bromate (si Br⁻ \> 20 µg/L) ; NDMA précurseurs ; PFAS résistants ; GAC/BAC recommandé en sécurité |
| **UV/H₂O₂**                              | 8–9     | NDMA, pesticides, certains pharma                 | NDMA : \> 4 log ; pharma réactifs : \> 90 %               | 0,01–1 kWh/m³ (composé dépendant)                           | Inefficace PFAS ; scavenging par NOM ; H₂O₂ résiduel                                |
| **O₃ + BAC (ozone + filtre biologique)** | 9       | CTO biodégradables, hormones, MIBE                | 60–95 % CTO selon biodégradabilité                        | Coût d'ozone + filtre BAC ; intégré filières potabilisation | PFAS non concernés ; formation de sous-produits d'oxydation                         |
| **Photocatalyse TiO₂/UV**                | 4–6     | Pharma, colorants, pesticides                     | \> 90 % certains pharma ; 83 % défluoration (combiné AOP) | Données pilote ; coût non établi à grande échelle           | Séparation catalyseur ; transfert de lumière ; sous-produits intermédiaires         |
| **Électro-oxydation (BDD, Ti₄O₇)**       | 6–7     | PFAS (concentrats), pharma, COV industriels       | PFOA/PFOS : 85–99,5 % ; minéralisation complète           | 132 kWh/m³ concentrat ; adapté aux petits volumes           | Électrodes coûteuses ; SPD si halogénures présents                                  |
| **Plasma non thermique**                 | 4–6     | PFAS (LC et CC), solvants, pathogènes             | PFOA/PFOS \< 70 ppt ; LC : \> 99,7 %                      | ≈ 2–6 kWh/m³ ; ~7,30 USD/m³                                  | PFAS CC moins efficace sans ajout surfactant ; scalabilité                          |
| **Sonolyse**                             | 3–5     | PFAS (avec persulfate), pharma hydrophobes        | PFOA : 99 % (+ PS) ; pharma : 50–100 % selon composé      | \> 19 USD/m³ (pilote 12 kW) ; très énergivore                | Coût énergétique prohibitif seule ; combinaison AOP nécessaire                      |
| **Incinération haute T (\> 1 100 °C)**   | 9       | Tous PFAS ; médias GAC/IX usés                    | DRE \> 99,9999 % (si T \> 1 100 °C)                       | 1 300–1 889 USD/t liquides ; 2,2–3,3 USD/kg médias            | PICs (CF₄, HF) si T \< 1 100 °C ; gaz acides à neutraliser                          |
| **SCWO**                                 | 7       | PFAS concentrats/médias ; COD industriel          | 5–6 log destruction ; effl. PFAS \< 55–100 µg/L           | 0,04 kWh/kg média ; coût global à établir                   | Conditions extrêmes (600 °C, 3 500 psi) ; corrosion                                 |
| **HALT (hydrothermie alcaline)**         | 4–5     | PFAS (PFCAs, polyfluorés ; PFSAs plus lents)      | 148 PFAS → non détectables ; défluoration quasi-complète  | Non établi à grande échelle                                 | PFSAs CC récalcitrants ; gestion NaOH / sel fluorure                                |
| **Mécanochimie (ball milling)**          | 3–5     | PFAS solides/médias ; PTFE et polymères F         | 99,99–100 % après 1 440 min (K₃PO₄ : quasi-quantitatif)   | Faible coût réactif (K₃PO₄ recyclable)                      | Temps long ; adapté aux solides/médias, non aux effluents aqueux                    |

Sources : EPA 2024([US EPA](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf))

EEA 2024([Agence européenne pour l'environnement (EEA)](https://www.eea.europa.eu/en/european-zero-pollution-dashboards/indicators/treatment-of-drinking-water-to-remove-pfas-signal))

Nature npj Clean Water 2025([Nature npj Clean Water](https://www.nature.com/articles/s41545-025-00457-3))

PMC Spent Media Management 2025([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12260480/))

PMC Electrochemical Oxidation 2023([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC10222772/))

Enviro Wiki / ITRC Plasma([Enviro Wiki (ITRC)](https://www.enviro.wiki/index.php?title=PFAS_Treatment_by_Electrical_Discharge_Plasma))

PMC Mechanochemical 2023([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC10462926/))

Nature 2025 (phosphate-mécanochimie) ([Nature](https://www.nature.com/articles/s41586-025-08698-5))

ACS EST SCWO 2022([ACS EST Water](https://pubs.acs.org/doi/10.1021/acsestwater.2c00548))

ACS EST HALT 2022([ACS ES&T](https://pubs.acs.org/doi/abs/10.1021/acs.est.2c00654))

PMC AOP review 2024([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC11079112/))

EPA PPCP brief 2024([US EPA](https://www.epa.gov/system/files/documents/2024-08/ppcp-technology-brief.pdf))

##### 11. Monitoring, analyse et besoins d'essais pilotes

##### 11.1 Défis analytiques

La détection des polluants émergents à des concentrations de l'ordre du ng/L à µg/L requiert des méthodes analytiques de haute sensibilité : chromatographie liquide haute résolution (UHPLC) couplée à la spectrométrie de masse en tandem (LC-MS/MS) pour les PFAS et les produits pharmaceutiques ; GC-MS pour les composés volatils ; pyrolyse-GC/MS pour les microplastiques (seule méthode validée pour les NP \< 1 µm). L'absence de méthode normalisée ISO/EN pour les nanoplastiques sous 1 µm et pour de nombreux PFAS non répertoriés (PFAS émergents, précurseurs) constitue un verrou majeur pour la surveillance réglementaire.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12339656/)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC12194651/))

##### 11.2 Essais pilotes : éléments clés à évaluer

La qualification des nouvelles technologies nécessite des essais pilotes rigoureux couvrant :

- Matrice eau réelle (eau de surface, souterraine, industrielle) versus eau dopée en laboratoire

- Spectre complet de polluants ciblés (y compris les PFAS non répertoriés par méthode total organic fluoride – TOF)

- Durée de campagne suffisante (≥ 3 mois) pour observer la variabilité saisonnière et le vieillissement des médias

- Mesure des sous-produits de transformation (SPD, PICs, fluorure inorganique)

- Bilan matière complet : polluants capturés vs. rejetés vs. détruits

- Consommation énergétique réelle et coûts d'exploitation

- Compatibilité avec la filière amont/aval (pH, redox, conductivité, NOM)

- Évaluation de la filière de gestion des résidus (concentrats, médias usés)

##### 11.3 Besoins réglementaires et de normalisation

La Commission européenne doit publier avant fin 2024 des lignes directrices techniques sur les méthodes analytiques pour les PFAS (DEP 2020/2184). Pour les microplastiques, la Décision déléguée 2024/1441 précise la méthodologie mais son applicabilité aux NP reste à démontrer. La 5e liste de surveillance UE (mars 2025), qui ajoute 12 nouvelles substances, illustre la dynamique réglementaire continue : les filières de traitement devront être adaptées au fur et à mesure que de nouvelles valeurs paramétriques seront fixées.([Commission européenne / Directive (UE) 2020/2184 relative à la qualité d...](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184)) ([Commission européenne / Environment](https://environment.ec.europa.eu/news/new-substances-added-eu-surface-water-watchlist-2025-03-03_en))

##### 12. Conclusions et recommandations

##### 12.1 Synthèse des enjeux

Les polluants émergents constituent un défi fondamental pour les exploitants de stations de traitement d'eau potable, d'eaux industrielles et d'eaux de process. Leur diversité physicochimique — des PFAS ioniques hydrophiles aux microplastiques colloïdaux, en passant par les pharmaceutiques polaires et les cyanotoxines — impose une approche par barrières multiples (multi-barrier approach). Aucune technologie seule ne couvre l'intégralité du spectre de contamination.

Les filières classiques (coagulation, filtration sable, chloration) présentent des limites structurelles bien documentées : faible abattement des composés polaires hydrophiles (\< 30 % pour PFAS, \< 25 % pour la carbamazépine), risque de formation de sous-produits dangereux (bromate, NDMA, organohalogénés), et incapacité totale à éliminer les PFAS ou à détruire les ARG. Ces limites justifient pleinement l'intégration de technologies complémentaires.([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/)) ([ACS EST](https://pubs.acs.org/doi/10.1021/acs.est.3c00538))

##### 12.2 Recommandations par famille de polluants

- PFAS : filière IX sélective ou GAC (longue chaîne) + NF/OI (courte chaîne), suivie de destruction des concentrats par SCWO, EO ou incinération réglementée

- Pharmaceutiques / PE : séquence O₃ + BAC pour les composés biodégradables (TRL 9) ; AOP UV/H₂O₂ pour les récalcitrants ; MBR+NF/OI pour les applications à haute performance

- Pesticides / TPs polaires : GAC + NF/OI ; ozonation si biodégradabilité induite ; surveillance des TPs de désinfection

- Microplastiques / Nanoplastiques : coagulation optimisée + filtration membranaire (céramique MF/UF) ; filtration sur sable multicouche avec aide coagulant pour MP \> 10 µm ; NF pour NP

- ARG / AMR : MBR à SRT élevé + désinfection UV ≥ 200 mJ/cm² ou ozonation à doses adaptées

- Cyanotoxines : ozonation (cellules intactes en amont) + GAC/PAC ; alerte précoce capteurs fluorescence

- NDMA / 1,4-dioxane : UV/H₂O₂ \> 700 mJ/cm² ; contrôle des précurseurs (amines) ; éviter chloramination des eaux riches en précurseurs NDMA

##### 12.3 Perspectives technologiques

Les avancées les plus prometteuses à surveiller pour la décennie 2025–2035 incluent : (1) les adsorbants polymériques sélectifs pour les PFAS à courte chaîne (TRL 4–6, potentiel de dépasser le GAC), (2) la mécanochimie au phosphate de potassium pour la destruction hors site des médias PFAS (Nature 2025), (3) le plasma non thermique comme technologie de concentration-destruction des PFAS à faible énergie (2–6 kWh/m³), et (4) l'électro-oxydation sur électrodes BDD/Ti₄O₇ comme brique de traitement des concentrats. La surveillance en ligne par capteurs optiques (fluorescence, spectroscopie UV) et la modélisation prédictive (IA/ML) constitueront des leviers d'optimisation opérationnelle transversaux.([Nature](https://www.nature.com/articles/s41586-025-08698-5)) ([Enviro Wiki (ITRC)](https://www.enviro.wiki/index.php?title=PFAS_Treatment_by_Electrical_Discharge_Plasma)) ([PMC/NIH](https://pmc.ncbi.nlm.nih.gov/articles/PMC10222772/)) ([Nature npj Clean Water](https://www.nature.com/articles/s41545-025-00457-3))

**Note de maturité et faisabilité** : les solutions classiques de barrière avancée — ozone, GAC/BAC, PAC, NF/OI, MBR, UV et UV/H₂O₂ — sont globalement matures pour les usages où elles sont déjà éprouvées, souvent TRL 8–9. Les adsorbants polymériques spécifiques PFAS, le plasma, HALT, la mécanochimie et certaines voies de destruction électrochimique ou hydrothermale restent à des niveaux de maturité plus faibles ou intermédiaires, typiquement TRL 3–7 selon le procédé, la matrice et l’échelle de démonstration. Leur intérêt technique est réel, mais leur adoption industrielle dépendra surtout du coût global, du traitement des résidus, de la robustesse face aux matrices réelles et de la capacité à s’intégrer dans une filière existante.

**Sources et références**

Les numéros de références renvoient aux notes de bas de page numérotées dans le texte. Toutes les URLs ont été vérifiées au 20 mai 2026.

**\[1\]** US EPA, PFAS National Primary Drinking Water Regulation Finalisation, Avril 2024. Technology and Cost Assessment. <https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf>

**\[2\]** Agence européenne pour l'environnement (EEA), Treatment of Drinking Water to Remove PFAS, 16 avril 2024. <https://www.eea.europa.eu/en/european-zero-pollution-dashboards/indicators/treatment-of-drinking-water-to-remove-pfas-signal>

**\[3\]** Commission européenne / Directive (UE) 2020/2184 relative à la qualité des eaux destinées à la consommation humaine (Directive Eau Potable révisée). <https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX%3A32020L2184>

**\[4\]** Frontiers in Microbiology, Pharmaceutically active micropollutants: origin, hazards and removal, 2024. <https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2024.1339469/full>

**\[5\]** PMC/NIH, PFAS in water environments: recent progress and challenges, 2025. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12339656/>

**\[6\]** PMC/NIH, Micro- and Nano-Plastics in Drinking Water: Threat or Hype? Critical Review, 2024. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12194651/>

**\[7\]** PMC/NIH, Pesticide transformation products: a potential new source of interest for drinking water, 2025. <https://pmc.ncbi.nlm.nih.gov/articles/PMC11850415/>

**\[8\]** PMC/NIH, Risk control technologies for emerging contaminants in drinking water, 2025. <https://pmc.ncbi.nlm.nih.gov/articles/PMC13069870/>

**\[9\]** OCDE, Endocrine Disrupting Chemicals in Freshwater, 2023. <https://www.oecd.org/content/dam/oecd/en/publications/reports/2023/10/endocrine-disrupting-chemicals-in-freshwater_34f8dd43/5696d960-en.pdf>

**\[10\]** ScienceDirect, Physico-chemical treatments for the removal of cyanotoxins from drinking water, 2024. <https://www.sciencedirect.com/science/article/pii/S0048969724002122>

**\[11\]** US EPA, Summary of Cyanotoxins Treatment in Drinking Water. <https://www.epa.gov/ground-water-and-drinking-water/summary-cyanotoxins-treatment-drinking-water>

**\[12\]** PMC/NIH, Advancement in Membrane Bioreactor (MBR) Technology, 2023. <https://pmc.ncbi.nlm.nih.gov/articles/PMC9965322/>

**\[13\]** PMC/NIH, Nanofiltration for drinking water treatment: a review, 2021. <https://pmc.ncbi.nlm.nih.gov/articles/PMC8617557/>

**\[14\]** ScienceDirect, Modeling micropollutant removal by nanofiltration and reverse osmosis, 2022. <https://www.sciencedirect.com/science/article/pii/S0043135422010764>

**\[15\]** US EPA, Interim Guidance on the Destruction and Disposal of PFAS, Avril 2024. <https://www.epa.gov/system/files/documents/2024-04/2024-interim-guidance-on-pfas-destruction-and-disposal.pdf>

**\[16\]** ACS EST Water, Application of SCWO to Effectively Destroy Per- and Polyfluoroalkyl Substances, 2022. <https://pubs.acs.org/doi/10.1021/acsestwater.2c00548>

**\[17\]** ACS ES&T, Application of Hydrothermal Alkaline Treatment for Destruction of PFAS, 2022. <https://pubs.acs.org/doi/abs/10.1021/acs.est.2c00654>

**\[18\]** PMC/NIH, Mechanochemical destruction of per- and polyfluoroalkyl substances, 2023. <https://pmc.ncbi.nlm.nih.gov/articles/PMC10462926/>

**\[19\]** Nature, Phosphate-enabled mechanochemical PFAS destruction for fluoride recovery, 2025. <https://www.nature.com/articles/s41586-025-08698-5>

**\[20\]** Enviro Wiki (ITRC), PFAS Treatment by Electrical Discharge Plasma. <https://www.enviro.wiki/index.php?title=PFAS_Treatment_by_Electrical_Discharge_Plasma>

**\[21\]** PMC/NIH, Ultrasound for the remediation of contaminated waters with organic pollutants, 2021. <https://pmc.ncbi.nlm.nih.gov/articles/PMC8387924/>

**\[22\]** PMC/NIH, Advancements in Biochar as a Sustainable Adsorbent for Water Treatment, 2025. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12097034/>

**\[23\]** PMC/NIH, Application of Electrochemical Oxidation for Water and Wastewater Treatment, 2023. <https://pmc.ncbi.nlm.nih.gov/articles/PMC10222772/>

**\[24\]** PMC/NIH, Advanced oxidation processes for water and wastewater treatment – Review, 2024. <https://pmc.ncbi.nlm.nih.gov/articles/PMC11079112/>

**\[25\]** ACS EST, Critical Review on Bromate Formation during Ozonation and Control Strategies, 2023. <https://pubs.acs.org/doi/10.1021/acs.est.3c00538>

**\[26\]** US EPA, Technology Brief on PPCPs Treatment, Août 2024. <https://www.epa.gov/system/files/documents/2024-08/ppcp-technology-brief.pdf>

**\[27\]** ScienceDirect, Microplastics in water: Occurrence, fate and removal, 2024. <https://www.sciencedirect.com/science/article/pii/S0169772224000640>

**\[28\]** PMC/NIH, Fate and Removal of Antibiotics and Antibiotic Resistance Genes in Wastewater Treatment, 2025. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12735332/>

**\[29\]** Nature npj Clean Water, Technology status to treat PFAS-contaminated water and limiting factors, 2025. <https://www.nature.com/articles/s41545-025-00457-3>

**\[30\]** PMC/NIH, Spent Media Management Pathways for PFAS Treatment Applications, 2025. <https://pmc.ncbi.nlm.nih.gov/articles/PMC12260480/>

**\[31\]** Water Europe, Facing the PFAS Issue – Position Paper, Décembre 2024. <https://watereurope.eu/wp-content/uploads/2024/12/WE-Position-Paper-PFAS-3.pdf>

**\[32\]** ITRC, PFAS 12 Treatment Technologies. <https://pfas-1.itrcweb.org/12-treatment-technologies/>

**\[33\]** Commission européenne / Environment, New substances added to EU surface water watchlist, 3 mars 2025. <https://environment.ec.europa.eu/news/new-substances-added-eu-surface-water-watchlist-2025-03-03_en>

**\[34\]** ScienceDirect, Emerging polymer-based adsorbents for short-chain PFAS, 2026. <https://www.maxapress.com/article/doi/10.48130/een-0026-0002>

**\[35\]** ScienceDirect, Combined ozonation-biological activated carbon process for micropollutants, 2024. <https://www.sciencedirect.com/science/article/abs/pii/S0043135424015094>

**\[36\]** ScienceDirect, How effective is biological activated carbon in removing micropollutants? Review, 2023. <https://www.sciencedirect.com/science/article/abs/pii/S0301479723022223>

## Partie III — Chaînes de traitement par secteur industriel et taille d’installation

**TRAITEMENT DE L'EAU INDUSTRIEL**

Technologies et procédés selon le type d'industrie et la taille des installations

*Dossier de recherche — chapitre d'ouvrage*

*Chaînes complètes de traitement · Physico-chimie approfondie · Grande industrie vs. petits ateliers*

Mai 2026 — Sources: BREF/BAT européens, US EPA, EMA, IWA, revues à comité de lecture

> Sources réglementaires principales du chapitre : les BREF/BAT européens sont publiés par EU-BRITE/JRC pour le traitement commun des eaux et gaz résiduaires du secteur chimique ([EU-BRITE CWW](https://bureau-industrial-transformation.jrc.ec.europa.eu/reference/common-waste-water-and-waste-gas-treatmentmanagement-systems-chemical-sector-0)), l’agroalimentaire et le lait ([EU-BRITE FDM](https://bureau-industrial-transformation.jrc.ec.europa.eu/reference/food-drink-and-milk-industries)), le traitement de surface des métaux et plastiques ([EU-BRITE STM](https://bureau-industrial-transformation.jrc.ec.europa.eu/reference/surface-treatment-metals-and-plastics)), les métaux ferreux ([JRC FMP 2022](https://publications.jrc.ec.europa.eu/repository/handle/JRC131649)) et le papier-carton ([EU-BRITE PP](https://bureau-industrial-transformation.jrc.ec.europa.eu/reference/production-pulp-paper-and-board)). Les références américaines sectorielles sont les Effluent Guidelines de l’EPA pour le metal finishing ([US EPA Metal Finishing](https://www.epa.gov/eg/metal-finishing-effluent-guidelines)), les composants électriques et électroniques ([US EPA Electrical and Electronic Components](https://www.epa.gov/eg/electrical-and-electronic-components-effluent-guidelines)), l’industrie pharmaceutique ([US EPA Pharmaceutical Manufacturing](https://www.epa.gov/eg/pharmaceutical-manufacturing-effluent-guidelines)), l’extraction pétrole-gaz ([US EPA Oil and Gas Extraction](https://www.epa.gov/eg/oil-and-gas-extraction-effluent-guidelines)) et les centrales thermiques ([US EPA Steam Electric 2024](https://www.epa.gov/eg/steam-electric-power-generating-effluent-guidelines-2024-final-rule)).

##### Cadrage sectoriel ajouté — adapter la filière au secteur et à l’échelle

Chaque secteur industriel génère des effluents dont la composition, la variabilité et les risques d’exploitation diffèrent fortement. La règle de conception est donc de raisonner par familles de flux plutôt que par procédé standard : flux concentrés à séparer, eaux de rinçage à recycler, effluents biodégradables à traiter biologiquement, flux toxiques à neutraliser ou externaliser, et résidus à qualifier juridiquement. Pour les très grandes installations, typiquement au-delà de quelques milliers de m³/j, une station centralisée sur site peut combiner physico-chimie, biologie, membranes, réutilisation et pilotage avancé. Pour les petites installations, la priorité est la robustesse : modules compacts, externalisation des flux complexes, automatisation minimale fiable et coûts d’exploitation maîtrisés.

| Secteur | Effluents typiques | Chaîne de traitement prioritaire | Points de vigilance |
|---|---|---|---|
| Agroalimentaire | DCO biodégradable élevée, graisses, MES, variations de production | Tamisage fin, égalisation, DAF coagulé/floculé, biologie aérobie ou anaérobie, finition si besoin | Graisses, acidification, odeurs, pics de DCO, valorisation biogaz possible |
| Pharmaceutique | Solvants, molécules actives, désinfectants, antibiotiques, hormones | Ségrégation des solvants, neutralisation, MBR, ozone/GAC ou UV, gestion séparée des flux hautement actifs | Ne pas envoyer les solvants ou toxiques concentrés en biologie ; risque micropolluants |
| Microélectronique | HF/fluorures, cuivre, arsenic, bore, glycols, eaux de rinçage ultrapures | Ségrégation, précipitation CaF₂, co-précipitation Fe, traitement métaux, MBR éventuel, NF/OI pour recyclage | Spéciation, flux acides, qualité UPW, recyclage élevé et concentrats |
| Data centers | Eau de refroidissement, sels, dureté, silice, biocides | Traitement appoint, contrôle cycles, adoucissement ou RO selon eau, purge maîtrisée | Consommation d’eau, entartrage, corrosion, biofouling, COC |
| Chimie/pétrochimie | DCO variable, solvants, phénols, HAP, cyanures, métaux, toxiques | Réduction à la source, récupération matière, prétraitement flux concentrés, physico-chimie, biologie, tertiaire | Ségrégation indispensable ; boues dangereuses ; compatibilité biologie |
| Textile | Colorants, tensioactifs, sels, DCO réfractaire | Coagulation/chaux/FeCl₃, flottation ou décantation, AOP ozone/Fenton, NF si recyclage | Couleur, AOX, salinité, boues chimiques |
| Papier-carton | Fibres, charges minérales, amidons, lignines, colles | DAF, récupération fibres, UASB ou boues activées, clarification, recyclage eau blanche | Variabilité, fibres, mousse, valorisation boues/fibres |
| Mines et carrières | Drainage acide, métaux, sulfates, nitrates, sédiments | Neutralisation chaux, précipitation métaux, HDS, éttringite/SAVMIN selon sulfates, dénitrification ou IX | pH élevé, boues minérales, stabilité des métaux, nitrates d’explosifs |
| Galvanoplastie | Cr(VI), cyanures, Ni, Cu, Zn, bains concentrés, rinçages | Séparation bains/rinçages, réduction Cr(VI), oxydation cyanures, précipitation hydroxydes/sulfures, filtration, IX de polissage | Chélatants, boues métalliques dangereuses, valorisation métaux possible |
| Pétrole/énergie | Huiles, HAP, phénols, sulfures, ammoniac, mercaptans | Séparateur API, DAF/DGF, stripping NH₃/COV, oxydation sulfures, MBBR/boues activées, charbon actif | Gaz, odeurs, sécurité ATEX, H₂S, hydrocarbures résiduels |

**Grandes vs petites installations** : les grands sites peuvent justifier une conception multi-barrières avec SCADA, récupération d’eau, méthanisation, membranes et gestion optimisée des boues. Les petits sites privilégient le prétraitement fiable, l’égalisation, le traitement physico-chimique compact, un MBBR/MBR modulaire si nécessaire, et l’externalisation des flux concentrés ou dangereux. Cette distinction doit être explicitée dans chaque étude de faisabilité, car un procédé performant à grande échelle peut devenir trop coûteux ou trop fragile à petite échelle.

**Table des matières**

##### 1. Cadre réglementaire et grands principes

##### 1.1 Les BREF/BAT européens

La Directive sur les Émissions Industrielles (IED, 2010/75/UE) impose aux grandes installations de respecter les Meilleures Techniques Disponibles (MTD/BAT). Les documents de référence BAT — les BREF — sont publiés par le Bureau EIPPCB/EU-BRITE (JRC Séville) et constituent la base technique des autorisations environnementales dans les 27 États membres.

Les BREF sectoriels pertinents pour les eaux industrielles sont : CWW (secteur chimique, 2016), FDM (agroalimentaire, 2019), FMP (métaux ferreux, 2022), STM (traitement de surface, Draft 1 février 2025), LVOC (chimie organique, 2017), PP (papier-pâte ([EU-BRITE PP](https://bureau-industrial-transformation.jrc.ec.europa.eu/reference/production-pulp-paper-and-board))). Le BREF CWW fixe la hiérarchie BAT : réduction à la source → récupération/recyclage → prétraitement → station centralisée.

##### 1.2 Valeurs limites BAT-AEL (BREF CWW 2016) — déversement direct

| **Paramètre**        | **BAT-AEL min (mg/L)** | **BAT-AEL max (mg/L)** | **Remarques**                    |
|----------------------|------------------------|------------------------|----------------------------------|
| COD (DCO)            | 30                     | 100                    | Charge organique totale          |
| TOC (COT)            | 10                     | 33                     | Indicateur organique             |
| TSS (MES)            | 5                      | 35                     | Matières en suspension           |
| Azote total (TN)     | 5                      | 25                     | NH4+, NO3-, organique            |
| Phosphore total (TP) | 0,5                    | 3                      | P dissous + particulaire         |
| AOX                  | 0,2                    | 1                      | Halogènes organiques adsorbables |
| Cr total             | 0,005                  | 0,025                  | mg/L (5–25 µg/L)                 |
| Ni                   | 0,005                  | 0,050                  | mg/L (5–50 µg/L)                 |
| Zn                   | 0,020                  | 0,300                  | mg/L (20–300 µg/L)               |
| Hg                   | 0,00002                | 0,001                  | mg/L (0,02–1 µg/L)               |

*Source : BREF CWW 2016, Tableau BAT-AEL. Valeurs pour déversement direct en milieu naturel. Les BAT-AEL pour rejets indirects (réseau) sont généralement moins restrictifs.*

##### 1.3 Réglementation américaine — EPA Effluent Guidelines

L'EPA américaine publie des Effluent Limitation Guidelines (ELG) sectoriels en vertu du Clean Water Act (CWA). Les principaux applicables : 40 CFR Part 414 (chimie organique), Part 419, pétrole raffiné ([US EPA Effluent Guidelines](https://www.epa.gov/eg)), Part 430 (papier-carton), Part 433 (traitement de surface), Part 469, composants électroniques ([US EPA Electrical and Electronic Components](https://www.epa.gov/eg/electrical-and-electronic-components-effluent-guidelines)). En 2024, l'EPA a finalisé la révision de la règle Effluent Guidelines pour les centrales électriques (Steam Electric Rule 2024), imposant la ZLD pour certains flux.

##### 1.4 Principes généraux du traitement physico-chimique

Le traitement physico-chimique constitue le cœur du traitement des eaux industrielles chargées en métaux, matières en suspension, huiles et composés inorganiques. Il s'articule autour de six opérations complémentaires :

- Neutralisation : ajustement du pH par addition de réactifs acides (H2SO4, HCl) ou basiques (NaOH, Ca(OH)2, CaCO3) pour atteindre la zone de précipitation optimale ou les exigences de rejet (pH 6–9).

- Précipitation des métaux : formation de précipités insolubles (hydroxydes, sulfures, carbonates) par ajustement du pH et/ou addition de précipitants. Chaque métal a son pH optimal : Cu pH 8,1, Cr(III) pH 7,5, Zn pH 10,1, Ni pH 10,8, Cd pH 11. En cas de mélange, pH compromis ~9.

- Gestion de l'amphotérisme : Zn, Al(III), Cr(III) sont amphotères. Al(III) précipite à pH 6–7 mais redissout au-dessus de pH 8 en aluminate \[Al(OH)4\]-. Zn précipite à pH 10 mais redissout au-dessus de pH 11 en zincate \[Zn(OH)4\]2-. Un contrôle précis du pH est impératif.

- Coagulation-floculation : neutralisation des charges négatives des colloïdes par des cations trivalents (Al3+, Fe3+, 700× plus efficaces que Na+). Coagulants usuels : sulfate d'aluminium (alun, pH 5,5–7,8), chlorure ferrique (FeCl3, pH 5–9), PAC/PACl (pré-hydrolysé, pH 6–8). Suivis de floculants polymères (PAM cationique/anionique, dose 0,1–2 mg/L).

- Gestion des chélatants (EDTA, NTA, gluconate, citrate, phosphonates) : ces complexants forment des complexes stables et solubles avec les métaux, bloquant la précipitation par hydroxyde. Solutions : (1) précipitation sulfure (surmonte la chélation), (2) polymères DTC (dithiocarbamate), (3) destruction oxydative du chélatant (Fenton, ozone) avant précipitation, (4) coprécipitation FeCl3.

- Séparation solide-liquide : décanteur lamellaire, flottation par air dissous (DAF), filtre-presse, presse à bande, centrifugeuse. Le choix dépend de la densité des flocs, du débit, et des exigences sur les boues.

##### 1.5 Tableau comparatif des réactifs de neutralisation

| **Réactif**              | **Usage typique**                               | **Avantages**                                             | **Inconvénients**                               | **Production de boues** |
|--------------------------|-------------------------------------------------|-----------------------------------------------------------|-------------------------------------------------|-------------------------|
| NaOH (soude, 50%)        | Neutralisation précise, petits volumes          | Réaction rapide, pas de boues supplémentaires, solubles   | Coût élevé, corrosif, ajoute Na+                | Nulle (sel soluble)     |
| Ca(OH)2 (lait de chaux)  | Grandes installations, acides minéraux forts    | Bon marché, alcalinité élevée, précipite sulfates (CaSO4) | Système slurry, entartrage, réactivité variable | CaSO4·2H2O (gypse)      |
| CaCO3 (lit calcaire)     | Drainage minier acide, neutralisation grossière | Très bon marché, passif, peu de manutention               | Colmatage si Fe2+, pas pour pH \< 6,5, lent     | Limitée                 |
| Na2CO3 (soude ash)       | Eaux acides modérées, chaudières                | Ajoute alcalinité tampon, pas de Ca2+                     | Plus cher que chaux, génère CO2                 | Faible                  |
| CO2 gazeux               | Neutralisation d'effluents alcalins (pH\>10)    | Pas de sel ajouté, précis, pas de sur-acidification       | Sous-pression, équipement gaz, coût CO2         | Nulle                   |
| H2SO4 (acide sulfurique) | Abaissement pH effluents alcalins               | Bon marché, efficace                                      | Corrosif, génère SO42-, risque H2S si pH \< 4   | Nulle                   |

##### 2. Agroalimentaire et boissons

##### 2.1 Caractéristiques et besoins

Le secteur agroalimentaire et boissons présente les charges organiques les plus élevées parmi les industries manufacturières : DCO 1 000–15 000 mg/L pour les abattoirs, 500–5 000 mg/L pour les laiteries, 2 000–8 000 mg/L pour les distilleries. Les graisses, huiles et matières grasses (FOG) atteignent 500–5 000 mg/L dans les effluents d'abattoir. Le BREF FDM (2019) est la référence européenne pour les industries agroalimentaires, boissons et lait ([EU-BRITE FDM](https://bureau-industrial-transformation.jrc.ec.europa.eu/reference/food-drink-and-milk-industries)).

##### 2.2 Polluants et contraintes

- DCO très élevée (matière organique biodégradable : sucres, protéines, lipides)

- FOG (graisses et huiles) : encrassage des réseaux, inhibition biologique

- MES (matières en suspension) : particules animales, végétales, fécules

- N et P (urines animales, produits de nettoyage phosphatés)

- pH variable : acide (vinaigrerie, fromagerie pH 3–4) à alcalin (nettoyage CIP pH 11–13)

- Agents de nettoyage : tensioactifs, NaOH, acide nitrique/phosphorique (CIP)

- Variation saisonnière forte (industrie betteravière, conserveries)

##### 2.3 Chaîne de traitement complète

| **Étape**             | **Procédé**                                                   | **Objectif / Paramètres**                                 |
|-----------------------|---------------------------------------------------------------|-----------------------------------------------------------|
| Prétraitement         | Dégrillage fin (1–6 mm) → dessablage → dégraissage            | Élimination graisses flottantes, sables, débris grossiers |
| Équilibration         | Bassin tampon (4–12h)                                         | Homogénéisation débit et charge, atténuation pics         |
| Physico-chimique      | DAF avec coagulation (FeCl3 ou PAC) + floculant anionique     | Abattement FOG 90–99%, MES 80–95%                         |
| Traitement biologique | Boues activées (faible charge) ou MBBR ou UASB + aération     | Élimination DCO 90–95%, DBO5 \<25 mg/L                    |
| Traitement tertiaire  | Filtration sable → UV ou chloration                           | Désinfection, élimination MES résiduelles                 |
| Gestion N/P           | Nitrification-dénitrification (grande taille) ou SBR          | TN \<10 mg/L, TP \<2 mg/L                                 |
| Boues                 | Épaississeur → centrifugeuse ou filtre-presse → méthanisation | Valorisation énergie (biogaz), épandage agricole          |
| Instrumentation       | pH-mètre, O2 dissous, NH4-N en ligne, turbidimètre            | Pilotage aération, dosage coagulant                       |

##### 2.4 Focus physico-chimique : DAF et coagulation

La flottation par air dissous (DAF) est l'étape physico-chimique centrale pour l'agroalimentaire. De l'eau sursaturée en air (4–6 bar, 30–50% du débit) est réinjectée et forme des microbulles de 10–100 µm qui élèvent les flocs en surface. Avant la DAF, on dose :

- Coagulant (FeCl3 20–80 mg/L ou PAC 10–50 mg/L) : neutralise les charges des particules et colloïdes lipidiques

- Floculant polymère anionique (0,5–2 mg/L) : pontage des microflocs en macroagrégats flottables

- Ajustement pH (5,5–7,5) si effluents acides ou très alcalins : NaOH ou H2SO4

Les graisses, qui sont naturellement chargées négativement, nécessitent une coagulation efficace avant toute flottation. Un jar test hebdomadaire est recommandé pour ajuster les doses selon la variabilité de l'effluent.

##### 2.5 Grande installation vs petite industrie

| **Critère**    | **Grande installation (\>1000 m3/j)**         | **Petite industrie (\<100 m3/j)**                   |
|----------------|-----------------------------------------------|-----------------------------------------------------|
| Prétraitement  | DAF industrielle + bassin tampon dédié        | Bac dégraisseur gravitaire + tamis rotatif          |
| Biologie       | Boues activées faible charge + clarificateur  | Bioréacteur compact (MBR) ou disques biologiques    |
| Traitement N/P | Nitrification-dénitrification continue ou SBR | Souvent absent ou traitement chimique P uniquement  |
| Boues          | Méthanisation centralisée + filtre-presse     | Filtre-presse + envoi vers plateforme de compostage |
| Reuse          | Recyclage eaux de lavage (UF + RO) 20–40%     | Peu fréquent, coût d'investissement prohibitif      |
| Investissement | 2–15 M€                                       | 50–500 k€                                           |

##### 3. Industrie pharmaceutique et biotechnologie

##### 3.1 Deux circuits distincts : eau de process et effluent

Le secteur pharmaceutique se distingue par la dualité absolue de ses besoins : (1) production d'eau ultra-pure pour la fabrication (eau purifiée PW, eau pour préparations injectables WFI) et (2) traitement des effluents qui peuvent contenir des principes actifs (API), solvants, produits de fermentation, et micro-organismes pathogènes.

##### 3.2 Eau de process : chaîne de production PW et WFI

| **Étape**                  | **Procédé**                                | **Paramètre cible**                            |
|----------------------------|--------------------------------------------|------------------------------------------------|
| Eau source                 | Eau potable / osmosée prétraitée           | Conductivité \<500 µS/cm                       |
| Adoucissement              | Échangeurs cationiques (SAC, résine Na+)   | Dureté \<0,1°f, limite entartrage RO           |
| Filtration charbon actif   | GAC ou PAC : déchloramination              | Cl2 résiduel \<0,1 mg/L, chloramines \<0,01    |
| Ultrafiltration préalable  | UF 50–100 kDa (optionnel)                  | MES \<1 NTU, colloïdes                         |
| Osmose inverse 1er passage | RO haute pression (10–16 bar)              | Conductivité \<20 µS/cm, déminéralisation 95%  |
| Osmose inverse 2e passage  | RO polissage (8–12 bar)                    | Conductivité \<5 µS/cm                         |
| EDI / CEDI                 | Électrodéionisation (Électrodésionisation) | Conductivité PW \<1,3 µS/cm (Ph. Eur.)         |
| UF endotoxines (WFI only)  | UF 10–20 kDa en boucle chaude              | Endotoxines \<0,25 UI/mL (WFI), TOC \<500 µg/L |
| Distribution               | Boucle à 70–80°C (WFI) ou ozonation (PW)   | Stérilité, pas de biofilm                      |

##### 3.3 Chaîne de traitement des effluents pharmaceutiques

Les effluents pharmaceutiques contiennent des résidus d'API, solvants organiques (méthanol, acétonitrile, dichlorométhane), agents de fermentation, et potentiellement des organismes génétiquement modifiés (OGM). Les principaux défis sont la biodégradabilité faible ou nulle de certains API (notamment antibiotiques, hormones, cytotoxiques).

- Prétraitement : neutralisation (pH 6–9), séparation des solvants par distillation ou stripping, dénaturation thermique des OGM (121°C, 20 min autoclave pour flux biosécurité)

- Physico-chimique : coagulation-floculation (FeCl3 ou PAC) pour MES et colloïdes. Pour les API solubles : adsorption sur charbon actif en poudre (PAC dosé dans le bioréacteur, 0,1–1 g/L) ou ozonation partielle avant biologie

- Traitement biologique : MBR (bioréacteur à membranes) recommandé — rétention des biomolécules actives, performance élevée (DCO \<30 mg/L, MES \<5 mg/L)

- Désinfection : UV + H2O2 ou peracétate de sodium (PAA) — évite la formation de chloramines réactives

- Polissage micropolluants : ozonation + GAC en lit fixe (procédé O3/GAC, abattement hormones \>80%)

- Boues : déshydratation + incinération obligatoire si contaminées API/cytotoxiques. Les boues issues de fermentations OGM suivent le protocole biosécurité

##### 3.4 Grande installation vs petite industrie

| **Critère**       | **Grand site pharma (\>5 000 m3/j)**         | **PME pharma/biotech (\<500 m3/j)**               |
|-------------------|----------------------------------------------|---------------------------------------------------|
| Eau process       | Centrale PW/WFI autonome, boucle chaude 70°C | Module compact RO+EDI (skid), parfois sous-traité |
| Effluent biologie | MBR avec récupération d'énergie              | MBR compact ou traitement externalisé             |
| API/hormones      | Ozonation + GAC in situ                      | GAC externe ou envoi vers filière spécialisée     |
| Biosécurité       | Autoclave centralisé + WWTP confinée         | Inactivation locale + WWTP classique              |
| Coût opération    | 0,5–2 €/m3                                   | 2–8 €/m3                                          |

##### 4. Microélectronique et semiconducteurs

##### 4.1 Besoins en eau ultra-pure (UPW)

Les fabs de semiconducteurs sont parmi les plus grands consommateurs d'eau industrielle, avec 2 à 4 millions de gallons/jour pour un site de grande taille. L'eau ultra-pure (UPW) est indispensable au rinçage des wafers entre chaque étape de gravure/dépôt. Les spécifications SEMI F63 et ASTM D5127 sont les références mondiales.

##### 4.2 Spécifications UPW (SEMI F63 / ASTM D5127)

| **Paramètre**       | **Spécification UPW** | **Conséquence si hors spec**     |
|---------------------|-----------------------|----------------------------------|
| Résistivité         | \>18,2 MΩ·cm (25°C)   | Court-circuit, défaut de gravure |
| TOC                 | \<1 µg/L (1 ppb)      | Contamination organique du wafer |
| SiO2                | \<0,3 µg/L            | Dépôt silice sur circuits        |
| Particules          | \<0,3/mL (\>50 nm)    | Défaut lithographie, rendement   |
| Bactéries           | \<0,01 UFC/mL         | Biofilm, endotoxines             |
| Métaux (Cu, Fe, Al) | \<0,1–1 ng/L (ppt)    | Contamination métallique wafer   |
| Anions (Cl-, SO4²-) | \<0,05–0,1 µg/L       | Corrosion cuivre/aluminium       |
| pH                  | 6,5–7,5               | Attaque silicium ou photorésine  |

##### 4.3 Chaîne de production UPW

- Prétraitement source : filtration multimédia, charbon actif, adoucissement

- Osmose inverse double passage : déminéralisation primaire → conductivité \<5 µS/cm

- Dégazage membranaire : élimination O2 dissous (\<5 µg/L) et CO2 (\<1 µg/L)

- Échange ionique lit mixte (SAC + SBA) : résistivité \>18 MΩ·cm

- Filtration UV 185 nm : photooxydation TOC résiduel + désinfection

- UF polissage (0,01–0,05 µm) : élimination particules et bactéries en sortie boucle

- Boucle de distribution en acier inox EP ou PFA (sans point mort, vitesse \>1 m/s)

##### 4.4 Traitement des effluents de fab

Les effluents de fab contiennent des polluants très spécifiques : fluorures (F-) issus de la gravure HF, arsenic, cuivre, ammonium (gravure de Si3N4), et azoles (benzotriazole, inhibiteur cuivre). Le régime réglementaire de référence est l’EPA 40 CFR Part 469 pour les composants électriques et électroniques ([US EPA Electrical and Electronic Components](https://www.epa.gov/eg/electrical-and-electronic-components-effluent-guidelines)).

| **Polluant**             | **Origine process**              | **Traitement spécifique**                                          |
|--------------------------|----------------------------------|--------------------------------------------------------------------|
| Fluorures (F-)           | Gravure HF, nettoyage            | Précipitation Ca(OH)2 → CaF2 (pH 10–11,5), abattement F- \<10 mg/L |
| Arsenic (As)             | Dépôt GaAs, implantation ionique | Coprécipitation Fe3+/As (pH 6–8), adsorption alumine activée       |
| Cuivre (Cu)              | Dépôt cuivre, CMP                | Précipitation hydroxyde (pH 8,1) ou ciment de cuivre (Cu0)         |
| Ammonium (NH4+)          | Gravure Si3N4, nettoyage SC1     | Stripping air (pH\>10) ou nitrification biologique                 |
| Azoles (BTA)             | Inhibiteur corrosion cuivre CMP  | Ozonation ou NF, résines échangeuses d'ions                        |
| Solvants (IPA, PGMEA)    | Nettoyage photorésines           | Récupération par distillation (économique si conc. \>5%)           |
| CMP slurry (SiO2, Al2O3) | Planarisation chimio-mécanique   | Coagulation (PAC) + UF → recyclage eau                             |

##### 4.5 Grande installation vs petite industrie

Un grand fab (300 mm wafer) a sa propre centrale UPW et WWTP intégrée. Un sous-traitant PCB ou MEMS de taille moyenne utilise des modules UPW préfabriqués (skid) et dispose rarement d'une WWTP complète : les effluents F- sont souvent précipités in situ et les effluents métalliques envoyés vers un prestataire agréé.

##### 5. Chimie et pétrochimie

##### 5.1 Caractéristiques sectorielles

La chimie et pétrochimie génèrent des effluents extrêmement variés selon les procédés : solvants organiques, phénols, cyanures, métaux lourds, HAP, composés chlorés, et charges organiques difficiles (DCO 500–30 000 mg/L, faible biodégradabilité). Le BREF CWW (2016) s’applique au traitement commun des eaux/gaz résiduaires du secteur chimique et le BREF LVOC (2017) couvre la chimie organique à grand volume ([EU-BRITE CWW](https://bureau-industrial-transformation.jrc.ec.europa.eu/reference/common-waste-water-and-waste-gas-treatmentmanagement-systems-chemical-sector-0)). La BAT 10 du BREF CWW impose une hiérarchie : réduction à la source → récupération matière → prétraitement des flux concentrés → WWTP centralisée.

##### 5.2 Ségrégation des flux (BAT 11 BREF CWW)

La ségrégation des flux est la mesure la plus efficace. Un grand site chimique collecte séparément : les effluents très concentrés (solvants récupérables, HAP) → récupération ou incinération ; les effluents organiques biodégradables → WWTP biologique ; les effluents inorganiques (acides/bases, métaux) → traitement physico-chimique dédié ; les eaux pluviales non contaminées → rejet direct ou bassin rétention.

##### 5.3 Chaîne de traitement complète

| **Étape**               | **Procédé**                                                                           | **Détail / Paramètres**                             |
|-------------------------|---------------------------------------------------------------------------------------|-----------------------------------------------------|
| Prétraitement           | Déshuilage gravitaire, stripping solvants, désorption CO2                             | Séparation huiles/solvants récupérables             |
| Neutralisation          | NaOH ou H2SO4 → pH 7–9 (avec tampon), chaux pour grandes quantités d'acide            | Contrôle automatique pH avec électrodes redondantes |
| Coagulation-floculation | FeCl3 (30–100 mg/L) + polymère anionique ; précipitation simultanée métaux lourds     | Jar test, pH 7–8 optimal pour Fe et métaux          |
| Précipitation métaux    | pH 8,5–9,5 pour Cu, Ni, Zn multi-métaux ; sulfure si chélatants présents              | Contrôle Eh (redox) pour éviter H2S                 |
| Traitement organique    | Boues activées à aération prolongée ou SBR ; si DCO réfractaire : ozonation ou Fenton | DCO \<100 mg/L en sortie biologie                   |
| Finition                | Filtre à sable → GAC ou NF → UV                                                       | Pour déversement direct ou réutilisation process    |
| Boues                   | Déshydratation méca (filtre-presse) + séchage thermique ou incinération               | Classification DTQD si métaux \> seuils             |
| Instrumentation         | pH, Eh, DCO en ligne, spectrométrie XRF pour métaux, débitmètre                       | SPC, alarmes automatiques                           |

##### 5.4 Physico-chimique : gestion des polluants complexes

Les chélatants industriels (EDTA de nettoyage, phosphonates d'anticorrosion, gluconate de dégraissage) sont particulièrement problématiques. L'EDTA forme avec Cu2+ un complexe de constante de stabilité logKf = 18,8, rendant la précipitation par hydroxyde quasi impossible même à pH 12. Solutions techniques :

- Coprécipitation FeCl3 à forte dose (50–200 mg/L) : formation de Fe(OH)3 colloïdal qui adsorbe et coprécipite les complexes métalliques, même chélatés

- Précipitation sulfure (Na2S ou NaHS) : forme des précipités de sulfures de métaux (ZnS, CuS) insolubles même en présence d'EDTA

- Polymères DTC (dithiocarbamate) : précipitation spécifique des métaux complexés, dosage 0,5–5 × concentration métal

- Destruction oxydative préalable : Fenton (H2O2 + Fe2+, pH 3) ou ozone (10–40 mg/L) dégrade l'EDTA → chélation rompue → précipitation classique

##### 5.5 Grande installation vs petite PME chimique

| **Critère**       | **Grand site pétrochimique**                             | **PME chimie fine (\<200 m3/j)**                      |
|-------------------|----------------------------------------------------------|-------------------------------------------------------|
| WWTP              | Centralisée pour tout le site (\>5 000 m3/j)             | Station modulaire ou transport vers filière autorisée |
| Traitement org.   | Boues activées + méthanisation + co-incinération         | Contrat incinérateur, biologie externe                |
| Métaux/chélatants | Unité dédiée avec contrôle Eh/pH automatisé              | Dosage manuel, contrat prestataire                    |
| Réutilisation     | Eaux refroidissement recyclées 95%, ZLD pour flux salins | Peu de recyclage, économies d'eau limitées            |
| Coût opération    | 0,3–1 €/m3                                               | 3–15 €/m3 (transport inclus)                          |

##### 5.6 Cas pratique ajouté — effluent de chimie fine avec métaux complexés

Un cas représentatif de petite chimie fine correspond à un rejet d’environ 50 m³/j, avec DCO 1 000–2 000 mg/L, pH 3–4, environ 50 mg/L de zinc et nickel complexés par EDTA, et environ 20 mg/L de solvants halogénés. Une filière robuste consiste à séparer autant que possible les solvants concentrés, puis à neutraliser à pH 8,5, précipiter les métaux par sulfures ou polymères DTC lorsque les hydroxydes sont inhibés par les chélatants, filtrer les boues dangereuses, traiter la DCO biodégradable par MBR ou SBR, puis ajouter une ozonation ou un charbon actif de sécurité pour les résidus organiques réfractaires. Les points de contrôle essentiels sont le pH, le redox, la DCO amont/aval, la concentration résiduelle en métaux par ICP, la toxicité éventuelle sur biomasse et la surveillance des sous-produits d’oxydation.

Ce cas illustre une règle générale : diluer un flux toxique ou complexé dans une station centrale rend souvent le traitement plus difficile et plus coûteux. La séparation amont, même rudimentaire, permet de traiter les polluants au bon endroit : récupération ou destruction des solvants, précipitation dédiée des métaux, puis biologie seulement sur la fraction compatible.

##### 6. Énergie : chaudières, circuits de refroidissement et centrales

##### 6.1 Besoins eau dans le cycle énergétique

Les centrales thermiques, nucléaires et industrielles sont les plus grands consommateurs d'eau en volume absolu. Les usages distincts génèrent des contraintes très différentes : l'eau de chaudière requiert une pureté extrême (absence de minéraux dissous pour éviter l'entartrage et la corrosion), tandis que les circuits de refroidissement concentrent les sels et génèrent un purge (blowdown) à traiter.

##### 6.2 Eau d'alimentation chaudières : exigences par pression

| **Pression chaudière**    | **Dureté (°f)** | **SiO2 (mg/L)** | **Conductivité (µS/cm)** | **Traitement requis**                               |
|---------------------------|-----------------|-----------------|--------------------------|-----------------------------------------------------|
| \<20 bar                  | \<0,5           | \<10            | \<300                    | Adoucissement + dégazage thermique + phosphate      |
| 20–60 bar                 | \<0,05          | \<1             | \<50                     | Déminéralisation partielle (SAC+WBA) + dégazage     |
| 60–120 bar                | \<0,01          | \<0,1           | \<10                     | Déminéralisation complète (SAC+SBA+mixte) ou RO+EDI |
| \>120 bar (supercritique) | \<0,005         | \<0,02          | \<2                      | RO double passage + EDI + polissage lit mixte       |

##### 6.3 Chaîne de traitement eau de chaudière (\>60 bar)

- Prétraitement source : adoucissement (résines SAC Na+), déchloramination (GAC), microfiltration

- RO 1er passage (10–16 bar, 75% récupération) : déminéralisation 95%, réduction SiO2

- RO 2e passage ou EDI : conductivité \<0,2 µS/cm, SiO2 \<0,02 mg/L

- Dégazage thermique (105°C) ou sous vide : O2 \<7 µg/L, CO2 \<0,5 mg/L

- Dosage correcteurs : hydrazine (N2H4) ou DEHA (déoxygénant), morpholine ou cyclohexylamine (alcalinisant volatil)

- pH condensat : 8,5–9,5 pour protection acier carbone

##### 6.4 Blowdown tours de refroidissement

Le purge (blowdown) de tours de refroidissement est concentré en Ca2+, Mg2+, SO42-, SiO2, biocides, inhibiteurs de corrosion (phosphonates). Son traitement vise soit la réduction de volume (économies eau), soit la ZLD.

- Physico-chimique : précipitation CaCO3 et Mg(OH)2 (pH 10–11) par lait de chaux → clarificateur lamellaire

- Précipitation SiO2 : ajout Mg2+ (MgO ou MgSO4) → co-précipitation silice-magnésie pH 10–11

- Membranes (UF → RO) : récupération 70–80% pour réutilisation

- ZLD (Zero Liquid Discharge) : évaporateur + cristalliseur → sel récupéré ou mis en décharge

- EPA Steam ELG 2024 ([US EPA Steam Electric 2024](https://www.epa.gov/eg/steam-electric-power-generating-effluent-guidelines-2024-final-rule)) : impose ZLD ou quasi-ZLD pour les flux FGD (flue gas desulfurization) des centrales charbon

##### 6.5 Grande centrale vs petite chaufferie industrielle

| **Critère**             | **Grande centrale (\>100 MW)**                   | **Petite chaufferie industrielle (\<5 MW)** |
|-------------------------|--------------------------------------------------|---------------------------------------------|
| Traitement alimentation | RO + EDI + lit mixte automatisé                  | Adoucisseur seul ou RO compact              |
| Contrôle qualité        | Analyseurs en ligne (conductivité, SiO2, O2, pH) | Analyses manuelles hebdomadaires            |
| Blowdown                | Traitement UF+RO+ZLD intégré                     | Blowdown rejeté réseau ou minimal           |
| Réutilisation           | Condensats récupérés \>90%                       | Condensats partiellement perdus             |
| Investissement station  | 1–10 M€                                          | 20–150 k€                                   |

##### 7. Industrie papier-carton

##### 7.1 Contexte

L'industrie papier-carton est l'une des plus consommatrices d'eau douce (1–100 m³/tonne de papier selon le procédé), mais aussi l'une des plus avancées dans la réduction de ses consommations (circuit fermé partiel). Les charges typiques comprennent : lignine (coloration), fibres, amidon, résines, et composés halogénés organiques (AOX issus du blanchiment au chlore).

##### 7.2 Polluants et contraintes

- DCO élevée (200–5 000 mg/L) et couleur intense (lignine, tanins, dérivés chlorés)

- MES : fibres cellulosiques, charges minérales (kaolin, CaCO3), pigments

- AOX (halogènes organiques adsorbables) : ECF/TCF réduit mais non nul

- DBO5/DCO ratio \<0,3 : effluents à biodégradabilité faible (récalcitrant pour la lignine)

- Colmatage résines échangeuses (pitch : extraits résineux, acides gras)

##### 7.3 Chaîne de traitement complète

| **Étape**                   | **Procédé**                                                      | **Performance**                                |
|-----------------------------|------------------------------------------------------------------|------------------------------------------------|
| Tamisage / Filtration fibre | Tamisage rotatif (0,25–1 mm) → récupération fibres               | MES grossières \<500 mg/L, valorisation fibres |
| Flottation (DAF)            | DAF avec coagulation Al2(SO4)3 ou FeCl3 (50–150 mg/L) + polymère | Abattement MES 80–90%, DCO colloïdale 50–70%   |
| Biologie anaérobie          | UASB (DCO concentrée \> 2 000 mg/L) → biogaz                     | Abattement DCO 60–70%, énergie récupérée       |
| Biologie aérobie            | Boues activées faible charge ou MBBR                             | DCO \<200 mg/L, DBO5 \<25 mg/L                 |
| Traitement couleur/AOX      | Ozonation (5–20 mg/L O3) → décoloration et réduction AOX         | Couleur -70–90%, AOX -40–60%                   |
| Filtration tertiaire        | Filtre à sable + UF                                              | MES \<5 mg/L pour recyclage interne            |
| Réutilisation eau           | Eau blanche recyclée dans circuit papetier                       | Réduction consommation 30–60%                  |
| Boues                       | Épaississement → presse à bande → incinération ou épandage       | Siccité 25–35%                                 |

##### 7.4 Coagulation-floculation dans le circuit papetier

La coagulation avant DAF est critique pour capturer les colloïdes anioniques (fibres, lignine, amidons en solution). On utilise préférentiellement :

- PAC (polyaluminium chloride) : performant en eau à faible température et pour colloïdes anioniques

- Coagulant cationique organique (polyDADMAC) : adapté aux circuits à forte conductivité (eaux blanches recycled avec beaucoup de sels)

- Bentonite + polymère cationique (programme microparticulaire) : très répandu en caisse de tête pour rétention fibres fines

##### 7.5 Grande vs petite papeterie

| **Critère**   | **Grande papeterie intégrée**               | **Petite cartonnerie/recyclage**   |
|---------------|---------------------------------------------|------------------------------------|
| Circuit eau   | Quasi-fermé, \<5 m3/t                       | 10–30 m3/t                         |
| Biologie      | UASB + boues activées + récupération biogaz | Bassin aéré, boues activées simple |
| AOX/Couleur   | Ozonation ou ClO2 de blanchiment ECF        | Traitement couleur limité          |
| Boues         | Incinération intégrée + énergie récupérée   | Plateforme de compostage externe   |
| Réutilisation | Recyclage \>80% eau de procédé              | Recyclage partiel (50–60%)         |

##### 8. Industrie textile

##### 8.1 Caractéristiques des effluents

Le textile génère certains des effluents les plus difficiles à traiter : colorants réactifs (azoïques, anthraquinoniques) à haute stabilité chimique, concentrations en sel très élevées (50–80 g/L NaCl pour le bain d'épuisement des colorants réactifs), températures 40–80°C, et DCO 500–5 000 mg/L. Le ratio DBO5/DCO est faible (\<0,2) pour les colorants non biodégradables.

##### 8.2 Chaîne de traitement complète

| **Étape**                          | **Procédé**                                                                        | **Performance / Paramètres**                               |
|------------------------------------|------------------------------------------------------------------------------------|------------------------------------------------------------|
| Équilibration/refroidissement      | Bassin tampon + échangeur thermique (récupération chaleur)                         | T \<40°C avant biologie, homogénéisation                   |
| Coagulation-floculation            | FeCl3 (80–150 mg/L) + chaux + polymère ; pH 8–9 pour précipiter colorants azoïques | Élimination 40–70% couleur, 60–80% MES                     |
| Traitement biologique              | Boues activées longue aération ou MBBR                                             | DCO 80–90%, DBO5 \<25 mg/L — les colorants peu biodégradés |
| Procédés d'oxydation avancée (AOP) | Ozonation (20–50 mg/L O3) ou réactif Fenton (H2O2/Fe2+, pH 3)                      | Décoloration 80–95% des colorants réfractaires             |
| Nanofiltration colorants           | NF (seuil 200–300 Da) : rétention colorants, perméation sel (NaCl)                 | Recyclage sel réduit la consommation 40–60%                |
| Osmose inverse finale              | RO pour concentration finale ou reuse                                              | Perméat recyclable au process                              |
| Désinfection                       | UV ou chloration légère si reuse                                                   | Conformité microbiologique                                 |
| Boues                              | Filtre-presse → incinération ou co-incinération cimenterie                         | Métaux ds colorants azoïques → DTQD possible               |

##### 8.3 Physico-chimique textile : coagulation des colorants

La coagulation-floculation des colorants est complexe car les colorants réactifs sont anioniques et très solubles. Le FeCl3 à pH 8–9 est plus efficace que l'alun car la gamme de pH est compatible avec la coprécipitation. Pour les colorants cationiques (basiques), un coagulant anionique ou un pH plus élevé est requis. En revanche, la NF est souvent préférée aux traitements chimiques pour sa sélectivité : elle retient les molécules colorantes (\>200 Da) tout en laissant passer le sel (NaCl, 58 Da), permettant un recyclage économique du sel.

##### 8.4 Grande vs petite teinturerie

| **Critère**       | **Grand groupe textile intégré**                        | **Petite teinturerie (\< 100 m3/j)**           |
|-------------------|---------------------------------------------------------|------------------------------------------------|
| AOP               | Ozonation in situ + pilotage automatique                | Réactif Fenton ou envoi filière spécialisée    |
| NF/sel recovery   | NF intégrée avec recyclage sel (économie significative) | Traitement conventionnel sans récupération sel |
| Réutilisation eau | RO + recyclage 60–80%                                   | Peu de recyclage                               |
| Boues             | Gestion intégrée, co-incinération                       | Prestataire déchets, coût élevé/m3             |

##### 9. Mines et métallurgie

##### 9.1 Drainage minier acide (AMD) — le cas central

Le drainage minier acide (AMD/ARD — Acid Rock Drainage) est généré par l'oxydation des sulfures métalliques (pyrite FeS2) au contact de l'eau et de l'oxygène. Les effluents AMD atteignent pH 2–4, avec Fe 10–9 000 mg/L, SO42- jusqu'à 16 000 mg/L, et une multitude de métaux (Cu, Zn, As, Pb, Cd, Mn). C'est l'un des défis environnementaux les plus critiques de l'industrie minière.

##### 9.2 Chaîne de traitement AMD

| **Étape**                    | **Procédé**                                                                 | **Détail / Performance**                                         |
|------------------------------|-----------------------------------------------------------------------------|------------------------------------------------------------------|
| Neutralisation primaire      | Lait de chaux Ca(OH)2 → pH 8–9 ou HDS (High Density Sludge)                 | HDS : recirculation boues 50–70% → boues plus denses (30–40% SS) |
| Précipitation Fe/Mn          | Aération + pH 7–8 : Fe2+ → Fe3+ (oxydation) → Fe(OH)3                       | Fe résiduel \<0,3 mg/L à pH 8                                    |
| Précipitation métaux         | pH 9–10 : Zn, Cu, Ni → hydroxydes ; attention Zn amphotère au-dessus pH 11  | pH maintenu pH 9,5 ± 0,2 pour Zn                                 |
| Précipitation As             | Coprécipitation FeOOH/As (ratio Fe:As\>3:1 molaire) à pH 6–8                | As résiduel \<0,1 mg/L si rapport Fe:As correct                  |
| Polissage                    | Adsorption schwertmannite ou ferrihydrite en lit fixe                       | Métaux traces (As, Sb, Se) à µg/L                                |
| Traitement biologique (HRVC) | Réacteur SRB (bactéries sulfatoréductrices) : SO42- → H2S → métaux sulfures | Réduction SO4 60–90%, pH passif, pas de réactif chimique         |
| Séparation boues             | Clarificateur + épaississeur + filtre-presse                                | Boues HDS : 30–40% TS, boues classiques 5–15%                    |
| Concentrat/ZLD               | RO pour effluents salins post-neutralisation                                | Réutilisation eau dans mine (circuit fermé)                      |

##### 9.3 HDS vs traitement conventionnel

Le procédé HDS (High Density Sludge) est la référence industrielle pour les grands sites miniers. Il diffère du traitement conventionnel par la recirculation d'une fraction de boues (40–70%) dans le réacteur de neutralisation, ce qui augmente la densité des boues (\>30% de solides vs 5–15% conventionnel) et réduit le volume de boues à gérer de 70–80%.

##### 9.4 Gestion des amphotères en AMD

Zn est le métal amphotère le plus problématique en contexte AMD. La précipitation optimale de Zn(OH)2 se situe à pH 10,0–10,5. Au-dessus de pH 11, le zincate \[Zn(OH)4\]2- se forme et le zinc redissout. En pratique, le pH de neutralisation est fixé à 9,0–9,5 pour un compromis entre précipitation du zinc et des autres métaux (As, Cu, Ni) sans atteindre la zone de redissolution. Si la concentration résiduelle en Zn est encore trop haute, on utilise la précipitation sulfure (ZnS, Ksp = 2×10-25) qui n'est pas amphotère.

##### 9.5 Grande mine vs petite exploitation

| **Critère**       | **Grande mine (\>10 000 m3/j)**                              | **Petite exploitation**                           |
|-------------------|--------------------------------------------------------------|---------------------------------------------------|
| Traitement AMD    | HDS continu automatisé + SRB passif en aval                  | Neutralisation chaux batch, bassin de décantation |
| Contrôle pH       | PID continu, pH-mètres redondants                            | Manuel ou semi-automatique                        |
| ZLD/réutilisation | Circuit fermé eau mine + RO blowdown                         | Rétention décantation naturelle                   |
| Boues             | Filtre-presse intégré, codéposition en carrière              | Évaporation bassin, stockage temporaire           |
| SRB biologique    | Réacteurs SRB actifs ou marais artificiels sulfatoreducteurs | Wetlands passifs                                  |

##### 10. Traitement de surface et galvanoplastie

##### 10.1 Contexte et réglementation

Le traitement de surface (galvanoplastie, anodisation, chromatation, décapage) génère des effluents très concentrés en métaux lourds (Cr, Ni, Cu, Zn, Cd), cyanures, et acides/bases. C'est l'un des secteurs industriels réglementés les plus exigeants. Le BREF STM est la référence européenne pour les procédés de traitement de surface des métaux et plastiques, avec un premier projet de révision annoncé en février 2025 ([EU-BRITE STM](https://bureau-industrial-transformation.jrc.ec.europa.eu/reference/surface-treatment-metals-and-plastics)).

##### 10.2 Ségrégation obligatoire des flux

La règle d'or est la ségrégation absolue des flux incompatibles. Un effluent de rinçage Cr(VI) ne doit jamais être mélangé à un effluent alcalin avant traitement, car cela consommerait de l'acide pour la réduction du Cr(VI) et créerait des risques d'emballement. Les flux typiques à séparer :

- Flux Cr(VI) (chromate, bichromate) : réduction à l'acide avant précipitation

- Flux cyanures : destruction alcaline avant tout mélange acide

- Flux métaux mixtes (rinçages Ni, Cu, Zn) : précipitation hydroxyde batch ou continu

- Flux acides concentrés (décapage) : neutralisation et récupération si possible

- Flux alcalins (dégraissage, anodisation) : neutralisation

##### 10.3 Chaîne de traitement complète

| **Flux / Étape**              | **Procédé spécifique**                                                  | **Paramètres clés**                                         |
|-------------------------------|-------------------------------------------------------------------------|-------------------------------------------------------------|
| Cr(VI) → réduction            | SO2 ou NaHSO3 à pH 2–3 : Cr(VI) → Cr(III). Potentiel redox -250 mV (Eh) | pH \<2,5 ; Eh \<-200 mV ; Cr(VI) résiduel \<0,05 mg/L       |
| Cr(III) → précipitation       | NaOH ou Ca(OH)2 → pH 8–9 : Cr(OH)3↓                                     | pH 7,5–9 ; Cr total résiduel BREF : 5–25 µg/L               |
| Cyanures → destruction        | Chloration alcaline : pH \>10,5 + NaOCl → CNO- puis CO2+N2 à pH 8       | CN- résiduel \<0,1 mg/L ; NaOCl en excès 30–50%             |
| Métaux mixtes → précipitation | NaOH + FeCl3 (50–100 mg/L) → pH 8,5–9,5 ; polymère floculant            | Ni pH 10,8 (compromis 9,5), Cu pH 8,1, Zn pH 10,1           |
| Amphotères Al/Zn              | Zn : pH 9,5 ± 0,2 (éviter \>11). Al : pH 6,5–7,5 (éviter \>8)           | pH-mètre en ligne, régulation PID automatique               |
| Chélatants (EDTA, gluconate)  | DTC polymère ou Na2S (si EDTA présent). Test : jar test avec DTC        | Concentration métal résiduelle vérifiée par ICP             |
| DAF ou décanteur lamellaire   | Flottation (DAF) ou décantation lamellaire 60° pour séparation flocs    | MES sortie \<20 mg/L                                        |
| Polissage                     | Filtre à sable + échangeur cationique pour Ni/Cu traces                 | Métaux \<50 µg/L sortie                                     |
| Boues                         | Filtre-presse (siccité 25–40%) → DTQD → incinération ou filière métaux  | Classification DTQD obligatoire si \> seuils réglementaires |
| Instrumentation               | pH en ligne (redondant), Eh, débitmètre, ICP ponctuel                   | Alarme pH \< 7 ou \> 10, registre traitements               |

##### 10.4 Focus : gestion de l'amphotérisme Al, Zn, Cr(III)

Les trois amphotères principaux en galvanoplastie sont :

- Al(III) : précipite à pH 6–7 (Al(OH)3), redissout en aluminate \[Al(OH)4\]- au-dessus de pH 8 → ne jamais dépasser pH 8 si Al doit être éliminé

- Zn : précipite à pH 9,5–10 (Zn(OH)2), redissout au-dessus de pH 11 en zincate \[Zn(OH)4\]2- → pH de travail 9,0–9,5, contrôle ± 0,2 pH

- Cr(III) : précipite à pH 7,5–9 (Cr(OH)3), amphotère modéré — redissout légèrement au-dessus de pH 10. Toujours traiter en deux étapes (réduction Cr(VI) → Cr(III) PUIS précipitation)

En cas de mélange Al + Zn (fréquent en anodisation + zingage), la fenêtre de pH commune est étroite : pH 7,5–8,0 permet une co-précipitation partielle mais laisse Al résiduel. Solution : soit deux étapes (pH 7 → sépare Al, pH 9,5 → précipite Zn), soit coprécipitation FeCl3 qui adsorbe les deux indépendamment du pH de l'hydroxyde.

##### 10.5 Grande installation vs petit atelier de galvanoplastie

| **Critère**            | **Grand site (\> 500 m3/j, \>1000 t métal/an)**              | **Petit atelier (\<50 m3/j)**                              |
|------------------------|--------------------------------------------------------------|------------------------------------------------------------|
| Ségrégation flux       | Réseaux séparés complets, cuves dédiées par flux             | Souvent 2–3 flux seulement, limites physiques              |
| Réduction Cr(VI)       | Réacteur continu avec Eh/pH automatisé, SO2 ou NaHSO3        | Batch manuel, NaHSO3                                       |
| Précipitation continue | Réacteurs à pH contrôlé, DAF automatisée                     | Batch en cuve, décanteur simple                            |
| Polissage/reuse        | NF ou RO pour recyclage eau de rinçage (zéro rejet possible) | Aucun recyclage, coût de mise en conformité élevé          |
| Boues                  | Filtre-presse + contrat filière métaux + valorisation Cu/Ni  | Prestataire élimination DTQD, coût 200–600 €/t             |
| Suivi réglementaire    | Auto-surveillance continue, rapport IED annuel               | Auto-contrôle trimestriel, ICPE déclaration/enregistrement |

##### 11. Pétrole et gaz (upstream, raffinage)

##### 11.1 Types d'effluents

Le secteur pétrolier et gazier génère deux grandes catégories d'effluents : (1) les eaux de production (produced water) — eau de gisement remontant avec les hydrocarbures, très chargée en sel (TDS 10 000–300 000 mg/L), huiles émulsionnées, BTEX, et radioactivité naturelle (NORM) ; (2) les effluents de raffinerie — eaux acides, eaux phenoliques, huiles émulsionnées, sulfures, ammoniaque.

##### 11.2 Chaîne de traitement raffinerie

| **Étape**                   | **Procédé**                                                                | **Performance / Norme**                           |
|-----------------------------|----------------------------------------------------------------------------|---------------------------------------------------|
| Séparateur API              | Décanteur gravitaire horizontal (Standard API 421) ; huile libre flottante | Huile libre \< 50–200 mg/L en sortie, MES -33–68% |
| DAF ou DGF                  | Flottation air dissous (DAF) ou gaz (DGF) avec coagulant                   | Huile émulsionnée \<50 mg/L, MES \<50 mg/L        |
| Stripping H2S/NH3           | Tour de stripping vapeur : pH 8–9 pour H2S, pH \>11 pour NH3               | H2S résiduel \<50 mg/L, NH3 \<50 mg/L             |
| Traitement biologique       | Boues activées aération prolongée (CAS) ou MBR                             | COD \<100 mg/L, phénols \<0,1 mg/L                |
| Filtration noix de grenoble | Filtre hydrophobe (walnut shell) pour huile résiduelle                     | Huile \<10 mg/L                                   |
| Tertiaire / Réutilisation   | UF + RO : eaux récupérées pour utilité ou réinjection gisement             | TDS adapté au gisement                            |

##### 11.3 Eaux de production (produced water)

Le traitement des eaux de production est dimensionné pour la réinjection en gisement (augmentation de pression, récupération assistée) ou le déversement en mer (offshore, norme OSPAR : \<30 mg/L d'huile dispersée). La chaîne typique : hydrocyclones → flotation → filtres → RO (si réinjection douce) ou injection direct (si réinjection même gisement/salinité).

##### 11.4 Grande raffinerie vs petite plateforme

| **Critère**    | **Grande raffinerie (\>5 000 m3/j)**                  | **Petite plateforme / terminal**      |
|----------------|-------------------------------------------------------|---------------------------------------|
| Séparateur API | Multi-unités, automatisé, récupération huile continue | Un séparateur, curage manuel          |
| Biologie       | Boues activées + nitrification/dénitrification        | Cellule de contact ou MBR compact     |
| NORM           | Gestion réglementée in situ                           | Évacuation déchets radioactifs agréés |
| Réutilisation  | Eaux recyclées pour utility, vapeur, refroidissement  | Minimal                               |

##### 12. Sidérurgie et métaux ferreux

##### 12.1 Effluents et contraintes

La sidérurgie (hauts fourneaux, aciéries à l'oxygène, laminoirs) génère des eaux de refroidissement contaminées en huiles, solides en suspension (calamine, poussières), zinc (revêtements), et phénols (eaux de gaz de cokerie). Le BREF FMP (2022) est la référence européenne pour la transformation des métaux ferreux ([JRC FMP 2022](https://publications.jrc.ec.europa.eu/repository/handle/JRC131649)).

##### 12.2 Chaîne de traitement

| **Source**                  | **Polluants principaux**                           | **Traitement spécifique**                                             |
|-----------------------------|----------------------------------------------------|-----------------------------------------------------------------------|
| Laminoir à chaud            | Calamine (Fe3O4), huile d'émulsion (5–50 mg/L), SS | Décanteur lamellaire + DAF ou filtres à sable, reuse en circuit fermé |
| Décapage acide              | Fe2+, HCl ou H2SO4, Zn (galvanisation)             | Neutralisation Ca(OH)2 → précipitation Fe(OH)3 à pH 8, décanteur      |
| Zn dissous (galvanisation)  | Zn2+ 5–100 mg/L, pH acide                          | Précipitation hydroxyde pH 9,5 (attention amphptère \>11)             |
| Gaz de cokerie (si présent) | Phénols, NH3, cyanures, thiocyanates               | Stripping NH3 → phénols bioextraction ou oxydation → biologie         |
| Eau de refroidissement      | Peu chargée, risque légionelles                    | Biocides, chromates interdits → phosphonates + UV/Cl2                 |
| Boues calamine              | Fe3O4, huile, MES                                  | Filtre-presse → réintégration four comme charge ferreuse              |

##### 12.3 Grande aciérie vs petite fonderie

| **Critère**    | **Grande aciérie intégrée**                     | **Petite fonderie/atelier**           |
|----------------|-------------------------------------------------|---------------------------------------|
| Circuits eau   | Circuits fermés pour 95% des eaux de process    | Circuits partiels, pertes importantes |
| Traitement Zn  | Précipitation continue automatisée, pH contrôlé | Batch, contrôle moins précis          |
| Boues calamine | Réutilisées in situ (four)                      | Envoyées ferrailleur ou décharge      |
| ZLD            | Possible pour circuits concentrés               | Rarement atteint                      |

##### 13. Hôpitaux et laboratoires

##### 13.1 Spécificité des effluents hospitaliers

Les eaux usées hospitalières (EUH) diffèrent fondamentalement des eaux usées domestiques par la présence de : bactéries multi-résistantes (BMR), antibiotiques, cytotoxiques (chimiothérapies — agents alkylants, platines), agents de contraste iodés (ICM : iopamidol, iobitridol, concentration 1–100 µg/L), produits de désinfection (glutaraldéhyde, produits chlorés), et radioéléments à courte période (médecine nucléaire). La consultation Procure4Health (2024) résume l'état des connaissances européennes.

##### 13.2 Chaîne de traitement recommandée

| **Étape**                 | **Procédé**                                                                                                       | **Cibles**                                          |
|---------------------------|-------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------|
| Collecte séparée          | Flux radioactifs (nucléaire) → bassin décroissance (10 demi-vies). Cytotoxiques → collecte séparée + incinération | Radioactivité, agents cytotoxiques                  |
| Prétraitement             | Dégrillage fin, dessablage                                                                                        | MES grossières                                      |
| MBR (Membrane Bioreactor) | Biomasse à haute concentration (8–12 g MVSB/L) + UF 0,04 µm                                                       | BMR \<1 UFC/mL, DCO \<20 mg/L, MES \<1 mg/L         |
| Désinfection avancée      | UV (254 nm, dose 40–60 mJ/cm2) + PAA (peracétate, 5–10 mg/L)                                                      | Inactivation virus, spores, BMR 4–6 log             |
| AOP micropolluants        | Ozonation (5–15 mg/L O3) + GAC post-ozone (EBCT 10–20 min)                                                        | ICM -80–95%, antibiotiques -90%, phénols            |
| Azide de sodium (NaN3)    | Collecte séparée + incinération haute température (\>850°C)                                                       | Azide → HN3 toxique à faible pH, risque explosion   |
| Boues MBR                 | Déshydratation + incinération si contamination BMR confirmée                                                      | Biosécurité                                         |
| Instrumentation           | Turbidité en ligne, débit UV, pH, NH4-N                                                                           | Alarme si turbidité \> 0,5 NTU (intégrité membrane) |

##### 13.3 Laboratoires de recherche et analyses

Les laboratoires génèrent des volumes faibles mais très concentrés : solvants chlorés (DCM, chloroforme), solvants organiques polaires (acétonitrile, méthanol, acétone), acides minéraux concentrés, métaux (Hg du laboratoire classique !), et réactifs biologiques (OGM). La gestion est quasi exclusivement ségrégative : collecte dans conteneurs homologués par famille chimique, évacuation par prestataire agrée (DTQD). Un traitement in situ minimal (neutralisation, précipitation Hg2+ par NaS) peut exister mais reste marginal.

##### 13.4 Grand CHU vs petite clinique

| **Critère**         | **Grand CHU (\>5 000 lits)**          | **Petite clinique (\<200 lits)**      |
|---------------------|---------------------------------------|---------------------------------------|
| Traitement          | MBR + UV + O3/GAC on-site             | Rejet réseau municipal (surveillance) |
| Radioactifs         | Bassin décroissance in situ           | Stockage fûts + prestataire agréé     |
| Cytotoxiques        | Collecte et incinération sous contrat | Collecte et incinération sous contrat |
| Coût investissement | 1–5 M€                                | Non rentable — sous-traitance         |

##### 14. Data centers

##### 14.1 Eau et refroidissement

Les data centers hyperscales (\>10 MW) consomment d'importants volumes d'eau dans leurs tours de refroidissement (évaporation pour dissiper la chaleur des serveurs). L'ASCE (2024) rapporte que certains grands centres peuvent consommer plusieurs millions de gallons/jour. Le blowdown (purge) des tours représente le principal effluent à traiter.

##### 14.2 Blowdown des tours de refroidissement — traitement

Le blowdown de tour est concentré en minéraux (Ca, Mg, SiO2, SO42-), biocides (isothiazolones, DBNPA), et inhibiteurs de corrosion (phosphonates, molybdates). Le ratio de concentration (COC — Cycle of Concentration) est typiquement 3–6, ce qui concentre d'autant les sels.

| **Étape**                | **Procédé**                                                             | **Performance**                                         |
|--------------------------|-------------------------------------------------------------------------|---------------------------------------------------------|
| Clarification            | Coagulation-floculation (PAC 20–50 mg/L) + décanteur lamellaire         | MES, turbidité, phosphonates partiels                   |
| UF                       | Ultrafiltration 0,01–0,1 µm                                             | MES \<0,1 NTU, colloïdes, bactéries                     |
| RO                       | Osmose inverse (75–80% récupération)                                    | TDS -95%, perméat réutilisé en tour ou process          |
| Traitement concentrat RO | Réacteur lit fluidisé (Crystallizer) : précipitation SiO2, CaCO3, CaSO4 | Dés-encrustage contrôlé, récupération eau jusqu'à \>95% |
| ZLD / near-ZLD           | Évaporateur + cristalliseur mécanique (MVR) si objectif ZLD             | Zéro liquide rejeté, sels récupérés                     |
| Réutilisation biocides   | Analyse résiduel biocide dans perméat RO avant réutilisation            | Prévention prolifération Legionella                     |

##### 14.3 Alternatives au refroidissement par eau

Les grands opérateurs (Microsoft, Google, Meta) investissent dans le refroidissement par immersion en liquide diélectrique (sans évaporation d'eau) et le free cooling (air froid extérieur), qui réduisent radicalement la consommation d'eau. L'indice PUE (Power Usage Effectiveness) et WUE (Water Usage Effectiveness, litres/kWh IT) sont les KPI sectoriels.

##### 14.4 Grand datacenter vs petite salle serveurs

| **Critère**         | **Hyperscale (\>10 MW)**                           | **Salle serveurs PME (\<0,5 MW)**            |
|---------------------|----------------------------------------------------|----------------------------------------------|
| Refroidissement     | Tours évaporatives grandes, chillers, free cooling | Climatisation DX classique (pas de tour eau) |
| Traitement blowdown | UF+RO+ZLD ou near-ZLD                              | Pas de traitement (volume négligeable)       |
| WUE                 | 0,5–2 L/kWh (optimisé)                             | 0 L/kWh (air, pas d'eau)                     |
| Investissement eau  | 1–20 M€ selon taille et objectif ZLD               | Nul                                          |

##### 15. Synthèse comparative par secteur

##### 15.1 Vue d'ensemble des chaînes de traitement

| **Secteur**          | **Polluants dominants**               | **Physico-chimique**                             | **Biologie**                 | **Finition / Reuse**      | **ZLD possible**     |
|----------------------|---------------------------------------|--------------------------------------------------|------------------------------|---------------------------|----------------------|
| Agroalimentaire      | DCO, FOG, MES, N, P                   | DAF + coag/flocc                                 | Boues activées / MBBR / UASB | UV, recyclage partiel     | Rare                 |
| Pharmaceutique       | API, solvants, BMR, COT               | Coag + PAC adsorbant                             | MBR                          | O3+GAC, UV/PAA            | Non                  |
| Semiconducteurs      | F-, As, Cu, NH4+, azoles              | Précipitation CaF2, hydroxyde                    | Stripping, nitrification     | UF+RO, reuse process      | Partiel              |
| Chimie / Pétrochimie | DCO réfractaire, métaux, solvants     | Coag FeCl3, précipitation métaux, Fenton         | Boues activées / UASB        | GAC, NF                   | Partiel (ZLD salins) |
| Énergie / Chaudières | Ca, Mg, SiO2, O2, sel                 | Adoucissement, précipitation Ca/Mg               | Non                          | RO+EDI, lit mixte         | Oui (EPA 2024)       |
| Papier-carton        | DCO, MES fibre, AOX, couleur          | DAF coag Al/Fe, alun                             | UASB + boues activées        | Ozonation, UF             | Partiel              |
| Textile              | Colorants, sel, DCO, T°               | Coag FeCl3, Fenton                               | Boues activées               | NF (sel recovery), RO     | Partiel              |
| Mines AMD            | Acidité, Fe, SO42-, Zn, As            | HDS Ca(OH)2, précipitation métaux                | SRB biologiques              | Adsorption, RO            | Objectif mine        |
| Galvanoplastie       | Cr(VI), CN-, Ni, Cu, Zn               | Réduction Cr(VI), destruction CN-, précipitation | Non (ou minimal)             | NF/RO reuse rinçage       | Possible rinçage     |
| Pétrole-gaz          | Huiles émulsionnées, BTEX, H2S        | API + DAF, précipitation Fe                      | Boues activées, phénols      | Filtres noix grenoble, RO | Injection gisement   |
| Sidérurgie           | Calamine, huile, Zn, phénols          | Décanteur lamellaire, précipitation Fe/Zn        | Biologie (phénols, cokerie)  | Circuit fermé             | Partiel circuits     |
| Hôpitaux             | BMR, antibiotiques, cytotoxiques, ICM | Coagulation limité, décroissance radio           | MBR                          | UV+PAA, O3+GAC            | Non                  |
| Data centers         | Ca, Mg, SiO2, biocides (CTBD)         | Coag + RO blowdown                               | Non                          | ZLD/near-ZLD              | Oui (hyperscales)    |

##### 15.2 Indicateurs de choix technologique

| **Critère de choix**                  | **Technologie favorisée**                                  | **Technologie défavorisée**             |
|---------------------------------------|------------------------------------------------------------|-----------------------------------------|
| DCO élevée + biodégradable            | Biologie aérobie/anaérobie + UASB                          | Physico-chimique seul (coûteux)         |
| DCO réfractaire (solvants, colorants) | AOP (ozone, Fenton) + GAC                                  | Biologie seule insuffisante             |
| Métaux lourds élevés                  | Précipitation hydroxyde/sulfure + DAF                      | Biologie (inhibition)                   |
| Chélatants présents                   | DTC ou Na2S ou Fenton pré-oxydation                        | NaOH seul (inefficace sur complexes)    |
| Amphotères (Al, Zn)                   | Contrôle pH précis + surveillance Eh                       | NaOH à la hâte sans pH-mètre en ligne   |
| Débit \> 5 000 m3/j                   | Traitement continu, bioréacteurs                           | Batch (coût opération trop élevé)       |
| Débit \< 50 m3/j                      | MBR compact, modules préfabriqués                          | Infrastructure centralisée lourde       |
| Objectif ZLD                          | RO + évaporateur + cristalliseur MVR                       | Traitement biologique seul              |
| Reuse eau de process                  | UF + RO + désinfection UV                                  | Traitement biologique simple            |
| Chargement solides \> 5 000 mg/L MES  | DAF, décanteur lamellaire, filtres presse                  | Décanteur simple (faible densité flocs) |
| Température \> 40°C                   | Prérefroidissement avant biologie, UASB thermophile (55°C) | Boues activées mésophile directement    |

##### 15.3 pH optimaux de précipitation des métaux par hydroxyde

| **Métal** | **pH opt. précipitation** | **Zone amphotère**      | **Ksp hydroxyde** | **Alternative sulfure**           |
|-----------|---------------------------|-------------------------|-------------------|-----------------------------------|
| Cu2+      | 8,1                       | Peu prononcé            | 2×10⁻¹⁹           | CuS : Ksp 6×10⁻³⁷ (si chélaté)    |
| Cr(III)   | 7,5–9                     | Oui, \>pH 10 (chromite) | 6,3×10⁻³¹         | Peu usité                         |
| Zn2+      | 10,1                      | Oui, \>pH 11 (zincate)  | 6,86×10⁻¹⁷        | ZnS : Ksp 2×10⁻²⁵ — pas amphotère |
| Al3+      | 6–7                       | Oui, \>pH 8 (aluminate) | 1,3×10⁻³³         | Pas de précipitation sulfure      |
| Ni2+      | 10,8                      | Faible                  | 5,48×10⁻¹⁶        | NiS : Ksp 3×10⁻²¹                 |
| Cd2+      | 11,0                      | Faible                  | 7,2×10⁻¹⁵         | CdS : Ksp 8×10⁻²⁸                 |
| Fe3+      | 3,5                       | Très faible             | 2,8×10⁻³⁹         | FeS2 stable                       |
| Fe2+      | 8,5                       | Non                     | 8×10⁻¹⁶           | FeS : Ksp 6×10⁻¹⁹                 |
| Pb2+      | 9,5                       | Modéré (\>pH 12)        | 1,2×10⁻²⁰         | PbS : Ksp 3×10⁻²⁸                 |
| Hg2+      | 7–9                       | Faible                  | 3×10⁻²⁶           | HgS : Ksp 1,6×10⁻⁵²               |

*Données de solubilité : compilées à partir de Water Specialists Technologies (2024) et Applied Mechtech/Université du Maryland. Les Ksp sont indicatifs à 25°C — la température, la force ionique, et la présence de complexants modifient les valeurs effectives.*

##### 16. Instrumentation, pilotage et exploitation

##### 16.1 Instruments clés par paramètre

| **Paramètre**          | **Technologie de mesure**                                | **Fréquence / Application**                                    |
|------------------------|----------------------------------------------------------|----------------------------------------------------------------|
| pH                     | Électrode de verre (redondance recommandée)              | En continu — neutralisation, précipitation métaux              |
| Potentiel redox (Eh)   | Électrode Pt/AgCl                                        | En continu — réduction Cr(VI), contrôle sulfure, oxydation CN- |
| Conductivité           | Capteur torique (2 ou 4 électrodes)                      | En continu — qualité eau de process, contrôle RO/EDI           |
| Oxygène dissous        | Optique (luminescence) ou électrochimique                | En continu — contrôle aération biologie, dégazage chaudière    |
| Turbidité              | Néphélométrie (NTU)                                      | En continu — contrôle intégrité membranes, clarification       |
| DCO / TOC              | Analyseur UV+persulfate (TOC en ligne) ou réacteur Cr    | Hebdomadaire (labo) ou en continu (grand site)                 |
| NH4-N                  | ISE (ion selective electrode) ou photométrie             | En continu — nitrification, alerte charge azotée               |
| Métaux (Cu, Zn, Ni...) | ICP-MS / ICP-OES (labo) ou stripping voltammetry in situ | Journalier (labo) ou continu (voltammetrie)                    |
| Débit                  | Débitmètre électromagnétique ou Doppler ultrason         | En continu — bilan matière, dosage réactif proportionnel       |
| Niveau boues           | Ultrason ou capteur à turbidité différentielle           | En continu — déclenchement recirculation/purge boues           |

##### 16.2 Automatisation et contrôle

- Boucles PID pH : neutralisation automatique avec capteur dual, seuils d'alarme pH \<6 et \>10 (rejet réglementaire)

- Dosage proportionnel au débit (rapport de proportionnalité coagulant/débit mesuré) : évite sur- ou sous-dosage

- SCADA : journalisation continue, exports réglementaires automatisés (rapport auto-surveillance)

- Télégestion : pour les installations décentralisées (petites stations) — alarme SMS/email, intervention à distance

- SPC (Statistical Process Control) : surveillance des dérives sur pH, conductivité, turbidité — anticipation des pannes

##### 16.3 Gestion des boues

| **Type de boue**                | **Origine**                               | **Traitement recommandé**                                        | **Valorisation**                                                 |
|---------------------------------|-------------------------------------------|------------------------------------------------------------------|------------------------------------------------------------------|
| Boues biologiques               | Boues activées, MBR                       | Épaississement + déshydratation (filtre-presse ou centrifugeuse) | Épandage agricole (si conformité), compostage, méthanisation     |
| Boues physico-chimiques métaux  | Précipitation hydroxyde/sulfure           | Filtre-presse (siccité 25–40%)                                   | DTQD si métaux \> seuils → filière agréée, récupération Cu/Ni/Zn |
| Boues DAF (flottation)          | DAF agroalimentaire, papier               | Épaississement + déshydratation                                  | Méthanisation si faible teneur métaux                            |
| Gâteaux de boues galvanoplastie | Précipitation métaux (Cr, Ni, Cu, Zn, Cd) | Filtre-presse haute pression (40 bar)                            | DTQD obligatoire, valorisation métallurgique si possible         |
| Boues HDS (AMD)                 | Neutralisation Ca(OH)2 eau acide minière  | HDS 30–40% TS — déshydratation naturelle ou mécanique            | Co-disposition avec stériles miniers                             |
| Résidus ZLD                     | Cristallisation sel après RO/évaporation  | Conditionnement en big bag                                       | Sel industriel ou mise en décharge ISDD                          |

##### 17. Conclusion et perspectives

Le traitement des eaux industrielles se définit toujours par la nature des polluants et les objectifs de rejet ou de réutilisation — il n'existe pas de chaîne universelle. Cependant, plusieurs tendances transversales se dessinent à l'horizon 2030 :

- Fermeture des circuits (ZLD/near-ZLD) : tendance forte, portée par la raréfaction des ressources en eau, les évolutions réglementaires (EPA Steam ELG 2024, révision IED) et l'économie des coûts de rejet. Les membranes (UF, NF, RO) et l'évaporation MVR en sont les moteurs techniques.

- Physico-chimie intelligente : l'automatisation du contrôle pH/Eh et le dosage adaptatif des coagulants et floculants réduisent la consommation de réactifs de 20–40% sur les sites avancés.

- MBR généralisé pour effluents complexes : le bioréacteur à membranes s'impose pour les effluents pharmaceutiques, hospitaliers et pétrochimiques où la qualité du perméat (MES \<1 mg/L) est indispensable pour le polissage ou la réutilisation.

- AOP ciblés : l'ozonation couplée au GAC (procédé O3/GAC) s'impose pour les micropolluants (médicaments, ICM, hormones) dans les effluents hospitaliers et pharmaceutiques.

- Économie circulaire des boues et métaux : la valorisation des boues riches en Cu, Ni ou Zn via des filières métallurgiques se développe, réduisant le volume de déchets DTQD et générant une valeur économique.

- Différentiation grande/petite installation : la digitalisation et la modularisation réduisent l'écart de performance entre grands sites et PME. Les solutions skid-mounted (MBR compact, module RO, station physico-chimique package) permettent aux petites installations d'accéder à des technologies autrefois réservées aux grands sites.

*Ce dossier s'appuie sur les sources réglementaires les plus récentes disponibles à mai 2026 : BREF STM Draft 1 (Février 2025), EPA Steam ELG 2024 Final Rule, BREF FMP 2022, BREF FDM 2019, BREF CWW 2016. Les valeurs numériques citées (concentrations, rendements, coûts indicatifs) sont issues de ces références et de publications à comité de lecture indexées PMC/ACS.*

## Partie IV — Compléments opérationnels, bibliographie métier et pistes d’enrichissement

Cette partie transforme l’ouvrage en outil d’ingénierie appliquée. Elle rassemble les compléments proposés dans la bibliothèque métier fournie, les relie aux sources publiques disponibles et précise les points à vérifier avant toute intégration dans un cahier des charges, une note de calcul ou une offre technique. Les liens de bibliothèque privée fournis par l’utilisateur sont conservés comme références internes à consulter ; les citations vers les sources publiques sont utilisées lorsque l’information doit être opposable ou réutilisable hors de ce contexte.

### Préambule opérationnel ajouté — exploitation, modélisation, conformité

Une station moderne doit être conçue comme un système piloté et auditable. Les capteurs en ligne usuels incluent pH, ORP/redox, température, conductivité, turbidité, oxygène dissous, UV254, chlore résiduel, ammonium, nitrates, débits, niveaux, pressions, PTM membranaire et consommations électriques. Ces données doivent alimenter un SCADA ou une GTC permettant le suivi des dérives, la traçabilité des incidents, la maintenance préventive et la justification réglementaire.

Les boucles de contrôle les plus utiles sont le réglage pH par acide/base, le dosage coagulant asservi à la turbidité ou à l’UV254, l’aération pilotée par O₂ dissous ou NH₄, la purge de refroidissement asservie à la conductivité, et le déclenchement des lavages membranes par flux normalisé ou PTM. Le traitement intelligent de l’eau ne consiste pas seulement à ajouter de l’automatisation : il exige des indicateurs calculés simples, robustes et compris par les opérateurs, comme charge volumique, rendement DCO/MES/N/P, kWh/m³, kgMS/j, dose réactif par kg polluant éliminé, coût €/m³ et alarme de dérive.

Les outils de modélisation doivent être utilisés comme appui à la décision et non comme substitution aux essais. PHREEQC est pertinent pour la spéciation, les précipitations et la stabilité calco-carbonique ; BioWin, GPS-X ou équivalents permettent d’affiner SRT, nitrification, production de boues et besoins en oxygène ; les essais jar-test, BMP, pilote DAF, pilote membranes et tests de biodégradabilité restent indispensables pour caler les hypothèses. Les modèles doivent être recalibrés périodiquement à partir de données terrain.

Sur le plan économique, le CAPEX doit toujours être complété par un OPEX détaillé : énergie, réactifs, consommables, membranes, résines, charbon actif, polymères, gestion des boues, concentrats, main-d’œuvre, maintenance et contrôles analytiques. Les ordres de grandeur ne suffisent pas pour décider : il faut tester la sensibilité au débit, à la charge, à la température, au coût de l’énergie, à la siccité des boues et au prix d’élimination des déchets.

L’exploitation quotidienne doit être formalisée par checklists. Les tâches de base incluent le relevé des volumes, pH, conductivité, DCO/COT si disponible, turbidité ou MES, consommations de réactifs, état des pompes, agitateurs, aérateurs, systèmes d’extraction de boues, alarmes et sécurité. Les contrôles hebdomadaires ou mensuels doivent inclure jar-tests de contrôle, calibration des instruments, bilan boues, MVS/SVI pour biologie, CIP membranes, test des sécurités H₂S ou chlore, revue des non-conformités et mise à jour des consignes.

La conformité environnementale repose sur trois piliers : connaître les prescriptions applicables, mesurer régulièrement les paramètres réglementés, et conserver une traçabilité exploitable. En France, les installations industrielles relèvent souvent d’arrêtés préfectoraux ICPE et des meilleures techniques disponibles issues des BREF/BAT européens. Le renforcement des exigences sur micropolluants, PFAS, microplastiques, énergie et récupération de ressources doit être intégré dans les audits et dans les scénarios de modernisation.

### 1. Audit critique du document et priorités d’enrichissement

Le document couvre déjà les grandes familles de procédés, mais il gagne à être enrichi par quatre couches supplémentaires : données économiques, retours d’expérience industriels, protocoles d’essais, et veille réglementaire européenne récente. La directive européenne révisée sur les eaux résiduaires urbaines renforce notamment la couverture des petites agglomérations, le traitement des nutriments, les micropolluants, le principe pollueur-payeur, la neutralité énergétique et la récupération de ressources comme le phosphore ([Commission européenne](https://environment.ec.europa.eu/news/new-rules-urban-wastewater-management-set-enter-force-2024-12-20_en)).

| Axe à renforcer | Pourquoi c’est important | Ajout recommandé |
|---|---|---|
| Économie des procédés | Un procédé performant peut être non viable si énergie, boues, réactifs ou membranes dominent l’OPEX | Ajouter CAPEX/OPEX indicatifs, sensibilité à la charge, coûts de résidus |
| Retours d’expérience | Les problèmes réels viennent souvent du prétraitement, des pics de charge, du colmatage, des sous-dosages et des défauts d’exploitation | Ajouter cas DAF agroalimentaire, Biobed/UASB/EGSB, MBR, membranes et AOP |
| Boues et résidus | Les boues physico-chimiques, biologiques, concentrats OI et médias PFAS déterminent souvent le coût global | Ajouter réduction, séchage, valorisation, filières déchets dangereux |
| Réglementation | Les contraintes ERU, PFAS, micropolluants, réutilisation et rejets industriels évoluent rapidement | Ajouter veille UE 2024/3019, DCE, arrêtés français, BREF/BAT |
| Outils numériques | Les choix de pH, précipitation, biologie, membranes et coûts doivent être simulés et suivis | Ajouter PHREEQC, BioWin, GPS-X, SCADA, capteurs en ligne |

### 2. Procédés physico-chimiques à détailler davantage

#### 2.1 Coagulation, floculation et polymères

La coagulation-floculation doit être présentée comme une opération de déstabilisation colloïdale suivie d’une croissance contrôlée des flocs. Les mécanismes dominants sont la neutralisation de charge, le balayage par précipité hydroxyde, le pontage polymérique et la capture dans un floc minéral. Les polymères doivent être traités séparément des coagulants minéraux : un polymère peut améliorer la taille, la densité et la résistance mécanique du floc, mais un surdosage peut restabiliser les particules ou produire des boues collantes. Les doses usuelles doivent rester des fourchettes de départ, à confirmer par jar-test, car l’optimum dépend de la DCO colloïdale, des huiles, du pH, de la conductivité, de la température et de la charge surfacique.

| Élément | Valeurs de départ à tester | Points d’attention |
|---|---:|---|
| FeCl₃ | 10–100 mg/L selon turbidité, DCO colloïdale et FOG | Abaisse le pH, augmente chlorures et boues ferriques |
| Sels d’aluminium / PAC | 10–80 mg/L | Fenêtre pH plus étroite, risque d’aluminium résiduel |
| Polymère cationique | 0,1–2 mg/L | Utile sur colloïdes organiques négatifs et boues DAF |
| Polymère anionique | 0,1–2 mg/L | Souvent utilisé après coagulant minéral pour grossir les flocs |
| Temps mélange rapide | 30–120 s | Suffisant pour dispersion, trop long peut casser les premiers noyaux |
| Floculation lente | 10–30 min | Ajuster G et Gt selon taille/floc résistance |

Références internes à exploiter : *Handbook of Industrial Water Soluble Polymers* de P. A. Williams pour les polymères hydrosolubles ([bibliothèque fournie](https://www.lechatbot.fr/library/019a254d-82f6-70e3-ae3b-1ab648dcff9e)), *Water Chemistry* de Mark M. Benjamin pour les équilibres chimiques et produits de solubilité ([bibliothèque fournie](https://www.lechatbot.fr/library/01996c3b-6510-7660-8498-c180c328a706)), et le *Mémento Technique de l’Eau* pour les protocoles de jar-test et la pratique industrielle ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)).

#### 2.2 Protocole de jar-test renforcé

Le jar-test doit être documenté comme un outil de décision, pas comme un simple essai de laboratoire. Il sert à définir la zone de pH, la dose de coagulant, le type et la dose de polymère, le comportement des boues, la vitesse de décantation/flottation et la robustesse face aux variations d’effluent.

1. Prélever un échantillon représentatif, idéalement composite sur plusieurs heures si l’effluent varie.
2. Mesurer pH, conductivité, température, turbidité, MES, DCO soluble/particulaire, alcalinité et, si besoin, métaux.
3. Préparer six béchers identiques, par exemple avec un gradient FeCl₃ de 10, 20, 40, 60, 80 et 100 mg/L.
4. Ajuster le pH par séries séparées si la neutralisation est dimensionnante.
5. Mélange rapide 30–120 s, puis floculation lente 10–30 min.
6. Ajouter le polymère en fin de mélange rapide ou au début de la floculation lente, à 0,1–2 mg/L selon la matrice.
7. Laisser décanter 15–30 min ou simuler une DAF si l’objectif est la flottation.
8. Comparer turbidité surnageant, DCO filtrée, métaux dissous, volume de boues, vitesse de clarification, floc résistant et coût réactif.

La dose industrielle ne doit pas être déduite mécaniquement du meilleur bécher. Il faut appliquer une marge de robustesse et vérifier la pompabilité, le stockage des réactifs, la production de boues, le risque de corrosion, la sécurité chimique et la qualité de l’effluent sur plusieurs campagnes.

#### 2.3 Précipitation à l’ettringite pour sulfates

La précipitation à l’ettringite est une option à ajouter pour les effluents riches en sulfates lorsque la simple précipitation au calcium ne suffit pas ou produit trop de gypse. Le principe consiste à former une phase sulfo-aluminate calcique hydratée en milieu basique, typiquement avec apport de calcium et d’aluminium à pH élevé. Cette voie peut être pertinente pour des eaux minières, effluents de neutralisation, lixiviats industriels ou eaux fortement sulfatées, mais elle impose une gestion stricte du pH, de l’aluminium résiduel et des boues minérales.

Référence interne à exploiter : article `s13201-022-01748-7.pdf` sur la précipitation à l’ettringite ([bibliothèque fournie](https://www.lechatbot.fr/library/01996c3b-6510-7660-8498-c180c328a706)).

### 3. Décantation, flottation et retours d’expérience agroalimentaires

La DAF doit être traitée comme une combinaison de chimie et d’hydraulique. Les performances dépendent autant de la coagulation/floculation que du rapport air/solides, de la taille des microbulles, du recyclage pressurisé, du temps de contact, de la raclage des boues flottées et de l’absence de cisaillement destructeur en amont. Dans l’agroalimentaire, la DAF est souvent le verrou de robustesse car elle protège la biologie contre les graisses, huiles, MES, protéines et pics de DCO.

| Paramètre DAF | Fourchette de conception | Commentaire d’exploitation |
|---|---:|---|
| Taille microbulles | 20–100 µm | Plus fin favorise l’attachement aux flocs, mais dépend du saturateur |
| Recyclage pressurisé | 15–50 % du débit | À ajuster selon MES/FOG et densité des flocs |
| Rapport air/solides | 0,01–0,05 | Ordre de grandeur de départ, à caler par pilote |
| FeCl₃/PAC | 20–100 mg/L | Très variable selon FOG, protéines, pH et alcalinité |
| Polymère | 0,5–2 mg/L | Trop de polymère peut créer des boues collantes ou flottées instables |
| Objectifs usuels | MES 80–95 %, FOG 90–99 % | DCO abattue surtout si DCO particulaire/colloïdale |

Références internes à exploiter : *Fundamentals of Wastewater Flotation* pour les critères de DAF ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)) et notice d’exploitation d’une station agroalimentaire type Danone pour retour d’expérience DAF/coagulation ([bibliothèque fournie](https://www.lechatbot.fr/library/aac890d1-71c6-4346-836b-b122ebe71987)).

### 4. Membranes, MBR et prétraitement anti-colmatage

Les membranes doivent être décrites non seulement par leur seuil de coupure, mais aussi par leur rôle dans une filière : barrière particulaire, production d’eau de process, recyclage, protection OI, polissage micropolluants, ou stabilisation d’un traitement biologique. L’EPA décrit le MBR comme une combinaison de traitement biologique et de séparation membranaire qui produit un perméat faible en MES, DBO, bactéries et nutriments, facilitant la désinfection ou la réutilisation selon les permis de rejet ([US EPA MBR](https://www.epa.gov/sustainable-water-infrastructure/membrane-bioreactors-wastewater-management-fact-sheet)).

| Technologie | Rôle principal | Risque dominant | Prétraitement recommandé |
|---|---|---|---|
| MF | Bactéries, MES, préfiltration | Colmatage particulaire | Tamisage fin, coagulation si colloïdes |
| UF | Colloïdes, macromolécules, pré-OI | Colmatage organique et biofouling | Tamis 0,5–1 mm, contrôle graisses, nettoyage chimique |
| NF | Dureté, sels divalents, colorants, micropolluants | Scaling, concentrat | Antitartre, clarification, contrôle SDI |
| OI | Désalage, PFAS, micropolluants, eau de process | Scaling, biofouling, concentrat | UF/MF amont, chlore déchloré, antitartre |
| MBR | Biologie compacte + séparation solide/liquide | Colmatage membrane, énergie air scour | Tamisage fin, égalisation, contrôle FOG |

Un retour d’expérience important à intégrer est que le colmatage n’est pas toujours un problème de membrane : il vient souvent d’un prétraitement absent ou insuffisant, de débris, d’une surcharge hydraulique, d’une mauvaise égalisation, d’une graisse mal séparée ou d’une stratégie de nettoyage trop tardive. Le cas Orangina/Biobed mentionné dans la bibliothèque doit être utilisé comme exemple de diagnostic : ajout d’un tamis en amont, correction des fuites et maîtrise de la surcharge avant d’attribuer le problème au réacteur lui-même ([bibliothèque fournie](https://www.lechatbot.fr/library/aac890d1-71c6-4346-836b-b122ebe71987)).

### 5. Procédés biologiques aérobies et anaérobies

#### 5.1 Boues activées, MBR et dysfonctionnements

Le traitement biologique doit inclure une section “exploitation et pathologies” : foisonnement, mousses, perte de boues, nitrification instable, inhibition toxique, carence nutritive, déficit d’oxygène et charge de choc. Les paramètres classiques restent indispensables : âge des boues, charge massique, oxygène dissous, température, pH, alcalinité, DBO/DCO biodégradable, rapport DCO/N/P et indice de boues.

| Paramètre | Zone de départ | Risque si hors plage |
|---|---:|---|
| Oxygène dissous bassin aéré | 1,5–3 mg/L | Nitrification limitée, filaments, surconsommation énergie |
| pH nitrification | 7–8,5 | Inhibition nitrifiants sous pH 6,5 |
| Âge des boues nitrification | 8–20 j selon température | Lessivage nitrifiants si trop faible |
| F/M faible charge | 0,05–0,2 kg DBO/kg MVS/j | Bonne nitrification mais risque de mousse selon conditions |
| SVI | 80–150 mL/g | Décantation difficile si trop élevé |

Références internes à exploiter : von Sperling pour les bases biologiques ([bibliothèque fournie](https://www.lechatbot.fr/library/019970bd-db43-7047-a11b-0c0a4b8c5823)), supports de dysfonctionnement pour mousses et filaments ([bibliothèque fournie](https://www.lechatbot.fr/library/aac890d1-71c6-4346-836b-b122ebe71987)) et documents MBR ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee5-4d9f-70e4-85c2-9d1b062005b4)).

#### 5.2 UASB, EGSB, Biobed et méthanisation industrielle

Les procédés anaérobies doivent être davantage développés pour les effluents industriels à forte DCO biodégradable : brasseries, boissons, sucreries, amidonneries, laiteries, papeteries et certains effluents chimiques. Une revue sur les réacteurs UASB rappelle que le lit granulaire retient une biomasse active à forte décantabilité, que l’écoulement ascendant et le séparateur triphasique permettent de séparer biogaz, liquide et biomasse, et que les vitesses ascensionnelles typiques se situent autour de 0,5–1,0 m/h, avec une plage recommandée de 0,5–1,5 m/h selon les configurations ([UASB review, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7355771/)).

| Critère | UASB | EGSB / Biobed |
|---|---|---|
| Principe | Lit de boues granulaires ascendant | Lit granulaire expansé, contact amélioré |
| Charge volumique indicative | 5–15 kg DCO/m³/j | 10–30 kg DCO/m³/j selon substrat |
| DCO adaptée | Forte, soluble et biodégradable | Forte, soluble, parfois plus diluée ou à meilleur transfert |
| Sensibilité | MES, graisses, toxiques, pH, AGV | Surcharge hydraulique, cisaillement, débris |
| Prétraitement | Tamisage, DAF si FOG, égalisation pH/température | Tamisage renforcé, protection hydraulique |
| Production | Biogaz, faible boues | Biogaz, forte compacité |

Le protocole de montée en charge doit être ajouté comme outil pratique. Une logique robuste consiste à ensemencer avec boues granulaires actives, démarrer à faible charge organique, surveiller pH, AGV, TAC, biogaz, DCO entrée/sortie, alcalinité et sulfures, puis augmenter progressivement seulement si le rapport AGV/TAC et la qualité du biogaz restent stables. Les UASB produisent peu de boues comparés aux procédés aérobies, car une fraction limitée de la matière organique est convertie en biomasse excédentaire ([UASB review, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7355771/)).

Références internes à exploiter : *Mémento Technique de l’Eau* pour UASB/EGSB ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)), protocole de montée en charge EGSB ([bibliothèque fournie](https://www.lechatbot.fr/library/aac890d1-71c6-4346-836b-b122ebe71987)), notes sur nickel/cuivre/zinc et inhibition/oligoéléments ([bibliothèque fournie](https://www.lechatbot.fr/library/019cae85-4894-710b-8f8c-57773ac9c9a4)).

#### 5.3 Oligoéléments, inhibition et toxicité

Les réacteurs anaérobies doivent être suivis comme des écosystèmes microbiens sensibles. Le nickel, le cobalt, le molybdène et le fer peuvent être des micronutriments utiles à la méthanogenèse, mais les métaux deviennent inhibiteurs à plus forte concentration ou sous forme biodisponible. Il faut donc distinguer concentration totale, fraction dissoute, spéciation, sulfures, complexants et pH.

| Sujet | À intégrer dans l’ouvrage | Usage pratique |
|---|---|---|
| Oligoéléments | Ni, Co, Mo, Fe comme cofacteurs enzymatiques | Correction de carence sur méthaniseur instable |
| Métaux inhibiteurs | Cu, Zn, Ni, Cr selon spéciation | Prétraitement physico-chimique avant anaérobie |
| Sulfures | Précipitation des métaux mais toxicité H₂S | Contrôle pH, dégazage, sécurité ATEX/H₂S |
| Complexants | EDTA, citrate, gluconate | Métaux restent solubles et biodisponibilité change |

### 6. Nitrification, dénitrification et Anammox

La nitrification/dénitrification doit être complétée par les procédés de déazotation intensifs : nitrification partielle, nitritation-dénitritation, Anammox, IFAS/MBBR nitrifiant, et traitements de retours de digestion. L’Anammox est particulièrement adapté aux flux riches en ammonium et pauvres en carbone biodégradable, notamment les centrats de déshydratation, lixiviats et certains effluents industriels. Il permet de réduire l’aération et l’apport externe de carbone par rapport à une nitrification/dénitrification conventionnelle, mais impose une maîtrise stricte de la température, du nitrite, de l’oxygène dissous et des inhibiteurs.

| Procédé | Usage prioritaire | Avantage | Limite |
|---|---|---|---|
| Nitrification/dénitrification classique | Eaux urbaines et industrielles biodégradables | Robuste et connue | Besoin carbone et aération |
| SBR | Petits/moyens débits variables | Flexible, cycles réglables | Exploitation plus séquentielle |
| MBBR/IFAS | Retrofit capacité nitrification | Biomasse fixée, compacité | Supports, colmatage possible |
| Anammox | Flux NH₄⁺ concentrés, retours boues | Moins d’O₂, moins de carbone, moins de boues | Démarrage lent, sensibilité NO₂⁻/O₂ |

Référence interne à exploiter : FNDAE azote pour petites collectivités ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)) et Metcalf & Eddy pour Anammox et récupération de ressources ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee5-4d9f-70e4-85c2-9d1b062005b4)).

### 7. Boues, réduction, valorisation et filières réglementaires

La gestion des boues doit devenir un chapitre à part entière : elle relie procédés, coûts, réglementation, bilan carbone et acceptabilité. Les boues physico-chimiques ne se comportent pas comme les boues biologiques : elles contiennent davantage d’hydroxydes métalliques, coagulants, sels, polymères, adsorbants et parfois métaux dangereux. Les boues biologiques offrent plus d’options de valorisation organique ou énergétique, mais dépendent de leur qualité sanitaire, métallique et organique.

| Option | Boues adaptées | Avantages | Limites |
|---|---|---|---|
| Épaississement + centrifugation | Biologiques, DAF, mixtes | Standard, compact | Polymère, maintenance, bruit |
| Filtre-presse | Physico-chimiques métaux | Siccité élevée, gâteau transportable | Batch, main-d’œuvre, lavage toiles |
| Séchage solaire | Petites/moyennes stations, climat favorable | Énergie faible | Surface, odeurs, météo |
| Méthanisation | Boues biologiques et DAF agroalimentaires | Biogaz, réduction MV | Besoin hygiénisation/qualité |
| Réduction biologique des boues | Boues activées | Moins d’extraction | Performances variables, pilotage |
| Valorisation P/struvite | Flux riches N/P | Ressource fertilisante | Qualité, débouchés, réglementation |
| Filière déchets dangereux | Boues métaux, PFAS, solvants | Sécurité réglementaire | Coût élevé, traçabilité |

La directive ERU révisée renforce l’économie circulaire, la récupération de ressources et la valorisation de composants comme le phosphore dans les eaux usées et boues ([Commission européenne](https://environment.ec.europa.eu/news/new-rules-urban-wastewater-management-set-enter-force-2024-12-20_en)). Les documents internes à exploiter incluent la FAQ boues STEU 2021 ([bibliothèque fournie](https://www.lechatbot.fr/library/019daed1-c6b8-7736-8ee6-557df009fb53)), les documents FNDAE sur réduction biologique des boues ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee5-4d9f-70e4-85c2-9d1b062005b4)), le séchage solaire pour petites collectivités ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee5-4d9f-70e4-85c2-9d1b062005b4)) et le traitement du phosphore/struvite ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee5-4d9f-70e4-85c2-9d1b062005b4)).

### 8. Désinfection et alternatives au chlore

La désinfection doit être reliée aux matrices : eau potable claire, effluent tertiaire, eau de process, réutilisation, eaux hospitalières ou pharmaceutiques. Le chlore donne une rémanence mais forme des sous-produits ; l’ozone est puissant mais peut former du bromate ; l’UV n’ajoute pas de résidu mais exige une faible turbidité et une bonne transmittance ; le dioxyde de chlore limite certains THM mais génère chlorites/chlorates. L’EPA regroupe les guides sur les règles de traitement des eaux de surface, incluant le manuel sur désinfectants et oxydants alternatifs ([US EPA Surface Water Treatment Rules](https://www.epa.gov/dwreginfo/guidance-manuals-surface-water-treatment-rules)).

| Désinfectant | Atout | Sous-produits / limites | Cas d’usage |
|---|---|---|---|
| Chlore | Rémanent, peu coûteux | THM, HAA, AOX, goût | Réseaux, eau potable avec contrôle NOM |
| Ozone | Oxydant fort, micropolluants, odeurs | Bromate si bromures, pas de rémanence | Potabilisation avancée, réutilisation |
| UV | Pas de réactif, efficace bactéries/virus/protozoaires | Pas de rémanence, sensible UVT/turbidité | Tertiaire, pharma, MBR, reuse |
| ClO₂ | Biofilm, moins de THM | Chlorite/chlorate | Réseaux industriels, désinfection ciblée |
| PAA | Effluents urbains/industriels, peu de THM | Résiduel, sécurité chimique | Tertiaire eaux usées |

Références internes à exploiter : manuel EPA Alternative Disinfectants and Oxidants ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee4-9881-74bd-9c08-2151a8b38ba8)) et guide filtration/désinfection pour exigences opérationnelles UV ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee4-9881-74bd-9c08-2151a8b38ba8)).

### 9. Oxydation avancée et électrochimie

Les procédés AOP doivent être classés selon la génération de radicaux, la matrice d’eau, la minéralisation réelle et les sous-produits. O₃, UV/H₂O₂, O₃/H₂O₂, photo-Fenton, électro-Fenton, électro-oxydation et photocatalyse ne sont pas interchangeables. Les AOP sont particulièrement utiles pour DCO réfractaire, colorants, solvants, médicaments, pesticides et prétraitement de biodégradabilité, mais leur performance baisse avec alcalinité élevée, NOM, turbidité, halogénures ou scavengers.

| Technologie | Cibles | Point fort | Point faible |
|---|---|---|---|
| O₃ | Colorants, odeurs, hormones, cyanotoxines | Mature, couplage BAC | Bromate, transfert gaz-liquide |
| UV/H₂O₂ | NDMA, 1,4-dioxane, pesticides | Radicalaire contrôlable | Énergie, UVT, H₂O₂ résiduel |
| Fenton / photo-Fenton | DCO réfractaire, textile, chimie | Efficace en eaux concentrées | pH acide, boues ferriques |
| Électro-Fenton | Eaux industrielles spécifiques | Génération in situ | Électrodes, énergie, mise à l’échelle |
| Électro-oxydation BDD/Ti₄O₇ | Concentrats, PFAS, composés réfractaires | Très oxydant | Coût électrodes, halogénures |

Références internes à exploiter : article Oturan sur AOP ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)) et *Advanced Physicochemical Treatment Technologies* ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)).

### 10. Données économiques et lecture CAPEX/OPEX

Les coûts doivent rester indicatifs parce qu’ils dépendent du pays, de la main-d’œuvre, de l’énergie, du génie civil, du niveau de rejet, de la filière boues, de la redondance, de l’automatisation et de la variabilité d’effluent. L’ouvrage doit présenter les coûts comme des ordres de grandeur pour présélection, puis imposer une validation par budget fournisseur, essai pilote et analyse de cycle de vie.

| Procédé | CAPEX indicatif | OPEX indicatif | Variable qui fait le coût |
|---|---:|---:|---|
| Boues activées | 500–1 500 €/m³/j | 0,10–0,30 €/m³ | Aération, boues, génie civil |
| UASB/EGSB | 300–1 000 €/m³/j | 0,05–0,20 €/m³ | Prétraitement, chauffage, biogaz |
| DAF physico-chimique | 200–800 €/m³/j | 0,05–0,30 €/m³ | Réactifs, boues DAF, polymère |
| MBR | 1 500–3 000 €/m³/j | 0,30–0,80 €/m³ | Aération membranes, remplacement modules |
| UF + OI | 1 500–5 000 €/m³/j | 0,30–3,00 €/m³ | Énergie, antitartre, concentrat |
| AOP | 1 000–2 500 €/m³/j | 0,10–0,50 €/m³ | Énergie, ozone/H₂O₂, UVT |
| ZLD | Très élevé, site-spécifique | 2–15 €/m³ ou plus | Évaporation, cristallisation, résidus |

Référence interne à exploiter : Metcalf & Eddy pour récupération de ressources et coûts ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee5-4d9f-70e4-85c2-9d1b062005b4)). Pour les PFAS, les ordres de grandeur américains doivent rester séparés des coûts européens car les unités, contraintes et marchés diffèrent ; le rapport EPA 2024 sur les technologies PFAS fournit des coûts capital/O&M pour GAC, résines et membranes dans le contexte américain ([US EPA PFAS Tech & Cost](https://www.epa.gov/system/files/documents/2024-04/2024-pfas-tech-cost_final-508.pdf)).

### 11. Outils de modélisation, capteurs et tableau de bord

Les outils numériques doivent être présentés comme des supports de décision, pas comme des substituts aux essais. PHREEQC est adapté aux équilibres chimiques, précipitation, complexation, alcalinité, dureté et spéciation. BioWin et GPS-X sont adaptés aux procédés biologiques, scénarios de charge, nitrification/dénitrification, MBR et bilans boues. Les tableurs restent utiles pour pré-dimensionnement, coûts, dilution, dosage et bilans matière.

| Besoin | Outil recommandé | Sorties utiles |
|---|---|---|
| Précipitation et amphotères | PHREEQC | Spéciation, saturation, pH optimum, complexants |
| Boues activées / MBR | BioWin, GPS-X | SRT, O₂, nitrification, boues, scénarios |
| UASB/EGSB | Tableur + modèle cinétique | OLR, HRT, biogaz, AGV/TAC, montée en charge |
| Membranes | Tableur fournisseur + données SDI | Flux, récupération, concentrat, CIP |
| Coûts | Tableur CAPEX/OPEX | Sensibilité énergie/réactifs/boues |
| Exploitation | SCADA + SPC | Alarmes, tendances, dérives, conformité |

| Paramètre en ligne | Usage | Seuils d’alerte à adapter |
|---|---|---|
| pH | Neutralisation, précipitation, biologie | pH hors fenêtre procédé ou rejet |
| Redox | Cr(VI), cyanures, sulfures, oxydation | Dérive Eh, réactif insuffisant |
| Conductivité | Salinité, OI, mélange de flux | Pic de sels ou fuite process |
| Turbidité | Filtration, membranes, clarification | Percée filtre ou floc insuffisant |
| O₂ dissous | Boues activées, nitrification | Sous-aération ou surconsommation |
| NH₄⁺ / NO₃⁻ | Azote | Nitrification/dénitrification instable |
| TOC/DCO UV | Charge organique | Pic process, rejet non conforme |
| Débit | Dosage proportionnel, bilan matière | Débit choc ou erreur pompe |

Référence interne à exploiter : *Nalco Water Handbook* pour instrumentation et suivi eau industrielle ([bibliothèque fournie](https://www.lechatbot.fr/library/019daed3-87cf-714e-8ada-ff67620d4358)).

### 12. Réglementation à intégrer dans la veille

#### 12.1 Directive ERU 2024/3019

La directive européenne révisée sur les eaux résiduaires urbaines est entrée en application au niveau européen début 2025 selon la communication de la Commission, avec des obligations progressivement déployées jusqu’aux années 2030–2040 ([Commission européenne](https://environment.ec.europa.eu/news/new-rules-urban-wastewater-management-set-enter-force-2024-12-20_en)). Les points à intégrer à l’ouvrage sont les suivants :

- Extension du champ à des agglomérations plus petites, à partir de 1 000 habitants/équivalents-habitants selon la communication de la Commission ([Commission européenne](https://environment.ec.europa.eu/news/new-rules-urban-wastewater-management-set-enter-force-2024-12-20_en)).
- Renforcement de l’élimination de l’azote et du phosphore, avec exigences plus fortes sur les nutriments ([Commission européenne](https://environment.ec.europa.eu/topics/water/urban-wastewater_en)).
- Introduction de standards et obligations pour les micropolluants, avec contribution financière des secteurs pharmaceutique et cosmétique à au moins 80 % du coût du traitement avancé selon le principe pollueur-payeur ([Commission européenne](https://environment.ec.europa.eu/news/new-rules-urban-wastewater-management-set-enter-force-2024-12-20_en)).
- Surveillance renforcée des PFAS, microplastiques, résistance antimicrobienne et paramètres de santé publique dans les eaux usées ([Commission européenne](https://environment.ec.europa.eu/news/new-rules-urban-wastewater-management-set-enter-force-2024-12-20_en)).
- Objectif de neutralité énergétique et climatique du secteur, récupération de ressources et meilleure réutilisation des eaux traitées ([Commission européenne](https://environment.ec.europa.eu/news/new-rules-urban-wastewater-management-set-enter-force-2024-12-20_en)).

#### 12.2 Rejets industriels et droit français

Pour les rejets industriels, l’ouvrage doit rappeler que les valeurs limites ne se résument pas à une table universelle : elles dépendent du secteur, du milieu récepteur, de l’arrêté préfectoral, du raccordement ou rejet direct, des BREF/BAT applicables et des conventions de déversement. La bonne démarche consiste à lire simultanément l’arrêté préfectoral, la convention de raccordement, les prescriptions ICPE, les BREF sectoriels, les objectifs du SDAGE/SAGE et les exigences de l’exploitant du réseau.

Références à exploiter : directive cadre sur l’eau 2000/60/CE ([texte consolidé repris sur legislation.gov.uk](https://www.legislation.gov.uk/eudr/2000/60/data.xht?view=snippet&wrap=true)), directive ERU 2024/3019 ([bibliothèque fournie](https://www.lechatbot.fr/library/019daed1-c6b8-7736-8ee6-557df009fb53)), arrêté du 2 février 1998 et modifications sur les prélèvements, consommations d’eau et émissions des ICPE soumises à autorisation ([AIDA-INERIS](https://aida.ineris.fr/reglementation/arrete-280222-modifiant-larrete-2-fevrier-1998-relatif-prelevements-a-consommation)), guides de conception eau potable et documents d’arrêtés/rejets ([bibliothèque fournie](https://www.lechatbot.fr/library/019daed1-c6b8-7736-8ee6-557df009fb53)).

### 13. Plan d’audit terrain pour effluents industriels

Ce plan d’audit peut être utilisé pour cadrer une mission client, une remise à niveau d’installation ou un diagnostic de non-conformité.

#### 13.1 Pré-audit documentaire

- Collecter les arrêtés, conventions de rejet, rapports d’autosurveillance, bilans 24 h, fiches sécurité réactifs, synoptiques, historiques alarmes et plans réseaux.
- Cartographier les sources : process, lavages, CIP, purges, eaux pluviales, eaux de refroidissement, eaux sanitaires, eaux concentrées.
- Identifier les flux à séparer : toxiques, concentrés, salins, métaux, solvants, graisses, eaux propres recyclables.

#### 13.2 Campagne analytique minimale

| Famille | Paramètres |
|---|---|
| Base | Débit, pH, température, conductivité, turbidité, MES |
| Organique | DCO totale/soluble, DBO₅, COT, FOG |
| Nutriments | NH₄⁺, NTK, NO₂⁻, NO₃⁻, P total, orthophosphates |
| Minéral | TAC, dureté, chlorures, sulfates, silice, alcalinité |
| Métaux | Fe, Al, Zn, Cu, Ni, Cr total/Cr(VI), Cd, Pb, Hg selon secteur |
| Spécifiques | AOX, solvants, pesticides, PFAS, API, cyanures, sulfures selon activité |
| Boues | Siccité, MVS/MES, métaux, lixiviation, pouvoir méthanogène si valorisation |

#### 13.3 Essais à mener

- Jar-tests coagulation/floculation à plusieurs pH et doses.
- Test DAF pilote si FOG/MES colloïdales dominent.
- Test biodégradabilité DBO₅/DCO et éventuellement respirométrie.
- BMP ou test anaérobie si DCO biodégradable élevée.
- Test membrane : SDI, colmatage, flux critique, lavabilité.
- Test AOP si DCO réfractaire, couleur, micropolluants ou toxicité.
- Test de déshydratation boues avec polymères.

### 14. Grille de décision rapide par problème

| Problème dominant | Première hypothèse | Essai prioritaire | Filière probable |
|---|---|---|---|
| FOG, graisses, protéines | Pollution colloïdale flottable | Jar-test + DAF pilote | Tamisage, égalisation, DAF, biologie |
| Métaux libres | Précipitation pH possible | Courbe pH + métaux dissous | Neutralisation, hydroxydes/sulfures, décantation |
| Métaux complexés | Chélatants ou solvants | Test sulfure/DTC/Fenton | Oxydation ou précipitant spécifique |
| DCO biodégradable forte | Biologie pertinente | DBO/DCO, BMP | UASB/EGSB puis aérobie |
| DCO réfractaire/couleur | Oxydation ou adsorption | Ozone/Fenton/GAC | AOP + biologie ou GAC |
| Salinité élevée | Concentrat ou purge process | Conductivité, ions majeurs | Ségrégation, OI, évaporation ou rejet spécifique |
| NH₄⁺ élevé | Nitrification ou Anammox | Respirométrie, alcalinité | Nitrification/dénitrification ou Anammox |
| Boues excessives | Surdosage, rendement biomasse, DAF | Bilan boues, siccité | Optimisation réactifs, digestion, déshydratation |
| Non-conformité variable | Pics process non tamponnés | Bilan débit/charge 24 h | Égalisation, dosage asservi, SCADA |

### 15. Bibliographie métier recommandée

| Référence | Apport principal | Usage dans l’ouvrage |
|---|---|---|
| *Mémento Technique de l’Eau*, Degrémont | Vue complète procédés eau potable/industrielle | Référentiel général, jar-tests, DAF, UASB, exploitation ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)) |
| Metcalf & Eddy, *Wastewater Engineering: Treatment and Resource Recovery* | Traitement eaux usées, bilans, ressources | Biologie, nutriments, coûts, ressources ([bibliothèque fournie](https://www.lechatbot.fr/library/019daee5-4d9f-70e4-85c2-9d1b062005b4)) |
| von Sperling, *Biological Wastewater Treatment in Warm Climate Regions* | Biologie pratique et dimensionnement | Boues activées, nitrification, exploitation ([bibliothèque fournie](https://www.lechatbot.fr/library/019970bd-db43-7047-a11b-0c0a4b8c5823)) |
| P. A. Williams, *Handbook of Industrial Water Soluble Polymers* | Polymères, floculation, rhéologie | Optimisation coag/floc et boues ([bibliothèque fournie](https://www.lechatbot.fr/library/019a254d-82f6-70e3-ae3b-1ab648dcff9e)) |
| Mark M. Benjamin, *Water Chemistry* | Équilibres, spéciation, Ksp | Physico-chimie, PHREEQC, amphotères ([bibliothèque fournie](https://www.lechatbot.fr/library/01996c3b-6510-7660-8498-c180c328a706)) |
| Lawrence K. Wang, *Advanced Physicochemical Treatment Technologies* | AOP, électrochimie, procédés avancés | Technologies émergentes industrielles ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)) |
| US EPA, *Alternative Disinfectants and Oxidants Guidance Manual* | Ozone, UV, ClO₂, désinfection | Chapitre désinfection et sous-produits ([US EPA](https://www.epa.gov/dwreginfo/guidance-manuals-surface-water-treatment-rules)) |
| US EPA, *MBR Fact Sheet* | MBR, configurations, qualité perméat | Chapitre MBR et réutilisation ([US EPA MBR](https://www.epa.gov/sustainable-water-infrastructure/membrane-bioreactors-wastewater-management-fact-sheet)) |
| Revue UASB, PMC | UASB, granular sludge, énergie, limites | Chapitre anaérobie industriel ([UASB review, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7355771/)) |

### 16. Architecture cible en quatre volumes

Pour transformer le document en référence complète, la structure finale peut être organisée en quatre volumes. Cette organisation évite de mélanger les bases scientifiques, les procédés, l’exploitation et la réglementation, tout en permettant à un technicien ou ingénieur de trouver rapidement le niveau de détail recherché.

| Volume | Objectif | Contenu principal | Public prioritaire |
|---|---|---|---|
| Volume 1 — Théories fondamentales | Donner les bases scientifiques | Chimie de l’eau, Ksp, Pourbaix, redox, complexation, microbiologie, physique, transfert de masse | Ingénieurs procédés, formateurs, bureaux d’études |
| Volume 2 — Procédés de traitement | Décrire les technologies et leurs calculs | Physico-chimie, décantation, DAF, filtration, membranes, biologie, AOP, désinfection, boues | Concepteurs, exploitants, responsables travaux |
| Volume 3 — Gestion des stations | Passer de la théorie au terrain | Dimensionnement, suivi, maintenance, dysfonctionnements, protocoles analytiques, tableaux de bord | Exploitants, techniciens, responsables de site |
| Volume 4 — Réglementation et économie | Sécuriser conformité et budget | ERU, DCE, ICPE, BREF/BAT, CAPEX/OPEX, ROI, achats, contrats d’exploitation | Direction technique, QHSE, responsables industriels |

### 17. Formules de calcul à intégrer comme fiches pratiques

#### 17.1 Précipitation, Ksp et solubilité

La fiche “précipitation” doit relier les calculs de solubilité à l’exploitation réelle. Pour un hydroxyde métallique \(M(OH)_n\), l’équilibre de solubilité s’écrit :

\[
K_{sp} = [M^{n+}][OH^-]^n
\]

La concentration dissoute maximale du métal libre peut donc être estimée par :

\[
[M^{n+}] = \frac{K_{sp}}{[OH^-]^n}
\]

Cette formule est utile pour comprendre la tendance, mais elle ne suffit pas pour dimensionner seule une station industrielle. Le pH, la température, la force ionique, les complexants, les carbonates, les sulfures, les silicates et les polymères modifient la concentration réellement mesurée. La fiche doit donc imposer une validation par essai de précipitation, filtration à 0,45 µm et analyse métal dissous.

Exemple de lecture opérationnelle : si un métal amphotère comme Al, Zn ou Cr(III) est traité trop haut en pH, la solubilité peut réaugmenter par formation d’espèces hydroxo-complexées. La consigne d’exploitation doit donc être une fenêtre de pH, pas un simple “pH le plus haut possible”.

#### 17.2 Redox et fenêtres biologiques

Le potentiel redox est un indicateur d’ambiance électronique, mais il ne remplace pas les analyses de NH₄⁺, NO₂⁻, NO₃⁻, sulfures, AGV, TAC et oxygène dissous. Dans une station, il peut aider à repérer les zones nitrifiantes, dénitrifiantes ou méthanogènes et à vérifier que le procédé travaille dans le bon domaine.

| Zone procédé | Redox indicatif | Interprétation |
|---|---:|---|
| Nitrification aérobie | +250 à +450 mV | O₂ disponible, oxydation NH₄⁺ possible |
| Dénitrification anoxique | +50 à +150 mV | NO₃⁻ accepteur d’électrons, O₂ faible |
| Sulfatoréduction | -100 à -200 mV | Risque H₂S, précipitation sulfures |
| Méthanogenèse | -200 à -350 mV | Conditions anaérobies strictes |

Références internes à exploiter : *Mémento Technique de l’Eau* pour domaines redox et exploitation biologique ([bibliothèque fournie](https://www.lechatbot.fr/library/019970b0-7ed1-70a7-b96e-d53eba39e738)) et Stumm & Morgan pour les diagrammes de Pourbaix et l’aquatic chemistry ([bibliothèque fournie](https://www.lechatbot.fr/library/019daed3-87cf-714e-8ada-ff67620d4358)).

#### 17.3 Besoins en oxygène d’un bassin biologique

La fiche “oxygène” doit distinguer l’oxygène carboné, l’oxygène de nitrification et la correction de transfert. Les calculs rapides doivent rester conservatifs.

Oxygène carboné simplifié :

\[
O_{2,C} \approx a \times Q \times (S_{DBO,in} - S_{DBO,out})
\]

où \(a\) vaut souvent 1,0 à 1,5 kg O₂/kg DBO₅ éliminée selon rendement cellulaire, âge des boues et respiration endogène. Pour la nitrification, la valeur théorique couramment utilisée est proche de 4,57 kg O₂ par kg de NH₄-N oxydé ; des documents de calcul de stations utilisent également 4,57 kg O₂/kg NH₄-N et indiquent que l’oxydation de 1 kg d’azote ammoniacal exige typiquement 4,1 à 4,6 kg d’oxygène ([Irish EPA calculation sheet](https://leap.epa.ie/docs/5d4e1b66-917a-48ab-ad64-51623eee7234.pdf)).

\[
O_{2,N} \approx 4{,}57 \times Q \times (N_{NH4,in} - N_{NH4,out})
\]

La puissance d’aération se calcule ensuite à partir de l’oxygène réel à transférer et du rendement réel en conditions bassin :

\[
P = \frac{O_{2,total}}{SOTE \times \alpha \times \beta \times C_T \times \eta}
\]

Dans un ouvrage pratique, il faut expliquer que le rendement catalogue en eau claire ne correspond pas au rendement réel en bassin. Les coefficients \(\alpha\), \(\beta\), température, salinité, profondeur, colmatage diffuseurs et vieillissement doivent être intégrés avant de choisir les surpresseurs.

#### 17.4 Exemple corrigé de besoin en O₂

Hypothèse : \(Q = 5\,000\) m³/j, DBO₅ entrée 250 mg/L, DBO₅ sortie 25 mg/L, NH₄-N entrée 40 mg/L, NH₄-N sortie 2 mg/L.

Charge DBO₅ éliminée :

\[
L_{DBO} = 5\,000 \times \frac{250 - 25}{1\,000} = 1\,125 \text{ kg DBO}_5/\text{j}
\]

Oxygène carboné avec \(a = 1{,}2\) :

\[
O_{2,C} = 1{,}2 \times 1\,125 = 1\,350 \text{ kg O}_2/\text{j}
\]

Charge NH₄-N oxydée :

\[
L_N = 5\,000 \times \frac{40 - 2}{1\,000} = 190 \text{ kg N}/\text{j}
\]

Oxygène nitrification :

\[
O_{2,N} = 4{,}57 \times 190 = 868 \text{ kg O}_2/\text{j}
\]

Besoin biologique total avant corrections de transfert :

\[
O_{2,total} \approx 2\,218 \text{ kg O}_2/\text{j}
\]

Si le rendement réel d’aération est de 1,8 kg O₂/kWh, la consommation énergétique d’aération est :

\[
E = \frac{2\,218}{1{,}8} = 1\,232 \text{ kWh/j}
\]

#### 17.5 Monod et dimensionnement biologique

Le modèle de Monod est utile pour expliquer la dépendance de la croissance au substrat :

\[
\mu = \mu_{max} \frac{S}{K_S + S}
\]

Il doit être présenté comme un outil de compréhension et de modélisation, pas comme une formule suffisante de dimensionnement. Les modèles ASM sont devenus des standards de conception et d’exploitation, mais les recherches récentes soulignent leurs limites pour décrire certains phénomènes complexes comme les émissions de N₂O ou l’intégration directe des données de microbiome ([npj Clean Water](https://www.nature.com/articles/s41545-021-00106-5)).

#### 17.6 Méthanisation, DCO et production de méthane

La conversion théorique de la DCO en méthane est :

\[
1 \text{ kg DCO éliminée} \rightarrow 0{,}35 \text{ Nm}^3 CH_4
\]

En exploitation, le méthane réellement valorisable dépend du rendement d’abattement DCO, de la fraction convertie en biomasse, des pertes dissoutes, de la température, des sulfures, de la pression, des fuites et de la qualité du biogaz. Une formule pratique prudente est :

\[
Q_{CH4} = 0{,}35 \times Q \times \frac{DCO_{in} - DCO_{out}}{1\,000} \times f_{CH4}
\]

où \(Q\) est en m³/j, la DCO en mg/L et \(f_{CH4}\) un facteur de récupération de 0,75 à 0,95 selon installation. Les UASB sont largement utilisés pour des effluents industriels biodégradables à forte charge, avec un lit granulaire, un séparateur triphasique et une vitesse ascensionnelle typique de l’ordre de 0,5–1,0 m/h, la revue PMC indiquant aussi une plage recommandée de 0,5–1,5 m/h selon conditions ([UASB review, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7355771/)).

#### 17.7 Exemple UASB corrigé

Hypothèse : \(Q = 100\) m³/j, DCO entrée 8 000 mg/L, rendement visé 85 %, charge volumique appliquée 10 kg DCO/m³/j.

Charge DCO entrante :

\[
L_{DCO} = 100 \times \frac{8\,000}{1\,000} = 800 \text{ kg DCO/j}
\]

Volume UASB sur charge appliquée :

\[
V = \frac{800}{10} = 80 \text{ m}^3
\]

DCO éliminée :

\[
L_{elim} = 800 \times 0{,}85 = 680 \text{ kg DCO/j}
\]

Méthane théorique :

\[
Q_{CH4,theo} = 0{,}35 \times 680 = 238 \text{ Nm}^3 CH_4/\text{j}
\]

Avec \(f_{CH4}=0{,}85\), méthane récupéré :

\[
Q_{CH4,recup} = 238 \times 0{,}85 = 202 \text{ Nm}^3 CH_4/\text{j}
\]

Énergie chimique du méthane, en prenant environ 10 kWh/Nm³ CH₄ :

\[
E_{CH4} \approx 2\,020 \text{ kWh/j}
\]

Cette énergie n’est pas entièrement transformée en électricité : en cogénération, la fraction électrique est souvent de l’ordre de 30–40 %, le reste étant valorisable en chaleur selon les besoins du site.

### 18. Protocoles analytiques et diagnostics à ajouter

#### 18.1 Mesure AGV/TAC

La mesure AGV/TAC doit être ajoutée comme protocole critique des méthaniseurs, UASB, EGSB et Biobed. Elle permet de détecter une acidification avant que le pH ne chute brutalement, car l’alcalinité peut masquer temporairement l’accumulation d’acides gras volatils.

| Indicateur | Interprétation pratique |
|---|---|
| AGV bas et TAC stable | Méthanisation équilibrée |
| AGV en hausse, TAC stable | Début de surcharge ou changement substrat |
| AGV élevé, TAC en baisse | Acidose en formation |
| pH en baisse + AGV élevé | Acidose installée, action urgente |
| Biogaz en baisse + CH₄ en baisse | Inhibition ou manque de substrat biodégradable |

Protocole interne à exploiter : fiche de mesure AGV/TAC fournie dans la bibliothèque ([bibliothèque fournie](https://www.lechatbot.fr/library/aac890d1-71c6-4346-836b-b122ebe71987)).

#### 18.2 Arbre décisionnel dysfonctionnements biologiques

| Symptôme | Vérifications immédiates | Causes probables | Actions correctives |
|---|---|---|---|
| Mousse stable brunâtre | Microscopie, FOG, SRT, température | Filamenteuses, graisses, faible F/M | Réduire FOG, ajuster SRT, FeCl₃/polymère si validé |
| Boues qui décantent mal | SVI, DO, filaments, charge | Foisonnement, carence, DO bas | Corriger O₂, nutriments, sélecteur, purge |
| NH₄⁺ en sortie | DO, pH, alcalinité, SRT, toxiques | Nitrification inhibée | Augmenter SRT/O₂, corriger pH/TAC, chercher toxique |
| NO₃⁻ élevé | Carbone disponible, redox, recirculation | Dénitrification incomplète | Ajouter carbone, régler anoxie, recirculation |
| UASB acidose | AGV/TAC, pH, débit, DCO, sulfures | Surcharge organique, toxique, manque alcalinité | Baisser charge, tamponner, recirculer, arrêter toxique |
| Membrane colmatée | TMP, flux, SDI, graisses, lavages | Prétraitement insuffisant, biofouling | Tamisage, DAF, CIP, baisse flux |

Références internes à exploiter : support de diagnostic des dysfonctionnements ([bibliothèque fournie](https://www.lechatbot.fr/library/aac890d1-71c6-4346-836b-b122ebe71987)).

### 19. Feuilles Excel à produire en annexe

Ces outils doivent devenir des annexes de calcul, séparées du texte. Les cellules d’entrée doivent être clairement distinguées des cellules calculées, avec unités, contrôles de cohérence et avertissements.

| Outil Excel | Entrées | Sorties | Contrôles qualité |
|---|---|---|---|
| Précipitation métaux | Métal, concentration, pH, Ksp, complexants, débit | Solubilité théorique, dose NaOH/chaux, boues | Alerte amphotère, pH hors fenêtre |
| Besoins O₂ | Q, DBO, NH₄-N, rendements, SOTE, alpha, beta | kg O₂/j, kWh/j, puissance | Alerte DO, température, nitrification |
| UASB/EGSB | Q, DCO, rendement, OLR, HRT, température | Volume, CH₄, biogaz, énergie | Alerte OLR trop haut, AGV/TAC |
| DAF | Q, MES, FOG, recycle, A/S, pression | recycle, air, boues, coagulant | Alerte charge solide ou polymère |
| MBR | Q, flux, MLSS, SRT, TMP, récupération | Surface membrane, modules, boues | Alerte flux élevé ou SRT incohérent |
| CAPEX/OPEX | Débit, procédé, énergie, réactifs, boues | coût annuel, coût €/m³, sensibilité | Séparer hypothèses et résultats |

### 20. Prochains livrables utiles

L’ouvrage peut être décliné en outils pratiques directement exploitables :

- Un modèle Excel de jar-test : calcul dose, solution mère, coût réactif, production boues, courbes pH/turbidité/métaux.
- Un modèle Excel UASB/EGSB : DCO, OLR, HRT, biogaz, AGV/TAC, montée en charge, alcalinité.
- Un comparateur CAPEX/OPEX : DAF, boues activées, UASB, MBR, UF/OI, AOP, ZLD.
- Une fiche diagnostic “non-conformité rejet” : arbre de décision, analyses minimales, essais à lancer.
- Un tableau de bord exploitation : pH, débit, DCO/TOC, NH₄⁺, NO₃⁻, turbidité, conductivité, O₂, alarmes et tendances.

## Partie V — Compléments issus des handbooks Spellman, Kemira, Kurita et MWH

Cette partie complète l’ouvrage avec les apports opérationnels et industriels extraits des quatre manuels fournis : *Handbook of Water and Wastewater Treatment Plant Operations* de Frank R. Spellman, *Kemira Water Handbook — About Water Treatment*, *Kurita Handbook of Water Treatment* et *MWH’s Water Treatment*. Ces sources renforcent quatre dimensions encore perfectibles du document : l’exploitation quotidienne, la chimie appliquée des réactifs, l’eau industrielle de chaudière et de refroidissement, et le passage du calcul théorique à la conduite réelle des installations.

### 21. Synthèse des apports par ouvrage

| Ouvrage fourni | Apport principal pour le présent ouvrage | Sections à enrichir |
|---|---|---|
| Spellman — *Handbook of Water and Wastewater Treatment Plant Operations* | Exploitation, rôle opérateur, calculs de base, detention time, dosage chimique, sampling, sécurité, maintenance, pompes, boues activées, filtres, désinfection et reporting. | Exploitation, checklists, calculs opérateur, maintenance, formation techniciens. |
| Kemira — *Water Handbook — About Water Treatment* | Chimie de coagulation/floculation, charge neutralization, sweep coagulation, polymères, boues, déshydratation, resource efficiency et smart process management. | Coagulation, DAF, boues, optimisation réactifs, pilotage en ligne. |
| Kurita — *Handbook of Water Treatment* | Eau de chaudière, eau de refroidissement, corrosion, scaling, conditionnement chimique, RO/UF cleaning, polymères, traitement industriel et contrôle analytique. | Eau de process, chaudières, tours de refroidissement, corrosion/entartrage, maintenance membranes. |
| MWH — *Water Treatment* | Référence de conception eau potable : sélection de procédé, coagulation améliorée, décantation, filtration, membranes, désinfection, adsorption, échange d’ions, RO, AOP, residuals management. | Eau potable, filières multi-barrières, dimensionnement avancé, résidus. |

### 22. Exploitation des stations : passer du procédé au système opéré

Un ouvrage de traitement des eaux doit distinguer la conception du procédé et son exploitation quotidienne. La conception définit les volumes, les flux, les doses et les performances attendues ; l’exploitation maintient ces performances sous variabilité réelle : débit, charge, température, réactifs, colmatage, boues, disponibilité des équipements et exigences réglementaires.

Les manuels d’exploitation insistent sur quatre piliers :

- **Mesurer** : débit, niveau, pression, pH, conductivité, turbidité, température, O₂ dissous, chlore résiduel, DCO/TOC, MES, NH₄-N, NO₃-N, PO₄-P, boues et paramètres spécifiques au site.
- **Comparer** : rapprocher les mesures des consignes, garanties, limites de rejet, valeurs historiques et bilans matière.
- **Agir** : ajuster dosage, purge, recirculation, aération, lavage, neutralisation, débit de polymère, pression membranaire ou séquence de nettoyage.
- **Tracer** : consigner les événements, alarmes, réglages, consommations, analyses, non-conformités, interventions et décisions.

#### 22.1 Registre minimal d’exploitation

| Famille | Données à enregistrer | Utilité |
|---|---|---|
| Hydraulique | Débit entrée/sortie, recirculations, by-pass, niveaux, temps de marche pompes | Identifier surcharge, courts-circuits, dérives de production. |
| Qualité eau | pH, conductivité, turbidité, MES, DCO/TOC, azote, phosphore, métaux, micro-polluants selon site | Vérifier conformité et efficacité par étape. |
| Réactifs | Stock, concentration solution, débit pompe doseuse, dose mg/L, coût journalier | Optimiser consommation et détecter surdosage/sous-dosage. |
| Énergie | kWh/j, kWh/m³, kWh/kg DCO éliminée, kWh/kg O₂ transféré | Comparer performance énergétique réelle et dimensionnement. |
| Boues | MS, siccité, volume, masse évacuée, polymère, coût transport/traitement | Maîtriser le coût total du traitement. |
| Maintenance | Lavages, CIP, graissages, pannes, vibrations, pressions, remplacements | Prévenir indisponibilité et pertes de performance. |
| Sécurité | Chlore, soude, acides, coagulants, polymères, biogaz, H₂S, espaces confinés | Réduire risques opérateurs et environnement. |

#### 22.2 Indicateurs de performance opérateur

| Indicateur | Formule | Interprétation |
|---|---|---|
| Rendement d’élimination | \(\eta = \frac{C_{in}-C_{out}}{C_{in}}\times100\) | À calculer par paramètre : DCO, DBO₅, MES, NH₄-N, P, métaux. |
| Charge massique journalière | \(L = Q \times C / 1000\) | \(Q\) en m³/j, \(C\) en mg/L, \(L\) en kg/j. |
| Dose réelle de réactif | \(D = \frac{Q_{reactif}\times C_{solution}}{Q_{eau}}\) | Vérifie la dose mg/L réellement appliquée. |
| Énergie spécifique | \(E_s = \frac{kWh/j}{m^3/j}\) | Comparaison entre filières et sites. |
| Production spécifique de boues | \(S_s = \frac{kgMS/j}{kg\;polluant\;éliminé/j}\) | Indique l’efficacité globale réactifs + séparation. |
| Taux de disponibilité | \(A = \frac{temps\;disponible}{temps\;total}\times100\) | Critique pour process industriels continus. |

### 23. Calculs opérateur essentiels à intégrer dans les fiches pratiques

Les manuels d’exploitation rappellent que les erreurs de terrain proviennent souvent moins de la théorie que des unités. Chaque formule doit donc être présentée avec unités, domaine d’emploi et exemple.

#### 23.1 Temps de séjour hydraulique

\[
TSH = \frac{V}{Q}
\]

Avec \(V\) en m³ et \(Q\) en m³/h, le TSH est en heures. Pour un bassin de 600 m³ recevant 150 m³/h :

\[
TSH = \frac{600}{150} = 4\;h
\]

Utilisation : égalisation, contact chlore, bassin biologique, décanteur, réacteur d’oxydation, neutralisation.

#### 23.2 Dosage chimique à partir d’une solution commerciale

\[
Q_{solution} = \frac{D \times Q_{eau}}{C_{solution}}
\]

où \(D\) est la dose visée en kg/m³ ou mg/L converti, \(Q_{eau}\) le débit d’eau et \(C_{solution}\) la concentration massique du produit. Exemple : eau 100 m³/h, FeCl₃ visé 60 mg/L, solution commerciale à 40 % et densité 1,4 kg/L.

Masse FeCl₃ active :

\[
100\,000\;L/h \times 60\;mg/L = 6\,000\,000\;mg/h = 6\;kg/h
\]

Solution commerciale nécessaire :

\[
\frac{6}{0{,}40} = 15\;kg/h
\]

Volume de solution :

\[
\frac{15}{1{,}4}=10{,}7\;L/h
\]

#### 23.3 Pourcentage d’élimination et bilan matière

Le rendement seul peut être trompeur si le débit change. Il faut toujours associer concentration et charge.

| Situation | DCO entrée | DCO sortie | Débit | Rendement | Charge éliminée |
|---|---:|---:|---:|---:|---:|
| Jour A | 2 000 mg/L | 400 mg/L | 100 m³/j | 80 % | 160 kg/j |
| Jour B | 2 000 mg/L | 400 mg/L | 200 m³/j | 80 % | 320 kg/j |

Même rendement, mais charge traitée doublée : aération, boues, réactifs et énergie doivent être évalués sur la charge massique.

### 24. Coagulation, floculation et polymères : approche industrielle renforcée

Les manuels Kemira, Kurita et MWH renforcent l’idée que la coagulation n’est pas un simple dosage de sel métallique. C’est un équilibre entre chimie, mélange, pH, alcalinité, colloïdes, polymères, température, vitesse de séparation et qualité des boues.

#### 24.1 Mécanismes à distinguer

| Mécanisme | Principe | Indices de terrain | Risques |
|---|---|---|---|
| Neutralisation de charge | Les ions Al³⁺ ou Fe³⁺ réduisent la charge négative des colloïdes. | Flocs rapides, dose faible à moyenne, sensibilité au pH. | Surdosage → inversion de charge, restabilisation. |
| Sweep coagulation | Formation massive d’hydroxydes Al(OH)₃ ou Fe(OH)₃ qui piègent les particules. | Boues plus abondantes, robustesse sur eaux variables. | Consommation alcalinité, boues chimiques élevées. |
| Pontage polymère | Chaînes polymères reliant les particules. | Flocs volumineux, meilleure séparation DAF/décantation. | Cisaillement, surdosage, boues collantes. |
| Adsorption sur flocs | Métaux, phosphore, arsenic ou organiques adsorbés sur hydroxydes. | Bon polissage si pH et temps de contact maîtrisés. | Compétition avec complexants, silice, matière organique. |

#### 24.2 Alcalinité consommée par les coagulants

Les sels d’aluminium et de fer consomment l’alcalinité et abaissent le pH. Cela doit être intégré dans les jar-tests et dans le dimensionnement de la neutralisation.

Réaction simplifiée avec sulfate d’aluminium :

\[
Al_2(SO_4)_3 + 6HCO_3^- \rightarrow 2Al(OH)_3(s) + 3SO_4^{2-} + 6CO_2
\]

Conséquence pratique : une eau faiblement alcaline peut nécessiter ajout de chaux, soude ou bicarbonate pour maintenir le pH optimal de coagulation. Sans correction, la dose optimale trouvée au laboratoire peut devenir inefficace en exploitation réelle lorsque l’alcalinité varie.

#### 24.3 Jar-test renforcé : du laboratoire au site

Le jar-test doit être conçu comme un essai de procédé, pas seulement comme un test de turbidité.

| Étape | Paramètres à varier | Mesures obligatoires | Critère de décision |
|---|---|---|---|
| Pré-caractérisation | pH, TAC, turbidité, MES, DCO/TOC, conductivité, température | Valeurs initiales | Définir la fenêtre de doses. |
| Coagulant | Type, dose, pH, alcalinité | Turbidité, pH final, floc visible | Choisir zone robuste, pas seulement minimum ponctuel. |
| Polymère | Type, charge, dose, point d’injection | Taille floc, vitesse montée/décantation, boues | Éviter flocs fragiles ou boues collantes. |
| Séparation | Décantation, DAF, filtration | MES résiduelle, turbidité, volume boues, siccité | Vérifier la technologie aval. |
| Coût | Dose, prix, boues générées | €/m³, kgMS/m³, coût boues | Optimiser coût global, pas seulement qualité. |

#### 24.4 Critères d’alerte en coagulation

| Symptôme | Cause probable | Action |
|---|---|---|
| Flocs fins, turbidité résiduelle élevée | Sous-dosage, pH hors fenêtre, mélange insuffisant | Refaire courbe dose/pH, vérifier agitation rapide. |
| Flocs formés puis cassés | Cisaillement excessif, pompe ou agitateur trop énergique | Réduire vitesse floculation, déplacer injection polymère. |
| Boues volumineuses | Sweep coagulation excessive, surdosage | Optimiser dose, vérifier polymère et pH. |
| pH chute fortement | Alcalinité insuffisante | Ajouter alcalinité ou changer coagulant. |
| Métaux restent solubles | Complexants, pH inadapté, redissolution amphotère | Essais sulfures, oxydation/réduction, rupture complexants. |

### 25. Eau potable : sélection de filière et approche multi-barrières

MWH rappelle l’importance de sélectionner une filière non pas par procédé isolé mais par objectifs de qualité et barrières successives. Une filière eau potable robuste combine généralement :

1. **Protection de la ressource** : caractérisation, suivi saisonnier, prévention des contaminations.
2. **Prétraitement** : tamisage, pré-oxydation si nécessaire, ajustement pH/alcalinité.
3. **Clarification** : coagulation, floculation, décantation ou flottation.
4. **Filtration** : sable, bicouche, charbon actif biologique, membranes selon risque.
5. **Traitement spécifique** : adsorption, échange d’ions, NF/OI, AOP selon micropolluants.
6. **Désinfection** : UV, chlore, ozone, chloramines ou combinaison.
7. **Stabilité réseau** : reminéralisation, pH, corrosion, désinfectant résiduel.

#### 25.1 Matrice de choix de filière eau potable

| Problème dominant | Filière recommandée | Points de vigilance |
|---|---|---|
| Turbidité variable, colloïdes | Coagulation + floculation + décantation/DAF + filtration | Jar-test saisonnier, alcalinité, boues. |
| NOM/TOC élevé | Coagulation améliorée + GAC/BAC + désinfection maîtrisée | Sous-produits de désinfection, dose coagulant. |
| Pesticides / micropolluants | Ozone-BAC, GAC, PAC, NF/OI selon cible | Percée charbon, concentrats membranes. |
| Dureté élevée | Adoucissement chaux/soude, échange d’ions, NF | Recarbonatation, boues calcaires, sodium. |
| Nitrates | Échange d’ions, dénitrification biologique, OI | Saumures, carbone, monitoring NO₂⁻. |
| Pathogènes résistants | Filtration performante + UV/ozone + désinfectant résiduel | Turbidité avant UV, CT, validation dose. |
| Goût/odeur | PAC/GAC, ozone-BAC, stripping selon composé | Identification MIB/géosmine, renouvellement média. |

### 26. Eau de chaudière : qualité, corrosion, entartrage et purge

Kurita apporte une dimension essentielle pour l’eau de process : le traitement ne s’arrête pas à l’eau de rejet. L’eau industrielle alimente chaudières, échangeurs, tours de refroidissement, réseaux fermés, rinçages et membranes. Les exigences dépendent fortement de la pression, de la température et du risque d’arrêt de production.

#### 26.1 Objectifs du traitement d’eau de chaudière

| Objectif | Risque évité | Moyens |
|---|---|---|
| Éliminer dureté | Tartre CaCO₃, CaSO₄, silice, perte transfert thermique | Adoucissement, déminéralisation, RO, antitartres. |
| Réduire oxygène dissous | Corrosion oxygène, piqûres | Dégazage thermique, scavengers, contrôle pH. |
| Contrôler alcalinité | Moussage, entraînement, corrosion caustique | Purge, phosphate, alcalinisants, suivi P/M alcalinité. |
| Maîtriser silice | Dépôts sur turbines, carryover | RO, échange d’ions, purge, limites selon pression. |
| Contrôler corrosion condensats | Retour fer/cuivre, amincissement lignes vapeur | Amines neutralisantes/filmantes, pH condensats. |

#### 26.2 Calcul de concentration par cycles et purge

Dans une chaudière ou une tour de refroidissement, les sels se concentrent par évaporation. Le nombre de cycles est :

\[
Cycles = \frac{C_{concentré}}{C_{appoint}}
\]

Pour un système à évaporation \(E\), une purge \(B\) et des pertes \(D\), l’approximation classique est :

\[
Cycles \approx \frac{E+B+D}{B+D}
\]

Si les pertes \(D\) sont négligeables :

\[
B \approx \frac{E}{Cycles-1}
\]

Exemple : évaporation 10 m³/h, cycles visés 5 :

\[
B = \frac{10}{5-1}=2{,}5\;m^3/h
\]

La réduction de purge économise eau, chaleur et produits chimiques, mais augmente le risque de scaling et corrosion si l’inhibition est insuffisante.

#### 26.3 Signaux d’alerte chaudière

| Symptôme | Cause probable | Analyse à lancer | Action |
|---|---|---|---|
| Conductivité chaudière monte | Purge insuffisante, cycles trop élevés | Conductivité, chlorures, silice | Augmenter purge, vérifier vanne. |
| Fer condensats élevé | Corrosion retour condensats | Fe total, pH condensats, O₂ | Ajuster amines, rechercher ingressions air. |
| Dureté détectée après adoucisseur | Fuite résine, régénération insuffisante | TH, calcium, magnésium | Régénérer, vérifier saumure/résine. |
| Silice vapeur élevée | Carryover ou silice chaudière trop haute | Silice eau chaudière/vapeur | Purge, antifoam, vérifier niveau. |
| O₂ dissous élevé | Dégazeur inefficace, scavenger insuffisant | O₂, température dégazeur | Ajuster vapeur dégazeur et dosage. |

### 27. Eau de refroidissement : cycles, corrosion, biofouling et scaling

Les circuits de refroidissement sont des réacteurs ouverts soumis à évaporation, oxygène, lumière, poussières, nutriments et concentration saline. Leur traitement vise un équilibre entre économie d’eau, limitation des dépôts, corrosion et contrôle microbiologique.

#### 27.1 Paramètres de pilotage d’une tour de refroidissement

| Paramètre | Rôle | Risque si dérive |
|---|---|---|
| Conductivité | Indicateur de concentration des sels | Scaling si trop haute, gaspillage si trop basse. |
| pH | Corrosion et précipitation carbonate | Corrosion à pH bas, tartre à pH haut. |
| Alcalinité | Tampon carbonate | Favorise CaCO₃ si cycles élevés. |
| Dureté calcium | Potentiel de tartre | Dépôts échangeurs, perte thermique. |
| Chlorures / sulfates | Corrosion et concentration | Piqûres, corrosion inox, purges. |
| Température | Cinétique corrosion / biologie | Croissance biofilm, Legionella. |
| ATP / flore / Legionella | Risque microbiologique | Biofouling, sécurité sanitaire. |
| Inhibiteur résiduel | Protection corrosion / tartre | Sous-protection ou surcoût. |

#### 27.2 Stratégie de traitement

| Problème | Traitement possible | Contrôle |
|---|---|---|
| Tartre CaCO₃ | Acide, antitartre phosphonate/polymère, réduction cycles | LSI/RSI, dureté, alcalinité, conductivité. |
| Corrosion acier | Phosphate, zinc, molybdate, azoles cuivre, pH | Coupons corrosion, fer, potentiel. |
| Biofilm | Biocide oxydant/non oxydant, biodispersant | ATP, flore, ΔP échangeur, inspection. |
| Encrassement particulaire | Filtration dérivée, purge, dispersant | Turbidité, MES, échangeurs. |
| Légionelles | Plan de maîtrise sanitaire, biocides, température, purge | Analyses réglementaires, carnet sanitaire. |

### 28. Membranes NF/OI/UF : prétraitement, exploitation et nettoyage

Les manuels Kurita et MWH renforcent trois principes pour les membranes : la membrane n’est pas le prétraitement, le colmatage est multifactoriel, et le nettoyage doit être décidé sur tendance et non seulement sur panne.

#### 28.1 Causes de colmatage et réponses

| Type de colmatage | Indicateurs | Prévention | Nettoyage typique |
|---|---|---|---|
| Particulaire | SDI élevé, turbidité, ΔP augmente en tête | Filtration, UF, DAF, coagulation maîtrisée | Rinçage, alcalin doux, dispersant. |
| Organique | TOC, couleur, perte flux progressive | GAC/PAC, coagulation, ozone-BAC selon cas | Alcalin + tensioactif compatible. |
| Biofouling | ΔP augmente, ATP, slime, odeur | Désinfection compatible, nutriments bas, nettoyage préventif | Alcalin, biocide compatible, rinçage. |
| Scaling minéral | Conductivité concentrat, saturation CaCO₃/CaSO₄/BaSO₄/silice | Antiscalant, acidification, recovery adapté | Acide, séquestrant selon dépôt. |
| Métaux oxydés | Fe/Mn, couleur brun/noir | Oxydation-filtration amont, contrôle redox | Acide/réducteur selon compatibilité. |

#### 28.2 Déclencheurs de nettoyage CIP

| Critère | Seuil usuel de déclenchement |
|---|---|
| Débit perméat normalisé | Baisse de 10 à 15 % |
| Pression transmembranaire normalisée | Hausse de 10 à 15 % |
| Différentiel de pression par étage | Hausse de 15 % |
| Conductivité perméat | Hausse persistante hors variation température/pression |
| Fréquence CIP | Si elle augmente, revoir prétraitement et recovery |

#### 28.3 Données minimales de suivi membrane

| Donnée | Fréquence | Utilité |
|---|---|---|
| Débit feed, perméat, concentrat | Continu | Calcul recovery et bilan hydraulique. |
| Pression feed/concentrat/perméat | Continu | TMP, ΔP, colmatage. |
| Conductivité feed/perméat/concentrat | Continu ou journalier | Rejet sels, rupture membrane, recovery. |
| Température | Continu | Normalisation flux. |
| SDI ou turbidité amont | Journalier à hebdomadaire | Qualité prétraitement. |
| pH et ORP | Continu | Scaling, chlore résiduel, compatibilité membrane. |
| Nettoyages | À chaque CIP | Diagnostic dépôt et efficacité. |

### 29. Boues, déshydratation et resource efficiency

Kemira et Kurita insistent sur le fait que le coût d’un traitement chimique ne se limite jamais au prix du coagulant. Il faut intégrer la production de boues, leur conditionnement, leur siccité, leur transport, leur valorisation ou élimination.

#### 29.1 Chaîne boues type

1. **Production** : boues biologiques, boues chimiques, boues DAF, boues de précipitation, concentrats, médias usés.
2. **Épaississement** : gravitaire, flottation, tambour, table d’égouttage.
3. **Conditionnement** : polymère, coagulant, chaux, ajustement pH.
4. **Déshydratation** : centrifugeuse, filtre-presse, presse à vis, lits de séchage.
5. **Stabilisation** : digestion, chaulage, compostage, séchage thermique.
6. **Valorisation / élimination** : agriculture, compost, incinération, cimenterie, centre spécialisé, récupération P ou énergie.

#### 29.2 Indicateurs de performance boues

| Indicateur | Formule | Utilité |
|---|---|---|
| Siccité | \(MS / masse\;boues\;humides\) | Détermine transport et coût. |
| Capture de solides | \(MS_{cake}/MS_{entrée}\) | Mesure performance déshydratation. |
| Dose polymère spécifique | \(kg\;polymère/tMS\) | Optimise coût et qualité cake. |
| Volume de boues par m³ traité | \(m^3\;boues/m^3\;eau\) | Compare filières chimiques/biologiques. |
| Coût boues spécifique | \(€/tMS\) ou \(€/m^3\;eau\) | Intègre coût réel de traitement. |

#### 29.3 Choix du polymère

| Situation | Polymère probable | Essais nécessaires |
|---|---|---|
| Boues biologiques négatives | Cationique | Charge, masse moléculaire, cisaillement. |
| Boues minérales / hydroxydes | Anionique ou non ionique selon charge | Jar-test, CST, drainage, cake. |
| DAF graisses | Cationique ou coagulant + polymère | Flottation, boues collantes, siccité. |
| Précipitation métaux | Polymère adapté au pH et sels | Décantation, filtration, lixiviation. |

### 30. Smart process management et optimisation en ligne

Le pilotage moderne ne consiste pas seulement à ajouter des capteurs. Il consiste à relier mesure, modèle, action et vérification. Kemira met en avant l’intérêt du smart process management pour améliorer dosage chimique, phosphore, DCO, désinfection, désodorisation, débordements et déshydratation.

#### 30.1 Architecture de pilotage recommandée

| Niveau | Exemple | Objectif |
|---|---|---|
| Mesure brute | pH, débit, turbidité, UV254, conductivité, NH₄, PO₄, ORP | Observer en temps réel. |
| Indicateur calculé | Charge kg/j, dose mg/L, kWh/m³, rendement, SVI, flux normalisé | Transformer données en décision. |
| Règle de contrôle | Dose coagulant proportionnelle à turbidité/UV254, aération pilotée NH₄/O₂ | Agir automatiquement avec garde-fous. |
| Validation | Analyse labo, jar-test, bilan mensuel | Vérifier que le contrôle améliore réellement coût et conformité. |
| Apprentissage | Historique saisons, pluie, production, dérives membranes | Anticiper les changements de charge. |

#### 30.2 Contrôles automatisables par procédé

| Procédé | Variable manipulée | Mesure de contrôle | Logique |
|---|---|---|---|
| Coagulation | Dose coagulant, pH, polymère | Turbidité, UV254, zêta, streaming current | Ajuster dose à la variabilité de l’eau brute. |
| DAF | Recycle, pression, coagulant, polymère | MES sortie, niveau boues, turbidité | Stabiliser séparation et boues. |
| Boues activées | Air, recirculation, purge | NH₄, NO₃, O₂, SVI, redox | Réduire énergie et maintenir nitrification. |
| UASB/EGSB | Charge, recirculation, alcalinité | pH, AGV/TAC, biogaz, CH₄ | Prévenir acidose et inhibition. |
| MBR | Flux, relaxation, backwash, air scour | TMP normalisée, ΔP, turbidité perméat | Limiter colmatage et énergie. |
| NF/OI | Recovery, pression, antiscalant | Conductivité, ΔP, flux normalisé, SDI | Prévenir scaling/fouling. |
| ZLD | Recovery, évaporation, purge sels | Conductivité, TDS, cristallisation, énergie | Éviter surconcentration et surcoût. |

### 31. Checklists opérationnelles par famille d’installation

#### 31.1 Checklist quotidienne — station physico-chimique / DAF

- Vérifier débit entrant, pH, conductivité, température, turbidité/MES.
- Vérifier niveaux de cuves coagulant, polymère, acide/base.
- Contrôler débit réel des pompes doseuses et absence de désamorçage.
- Observer flocs : taille, cohésion, vitesse de montée/décantation.
- Mesurer turbidité ou MES sortie.
- Contrôler niveau boues, extraction, siccité approximative.
- Noter toute variation production industrielle, lavage, CIP, pluie ou rejet accidentel.

#### 31.2 Checklist quotidienne — biologique aérobie / MBR

- Vérifier O₂ dissous, pH, température, débit, charge DCO/DBO si disponible.
- Contrôler NH₄-N et NO₃-N selon objectif nitrification/dénitrification.
- Observer mousse, odeur, couleur, décantabilité, flocs.
- Suivre SVI, MLSS, MVS et âge des boues selon fréquence définie.
- Pour MBR : suivre TMP normalisée, flux, backwash, turbidité perméat.
- Vérifier purges boues et recirculations.
- Vérifier compresseurs, diffuseurs, pompes, alarmes et consommation kWh.

#### 31.3 Checklist quotidienne — UASB/EGSB/méthanisation

- Vérifier pH, température, débit, DCO entrée/sortie.
- Suivre AGV/TAC, alcalinité, sulfures si risque.
- Suivre biogaz : débit, CH₄, H₂S, pression, torchère/cogénération.
- Contrôler recirculation, distribution hydraulique, pertes de granules.
- Vérifier absence de toxiques, chocs pH, détergents, désinfectants, solvants.
- Noter toute baisse de biogaz avant baisse de pH : signe précoce d’inhibition.

#### 31.4 Checklist quotidienne — chaudière et refroidissement

- Chaudière : conductivité, pH, phosphate, sulfite ou scavenger, dureté appoint, silice selon pression.
- Condensats : pH, fer, cuivre, conductivité, retour condensats.
- Tour de refroidissement : conductivité, pH, dureté, alcalinité, biocide, cycles, purge.
- Vérifier corrosion coupons, dépôts, échangeurs, ΔT, ΔP et appoint d’eau.
- Enregistrer purges et consommations pour bilan eau/énergie.

#### 31.5 Checklist hebdomadaire / mensuelle

| Fréquence | Actions |
|---|---|
| Hebdomadaire | Jar-test rapide si qualité variable, vérification pompes doseuses, bilan réactifs, inspection boues, nettoyage sondes. |
| Mensuelle | Bilan massique complet, coût €/m³, énergie kWh/m³, rendement par paramètre, calibration instruments, revue alarmes. |
| Trimestrielle | Audit sécurité chimique, performance membranes/CIP, inspection mécanique, revue stockage produits, mise à jour consignes. |
| Annuelle | Revue de conformité, optimisation CAPEX/OPEX, vieillissement équipements, plan de renouvellement, formation opérateurs. |

### 32. Ajouts à répercuter dans les annexes Excel

Les apports des quatre handbooks doivent être intégrés dans les annexes de calcul et d’exploitation sous forme d’onglets complémentaires :

| Nouvel onglet recommandé | Objectif | Entrées | Sorties |
|---|---|---|---|
| Coagulation avancée | Relier dose, alcalinité, pH, boues et coût. | Q, turbidité, UV254/TOC, TAC, coagulant, polymère. | Dose, alcalinité consommée, boues, coût €/m³. |
| Jar-test | Convertir résultats labo en dose site. | Bécher, dose, pH, turbidité, MES, volume boues. | Dose optimale, courbes, coût, robustesse. |
| Chaudière | Cycles, purge, dureté, silice, O₂. | Appoint, cycles, pression, conductivité, silice. | Purge, économie eau/énergie, alertes. |
| Refroidissement | Cycles, scaling, corrosion, biocide. | Appoint, évaporation, conductivité, dureté, alcalinité. | Purge, cycles, indices, coût. |
| Membranes exploitation | Normalisation flux/TMP et CIP. | Débits, pressions, température, conductivité. | Flux normalisé, recovery, alerte CIP. |
| Boues | Polymère, capture, siccité, coût. | MS, débit boues, polymère, cake, transport. | kgMS/j, siccité, €/tMS, €/m³ eau. |

### 33. Bibliographie complémentaire fournie par l’utilisateur

- Frank R. Spellman, *Handbook of Water and Wastewater Treatment Plant Operations*, CRC Press, 2003.
- Kemira, *Water Handbook — About Water Treatment*, 2020.
- Kurita, *Handbook of Water Treatment*.
- MWH, *Water Treatment: Principles and Design*.

Ces sources doivent être conservées comme références internes du corpus et utilisées pour justifier les futures fiches d’exploitation, les annexes de calcul, les checklists et les onglets Excel avancés.
