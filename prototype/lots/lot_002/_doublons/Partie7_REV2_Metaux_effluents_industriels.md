# Partie 7 — Dossier Métaux et effluents industriels minéraux

**REV2 — Généré le 22/05/2026**

## Résumé exécutif

Cette partie traite les effluents industriels minéraux contenant des métaux dissous, colloïdaux ou complexés, en particulier ceux issus de la galvanoplastie, de la métallurgie, du traitement de surface, du décapage, des bains chimiques et de certains rinçages industriels. La logique de traitement repose sur cinq piliers : ségrégation des flux, compréhension de la spéciation, choix de la fenêtre de pH ou du procédé de précipitation, séparation solide-liquide robuste, puis polissage éventuel si les objectifs de rejet sont serrés. [web:607][web:567][web:606]

Les documents BAT européens rappellent que les performances ne dépendent pas seulement de la réaction chimique, mais aussi de l'organisation de l'atelier : séparation des bains concentrés, limitation des chélatants, traitement spécifique des lignes cyanurées ou chromiques, surveillance du pH et du redox, et maîtrise des boues produites. Les substances telles que l'EDTA, les cyanures, le chrome hexavalent et, dans la révision récente du BREF STM, les PFAS, sont identifiées comme points critiques techniques et réglementaires. [web:606][web:585][web:610]

---

## Légende des icônes

| Icône | Signification |
|---|---|
| 📐 | Formule validée |
| ⚠️ | Piège à éviter |
| 🔧 | Fiche terrain |
| 📊 | Exemple chiffré |
| 🔗 | Renvoi croisé |
| 🛡️ | Sécurité / HSE |
| 📜 | Référence réglementaire |
| 🌳 | Arbre de décision |
| ⭐ | Point de vigilance exploitation |

---

## Index des formules

| N° | Formule | Objet |
|---|---|---|
| 7.1 | \(K_s = [M^{n+}]^a[A^{m-}]^b\) | Produit de solubilité |
| 7.2 | \(D_{OH^-} = \sum_i \nu_i C_i\) | Dose théorique d'alcalin |
| 7.3 | \(\eta = \frac{C_{in}-C_{out}}{C_{in}}\times100\) | Rendement d'abattement |
| 7.4 | \(M_j = Q_j \times C \times 10^{-3}\) | Charge massique journalière |
| 7.5 | \(P_{bh} = P_{ms}/S\) | Production de boues humides |
| 7.6 | \(V = Q\times t\) | Volume d'égalisation / réacteur |
| 7.7 | \(G = \sqrt{P/(\mu V)}\) | Gradient de vitesse mélange |
| 7.8 | \(CS = Q/A\) | Charge surfacique clarificateur |
| 7.9 | \(Q_{NaOH} = D/\rho C\) | Débit de dosage soude |
| 7.10 | \(\Delta pH/\Delta t\) | Indicateur de dérive procédé |
| 7.11 | \(R = C_{perm}/C_{feed}\) | Taux de passage en polissage membranaire |
| 7.12 | \(C_{eq} = \sum z_i C_i\) | Charge équivalente simplifiée |

---

## 7.1. Spéciation des métaux et produits de solubilité (Ks)

### 7.1.1. Logique de spéciation

La traitabilité d'un métal dépend d'abord de sa forme chimique. Une même concentration totale peut correspondre à une fraction dissoute libre, une fraction complexée, une fraction colloïdale et une fraction particulaire, chacune n'ayant pas la même réactivité vis-à-vis d'une neutralisation-précipitation. Cette distinction explique pourquoi deux effluents affichant le même nickel total peuvent réagir de manière très différente au même pH. [web:606][web:567]

Avant tout essai de traitement, les paramètres minimaux à vérifier sont : pH, température, conductivité, MES, métal total, métal dissous filtré à 0,45 µm, potentiel redox si un couple oxydoréduction intervient, et présence de ligands connus comme ammoniac, cyanures, phosphates, EDTA ou autres complexants. Les BREF du traitement de surface et du traitement commun des effluents industriels insistent fortement sur la ségrégation des flux problématiques à la source. [web:607][web:606][web:567]

### 7.1.2. Produit de solubilité

📐 **Formule 7.1 — Produit de solubilité**

Pour un précipité générique :

\[
M_aA_b (s) \rightleftharpoons aM^{n+} + bA^{m-}
\]

\[
K_s = [M^{n+}]^a [A^{m-}]^b
\]

Le précipité devient thermodynamiquement favorable lorsque le produit ionique excède le produit de solubilité. En pratique, cette lecture doit être corrigée par la force ionique, les réactions parasites, la complexation et la coprécipitation. [web:567][web:611]

### 7.1.3. Fenêtres pratiques de précipitation

Les courbes de solubilité des hydroxydes métalliques montrent souvent une zone optimale de pH. Pour les métaux amphotères, une suralcalinisation peut augmenter la fraction dissoute au lieu de l'abaisser, ce qui impose un réglage plus fin que la simple règle « plus de soude = mieux ». [web:608][web:611]

📊 **Tableau 7.1 — Fenêtres pratiques de précipitation des hydroxydes**

| Métal / espèce | Fenêtre pratique de pH | Point de vigilance |
|---|---:|---|
| Fe(III) | 6,5–8,5 | Flocs abondants, coprécipitation utile [web:608] |
| Cu(II) | 7,5–9,5 | Sensible aux complexes ammoniacaux [web:608] |
| Ni(II) | 9,5–11 | Résiduel souvent élevé si chélaté [web:608][web:606] |
| Zn(II) | 8,5–10,5 | Risque de redissolution à pH trop élevé [web:608] |
| Cr(III) | 7,5–9,5 | Réduire Cr(VI) en amont [web:606] |
| Al(III) | 6,0–7,5 | Comportement amphotère [web:608] |
| Cd(II) | 9–11 | Souvent mieux fini par sulfures [web:611] |
| Pb(II) | 8–10 | Vérifier carbonates et sulfates [web:611] |

### 🔧 Fiche terrain 7-T1 — Lecture rapide de la spéciation probable

**🔴 Symptômes**

- Métal total élevé mais métal dissous faible.
- Résultats incohérents entre laboratoire et terrain.
- Abattement irrégulier malgré un pH apparemment stable.

**🔍 Diagnostic**

1. Mesurer pH, conductivité, température et ORP si redox en jeu.
2. Comparer métal total et métal dissous après filtration 0,45 µm.
3. Vérifier présence de chélatants, ammoniac, cyanures, tensioactifs ou phosphates.
4. Contrôler si le métal concerné est amphotère ou à valence variable.

**✅ Actions**

- Séparer les flux incompatibles.
- Réaliser un jar-test à pH progressif.
- Tester une étape spécifique de réduction, d'oxydation ou de décomplexation si nécessaire.

**⚠️ Piège terrain**

Un pH final « correct » n'assure pas la conformité si la spéciation n'a pas été comprise.

**📊 Donnée de référence**

Les guides BAT recommandent explicitement la séparation des flux complexes à la source pour fiabiliser le traitement des métaux. [web:606][web:567]

---

## 7.2. Hydroxydes, sulfures et fenêtres de pH de précipitation

### 7.2.1. Précipitation par hydroxydes

La précipitation par hydroxydes reste la voie de référence en raison de sa simplicité, de son coût souvent modéré et de sa compatibilité avec la majorité des effluents métalliques faiblement complexés. Elle suppose toutefois une neutralisation homogène, un temps de réaction suffisant, puis une étape de floculation-clarification correctement dimensionnée. [web:608][web:567]

📐 **Formule 7.2 — Dose théorique d'alcalin**

\[
D_{OH^-} = \sum_i \nu_i \times C_i
\]

avec \(D_{OH^-}\) en équivalents par litre, \(\nu_i\) le nombre d'équivalents hydroxydes requis et \(C_i\) la concentration molaire de chaque espèce consommant de l'alcalinité.

📐 **Formule 7.9 — Débit de dosage soude**

\[
Q_{NaOH} = \frac{D}{\rho \times C}
\]

avec \(D\) la masse journalière de soude utile, \(\rho\) la masse volumique de la solution commerciale et \(C\) sa fraction massique.

### 7.2.2. Précipitation par sulfures

La voie sulfure permet d'atteindre des résiduels plus faibles pour certains métaux et de mieux casser certaines situations de complexation. Elle reste en revanche plus contraignante en sécurité, en instrumentation et en maîtrise du pH. [web:561][web:608]

🛡️ **Sécurité — Sulfures**

Un abaissement excessif du pH peut provoquer la formation d'H₂S, gaz très toxique et corrosif. Toute ligne utilisant des sulfures doit donc disposer au minimum d'un contrôle pH robuste, d'une ventilation adaptée, d'une détection gaz et de procédures de consignation strictes. [web:561]

### 7.2.3. Choix hydroxydes vs sulfures

| Critère | Hydroxydes | Sulfures |
|---|---|---|
| Simplicité d'exploitation | Très bonne [web:608] | Moyenne [web:561] |
| Coût réactifs | Faible à modéré [web:608] | Modéré à élevé [web:561] |
| Résiduel atteignable | Bon [web:611] | Très bon [web:561][web:608] |
| Sensibilité aux complexants | Élevée [web:606] | Plus faible [web:608] |
| Risque HSE | Modéré | Élevé si pH mal maîtrisé [web:561] |
| Boues produites | Importantes | À caractériser finement |

### 📊 Tableau 7.2 — « Que faire si… » sur la précipitation

| Problème observé | Paramètre à vérifier | Zone normale | Alerte | Action immédiate |
|---|---|---|---|---|
| Métal résiduel élevé | pH réaction | Dans la fenêtre cible | Hors fenêtre | Refaire courbe pH-résiduel |
| Floc absent | Mélange / polymère | Floc visible | Aucun floc | Vérifier polymère et agitation |
| Boues gélatineuses | pH Al/Zn/Cr | pH maîtrisé | pH trop haut | Redescendre pH et retester |
| Nickel non conforme | Complexants | Faibles | Probables | Tester décomplexation ou sulfure |
| Odeur d'œuf pourri | pH ligne sulfures | > 7 | < 6,5 | Stop acide, évacuer et sécuriser |
| Clarificateur trouble | MES / charge | Stable | Pic de charge | Réduire débit, renforcer floculation |

### 🔧 Fiche terrain 7-T2 — Jar-test métaux / pH optimal

**🔴 Symptômes**

- Rejet instable.
- Variations importantes selon ateliers.
- Doute sur la bonne consigne de pH.

**🔍 Diagnostic**

1. Prélever un échantillon représentatif homogénéisé.
2. Réaliser 6 béchers à pH croissants, par exemple 7 / 8 / 9 / 9,5 / 10 / 11.
3. Ajouter coagulant et polymère à dose constante si nécessaire.
4. Laisser décanter 20 à 30 min.
5. Mesurer métal dissous, turbidité, aspect et vitesse de décantation du floc.

**✅ Actions**

- Retenir le meilleur compromis résiduel / décantabilité / consommation réactifs.
- Définir une bande de pilotage de terrain, par exemple consigne ±0,2 pH.

**⚠️ Piège terrain**

Le meilleur pH en laboratoire peut se décaler si la matrice réelle varie en température, salinité ou complexants.

**📊 Donnée de référence**

Les approches BAT recommandent un ajustement régulier aux variations de charge et de composition. [web:567][web:606]

---

## 7.3. Traitement des effluents de galvanoplastie, métallurgie, traitement de surface

### 7.3.1. Segmentation des flux

Dans les ateliers de traitement de surface, la séparation des flux acides, alcalins, cyanurés, chromiques, concentrés et de rinçage est un prérequis majeur. Elle améliore la sécurité, réduit la consommation de réactifs et limite les situations de re-solubilisation ou d'interférences chimiques. [web:607][web:606][web:612]

📜 **Référence réglementaire**

Le BREF Surface Treatment of Metals and Plastics couvre explicitement les installations de traitement de surface par procédés électrolytiques ou chimiques et décrit les meilleures techniques disponibles associées à la gestion séparée des effluents critiques. [web:607][web:584]

### 7.3.2. Filière type galvanoplastie

Une filière robuste comprend en général :

1. Séparation des bains concentrés et rinçages.
2. Réduction spécifique du chrome VI si présent.
3. Destruction des cyanures si présents, sur ligne séparée.
4. Neutralisation-précipitation.
5. Floculation.
6. Décantation ou flottation.
7. Filtration de sécurité et, si nécessaire, résines de finition.

Cette séquence est cohérente avec les pratiques de finition mentionnées par SUEZ et les références BAT pour le traitement de surface. [web:601][web:607][web:567]

### 7.3.3. Cas du chrome hexavalent

Le chrome VI doit être réduit en chrome III avant d'entrer dans la logique de précipitation par hydroxydes. Le traiter directement comme un métal ordinaire conduit à des performances aléatoires et à un risque réglementaire élevé. [web:606][web:612]

📐 **Formule 7.3 — Rendement d'abattement**

\[
\eta = \frac{C_{in} - C_{out}}{C_{in}} \times 100
\]

### 7.3.4. Cas des rinçages faiblement chargés

Les rinçages peuvent être traités de manière différenciée : recyclage partiel, concentration, échange d'ions, membranes ou polissage terminal. Le choix dépend du débit, de la valeur de récupération du métal, des objectifs de rejet et de la variabilité de la charge. [web:601][web:607]

### 🔧 Fiche terrain 7-T3 — Atelier de traitement de surface : diagnostic express

**🔴 Symptômes**

- Dépassement nickel ou zinc en sortie.
- Consommation soude anormalement élevée.
- Boues abondantes et mal décantables.

**🔍 Diagnostic**

1. Vérifier si un bain concentré a été envoyé vers la ligne commune.
2. Contrôler la qualité de ségrégation des réseaux.
3. Analyser pH, métal dissous, ammoniac et complexants probables.
4. Vérifier l'ordre d'injection des réactifs.

**✅ Actions**

- Isoler le flux perturbateur.
- Réaliser un jar-test ciblé.
- Si complexation avérée, tester sulfures, ferrique d'appoint ou ligne dédiée.

**⚠️ Piège terrain**

Une dérive brutale peut provenir d'un seul rejet concentré envoyé accidentellement vers la ligne générale.

**📊 Donnée de référence**

La ségrégation à la source fait partie des mesures BAT centrales du secteur. [web:607][web:612]

---

## 7.4. Co-précipitation, complexation, effet des chélatants

### 7.4.1. Complexation

Les agents complexants, notamment l'EDTA et certains ligands ammoniacaux, maintiennent les métaux en solution et dégradent fortement les performances de la précipitation hydroxydée. Les documents sectoriels BAT les citent explicitement comme facteurs de perturbation et de remobilisation des métaux. [web:606][web:564]

### 7.4.2. Co-précipitation et entraînement

L'ajout de sels ferriques ou aluminiques peut améliorer l'entraînement de certains métaux dissous ou colloïdaux par adsorption et coprécipitation. Cette stratégie ne remplace pas une vraie décomplexation mais peut améliorer la robustesse dans certaines situations mixtes. [web:608][web:567]

📐 **Formule 7.4 — Charge massique journalière**

\[
M_j = Q_j \times C \times 10^{-3}
\]

avec \(M_j\) en kg/j si \(Q_j\) est en m³/j et \(C\) en mg/L.

📐 **Formule 7.12 — Charge équivalente simplifiée**

\[
C_{eq} = \sum z_i C_i
\]

Cette écriture simplifiée aide à comparer des contributions ioniques multiples dans une approche de terrain, sans remplacer une modélisation de spéciation complète.

### 7.4.3. Quand suspecter un chélatant

- pH correct mais métal dissous toujours élevé ;
- nickel, cuivre ou zinc particulièrement réfractaires ;
- écart important entre échantillon synthétique et effluent réel ;
- historique atelier compatible avec dégraissage complexe ou bains spéciaux. [web:606][web:564]

### 🌳 Arbre de décision 7.4 — Métal non conforme malgré neutralisation

```mermaid
flowchart TD
A[Métal sortie > objectif] --> B{pH dans la fenêtre cible ?}
B -- Non --> C[Corriger pH et refaire essai]
B -- Oui --> D{Floc correct ?}
D -- Non --> E[Vérifier coagulation floculation polymère]
D -- Oui --> F{Métal amphotère ?}
F -- Oui --> G[Tester redescente pH]
F -- Non --> H{Présence possible de chélatants ?}
H -- Oui --> I[Tester décomplexation, ferrique ou sulfures]
H -- Non --> J[Ajouter étape de polissage filtration ou résines]
```

### 🔧 Fiche terrain 7-T4 — Métaux complexés

**🔴 Symptômes**

- Nickel ou cuivre stables à un niveau élevé malgré pH optimisé.
- Consommations réactifs élevées sans amélioration notable.

**🔍 Diagnostic**

1. Interroger l'atelier sur les produits utilisés.
2. Rechercher EDTA, ammoniac, citrate ou tensioactifs.
3. Comparer hydroxydes seuls, hydroxydes + ferrique et sulfures au jar-test.

**✅ Actions**

- Réduire ou substituer les complexants à la source.
- Créer une ligne dédiée pour les flux difficiles.
- Ajouter un polissage final si nécessaire.

**⚠️ Piège terrain**

Augmenter indéfiniment la soude n'est pas une réponse pertinente face à un métal fortement chélaté.

**📊 Donnée de référence**

L'EDTA est explicitement identifié comme substance critique pour le traitement des effluents de surface treatment. [web:564][web:606]

---

## 7.5. Séparation solide-liquide et caractéristiques des boues

### 7.5.1. Clarification et filtration de sécurité

Après la réaction chimique, la performance réelle dépend fortement de la séparation solide-liquide. Des flocs fragiles, un temps de contact insuffisant ou une hydraulique instable dégradent rapidement la qualité du rejet, même si la réaction de précipitation est correcte. [web:567][web:601]

### 7.5.2. Boues de métaux

Les boues métalliques sont des résidus sensibles qui exigent une caractérisation adaptée avant évacuation ou valorisation éventuelle. Le risque de relargage sous conditions de lixiviation justifie une gestion prudente, une traçabilité renforcée et une attention particulière au mélange avec d'autres déchets. [file:570][web:567]

📐 **Formule 7.5 — Production de boues humides**

\[
P_{bh} = \frac{P_{ms}}{S}
\]

avec \(P_{bh}\) en kg/j de boues humides, \(P_{ms}\) en kg/j de matière sèche et \(S\) la siccité massique.

### 7.5.3. Paramètres de dimensionnement rapide

📐 **Formule 7.6 — Volume d'ouvrage**

\[
V = Q \times t
\]

📐 **Formule 7.7 — Gradient de vitesse**

\[
G = \sqrt{\frac{P}{\mu V}}
\]

📐 **Formule 7.8 — Charge surfacique**

\[
CS = \frac{Q}{A}
\]

Ces relations servent à vérifier les réacteurs de neutralisation, floculateurs et clarificateurs en première approche. Elles doivent ensuite être croisées avec la décantabilité réelle du floc. [web:567][file:570]

### 📊 Tableau 7.3 — Diagnostic séparation solide-liquide

| Symptôme | Cause probable | Vérification | Action |
|---|---|---|---|
| Surnageant trouble | Floc faible | Jar-test | Revoir polymère / pH |
| Boues flottantes | Gaz / graisses / air | Observation bassin | Isoler flux perturbateur |
| Colmatage filtre-presse | Boue colloïdale | Test siccité / capillarité | Adapter conditionnement |
| Variabilité rejet | Hydraulique instable | Débit / égalisation | Lisser charge |
| Filtre final saturé | Solides fins résiduels | Delta P | Améliorer clarification amont |

### 🔧 Fiche terrain 7-T5 — Boues de métaux difficiles à déshydrater

**🔴 Symptômes**

- Gâteaux mous.
- Temps de cycle de presse très long.
- Filtrat encore chargé.

**🔍 Diagnostic**

1. Vérifier pH final et nature du précipité.
2. Comparer plusieurs polymères de conditionnement.
3. Mesurer siccité, temps de filtration et qualité du filtrat.

**✅ Actions**

- Réajuster le pH de précipitation.
- Optimiser le polymère.
- Tester appoint ferrique ou maturation des boues.

**⚠️ Piège terrain**

Une boue mal formée dans le réacteur n'est généralement pas récupérée par la seule déshydratation mécanique.

**📊 Donnée de référence**

La filtration terminale ou les résines de finition sont des solutions classiques pour fiabiliser le rejet. [web:601]

---

## 7.6. Exemples de dimensionnement et de réglage

### 📊 Exemple 7.1 — Neutralisation-précipitation d'un effluent nickelé

**Données**

- Débit : 120 m³/j
- Nickel dissous en entrée : 25 mg/L
- Objectif sortie : 1 mg/L
- Réactif alcalin : NaOH 30 %
- pH cible initial : 10,2

**Calcul de charge journalière**

\[
M_{Ni,in} = 120 \times 25 \times 10^{-3} = 3,0\;kg/j
\]

\[
M_{Ni,out} = 120 \times 1 \times 10^{-3} = 0,12\;kg/j
\]

\[
\eta = \frac{3,0 - 0,12}{3,0} \times 100 = 96\%
\]

**Lecture opérationnelle**

Cet objectif est atteignable par hydroxydation si le nickel est peu complexé. En cas d'échec malgré un bon pH, la première hypothèse reste la présence de chélatants ou d'ammoniac. [web:608][web:606]

### 📊 Exemple 7.2 — Cas zinc amphotère

**Données**

- Débit : 80 m³/j
- Zinc dissous : 18 mg/L
- Essais jar-test : pH 8,5 → 2,0 mg/L ; pH 9,5 → 0,6 mg/L ; pH 11,2 → 3,5 mg/L

**Conclusion**

Le meilleur réglage se situe autour de pH 9,5. Au-delà, le zinc se redissout partiellement, comportement typique d'un métal amphotère. [web:608][web:611]

### 📊 Exemple 7.3 — Choix d'une étape de polissage

**Contexte**

- Effluent traité conforme 80 % du temps mais pics de cuivre en sortie.
- Clarification correcte, mais fines résiduelles persistantes.

**Solution retenue**

Ajout d'une filtration terminale suivie d'un contrôle renforcé du jar-test. Cette approche est cohérente avec les solutions de finition citées pour le traitement de surface. [web:601]

### 📊 Exemple 7.4 — Atelier mixte Ni/Cr avec ségrégation insuffisante

**Contexte**

- Débit global : 200 m³/j
- Nickel sortie : 2,4 mg/L, chrome total sortie : 0,9 mg/L
- Épisodes de dérive 2 à 3 fois par semaine

**Diagnostic**

Une enquête atelier montre des transferts ponctuels d'un bain concentré vers la ligne commune. Le problème n'est donc pas seulement chimique mais organisationnel.

**Solution retenue**

Création d'une cuve tampon dédiée pour effluents concentrés, consignation des vidanges bains, et alarme conductivité haute sur la ligne générale. Cette approche suit la logique BAT de ségrégation à la source. [web:607][web:612]

### 📊 Exemple 7.5 — Choix hydroxydes puis sulfures sur effluent cadmié complexe

**Contexte**

- Cadmium entrée : 6 mg/L
- pH 10,5 en hydroxydation : sortie 0,8 mg/L
- Objectif site : < 0,2 mg/L

**Lecture**

Le résiduel reste trop élevé malgré optimisation du pH et floculation correcte.

**Solution retenue**

Essai ciblé en voie sulfure sous pilotage HSE renforcé pour atteindre les objectifs bas. Le choix est cohérent avec la meilleure performance des sulfures pour les objectifs serrés. [web:561][web:611]

---

## 7.7. Fiches terrain : tableaux métaux / pH / réactifs / performances

### 📊 Tableau 7.4 — Réactifs usuels par fonction

| Fonction | Réactifs usuels | Avantages | Vigilances |
|---|---|---|---|
| Neutralisation acide | NaOH, chaux | Simples, disponibles | Surconsommation, encrassement |
| Coagulation | FeCl3, sels d'aluminium | Coprécipitation utile | Production de boues |
| Précipitation sulfure | Na2S, équivalents | Très bas résiduels | H₂S, sécurité renforcée |
| Floculation | Polymères | Clarification améliorée | Sensibles au cisaillement |
| Polissage | Filtres, résines | Sécurise rejet | Coût et maintenance |

### 🔧 Fiche terrain 7-T6 — pH correct mais rejet non conforme

**🔴 Symptômes**

- pH mesuré dans la fenêtre cible.
- Métal dissous toujours trop élevé.

**🔍 Diagnostic**

1. Vérifier métal dissous vs total.
2. Chercher un chélatant ou un métal amphotère.
3. Contrôler le floc, le temps de réaction et la clarification.

**✅ Actions**

- Refaire la courbe pH-résiduel.
- Tester appoint ferrique ou sulfures.
- Mettre un polissage si la ligne amont est déjà optimisée.

**⚠️ Piège terrain**

Confondre conformité de pH avec conformité de rejet.

**📊 Donnée de référence**

Les agents complexants peuvent empêcher l'abattement malgré un pH correct. [web:606]

### 🔧 Fiche terrain 7-T7 — Dérive rapide de consommation de soude

**🔴 Symptômes**

- Consommation NaOH en hausse de plus de 20 %.
- Pas d'augmentation apparente du débit moyen.

**🔍 Diagnostic**

1. Vérifier si un flux acide concentré a rejoint la ligne générale.
2. Comparer conductivité et pH en entrée par campagne horaire.
3. Contrôler l'étalonnage de la sonde pH.

**✅ Actions**

- Isoler l'origine atelier.
- Vérifier vannes, ségrégation et automatismes.
- Recaler la régulation pH après retour à la normale.

**⚠️ Piège terrain**

Attribuer automatiquement la dérive au doseur chimique alors que le problème est souvent amont.

### 🔧 Fiche terrain 7-T8 — Filtration terminale qui colmate trop vite

**🔴 Symptômes**

- Delta P en hausse rapide.
- Cartouches à remplacer trop souvent.

**🔍 Diagnostic**

1. Mesurer turbidité avant filtre.
2. Observer le floc et la qualité du surnageant.
3. Vérifier si les pointes hydrauliques dépassent la clarification.

**✅ Actions**

- Revoir le conditionnement amont.
- Augmenter l'égalisation si nécessaire.
- Passer à une double barrière ou à une maille mieux adaptée.

**⚠️ Piège terrain**

Traiter le symptôme sur le filtre sans corriger la clarification amont.

### 📊 Synthèse KPI — Métaux et effluents minéraux

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---|---|---|---|---|
| pH de réaction | — | Dans fenêtre métal | ±0,3 pH | Hors fenêtre | Corriger consigne |
| Métal dissous sortie | mg/L | Conforme | > 80 % limite | Dépassement | Jar-test immédiat |
| Écart total/dissous | % | Cohérent | Variable | Très variable | Revoir spéciation |
| Consommation soude | kg/m³ | Stable | +15 % | +30 % | Chercher flux perturbateur |
| Siccité boue | % MS | Conforme site | Baisse | Très basse | Optimiser conditionnement |
| Turbidité sortie | NTU | Basse | Hausse | Forte hausse | Vérifier clarification |
| Conductivité entrée | mS/cm | Stable | Dérive | Pic brutal | Chercher mélange anormal |
| ORP ligne redox | mV | Dans consigne | Dérive | Hors plage | Vérifier réactif / sonde |

### 🌳 Arbre de décision 7.7 — Choix rapide de traitement

```mermaid
flowchart TD
A[Effluent métallique] --> B{Flux ségrégués ?}
B -- Non --> C[Séparer à la source]
B -- Oui --> D{Cr VI / cyanure / complexants ?}
D -- Oui --> E[Traitement spécifique dédié]
D -- Non --> F{Objectif de rejet standard ?}
F -- Oui --> G[Hydroxydation + floculation + clarification]
F -- Non --> H[Test sulfures ou polissage final]
H --> I[Filtration / résines / membranes si besoin]
```

### 🛡️ Sécurité — points HSE majeurs

- Vérifier la compatibilité des réactifs avant mélange.
- Interdire toute acidification accidentelle d'une ligne sulfure.
- Gérer séparément les effluents cyanurés et chromiques.
- Ventiler les zones de stockage et de préparation des réactifs.
- Exiger EPI, FDS à jour, douche de sécurité et procédure déversement.
- Surveiller les opérations de transfert de bains concentrés et de neutralisants.

Ces précautions sont cohérentes avec les risques explicitement signalés pour les traitements sulfures et les substances dangereuses des ateliers de surface. [web:561][web:606][web:612]

---

## Références croisées

- 🔗 Partie 1.4.2 — Unités et conversions.
- 🔗 Partie 2.3 — Paramètres réglementés : métaux et micropolluants.
- 🔗 Partie 3.1 — Bilans de matière et de débit.
- 🔗 Partie 3.3 — Dosage des réactifs et bilans de boues.
- 🔗 Partie 3.4 — Indices et critères d'interprétation.
- 🔗 Partie 11 — Résidus, boues et déchets.

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Perplexity | Création initiale de la Partie 7. |
| REV2 | 22/05/2026 | Perplexity | Révision complète : index des formules, enrichissement BAT/IED, nouvelles fiches terrain, nouveaux exemples, KPI renforcés, précisions HSE et exploitation. |

## Checklist de validation

- [x] Logique de spéciation clarifiée.
- [x] Fenêtres de pH et logique hydroxydes / sulfures décrites.
- [x] Risques HSE sulfures, flux chromiques et cyanurés rappelés.
- [x] Références BAT et STM BREF intégrées.
- [x] 8 fiches terrain fournies.
- [x] 2 arbres de décision Mermaid ajoutés.
- [x] Exemples de réglage et de dimensionnement fournis.
- [x] KPI et tableaux « Que faire si… » intégrés.
- [x] Références croisées vers les autres parties ajoutées.
