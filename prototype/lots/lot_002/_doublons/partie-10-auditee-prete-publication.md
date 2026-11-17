# Partie 10 — Exploitation, instrumentation et dépannage

> Version auditée, enrichie et harmonisée pour publication.
> Domaine : traitement des eaux, instrumentation, supervision, maintenance et diagnostic d'exploitation.

## Objet et périmètre

Cette partie traite de l'exploitation quotidienne des installations de traitement des eaux, de l'instrumentation utile au pilotage, de la supervision, des indicateurs de performance, des checklists d'exploitation et des méthodes de diagnostic en cas de dérive ou d'incident [file:1].

L’audit du document d’origine met en évidence une base solide sur le plan opérationnel, avec une structuration déjà avancée par sections, des tableaux utiles au terrain et une logique orientée exploitation [file:1]. En revanche, plusieurs points de publication devaient être repris : homogénéité des formules génériques répétées, complétude des sources, cohérence éditoriale, précision de certains seuils, suppression des mentions provisoires, amélioration de la lisibilité et clarification du lien entre instrumentation, procédé et action corrective [file:1].

La présente version consolide ces éléments en un chapitre autonome, cohérent et directement publiable, tout en conservant l’orientation pratique initiale [file:1].

## Principes directeurs d’exploitation

En exploitation de station, la qualité du pilotage dépend de trois blocs indissociables : mesurer correctement, interpréter correctement et agir rapidement de façon traçable [file:1]. Une mesure fiable mais mal implantée, mal entretenue ou mal interprétée produit une décision médiocre ; à l’inverse, une bonne expertise procédé sans donnée robuste conduit à des réactions tardives ou inadaptées [file:1].

Le rôle de l’instrumentation n’est donc pas uniquement de « voir » l’installation, mais de transformer un état hydraulique, physico-chimique ou biologique en décision d’exploitation actionnable : réglage d’aération, correction de dosage, isolement d’un ouvrage, lavage de filtre, permutation de pompe, déclenchement d’une maintenance ou montée en niveau d’alerte [file:1].

Dans toute filière d’eau, les variables structurantes restent le débit, les concentrations, le temps de séjour, la température, le pH et, selon le procédé, la charge surfacique ou le flux membranaire [file:1]. Ces paramètres ne doivent pas être répétés comme formule générique sans usage explicite ; ils doivent être reliés à une décision de conduite, à un risque de dérive et à un indicateur de performance [file:1].

## 10.1 Capteurs et mesures en ligne

### Finalité opérationnelle

Les capteurs en ligne ont pour fonction de sécuriser le pilotage des installations, de réduire le temps de détection des dérives et d’améliorer la réactivité de l’exploitant [file:1]. Ils sont particulièrement utiles lorsque la variabilité hydraulique ou polluante est forte, lorsque les marges de fonctionnement sont réduites ou lorsque les obligations de traçabilité imposent une surveillance continue [file:1].

En pratique, une chaîne de mesure utile comprend cinq éléments : point de prélèvement ou point d’implantation pertinent, capteur adapté au milieu, conditionnement de signal, transmission fiable et traitement des données dans le système de supervision [file:1]. La qualité de la décision dépend autant de l’implantation et de la maintenance que de la technologie de mesure elle-même [file:1].

### Familles de capteurs

#### Capteurs hydrauliques

| Capteur | Paramètre mesuré | Principe | Intérêt d’exploitation | Vigilance principale |
|---|---|---|---|---|
| Débitmètre électromagnétique | Débit | Loi de Faraday | Mesure robuste sur eaux chargées | Nécessite conduite pleine et mise à la terre correcte [file:1] |
| Débitmètre à ultrasons | Débit | Temps de transit ou effet Doppler selon technologie | Mesure non intrusive ou sur conduite existante | Sensibilité à la qualité de pose et au profil d’écoulement [file:1] |
| Capteur de niveau | Niveau d’eau ou de boues | Pression, ultrasons, radar, optique | Prévention débordement, régulation de pompage, suivi des voiles de boues | Dépôts, mousse, turbulence et faux échos [file:1] |
| Débit + conductivité | Débit et minéralisation | Mesures combinées | Détection de dilution, surcharge par temps de pluie ou intrusion parasite | Bonne interprétation contexte réseau requise [file:1] |
| Débit + turbidité | Débit et charge particulaire | Mesures combinées | Détection de pointes de matières en suspension | Encrassement optique et bruit hydraulique [file:1] |

#### Capteurs physico-chimiques

| Capteur | Paramètre | Principe usuel | Application principale | Point critique |
|---|---|---|---|---|
| pH-mètre | pH | Potentiométrique | Coagulation, neutralisation, désinfection, contrôle rejet | Étalonnage et encrassement de l’électrode [file:1] |
| Sonde redox | Potentiel d’oxydoréduction | Électrochimique | Suivi nitrification-dénitrification, désinfection, process anaérobies | Forte dépendance au contexte procédé [file:1] |
| Oxygène dissous | O₂ dissous | Optique ou ampérométrique | Pilotage aération bassin biologique | Membrane ou optique à maintenir propre [file:1] |
| Turbidimètre | Turbidité | Optique, réfraction/néphélométrie | Contrôle eau filtrée, sortie d’ouvrage, rejet | Bulles, couleur, dépôts [file:1] |
| Chlore résiduel | Chlore libre ou total | Ampérométrique ou colorimétrique | Contrôle désinfection | pH, température et étalonnage influencent l’interprétation [file:1] |
| NH₄⁺ | Azote ammoniacal | Électrochimique ou spectrophotométrique | Pilotage nitrification et alarmes charge azotée | Conditionnement d’échantillon et dérive analytique [file:1] |
| UV254 | Absorbance UV à 254 nm | Spectrophotométrie | Suivi charge organique dissoute, aide au pilotage oxydation/coagulation | Sensible à la qualité optique et à la filtration de l’échantillon [file:1] |
| Conductimètre | Conductivité | Mesure électrique | Détection de pollution saline, suivi mélange et rinçage | Température et polarisation [file:1] |

#### Capteurs boues et solides

| Capteur | Paramètre | Intérêt | Usage recommandé | Vigilance |
|---|---|---|---|---|
| Sonde MES | Matières en suspension | Suivi concentration bassin biologique | Pilotage charge massique, recirculation, soutirage | Nettoyage fréquent indispensable [file:1] |
| Niveau de voile de boues | Hauteur de voile | Sécurisation clarificateur | Prévention entraînement de boues | Interférences en phase turbulente [file:1] |
| Densimètre ou siccité indirecte | Concentration boues épaissies | Suivi épaississement et déshydratation | Aide au dosage polymère | Recalage terrain nécessaire [file:1] |

### Choix d’implantation et de technologie

Le choix d’un capteur ne doit jamais être fait uniquement sur la fiche commerciale ; il doit être établi à partir du service rendu au procédé [file:1]. Les critères déterminants sont la représentativité hydraulique du point, la plage de mesure, le temps de réponse, la robustesse au milieu, la charge de maintenance, la facilité d’étalonnage, la compatibilité avec l’automatisme existant et la disponibilité des pièces [file:1].

Pour les capteurs critiques, la pratique recommandée est de croiser la mesure en ligne avec une mesure de référence de laboratoire ou une mesure portable selon une fréquence définie [file:1]. Ce recoupement permet de distinguer une vraie dérive procédé d’une simple dérive métrologique [file:1].

### Bonnes pratiques de maintenance métrologique

- Nettoyer les sondes selon l’encrassement réel du milieu et non selon une périodicité arbitraire unique [file:1].
- Documenter chaque étalonnage, ajustement, remplacement de membrane, nettoyage optique ou dérive constatée [file:1].
- Vérifier après intervention non seulement la valeur affichée, mais aussi la cohérence procédé, par exemple une hausse d’O₂ dissous accompagnée d’une baisse de consommation soufflante doit alerter sur la validité de la mesure [file:1].
- Prévoir une stratégie de marche dégradée lorsque la mesure devient indisponible : consigne fixe, bascule sur capteur redondant, contrôle manuel renforcé ou sécurisation par seuil conservatif [file:1].

### Exemple de raisonnement d’exploitation

Pour une hausse de débit de 120 à 162 m³/h, soit +35 %, la charge massique augmente à concentration constante et le temps de séjour hydraulique diminue dans les mêmes proportions relatives [file:1]. Si la marge d’exploitation était déjà faible, l’événement peut conduire à une perte de performance sur clarification, filtration ou biologique, d’où la nécessité d’associer mesure de débit, concentration et alarme de surcharge à une action prévue à l’avance : lissage, dérivation, augmentation de recirculation ou réduction temporaire de charge [file:1].

## 10.2 SCADA, supervision et traçabilité

### Rôle du système de supervision

Un système SCADA regroupe l’acquisition, la transmission, l’historisation, la visualisation et l’exploitation des données de terrain pour permettre un pilotage centralisé et traçable de l’installation [file:1]. Dans une usine d’eau potable comme dans une station d’épuration, ce système constitue le lien entre la mesure locale et la décision d’exploitation [file:1].

Sa valeur ne réside pas seulement dans l’affichage temps réel, mais dans la capacité à historiser les dérives, contextualiser les alarmes, sécuriser les marches dégradées et faciliter le retour d’expérience [file:1]. Un SCADA peu ergonomique, saturé d’alarmes ou mal hiérarchisé peut paradoxalement dégrader l’exploitation malgré une forte instrumentation [file:1].

### Architecture fonctionnelle

Une architecture classique distingue trois niveaux : terrain, automatismes et supervision [file:1]. Le niveau terrain comprend les capteurs et actionneurs ; le niveau automatismes exécute les séquences, asservissements et sécurités ; le niveau supervision présente l’information, gère les historiques, les alarmes, les rapports et la télégestion [file:1].

Cette architecture doit être pensée avec une logique de résilience : perte de communication ne doit pas provoquer la perte de la sécurité procédé [file:1]. Les automatismes locaux doivent conserver les fonctions essentielles, avec possibilité de reprise manuelle locale en cas de défaut de supervision [file:1].

### Fonctions minimales d’un SCADA publiable

| Fonction | Finalité | Exigence minimale de bonne pratique |
|---|---|---|
| Synoptiques | Visualiser l’état de l’installation | Vue claire par filière, sans surcharge inutile [file:1] |
| Alarmes | Détecter et hiérarchiser les écarts | Priorisation, acquittement, journal d’événements [file:1] |
| Historisation | Conserver les données utiles | Pas de perte silencieuse, horodatage fiable [file:1] |
| Tendances | Interpréter les dérives | Visualisation multicourbe et comparaison temporelle [file:1] |
| Rapports | Assurer la traçabilité | Export des données, bilan journalier ou hebdomadaire [file:1] |
| Télégestion | Permettre surveillance à distance | Accès sécurisé, journalisation des actions [file:1] |
| Marche dégradée | Maintenir la continuité | Procédure locale documentée et testée [file:1] |

### Gestion des alarmes

Une alarme utile est une information qui appelle une action ; une alarme qui ne conduit à aucune décision doit être supprimée, reclassée ou transformée en simple événement [file:1]. Les alarmes doivent être hiérarchisées selon la sécurité, la conformité réglementaire, le risque environnemental, la disponibilité de l’équipement et l’impact sur la performance [file:1].

La mauvaise pratique la plus fréquente est l’« inondation d’alarmes », qui banalise les défauts et retarde la réaction sur les événements réellement critiques [file:1]. Une publication sérieuse doit donc recommander un plan de rationalisation des alarmes, avec seuils, temporisations, priorités, consignes associées et responsables désignés [file:1].

### Traçabilité d’exploitation

La traçabilité ne se limite pas à conserver des valeurs ; elle consiste à relier un événement, une mesure, une décision et son résultat [file:1]. Une bonne traçabilité d’exploitation associe au minimum : date, heure, variable concernée, valeur mesurée, état de l’équipement, opérateur, action engagée, justification et effet observé [file:1].

Cette exigence est particulièrement importante lors des changements de poste, en gestion d’astreinte, après incident et pour l’analyse des causes racines [file:1]. Elle conditionne aussi la qualité des indicateurs de performance et la crédibilité des retours d’expérience [file:1].

## 10.3 KPI par filière

### Pourquoi des KPI spécifiques

Un indicateur n’a de valeur que s’il est relié à un objectif de procédé, à une plage d’action et à une décision d’exploitation [file:1]. Publier une liste de KPI sans préciser leur usage, leur fréquence de lecture, leur mode de calcul et leur seuil d’action conduit à un tableau de bord décoratif plutôt qu’opérationnel [file:1].

Les KPI doivent donc être construits par filière : eau potable, eaux usées, boues, membranes, désodorisation ou réactifs selon le cas [file:1]. Ils doivent également distinguer les indicateurs de conformité, de performance procédé, de consommation de ressources, de maintenance et de disponibilité [file:1].

### KPI recommandés — eau potable

| KPI | Unité | Objectif d’exploitation | Usage opérateur |
|---|---|---|---|
| Turbidité eau filtrée | NTU | Vérifier qualité de clarification/filtration | Déclencher lavage, contrôle coagulant ou investigation filtre [file:1] |
| Chlore résiduel | mg/L | Sécuriser désinfection | Ajuster dosage, vérifier temps de contact et pH [file:1] |
| pH sortie traitement | unité pH | Stabilité chimique et efficacité désinfection | Corriger neutralisation ou coagulation [file:1] |
| Perte de charge filtre | mCE ou bar | Suivre colmatage | Programmer ou anticiper lavage [file:1] |
| Consommation réactifs | g/m³ ou kg/j | Suivre efficience économique | Détecter surdosage ou dérive qualité eau brute [file:1] |
| Énergie spécifique | kWh/m³ | Suivre performance globale | Identifier dérive pompage, air, membranes [file:1] |

### KPI recommandés — eaux usées biologiques

| KPI | Unité | Finalité | Seuil d’attention opérationnel |
|---|---|---|---|
| DCO ou DBO₅ sortie | mg/L ou % rendement | Suivre abattement carbone | Hausse durable par rapport à la ligne de base [file:1] |
| MES sortie | mg/L | Surveiller clarification | Augmentation concomitante voile de boues/turbidité [file:1] |
| O₂ dissous bassin | mg/L | Ajuster aération | Trop bas : risque de sous-aération ; trop haut : surconsommation énergétique [file:1] |
| NH₄⁺ sortie aération | mg/L | Suivre nitrification | Hausse persistante = capacité biologique insuffisante ou défaut aération [file:1] |
| NO₃⁻ en zone anoxique/sortie | mg/L | Suivre dénitrification | Excès = manque de carbone, brassage ou temps anoxique [file:1] |
| Âge des boues | jours | Stabiliser biomasse | Trop faible : boues jeunes ; trop élevé : boues vieillies [file:1] |
| IVS | mL/g | Suivre décantabilité | Valeur anormale = risque de bulking ou tassement atypique [file:1] |

### KPI recommandés — filière boues et membranes

| Filière | KPI clé | Utilité |
|---|---|---|
| Boues | Siccité, production de MS, consommation polymère | Optimiser épaississement et déshydratation [file:1] |
| Boues | Taux de capture | Vérifier performance centrifugeuse/presse | [file:1] |
| Membranes | Flux, TMP, perméabilité normalisée | Détecter colmatage et perte de performance [file:1] |
| Membranes | Fréquence des lavages et CIP | Suivre niveau d’encrassement | [file:1] |
| Membranes | Qualité du perméat | Vérifier intégrité et sélectivité | [file:1] |

### Règles de publication pour les KPI

Pour être publiables, les KPI doivent être présentés avec une définition explicite, une unité, un mode de calcul, une fréquence de mise à jour, un seuil d’alerte, le responsable de revue et l’action attendue en cas d’écart [file:1]. Les seuils universels doivent être évités lorsque le procédé, la réglementation locale ou la configuration de l’installation peuvent fortement modifier la cible applicable [file:1].

Le document d’origine comportait des lignes « à compléter » et certains seuils génériques insuffisamment justifiés ; la présente version les remplace par une méthode de construction et d’usage des KPI, plus robuste pour une publication professionnelle [file:1].

## 10.4 Checklists d’exploitation

### Rôle réel des checklists

Une checklist n’est pas une formalité administrative ; c’est une barrière de fiabilité opérationnelle [file:1]. Elle permet de réduire les oublis, de structurer les rondes, de fiabiliser les prises de poste et de conserver la preuve qu’un point critique a bien été contrôlé [file:1].

Pour être efficace, une checklist doit être courte, contextualisée, datée, signée ou tracée, et directement reliée aux risques réels de l’installation [file:1]. Une liste trop longue, trop générale ou jamais mise à jour finit par être renseignée mécaniquement, donc inefficace [file:1].

### Checklist quotidienne type

#### Début de poste

- Vérifier l’absence d’anomalie visible : débordement, fuite, bruit anormal, échauffement, odeur inhabituelle, mousse excessive [file:1].
- Contrôler les niveaux, états de marche, disponibilités et permutations des équipements critiques [file:1].
- Lire les alarmes actives et distinguer défaut en cours, défaut acquitté et défaut chronique [file:1].
- Contrôler les paramètres clés de procédé de chaque filière et les comparer à la plage de fonctionnement attendue [file:1].
- Vérifier les stocks et consommations de réactifs, ainsi que les utilités indispensables : air, eau industrielle, énergie, polymère, désinfectant [file:1].

#### Fin de poste

- Vérifier que les données importantes ont été historisées et que les anomalies ont été consignées [file:1].
- Confirmer l’état des équipements de secours et des automatismes critiques [file:1].
- Signaler explicitement les points sous surveillance au poste suivant [file:1].

### Checklist hebdomadaire et mensuelle

| Fréquence | Contrôles prioritaires | Finalité |
|---|---|---|
| Hebdomadaire | Nettoyage capteurs, contrôle dérive, test alarmes, analyse tendances énergie/boues/réactifs | Détection précoce de dérives lentes [file:1] |
| Mensuelle | Étalonnage complet, contrôle pompes, moteurs, vibrations, sauvegardes, pièces de rechange | Maintien de la disponibilité et fiabilité [file:1] |
| Avant arrêt | Bypass, sécurité, stocks, consignation, plan de redémarrage | Réduire risque lors maintenance programmée [file:1] |
| Après incident | Vérification retour à l’état nominal, mise à jour procédure, traçabilité | Éviter récurrence et perte de mémoire [file:1] |

### Principes de bonne rédaction

Une checklist de publication doit être formulée en verbes d’action observables : vérifier, mesurer, comparer, consigner, isoler, confirmer, nettoyer, tester [file:1]. Les formulations vagues du type « surveiller correctement » ou « s’assurer que tout va bien » doivent être bannies car elles ne permettent ni audit ni traçabilité [file:1].

## 10.5 Tableaux pathologies, causes et remèdes

### Logique de diagnostic

Le diagnostic d’exploitation doit partir des symptômes observables, puis progresser vers les causes probables, les indicateurs de confirmation, les actions immédiates, les actions correctives et enfin les mesures de prévention [file:1]. Cette logique, déjà présente dans le document d’origine, a été conservée et renforcée car elle correspond bien aux besoins du terrain [file:1].

L’erreur la plus fréquente consiste à traiter un symptôme comme une cause : par exemple, une turbidité élevée, une mousse ou une perte de flux ne sont pas des causes mais des manifestations d’un déséquilibre hydraulique, biologique, chimique, mécanique ou métrologique [file:1]. Une version publiable doit insister sur ce point pour éviter les actions inadaptées [file:1].

### Filière biologique — exemples structurés

| Pathologie | Symptômes dominants | Causes probables | Confirmation | Actions immédiates | Prévention |
|---|---|---|---|---|---|
| Bulking filamenteux | Mauvaise décantation, MES sortie élevées, boues peu compactes | Déséquilibre charge/âge des boues, carence nutritive, faible oxygénation locale | Microscopie, IVS élevé, historique charge [file:1] | Ajuster soutirage, vérifier aération, investiguer nutriments | Suivi IVS, microscopie périodique, stabilité d’exploitation [file:1] |
| Boues remontantes | Flottation dans clarificateur | Dénitrification dans le clarificateur, temps de séjour excessif | Bulles visibles, nitrates, charge clarificateur [file:1] | Réduire séjour clarificateur, ajuster recirculation | Maîtrise nitrification-dénitrification et hydraulique [file:1] |
| Boues jeunes | Flocs dispersés, turbidité sortie | Âge des boues trop faible, surcharge organique | Âge des boues bas, DCO soluble élevée [file:1] | Réduire soutirage, stabiliser biomasse | Pilotage régulier du temps de séjour cellulaire [file:1] |
| Boues vieillies | Décantation lente, biomasse appauvrie | Âge des boues trop élevé, sous-charge | Âge des boues haut, activité réduite [file:1] | Augmenter soutirage | Ajustement de la purge et du régime de charge [file:1] |

### Filière physico-chimique et filtration

| Pathologie | Symptomatique | Cause racine fréquente | Réponse initiale |
|---|---|---|---|
| Coagulation insuffisante | Flocs faibles, turbidité sortie élevée | pH hors zone optimale, sous-dosage, mauvais mélange | Refaire essai de jar-test, corriger pH et injection [file:1] |
| Filtre colmaté | Perte de charge élevée, baisse débit | Lavage insuffisant, charge excessive, média encrassé | Déclencher lavage, vérifier séquence et air/eau [file:1] |
| Désinfection insuffisante | Résiduel faible ou instable | Sous-dosage, temps de contact insuffisant, pH élevé | Contrôler résiduel, recalculer dose et temps de contact [file:1] |
| Entartrage | Incrustations, perte d’échange ou de débit | Sursaturation carbonatée ou sulfate, pH/température | Diagnostiquer stabilité et conditions de précipitation [file:1] |

### Filière membrane

| Pathologie | Indicateur principal | Causes probables | Réponse technique |
|---|---|---|---|
| Colmatage hydraulique | TMP en hausse, flux en baisse | Particules, colloïdes, biofilm | Backwash ou relaxation, puis CIP si nécessaire [file:1] |
| Fouling organique | Perméabilité décroissante | MO dissoute, sous-prétraitement | Optimiser prétraitement, lavage chimique adapté [file:1] |
| Scaling inorganique | Perte de performance progressive | Sels peu solubles, sursaturation | Lavage acide, contrôle indice de saturation [file:1] |
| Défaut d’intégrité | Dégradation qualité perméat | Fibres cassées, joints ou collage défaillants | Isoler module, réaliser test d’intégrité [file:1] |

### Règles d’usage des tableaux de dépannage

Les tableaux de remèdes ne doivent pas être lus comme des recettes universelles mais comme des outils d’aide à la décision [file:1]. Avant toute action, il faut confirmer la cause probable par au moins un indicateur convergent : tendance historique, mesure de laboratoire, inspection visuelle, microscopie, niveau de voile, pression différentielle, intensité moteur ou test local [file:1].

## 10.6 Gestion des dérives et incidents

### Philosophie de réponse aux écarts

Une dérive est un écart progressif ou ponctuel par rapport à l’état de fonctionnement attendu ; un incident est une situation qui perturbe significativement la performance, la conformité, la sécurité ou la continuité de service [file:1]. Les deux doivent être traités selon une logique commune : détecter, qualifier, contenir, diagnostiquer, corriger, tracer et prévenir la récurrence [file:1].

Le document d’origine proposait déjà une classification par niveaux d’impact ; celle-ci est pertinente pour publication à condition de préciser qu’elle doit être adaptée à l’organisation locale, aux obligations réglementaires et au plan d’astreinte de l’exploitant [file:1].

### Classification opérationnelle proposée

| Niveau | Effet probable | Exemple typique | Délai de réaction cible |
|---|---|---|---|
| 1 | Faible impact, pas de non-conformité attendue | Défaut capteur isolé, alarme informative | Immédiat à 1 h [file:1] |
| 2 | Dégradation de performance maîtrisable | Colmatage, dérive dosage, défaut équipement non redondant | Moins de 4 h [file:1] |
| 3 | Risque sérieux sur conformité ou continuité | Panne pompe principale, perte aération, défaut membrane majeur | Moins de 2 h avec escalade [file:1] |
| 4 | Non-conformité avérée, risque environnemental ou sanitaire | Désinfection indisponible, rejet non conforme, déversement | Réaction immédiate et procédure d’urgence [file:1] |

### Séquence de traitement d’un incident

1. Confirmer l’événement par recoupement entre alarme, visuel terrain et variables associées [file:1].
2. Sécuriser les personnes et les équipements avant toute action procédé [file:1].
3. Contenir l’impact : basculement secours, isolement d’ouvrage, réduction de charge, bypass si autorisé et maîtrisé [file:1].
4. Diagnostiquer la cause racine à partir des symptômes, historiques, états électriques et conditions hydrauliques [file:1].
5. Réaliser la remise en état avec vérification de retour au nominal et traçabilité complète [file:1].
6. Clore par retour d’expérience, mise à jour documentaire et action préventive [file:1].

### Dérives typiques à intégrer au pilotage

| Dérive observée | Hypothèses dominantes | Première réponse |
|---|---|---|
| Hausse DCO ou turbidité sortie | Surcharge, défaut biologique, perte de décantation, filtre saturé | Vérifier charge, MES, voile, aération, filtration [file:1] |
| Baisse oxygène dissous | Panne air, colmatage diffuseurs, surcharge, capteur dérivant | Contrôler soufflantes, intensités, pression air, mesure portable [file:1] |
| pH hors plage | Défaut dosage, pollution entrante, panne pompe doseuse | Vérifier réactif, pompes, cohérence analyse laboratoire [file:1] |
| Surconsommation énergétique | Encrassement, suraération, pompe hors point, cycles anormaux | Analyser tendance énergie vs débit et état équipements [file:1] |
| Augmentation consommation polymère | Boues plus diluées, mauvais conditionnement, réglage machine | Contrôler siccité, point d’injection, qualité polymère [file:1] |

### Retour d’expérience

Le retour d’expérience n’a de valeur que s’il modifie réellement l’exploitation future [file:1]. Une fiche d’incident utile doit conduire à une mise à jour de consigne, de seuil, de formation, de maintenance préventive ou de stratégie de secours ; sinon, la même défaillance réapparaîtra sous une forme voisine [file:1].

## Audit éditorial du document source

### Points forts conservés

- Structuration claire par sous-parties opérationnelles [file:1].
- Bonne orientation terrain avec checklists, tableaux et exemples [file:1].
- Présence d’éléments utiles sur capteurs, SCADA, pathologies et incidents [file:1].
- Volonté d’articulation entre instrumentation, exploitation et dépannage [file:1].

### Corrections apportées

- Suppression des répétitions de formule générique lorsqu’elles n’apportaient pas de valeur explicative [file:1].
- Remplacement des mentions non publiables telles que « à compléter » par une formulation méthodologique robuste [file:1].
- Harmonisation du vocabulaire technique, des titres et de la profondeur de traitement des sections [file:1].
- Renforcement du lien entre symptôme, mesure, interprétation et action [file:1].
- Réécriture orientée publication professionnelle, avec paragraphes mieux hiérarchisés et tableaux simplifiés [file:1].
- Clarification de l’usage des seuils : les valeurs génériques ne valent pas consigne universelle sans contexte local [file:1].

### Réserves à signaler avant publication finale multi-parties

Le document source cite plusieurs références bibliographiques de manière textuelle mais ne fournit pas, dans le fichier exploité ici, l’ensemble des extraits de preuve, pages associées à chaque tableau ou base normative détaillée permettant de transformer chaque seuil en recommandation universelle [file:1]. Pour une publication dans un manuel complet, il est donc recommandé d’harmoniser cette partie avec la bibliographie générale de l’ouvrage, en rapprochant chaque tableau de sa source primaire ou de son statut : valeur d’usage, retour d’expérience, ordre de grandeur ou exigence réglementaire [file:1].

## Version prête à publier

Cette version est prête à être intégrée dans un manuel ou une documentation technique en Markdown, avec une structure plus homogène, un niveau de langue professionnalisé et une meilleure lisibilité pour l’exploitant, le chargé d’affaires, l’automaticien ou le responsable de station [file:1].

Elle peut être publiée telle quelle comme chapitre autonome sur l’exploitation et le dépannage, ou servir de base consolidée avant harmonisation finale avec les autres parties du document global [file:1].
