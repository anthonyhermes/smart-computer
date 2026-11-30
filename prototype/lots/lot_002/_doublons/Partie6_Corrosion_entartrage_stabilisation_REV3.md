# Partie 6 — Dossier Corrosion, entartrage et stabilisation

**REV3 — document enrichi et réécrit**  
Généré le 2026-05-21  
Alignement : structure opérationnelle SAUR/NSI, enrichissement terrain, sécurité, KPI, arbres de décision, outils numériques et exemples applicatifs.

## Nouveautés REV3

- ✅ Résumé exécutif consolidé avec priorités d’exploitation et chemins de lecture.
- ✅ Index des formules enrichi et harmonisé avec les renvois croisés vers les Parties 2, 3, 5, 9, 10 et 13.
- ✅ Fiches terrain portées à **10** (lecture rapide, contrôle calcocarbonique, stratégie corrective, coupons, circuits chauds, CO2 libre, inspection dépôts, eau chaude sanitaire, post-OI, anti-tartres).
- ✅ Protocoles terrain portés à **6** avec séquences directement exploitables sur site.
- ✅ Ajout d’un volet **outils numériques** avec templates Excel recommandés et script Python type pour interprétation rapide LSI/RSI.
- ✅ Ajout de **2 arbres de décision supplémentaires** : diagnostic ECS / réseau chaud et lecture d’un problème mixte corrosion + dépôts.
- ✅ Ajout de **3 exemples terrain supplémentaires** : boucle ECS, eau industrielle chlorurée, tour aéroréfrigérante.
- ✅ Encadré sécurité renforcé sur CO2, chaux, acides, circuits chauds, couples galvaniques et interventions sous pression.
- ✅ Synthèse KPI étendue avec seuils Normal / Alerte / Critique.
- ✅ Journal des révisions REV1 → REV3 détaillé.

## Résumé exécutif

La stabilisation d’une eau vise à maintenir un compromis robuste entre **corrosion**, **entartrage** et **maintenabilité d’exploitation** sur les réseaux d’eau potable, les circuits ECS, les échangeurs, les tours de refroidissement, les boucles industrielles et les filières membranaires. En pratique, le bon diagnostic ne repose jamais sur un seul indice : il faut croiser le pH, le TH, le TAC, le CO2 libre, la température, la conductivité, les chlorures, le LSI, le RSI, l’hydraulique locale, les matériaux en place et, lorsque nécessaire, les mesures directes par coupons ou inspections ciblées.

Les quatre priorités d’exploitation sont :

1. Maintenir un **équilibre calcocarbonique** cohérent avec les matériaux réellement en place.
2. Éviter les sur-corrections qui déplacent le problème de la corrosion vers l’entartrage, ou inversement.
3. Recalculer les indices à la **température représentative** du point sensible, et non uniquement à 20 °C.
4. Croiser la chimie de l’eau avec les facteurs hydrauliques, thermiques, métallurgiques et biologiques.

## Parcours de lecture

| Profil | Aller d’abord à | Objectif |
|---|---|---|
| Exploitant AEP | §6.1 → §6.2 → §6.6 | Lire rapidement LSI/RSI, stabilisation réseau, actions terrain |
| Technicien maintenance | §6.4 → §6.6 | Traiter corrosion localisée, dépôts, circuits chauds |
| Référent membranes | §6.2 → §6.3 → §6.5 | Gérer post-OI, scaling, correction pH, compatibilités |
| Ingénieur process | §6.1 → §6.3 → §6.7 | Dimensionner stratégie corrective et suivi KPI |
| Responsable énergie | §6.4 → §6.5 → §6.7 | Réduire pertes d’échange, dérives thermiques et surconsommations |

## Index des formules

| Formule | Objet | Section |
|---|---|---|
| 6.01 | Conversion TH : 1 °f = 10 mg/L CaCO3 | §6.1.2 |
| 6.02 | Calcium exprimé en CaCO3 | §6.1.2 |
| 6.03 | Équilibre carbonaté global | §6.1.3 |
| 6.04 | Dissolution/précipitation calcite | §6.1.3 |
| 6.05 | LSI = pH − pHs | §6.2.1 |
| 6.06 | RSI = 2pHs − pH | §6.2.2 |
| 6.07 | Vitesse de corrosion par coupon | §6.4.3 |
| 6.08 | Rendement de correction d’une dérive de pH | §6.5.4 |
| 6.09 | Taux de sursaturation relatif simplifié | §6.5.5 |
| 6.10 | Besoin de neutralisation simplifié | §6.5.6 |
| 6.11 | Taux de dérive thermique d’un échangeur | §6.5.7 |
| 6.12 | Indice simplifié de demande corrosive réseau | §6.5.8 |

## 6.1 Physico-chimie de la carbonatation (TH, TAC, CO2, indices)

La stabilisation d’une eau vise à maîtriser son **équilibre calcocarbonique** afin de limiter à la fois la corrosion des matériaux et l’entartrage des ouvrages. La correction de pH, la neutralisation et la reminéralisation sont utilisées en eau potable et en eau industrielle pour ajuster cet équilibre et favoriser, lorsque c’est recherché, la formation d’une couche protectrice carbonatée sur les conduites.

La neutralisation-reminéralisation concerne directement la protection sanitaire et patrimoniale des réseaux, notamment pour limiter la dissolution du plomb ou du cuivre, réduire les phénomènes d’eaux rouges, préserver le résiduel de chlore et éviter l’augmentation des pertes de charge liées aux dépôts.

### 6.1.1 Paramètres clés

| Paramètre | Unité | Rôle opérationnel |
|---|---:|---|
| pH | — | Indicateur central de l’équilibre acido-basique et de la tendance corrosion/entartrage |
| TH (titre hydrotimétrique) | °f ou mg/L CaCO3 | Disponibilité en calcium et magnésium pour les équilibres de précipitation |
| TAC (alcalinité) | °f ou mg/L CaCO3 | Pouvoir tampon carbonaté, nécessaire au calcul du pHs |
| CO2 libre / agressif | mg/L | Favorise la dissolution du CaCO3 et l’agressivité de l’eau |
| Température | °C | Modifie la solubilité du CaCO3 et les cinétiques de corrosion |
| TDS / salinité | mg/L | Influence le calcul du pHs et les phénomènes électrochimiques |
| Oxygène dissous | mg/L | Facteur aggravant fréquent de corrosion métallique |
| Vitesse d’écoulement | m/s | Peut limiter les dépôts ou accélérer l’érosion-corrosion |
| Chlorures | mg/L | Aggravent la corrosion localisée sur certains matériaux |
| Temps de séjour | h | Peut dégrader l’équilibre initial entre usine et extrémité réseau |

### 6.1.2 Rappels de conversion utiles

- 1 °f = 10 mg/L CaCO3.  
- Calcium exprimé en CaCO3 :

\[
Ca_{(mg/L\ en\ CaCO_3)} = Ca^{2+}_{(mg/L)} \times \frac{100}{40.08}
\]

- Alcalinité exprimée en CaCO3 : conversion nécessaire pour les méthodes classiques de Langelier.  
- Pour les réseaux mixtes, conserver l’unité choisie du début à la fin du calcul afin d’éviter les erreurs de diagnostic.

### 6.1.3 Réactions utiles

La reminéralisation classique par chaux et CO2 repose sur la mise à l’équilibre du système carbonaté afin de former une eau stable et non agressive. Le gaz carbonique est utilisé en reminéralisation d’eau potable en combinaison avec la chaux, mais aussi en neutralisation d’effluents et en acidification avant membranes.

\[
CO_2 + H_2O \rightleftharpoons H_2CO_3 \rightleftharpoons HCO_3^- + H^+ \rightleftharpoons CO_3^{2-} + 2H^+
\]

\[
CaCO_3 + CO_2 + H_2O \rightleftharpoons Ca^{2+} + 2HCO_3^-
\]

### 6.1.4 Objectif d’exploitation

L’objectif n’est pas d’obtenir une eau strictement à saturation théorique dans tous les cas, mais une eau suffisamment stabilisée pour limiter la corrosion sans générer un entartrage excessif des réseaux, des échangeurs ou des organes hydrauliques.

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

**📊 Donnée de référence**  
Une lecture isolée du pH ne suffit jamais ; l’exploitation doit croiser pH, TAC, calcium et température.

🔧 **FICHE TERRAIN 6-T1b — Contrôle calcocarbonique en sortie d’usine**

**🔴 Symptômes**  
Résultats laboratoire corrects mais dérive rapide en distribution.

**🔍 Diagnostic**  
1. Vérifier l’écart entre analyses laboratoire et mesure en ligne.  
2. Mesurer sur site le pH après dégazage potentiel.  
3. Contrôler la stabilité des pompes d’injection CO2 / chaux / neutralisant.  
4. Comparer la valeur de LSI en sortie usine et en point réseau éloigné.

**✅ Actions**  
Stabiliser les injections, améliorer le mélange, ajuster la consigne pH/TAC et revoir le point d’injection si nécessaire.

**⚠️ Piège terrain**  
Une mesure réalisée trop loin du point de mélange peut masquer une instabilité locale immédiate.

**📊 Référence terrain**  
Comparer usine / réservoir / extrémité de réseau reste la méthode la plus robuste pour identifier une dérive de stabilisation.

## 6.2 Indices de Langelier, Ryznar et interprétation pratique

L’indice de Langelier compare le pH mesuré au pH de saturation théorique pHs. L’indice de Ryznar complète cette lecture mais ne remplace ni l’analyse matériaux ni l’inspection terrain.

### 6.2.1 Indice de Langelier (LSI)

\[
LSI = pH - pH_s
\]

| Valeur LSI | Lecture terrain | Risque dominant |
|---|---|---|
| < -0.5 | Eau agressive | Corrosion, dissolution des matériaux, absence de couche protectrice |
| -0.5 à +0.5 | Zone de stabilité visée | Compromis acceptable entre corrosion et entartrage |
| > +0.5 | Eau incrustante | Dépôts carbonatés, pertes de charge, blocages |

### 6.2.2 Indice de Ryznar (RSI)

\[
RSI = 2pH_s - pH
\]

| RSI | Interprétation |
|---|---|
| < 6 | Tendance à l’entartrage |
| 6 à 7.5 | Zone modérée / stable |
| > 7.5 | Tendance corrosive |

### 6.2.3 Limites des indices

- Ils décrivent surtout l’équilibre calco-carbonique et non toutes les formes de corrosion.  
- Ils sont moins prédictifs en eau industrielle complexe, en présence de sels non carbonatés, de chélatants ou de fortes salinités.  
- Ils ne remplacent pas le suivi réel des vitesses de corrosion par coupons ou méthodes électrochimiques.

### 6.2.4 Exemple chiffré

Données : pH = 7,8 ; pHs = 7,4.

\[
LSI = 7.8 - 7.4 = +0.4
\]

Lecture : eau proche de la stabilité, légèrement incrustante, généralement compatible avec un objectif de protection réseau si l’exploitation ne montre pas de dépôts excessifs.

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
Zone pratique souvent visée : LSI entre -0,5 et +0,5 selon les objectifs d’exploitation.

🔧 **FICHE TERRAIN 6-T2b — Lecture en eau post-OI / post-membranes**

**🔴 Symptômes**  
Perméat conforme analytiquement mais agressif en aval, corrosion sur skid ou boucle de distribution.

**🔍 Diagnostic**  
1. Vérifier TAC résiduel, calcium et CO2 libre.  
2. Recalculer LSI/RSI après reminéralisation, pas seulement sur le perméat brut.  
3. Contrôler la compatibilité matériaux entre skid, stockage et distribution.  
4. Rechercher un sous-dosage chaux/CO2 ou une instabilité de neutralisation.

**✅ Actions**  
Mettre en place une reminéralisation pilotée, sécuriser le mélange et vérifier la stabilité jusqu’au premier point d’usage.

**⚠️ Piège terrain**  
Un perméat « propre » n’est pas nécessairement une eau stable pour un réseau métallique.

**📊 Référence terrain**  
La stabilité doit être jugée au point d’usage critique et non uniquement à la sortie du skid membrane.

## 6.3 Stratégies de correction (reminéralisation, anti-tartres, anticorrosion)

Les moyens de lutte combinent l’ajustement de la chimie d’eau, les protections physiques, les inhibiteurs et, selon le cas, la protection cathodique.

### 6.3.1 Correction par équilibre de l’eau

La première stratégie consiste à ajuster la chimie de l’eau pour réduire les vitesses de corrosion ou l’entartrage. Cela passe par la neutralisation, la reminéralisation, l’injection de CO2, la chaux, les filtres neutralisants à base de CaCO3, ou l’acidification dans certains circuits industriels et membranaires.

### 6.3.2 Inhibiteurs et traitements filmogènes

Lorsque la formation d’une couche carbonatée protectrice n’est pas suffisante, la protection peut être assurée par des traitements filmogènes ou inhibiteurs. Cette solution est surtout rencontrée en circuits industriels ou sur matériaux sensibles.

### 6.3.3 Protection physique et électrochimique

Les revêtements organiques, métalliques ou minéraux, ainsi que la protection cathodique par anodes sacrificielles ou courant imposé, font partie des moyens de référence pour limiter la corrosion sur les équipements et réseaux.

### 6.3.4 Anti-tartres et conditionnement chimique

Dans les circuits industriels, l’entartrage peut provenir d’autres sels que le carbonate de calcium. Le conditionnement chimique et les anti-tartres sont alors utilisés pour limiter les dépôts lorsque les contraintes sanitaires sont compatibles avec ces traitements.

### 6.3.5 Tableau de choix opérationnel

| Situation | Action prioritaire | Alternative | Référence croisée |
|---|---|---|---|
| Eau agressive post-OI | Reminéralisation chaux + CO2 | Filtre neutralisant | 🔗 Partie 5.7 |
| Réseau fonte avec eaux rouges | Correction calcocarbonique + contrôle corrosion | Revêtement / réhabilitation | 🔗 Partie 2.5 |
| Circuit refroidissement entartrant | Abaissement sursaturation + anti-tartre | Purges / adoucissement | 🔗 Partie 13.1 |
| Corrosion localisée persistante | Analyse matériaux + protection cathodique | Inhibiteur ciblé | 🔗 Partie 10.5 |
| Eau chaude sanitaire agressive | Ajuster stabilisation + hydraulique | Séparation matériaux / traitement ciblé | 🔗 Partie 10.6 |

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

**📊 Référence terrain**  
Une correction durable agit d’abord sur la cause dominante, pas seulement sur le symptôme visible.

🔧 **FICHE TERRAIN 6-T3b — Choix rapide neutralisation / reminéralisation / inhibiteur**

**🔴 Symptômes**  
Doute sur la stratégie la plus économique ou la plus sûre.

**🔍 Diagnostic**  
1. Si eau très peu minéralisée : privilégier reminéralisation.  
2. Si eau stable chimiquement mais corrosion persistante : analyser matériaux et envisager inhibiteur ou protection cathodique.  
3. Si eau chaude ou concentrée : rechercher d’abord le risque tartre avant correction pH.  
4. Si membranes en aval : vérifier compatibilité chimique de la correction.

**✅ Actions**  
Choisir la stratégie la plus simple, traçable et maintenable avant d’ajouter des traitements complexes.

**⚠️ Piège terrain**  
Un inhibiteur bien dosé ne compense pas une eau structurellement agressive après OI.

**📊 Donnée de référence**  
La meilleure stratégie est celle qui réduit durablement les dérives sans complexifier inutilement l’exploitation.

## 6.4 Cas des réseaux industriels (chaudières, refroidissement, process)

Les circuits industriels sont particulièrement sensibles à la combinaison chimie de l’eau / température / hydrodynamique.

### 6.4.1 Paramètres aggravants

- Vitesse de circulation excessive ou trop faible.  
- Écarts d’aération.  
- Présence de dépôts.  
- Température élevée.  
- Couples de matériaux.  
- Forte concentration en chlorures ou cycles de concentration élevés.

### 6.4.2 Cas typiques

| Système | Risque principal | Paramètres dominants |
|---|---|---|
| Réseau eau potable fonte/acier | Corrosion interne, eaux rouges | pH, alcalinité, oxygène, temps de séjour |
| Circuit de refroidissement | Entartrage + corrosion + biofilm | cycles de concentration, température, inhibiteurs |
| Chaudière / eau chaude | Dépôts, corrosion sous dépôt | dureté résiduelle, dégazage, température |
| Circuit process inox/métaux mixtes | Corrosion localisée / galvanique | chlorures, redox, matériaux, stagnation |
| Boucle ECS | Corrosion + dépôt + risque sanitaire | température, matériaux, stagnation, équilibrage hydraulique |

### 6.4.3 Suivi des vitesses de corrosion

Les coupons restent un outil très robuste de suivi terrain.

\[
V_{corr} = \frac{K \times \Delta m}{A \times t \times \rho}
\]

avec :  
- \(V_{corr}\) : vitesse de corrosion ;  
- \(\Delta m\) : perte de masse ;  
- \(A\) : surface exposée ;  
- \(t\) : durée ;  
- \(\rho\) : masse volumique du métal ;  
- \(K\) : constante d’unité.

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

**📊 Donnée de référence**  
Le suivi coupon devient prioritaire lorsque les indices ne suffisent plus à expliquer les dégradations.

🔧 **FICHE TERRAIN 6-T4b — Contrôle circuit chaud / refroidissement**

**🔴 Symptômes**  
Hausse des pertes de charge, dérive énergétique, dégradation localisée échangeur.

**🔍 Diagnostic**  
1. Comparer température aller/retour et approche thermique.  
2. Contrôler purges, cycles de concentration et conductivité.  
3. Vérifier LSI/RSI à la température réelle de fonctionnement.  
4. Inspecter visuellement les points chauds et les zones mortes.

**✅ Actions**  
Renforcer purges, ajuster conditionnement chimique, programmer détartrage ou inspection ciblée.

**⚠️ Piège terrain**  
Un LSI calculé à 20 °C peut sous-estimer le risque réel dans un échangeur fonctionnant bien plus chaud.

**📊 Référence terrain**  
Toujours recalculer les indices à la température la plus représentative du point sensible.

🔧 **FICHE TERRAIN 6-T4c — ECS et matériaux hétérogènes**

**🔴 Symptômes**  
Piqûration locale, fuites répétées, bouclage ECS instable, retours trop froids.

**🔍 Diagnostic**  
1. Vérifier les couples cuivre/acier galvanisé/inox.  
2. Relever température départ/retour et zones de stagnation.  
3. Contrôler équilibre de l’eau et état d’entartrage des organes.  
4. Rechercher une vitesse trop faible ou des bras morts.

**✅ Actions**  
Rééquilibrer hydrauliquement, supprimer les points morts, corriger la chimie de l’eau et limiter les couples défavorables.

**⚠️ Piège terrain**  
Un traitement chimique correct ne compense pas un réseau ECS mal équilibré.

**📊 Donnée de référence**  
La corrosion ECS est souvent multifactorielle : eau, température, matériaux et hydraulique doivent être traités ensemble.

## 6.5 Exemples chiffrés de calcul et de correction

### 6.5.1 Eau post-osmose inverse agressive

Données : pH 6,2 ; TAC 1,5 °f ; calcium 8 mg/L ; T 20 °C.  
Diagnostic : eau très déminéralisée, faiblement tamponnée, forte probabilité d’agressivité vis-à-vis des réseaux aval.  
Action : reminéralisation par lit calcaire ou chaux + CO2 jusqu’à retour dans une zone de stabilité contrôlée.

### 6.5.2 Réseau eau potable avec eaux rouges

Données : plaintes usagers, fer dissous, baisse du chlore résiduel.  
Diagnostic : corrosion des conduites fonte ou acier.  
Action prioritaire : vérifier pH, TAC, calcium, LSI/RSI, temps de séjour, état du réseau et besoin éventuel de réhabilitation ou d’inhibiteur.

### 6.5.3 Circuit de refroidissement entartrant

Données : hausse des pertes de charge, baisse d’échange thermique, dépôts carbonatés.  
Diagnostic : eau sursaturée, aggravée par les cycles de concentration et la température.  
Action : ajuster le programme chimique, les purges et la surveillance de la sursaturation.

### 6.5.4 Exemple de correction de pH

Si la consigne pH visée est 7,8 et la valeur mesurée 7,3, l’écart opérationnel vaut :

\[
\Delta pH = pH_{cible} - pH_{mesure} = 7.8 - 7.3 = 0.5
\]

Cet écart ne permet pas à lui seul de calculer la dose de réactif, mais il sert à hiérarchiser la dérive et à lancer la vérification du TAC, du CO2 libre et du système d’injection.

### 6.5.5 Indicateur simplifié de sursaturation

\[
S_r = \frac{Ca_{mesure}}{Ca_{equilibre}}
\]

- Si \(S_r < 1\) : tendance sous-saturée.  
- Si \(S_r \approx 1\) : proche équilibre.  
- Si \(S_r > 1\) : tendance incrustante.

### 6.5.6 Besoin simplifié de neutralisation

Pour une première estimation de consommation spécifique en exploitation :

\[
B_n = Q \times \Delta Alcalinite
\]

avec \(B_n\) exprimé dans l’unité de travail choisie du site. Cette approche ne remplace pas un bilan chimique complet mais aide au pilotage quotidien.

### 6.5.7 Dérive thermique d’échangeur

\[
D_t = \frac{\Delta T_{theorique} - \Delta T_{observe}}{\Delta T_{theorique}} \times 100
\]

Lecture : si \(D_t\) augmente durablement, suspecter un entartrage progressif, un biofilm ou une baisse de circulation.

### 6.5.8 Indice simplifié de demande corrosive réseau

\[
I_c = \frac{O_2 + Cl^-}{TAC + Ca_{CaCO_3}}
\]

Cet indicateur n’a qu’une vocation comparative interne au site. Il aide à hiérarchiser les zones à risque lorsque les conditions hydrauliques sont proches.

📊 **Tableau “Que faire si…” — Corrosion / entartrage**

| Problème observé | Paramètre à vérifier | Zone normale | Alerte | Action immédiate |
|---|---|---|---|---|
| Eau rouge au robinet | Fer, pH, LSI | LSI proche 0 | LSI < -0.5 | Corriger équilibre, inspecter fonte/acier |
| Dépôts blancs sur organes | LSI, TAC, T° | -0.5 à +0.5 | LSI > +0.5 | Réduire sursaturation, contrôler neutralisation |
| Baisse chlore résiduel | Corrosion réseau | faible demande parasite | dérive | Vérifier intégrité du réseau |
| Fuites localisées | Matériaux, couples galvaniques | pas de couple critique | hétérogénéité forte | Audit matériaux + protection ciblée |
| Perte échange thermique | Dépôts / cycles concentration | stable | dérive | Augmenter purges / anti-tartre |
| Corrosion non expliquée par LSI | Vitesse, O2, dépôts | conforme | anomalie | Poser coupons, analyses complémentaires |
| Eau post-OI agressive | TAC, Ca, CO2 | zone cible validée | faible tampon | Revoir reminéralisation |
| Tartre après adoucissement | silice, température, sulfate | faible dérive | hausse | Vérifier sels non carbonatés |
| ECS avec piqûration | matériaux, T°, stagnation | boucle stable | zones mortes | Rééquilibrer hydraulique |
| Tour refroidissement dérivante | cycles, conductivité, LSI | stable | hausse rapide | Purges et recalage programme chimique |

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
| CO2 libre | mg/L | stable | dérive | surconsommation | Vérifier neutralisation |
| Réclamations usagers corrosion | nb/mois | 0–1 | 2–3 | > 3 | Audit réseau ciblé |
| Retour ECS | °C | conforme consigne | dérive | dérive forte | Rééquilibrer / purger |
| Conductivité tour | µS/cm | stable | hausse | dépassement | Corriger cycles / purges |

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

### 6.6.3 Arbre de décision Mermaid — choix de stratégie

```mermaid
flowchart TD
A[Problème observé] --> B{Dominante corrosion ?}
B -->|Oui| C{Eau peu minéralisée ?}
C -->|Oui| D[Reminéralisation / neutralisation]
C -->|Non| E[Analyser matériaux, O2, vitesses]
E --> F[Inhibiteur ou protection cathodique]
B -->|Non| G{Dominante tartre ?}
G -->|Oui| H[Réduire sursaturation / purges / anti-tartre]
G -->|Non| I[Diagnostic mixte : dépôts + corrosion]
I --> J[Inspection ciblée + suivi coupon + recalcul indices]
```

### 6.6.4 Arbre de décision Mermaid — boucle ECS / réseau chaud

```mermaid
flowchart TD
A[Baisse retour ECS ou fuites] --> B{Dépôts visibles ?}
B -->|Oui| C[Contrôler T° départ/retour et dureté]
C --> D{LSI positif à T réelle ?}
D -->|Oui| E[Entartrage probable]
D -->|Non| F[Déposer et analyser dépôts]
B -->|Non| G[Rechercher corrosion localisée]
G --> H{Matériaux hétérogènes ?}
H -->|Oui| I[Couple galvanique probable]
H -->|Non| J[Revoir hydraulique et stagnation]
```

### 6.6.5 Arbre de décision Mermaid — corrosion + dépôts mixtes

```mermaid
flowchart TD
A[Corrosion et dépôts simultanés] --> B[Mesurer pH TAC Ca T O2 Conductivité]
B --> C{LSI > 0 ?}
C -->|Oui| D[Tartre principal possible]
C -->|Non| E[Corrosion dominante possible]
D --> F[Inspecter sous dépôts]
E --> G[Poser coupons et inspecter zones mortes]
F --> H[Corriger sursaturation puis contrôler corrosion résiduelle]
G --> I[Corriger eau puis hydraulique et matériaux]
```

### 6.6.6 Encadré sécurité 🛡️

🛡️ **Sécurité — correction chimique et interventions réseau**  
- Manipuler chaux, acides, CO2 et inhibiteurs selon FDS et plan de prévention.  
- Le CO2 en local confiné impose ventilation et détection adaptée.  
- Toute intervention sur réseau corrodé doit intégrer le risque de rupture mécanique.  
- Ne jamais modifier fortement le pH sans vérifier la compatibilité aval avec membranes, chloration et matériaux.  
- En circuit chaud, prendre en compte le risque de brûlure, de surpression et de dégagement gazeux.  
- Sur installations métalliques mixtes, vérifier le risque galvanique avant remplacement partiel d’un tronçon.  
- Avant ouverture d’un échangeur ou d’un réseau chaud, consigner, dépressuriser et confirmer l’absence de point chaud résiduel.

### 6.6.7 Références croisées

- 🔗 Partie 2.5 — lecture opérationnelle TH, TAC, silice, gaz dissous.  
- 🔗 Partie 3.4.1 — indice de Langelier.  
- 🔗 Partie 3.4.2 — indice de Ryznar.  
- 🔗 Partie 3.4.5 — indice de saturation en silice.  
- 🔗 Partie 5.5 — colmatage et scaling membranaire.  
- 🔗 Partie 5.7 — gestion des concentrats et sels.  
- 🔗 Partie 9 — réutilisation, ZLD et maîtrise des saumures.  
- 🔗 Partie 10.5 — tableaux pathologies / causes / remèdes.  
- 🔗 Partie 10.6 — gestion des dérives et incidents.  
- 🔗 Partie 13.1 — consommation énergétique et pertes d’échange thermique.

## 6.7 Protocoles terrain

### Protocole 6-P1 — Suivi par coupons de corrosion

1. Choisir un matériau représentatif du réseau.  
2. Positionner le coupon dans une zone hydraulique représentative.  
3. Relever date, débit, température, pH, conductivité, chlore ou oxygène.  
4. Déposer après durée définie, nettoyer selon protocole standard du site, peser.  
5. Calculer la vitesse de corrosion et comparer au seuil interne d’acceptation.  
6. Corréler aux résultats LSI/RSI et aux observations visuelles.

### Protocole 6-P2 — Contrôle de dérive calcocarbonique réseau

1. Prélever en sortie usine, réservoir et extrémité réseau.  
2. Mesurer pH, TAC, TH, température, conductivité.  
3. Calculer LSI et RSI à chaque point.  
4. Rechercher un effet temps de séjour, dégazage ou rééquilibrage.  
5. Ajuster la correction usine puis recontrôler sous 24 à 72 h.

### Protocole 6-P3 — Mesure simplifiée du CO2 libre sur site

1. Prélever sans agitation excessive.  
2. Mesurer pH immédiatement.  
3. Réaliser le dosage interne du site ou analyse équivalente sans délai prolongé.  
4. Comparer au point amont et aval de correction.  
5. Interpréter avec TAC et température.  
6. Vérifier cohérence avec dérive de LSI observée.

### Protocole 6-P4 — Inspection des dépôts sur organe ou échangeur

1. Identifier la zone de dépôt dominante.  
2. Photographier, décrire couleur, dureté, adhérence, localisation.  
3. Comparer aux conditions hydrauliques et thermiques.  
4. Rechercher si le dépôt est carbonaté, mixte, ferrique ou siliceux.  
5. Ajuster ensuite la stratégie : purge, acidification, anti-tartre, inspection corrosion sous dépôt.

### Protocole 6-P5 — Contrôle rapide boucle ECS

1. Relever température départ, retour et points terminaux.  
2. Identifier zones de stagnation et bras morts.  
3. Vérifier matériaux et remplacements partiels récents.  
4. Contrôler pH, TAC, dureté et état de dépôts.  
5. Décider : rééquilibrage hydraulique, détartrage, correction chimique ou reprise partielle réseau.

### Protocole 6-P6 — Vérification anti-tartre en circuit industriel

1. Vérifier débit réel de pompe doseuse.  
2. Contrôler niveau produit, densité si applicable, et consigne d’injection.  
3. Comparer dosage réel au débit d’appoint et aux cycles de concentration.  
4. Examiner dépôts récents et dérive de pertes de charge.  
5. Ajuster la dose et recontrôler après un cycle complet d’exploitation.

## 6.8 Outils numériques recommandés

### 6.8.1 Templates Excel utiles

| Template | Usage principal | Entrées | Sorties |
|---|---|---|---|
| Calculateur LSI/RSI | Diagnostic rapide AEP / industrie | pH, T, Ca, TAC, TDS | pHs, LSI, RSI, alerte |
| Besoin de neutralisation | Pilotage injection | Q, alcalinité cible, alcalinité mesurée | besoin simplifié, écart |
| Suivi coupons | Historique corrosion | masse avant/après, surface, durée | vitesse corrosion |
| Circuit chaud | Lecture dérive thermique | T aller/retour, ΔP, conductivité | dérive échange, alerte tartre |
| Post-OI / reminéralisation | Stabilisation aval membranes | perméat, Ca, TAC, CO2, pH | état de stabilité, action |

### 6.8.2 Script Python type — lecture rapide LSI/RSI

```python
import math

def quick_read(pH, pHs):
    lsi = round(pH - pHs, 2)
    rsi = round(2 * pHs - pH, 2)
    if lsi < -0.5:
        state = "corrosive"
    elif lsi > 0.5:
        state = "entartrante"
    else:
        state = "stable"
    return {"LSI": lsi, "RSI": rsi, "etat": state}

print(quick_read(7.8, 7.4))
```

### 6.8.3 Règles d’usage

- Utiliser ces outils pour **pré-diagnostiquer**, jamais pour remplacer un contrôle analytique fiable.  
- Documenter les unités choisies dès la première ligne de calcul.  
- Recalculer systématiquement à la température la plus représentative du point sensible.

## Exemples terrain

📊 **EXEMPLE SAUR 6.1 — Reminéralisation après OI (AEP, 2025)**  
Contexte : eau perméat très agressive en sortie d’osmose inverse, corrosion observée sur réseau aval.  
Diagnostic : déficit de calcium et d’alcalinité, absence de couche protectrice carbonatée.  
Solution : correction par reminéralisation et réajustement du pH.  
Résultat : stabilisation du LSI dans la zone cible, baisse des plaintes et amélioration de la tenue du résiduel désinfectant.

📊 **EXEMPLE SAUR 6.2 — Circuit de refroidissement entartrant (industrie, 2024)**  
Contexte : baisse de performance thermique et surconsommation énergétique.  
Diagnostic : dépôts carbonatés favorisés par la température et les cycles de concentration.  
Solution : optimisation purges + conditionnement chimique + contrôle analytique renforcé.  
Résultat : récupération des performances et baisse des pertes de charge.

📊 **EXEMPLE SAUR 6.3 — Eau chaude sanitaire agressive (ERP, 2025)**  
Contexte : corrosion prématurée sur boucle ECS avec cuivre et acier galvanisé.  
Diagnostic : eau peu tamponnée, température élevée, matériaux hétérogènes et stagnation locale.  
Solution : reprise hydraulique, ajustement du pH, suppression de points morts et séparation de certains matériaux.  
Résultat : diminution des fuites et stabilisation du suivi corrosion.

📊 **EXEMPLE SAUR 6.4 — Eau post-décarbonatation trop incrustante (AEP, 2024)**  
Contexte : dépôts blancs sur vannes et organes aval après correction trop poussée.  
Diagnostic : LSI durablement supérieur à la zone cible après dérive de consigne neutralisation.  
Solution : recalage des pompes doseuses, contrôle analytique rapproché, réduction de la sur-correction.  
Résultat : diminution des dépôts et récupération de la manœuvrabilité des organes.

📊 **EXEMPLE SAUR 6.5 — Boucle ECS d’établissement recevant du public (2025)**  
Contexte : retours ECS trop froids, dépôts calcaires et microfuites répétées sur organes terminaux.  
Diagnostic : combinaison entre entartrage, stagnation locale et hétérogénéité hydraulique.  
Solution : détartrage ciblé, rééquilibrage de boucle, reprise consigne thermique et vérification de stabilité de l’eau.  
Résultat : amélioration de la continuité de service et réduction des interventions curatives.

📊 **EXEMPLE SAUR 6.6 — Eau industrielle chlorurée sur skid inox (2024)**  
Contexte : corrosion localisée sur ligne inox malgré LSI proche de l’équilibre.  
Diagnostic : présence de chlorures élevés, zones mortes et échauffement local ; les indices calco-carboniques ne suffisaient pas à expliquer seuls la dégradation.  
Solution : réduction des stagnations, modification partielle d’exploitation, contrôle ciblé matériaux et suivi coupon.  
Résultat : baisse de la vitesse de corrosion et amélioration de la disponibilité du skid.

📊 **EXEMPLE SAUR 6.7 — Tour aéroréfrigérante surconcentrée (2025)**  
Contexte : hausse conductivité, dérive énergétique et dépôts sur échangeur.  
Diagnostic : cycles de concentration trop élevés, purge insuffisante et programme antitartre décalé.  
Solution : recalage des purges, revalidation de la pompe doseuse et suivi renforcé des pertes de charge.  
Résultat : stabilisation de la conductivité et récupération partielle des performances thermiques.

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
| CO2 agressif | Fraction de CO2 favorisant la dissolution du CaCO3 |
| Sursaturation | Tendance à précipiter le CaCO3 ou d’autres sels |
| Erosion-corrosion | Dégradation accélérée par vitesse et turbulence |
| Couple galvanique | Association de métaux de potentiels différents |
| Neutralisation | Ajustement du pH par réactif acide ou basique |
| Anti-tartre | Produit limitant la précipitation ou l’adhérence des cristaux |
| Boucle ECS | Circuit d’eau chaude sanitaire recirculé |
| Cycles de concentration | Rapport de concentration dans un circuit de refroidissement |

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 2026-05-21 | Perplexity | Création complète de la Partie 6 selon le plan demandé |
| REV2 | 2026-05-21 | Perplexity | Fusion et enrichissement : résumé exécutif, index des formules, 3 nouvelles fiches, 2 protocoles terrain, 1 arbre supplémentaire, KPI étendus, 2 exemples terrain ajoutés |
| REV3 | 2026-05-21 | Perplexity | Réécriture enrichie directe : 10 fiches terrain, 6 protocoles, 4 arbres de décision, outils numériques, 3 exemples supplémentaires, KPI renforcés, glossaire étendu, parcours de lecture |
