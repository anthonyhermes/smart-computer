# Partie 7 — Dossier Métaux et effluents industriels minéraux

**REV1 — Généré le 21/05/2026**

## Résumé exécutif

Cette partie traite les effluents industriels minéraux contenant des métaux dissous ou complexés, en particulier ceux issus de la galvanoplastie, de la métallurgie, du traitement de surface, du décapage et de certains rinçages industriels. La stratégie de base repose sur la spéciation, le choix raisonné de la fenêtre de pH, la maîtrise des complexants, puis une séparation solide-liquide robuste avec contrôle terrain serré. Les hydroxydes métalliques constituent la voie de précipitation la plus courante, tandis que la voie sulfure est réservée aux cas difficiles ou aux teneurs résiduelles très basses, avec des précautions HSE renforcées. [web:557][web:563][web:567]

Les documents BAT européens pour les effluents industriels soulignent l'importance de séparer les flux à la source, de limiter les espèces complexantes, d'égaliser les charges et de piloter les traitements par mesures en ligne et bilans réguliers. Dans les ateliers de traitement de surface, les substances telles que l'EDTA, le cyanure, le chrome hexavalent et certains PFAS sont explicitement identifiées comme points de vigilance techniques et réglementaires. [web:563][web:564][web:565]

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

---

## 7.1. Spéciation des métaux et produits de solubilité (Ks)

### 7.1.1. Logique de spéciation

La forme chimique d'un métal gouverne directement sa traitabilité. Un même métal peut être présent sous forme ionique libre, hydroxo-complexée, complexée par ligands organiques, associé à des colloïdes, ou sous forme particulaire. La précipitation chimique est efficace surtout sur la fraction dissoute libre ou faiblement complexée. En présence de chélatants, la simple montée de pH ne suffit souvent plus. [web:563][web:564]

Les paramètres à vérifier avant tout essai de traitement sont : pH, potentiel redox si nécessaire, conductivité, MES, DCO, teneur en complexants, métaux dissous et totaux, présence de cyanures, chrome VI, fluorures ou tensioactifs. La séparation à la source des bains concentrés, rinçages, effluents cyanurés, chromiques ou complexés reste une règle BAT avant mélange global. [web:563][web:565]

### 7.1.2. Produit de solubilité

📐 **Formule 7.1 — Produit de solubilité**

Pour un précipité générique :

\[
M_aA_b (s) \rightleftharpoons aM^{n+} + bA^{m-}
\]

\[
K_s = [M^{n+}]^a [A^{m-}]^b
\]

Un précipité devient thermodynamiquement favorable lorsque le produit ionique dépasse le produit de solubilité. En pratique, les équilibres réels sont perturbés par la force ionique, la complexation et la coprécipitation. [web:557][web:563]

### 7.1.3. Conséquence opérationnelle

Les hydroxydes de nombreux métaux présentent une solubilité minimale dans une fenêtre de pH spécifique, ce qui explique les courbes classiques en U. Une suralcalinisation peut redissoudre certains métaux amphotères, notamment l'aluminium, le zinc et le chrome trivalent. [web:557][web:559]

📊 **Tableau 7.1 — Fenêtres pratiques de précipitation des hydroxydes**

| Métal / espèce | Fenêtre pratique de pH | Point de vigilance |
|---|---:|---|
| Fe(III) | 6,5–8,5 | Flocs abondants, bon entraînement |
| Cu(II) | 7,5–9,5 | Sensible aux complexants ammoniacaux |
| Ni(II) | 9,5–11 | Souvent difficile sous chélatants |
| Zn(II) | 8,5–10,5 | Risque de redissolution si pH trop élevé |
| Cr(III) | 7,5–9,5 | Bien réduire Cr(VI) avant neutralisation |
| Al(III) | 6,0–7,5 | Amphotère, redissolution à pH élevé |
| Pb(II) | 8–10 | Vérifier carbonates et sulfates |
| Cd(II) | 9–11 | Résiduel souvent mieux abaissé par sulfures |

Ces ordres de grandeur sont utiles pour le réglage initial, mais doivent toujours être validés au jar-test sur l'effluent réel. [web:557][web:559]

### 🔧 Fiche terrain 7-T1 — Lecture rapide de la spéciation probable

**🔴 Symptômes**

- Métal total élevé mais métal dissous faible.
- Résultats incohérents entre laboratoire et terrain.
- Abattement irrégulier malgré pH constant.

**🔍 Diagnostic**

1. Mesurer pH, conductivité, température, ORP si redox en jeu.
2. Comparer métal total et métal dissous filtré à 0,45 µm.
3. Rechercher la présence de chélatants, ammoniac, cyanures, phosphates ou tensioactifs.
4. Vérifier si le métal est amphotère ou s'il existe sous plusieurs valences.

**✅ Actions**

- Séparer les flux incompatibles.
- Réaliser un jar-test avec ajustement progressif du pH.
- Tester une décomplexation ou une réduction spécifique avant neutralisation.

**⚠️ Piège terrain**

Un pH final correct ne garantit pas un résiduel conforme si la forme chimique du métal n'a pas été traitée en amont.

**📊 Donnée de référence**

La séparation des effluents complexes à la source fait partie des recommandations BAT pour améliorer la robustesse du traitement. [web:563][web:565]

---

## 7.2. Hydroxydes, sulfures et fenêtres de pH de précipitation

### 7.2.1. Précipitation par hydroxydes

La voie hydroxydes est la plus utilisée en traitement des métaux car elle est simple, économique et compatible avec de nombreux effluents. Elle nécessite un contrôle fin du pH, un bon mélange, puis une floculation et une clarification efficaces. [web:559][web:561]

📐 **Formule 7.2 — Dose théorique d'alcalin**

\[
D_{OH^-} = \sum_i \nu_i \times C_i
\]

avec \(D_{OH^-}\) en équivalents par litre, \(\nu_i\) le nombre d'équivalents hydroxydes requis par espèce neutralisée ou précipitée, et \(C_i\) la concentration molaire de l'espèce. Cette écriture est utile pour estimer la consommation d'alcalin, à corriger ensuite au terrain par titrage et jar-test.

### 7.2.2. Précipitation par sulfures

Les sulfures permettent d'atteindre des résiduels plus faibles et restent plus performants en présence de certains agents complexants, grâce à des produits de solubilité généralement plus faibles que ceux des hydroxydes. Cette voie est cependant plus exigeante en sécurité et en pilotage. [web:559][web:561][web:562]

🛡️ **Sécurité — Sulfures**

En milieu trop acide, la présence de sulfures peut conduire à la formation d'H₂S, gaz extrêmement toxique et corrosif. Un fonctionnement sous pH 6,5 avec sulfures expose donc à un risque majeur et impose ventilation, détection gaz, procédures HSE et interdiction des mélanges acides non maîtrisés. [web:561]

### 7.2.3. Choix hydroxydes vs sulfures

| Critère | Hydroxydes | Sulfures |
|---|---|---|
| Simplicité d'exploitation | Très bonne | Moyenne |
| Coût réactifs | Faible à modéré | Modéré à élevé |
| Résiduel atteignable | Bon | Très bon |
| Sensibilité aux complexants | Élevée | Plus faible |
| Risque HSE | Modéré | Élevé si mauvaise maîtrise |
| Boues produites | Importantes | À caractériser finement |

Dans la plupart des cas courants, l'hydroxydation suffit si le flux est bien ségrégué et peu complexé. Les sulfures sont réservés aux cas difficiles ou aux objectifs de rejet serrés. [web:559][web:561]

### 📊 Tableau 7.2 — « Que faire si… » sur la précipitation

| Problème observé | Paramètre à vérifier | Zone normale | Alerte | Action immédiate |
|---|---|---|---|---|
| Métal résiduel élevé | pH réaction | Selon métal | Hors fenêtre | Refaire courbe pH-résiduel |
| Floc absent | Mélange / polymère | Floc visible | Aucun floc | Vérifier polymère et G |
| Boues gélatineuses | Hydroxydation Al/Zn | pH maîtrisé | pH > fenêtre | Redescendre pH |
| Ni non conforme | Complexants | Faibles | Présents | Tester sulfure ou décomplexation |
| Odeur d'œuf pourri | pH avec sulfures | > 7 | < 6,5 | Stop acide, sécuriser zone |
| Clarificateur trouble | MES / charge | Stable | Pic MES | Réduire débit, améliorer floculation |

### 🔧 Fiche terrain 7-T2 — Jar-test métaux / pH optimal

**🔴 Symptômes**

- Rejet instable.
- Variations importantes selon ateliers.
- Doute sur la bonne consigne pH.

**🔍 Diagnostic**

1. Prélever un échantillon représentatif homogénéisé.
2. Réaliser 6 béchers à pH croissants, par exemple 7 / 8 / 9 / 9,5 / 10 / 11.
3. Ajouter si besoin coagulant et polymère à dose constante.
4. Laisser décanter 20 à 30 min.
5. Mesurer métal dissous, turbidité et aspect du floc.

**✅ Actions**

- Retenir le pH donnant le meilleur compromis résiduel/floc/consommation réactif.
- Fixer une bande de pilotage terrain, par exemple consigne ±0,2 pH.

**⚠️ Piège terrain**

Le meilleur pH labo peut dériver en exploitation si l'effluent réel varie en complexants, température ou salinité.

**📊 Donnée de référence**

Les BAT recommandent le suivi régulier du traitement et l'ajustement aux variations de flux et de charge. [web:563]

---

## 7.3. Traitement des effluents de galvanoplastie, métallurgie, traitement de surface

### 7.3.1. Segmentation des flux

Les ateliers de traitement de surface doivent autant que possible séparer les flux acides, alcalins, cyanurés, chromiques, concentrés et de rinçage. Cette ségrégation améliore la sécurité, réduit la consommation de réactifs et augmente la conformité finale. [web:563][web:565]

📜 **Référence réglementaire**

Les documents BAT pour les secteurs chimiques et de traitement de surface insistent sur la réduction à la source, la ségrégation des effluents problématiques et la maîtrise des substances dangereuses comme l'EDTA, les cyanures, Cr(VI) et les PFAS. [web:563][web:564][web:565]

### 7.3.2. Filière type galvanoplastie

Une filière classique comprend :

1. Séparation des bains concentrés et rinçages.
2. Réduction spécifique du chrome VI si présent.
3. Oxydation/destruction des cyanures si présents, sur ligne séparée.
4. Neutralisation-précipitation.
5. Floculation.
6. Décantation ou flottation.
7. Filtration de sécurité, voire échange d'ions en polissage.

Cette logique multi-étapes rejoint les meilleures pratiques décrites dans la littérature technique et les BREF européens. [web:559][web:563][web:565]

### 7.3.3. Cas du chrome hexavalent

Le chrome VI ne doit pas être traité comme un simple métal dissous. Il doit d'abord être réduit en chrome III, puis précipité sous forme d'hydroxyde dans une fenêtre de pH adaptée. [web:564][web:565]

📐 **Formule 7.3 — Rendement d'abattement**

\[
\eta = \frac{C_{in} - C_{out}}{C_{in}} \times 100
\]

avec \(C_{in}\) et \(C_{out}\) les concentrations d'entrée et de sortie.

### 7.3.4. Cas des rinçages faiblement chargés

Les rinçages peuvent parfois être traités par concentration, recirculation partielle, échange d'ions ou membranes selon la valeur du métal récupérable et la stratégie de réemploi d'eau. Le choix dépend du débit, de la salinité, de la diversité des contaminants et du niveau de rejet visé. [web:559][web:563]

### 🔧 Fiche terrain 7-T3 — Atelier de traitement de surface : diagnostic express

**🔴 Symptômes**

- Dépassement nickel ou zinc en sortie.
- Consommation soude anormalement élevée.
- Boues abondantes et mal décantables.

**🔍 Diagnostic**

1. Vérifier si un bain concentré a été envoyé vers la ligne commune.
2. Contrôler l'état des rinçages et la qualité de ségrégation des réseaux.
3. Analyser pH, métal dissous, ammoniac, EDTA si usage connu.
4. Vérifier les doseurs et l'ordre d'injection réactifs.

**✅ Actions**

- Isoler le flux perturbateur.
- Réaliser un jar-test ciblé.
- Si complexation avérée, tester voie sulfure ou décomplexation spécifique.

**⚠️ Piège terrain**

Une dérive brutale peut venir d'un seul bain concentré envoyé accidentellement, ce que le pH seul ne permet pas d'identifier.

**📊 Donnée de référence**

La séparation à la source des effluents spécifiques figure parmi les mesures BAT centrales des secteurs concernés. [web:563][web:565]

---

## 7.4. Co-précipitation, complexation, effet des chélatants

### 7.4.1. Complexation

Les agents chélatants comme l'EDTA maintiennent les métaux en solution et dégradent fortement les performances de précipitation par hydroxydes. Les documents de référence techniques pour le traitement de surface identifient explicitement l'EDTA comme une substance critique pour le traitement des effluents. [web:564]

### 7.4.2. Co-précipitation et entraînement

La présence d'hydroxydes ferriques ou aluminiques peut favoriser l'entraînement d'autres espèces par adsorption et coprécipitation. Cette stratégie est souvent utilisée comme appoint lorsque le métal visé reste partiellement dissous ou colloïdal. [web:563]

📐 **Formule 7.4 — Charge massique journalière**

\[
M_j = Q_j \times C \times 10^{-3}
\]

avec \(M_j\) en kg/j si \(Q_j\) est en m³/j et \(C\) en g/m³, soit mg/L.

### 7.4.3. Quand suspecter un chélatant

- pH correct mais métal résiduel élevé.
- Écart important entre effluent synthétique et effluent réel.
- Nickel, cuivre ou zinc réfractaires.
- Odeur / usage atelier compatible avec dégraissage complexe ou bains spécialisés.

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
H -- Oui --> I[Tester décomplexation ou sulfures]
H -- Non --> J[Ajouter étape de polissage filtration ou IX]
```

### 🔧 Fiche terrain 7-T4 — Métaux complexés

**🔴 Symptômes**

- Nickel ou cuivre stables à un niveau élevé malgré pH optimisé.
- Consommations réactifs élevées sans amélioration.

**🔍 Diagnostic**

1. Interroger l'atelier sur les produits utilisés.
2. Vérifier présence possible d'EDTA, ammoniac, citrate ou tensioactifs.
3. Comparer traitement hydroxydes seul vs hydroxydes + ferrique vs sulfures.

**✅ Actions**

- Réduire ou substituer les complexants à la source.
- Mettre en place une ligne dédiée pour flux difficiles.
- Ajouter un polissage final si nécessaire.

**⚠️ Piège terrain**

Augmenter indéfiniment la soude n'est pas une réponse efficace face à un métal fortement chélaté.

**📊 Donnée de référence**

Les BREF identifient explicitement l'EDTA comme un point critique pour les effluents de traitement de surface. [web:564]

---

## 7.5. Séparation solide-liquide et caractéristiques des boues

### 7.5.1. Clarification

Après précipitation, la performance réelle dépend fortement de la qualité de séparation solide-liquide. Les hydroxydes métalliques peuvent générer des boues abondantes, peu denses ou difficiles à filtrer. Une décantation seule ne suffit pas toujours, d'où l'intérêt fréquent d'une filtration de sécurité. [web:559][web:563]

### 7.5.2. Boues de métaux

Les boues issues d'effluents métalliques sont à considérer comme résidus sensibles et doivent faire l'objet d'une caractérisation adaptée avant élimination ou valorisation éventuelle. Des travaux montrent que certains métaux peuvent relarguer significativement selon le milieu de lixiviation, ce qui renforce la nécessité d'une gestion prudente. [web:558]

📐 **Formule 7.5 — Production de boues humides**

\[
P_{bh} = \frac{P_{ms}}{S}
\]

avec \(P_{bh}\) en kg/j de boues humides, \(P_{ms}\) en kg/j de matière sèche et \(S\) la siccité massique en fraction.

### 7.5.3. Post-traitements possibles

- Épaississement gravitaire ou statique.
- Filtre-presse ou presse à vis selon la nature des boues.
- Filtration cartouche en aval pour sécuriser le rejet.
- Échange d'ions de finition pour objectifs très bas.

### 📊 Tableau 7.3 — Diagnostic séparation solide-liquide

| Symptôme | Cause probable | Vérification | Action |
|---|---|---|---|
| Surnageant trouble | Floc faible | Jar-test | Revoir polymère / pH |
| Boues flottantes | Dégagement gaz / graisses | Observation bassin | Isoler flux perturbateur |
| Colmatage filtre-presse | Boue trop colloïdale | Test siccité / capillarité | Conditionnement adapté |
| Variabilité rejet | Hydraulique instable | Débit / égalisation | Lisser charge |
| Filtre final saturé | Solides fins résiduels | Delta P | Améliorer clarification amont |

### 🔧 Fiche terrain 7-T5 — Boues de métaux difficiles à déshydrater

**🔴 Symptômes**

- Gâteaux mous.
- Temps de cycle presse très long.
- Filtrat encore chargé.

**🔍 Diagnostic**

1. Vérifier pH final et nature du précipité.
2. Comparer polymères de conditionnement.
3. Mesurer siccité, temps de filtration, qualité du filtrat.

**✅ Actions**

- Réajuster le pH de précipitation.
- Optimiser le polymère de déshydratation.
- Tester appoint ferrique ou maturation boues.

**⚠️ Piège terrain**

Une boue mal formée au réacteur ne sera jamais réellement corrigée par la seule déshydratation mécanique.

**📊 Donnée de référence**

Les étapes de filtration ou de polissage final sont souvent recommandées pour fiabiliser le respect des limites de rejet. [web:559]

---

## 7.6. Exemples de dimensionnement et de réglage

### 📊 Exemple 7.1 — Neutralisation-précipitation d'un effluent nickelé

**Données**

- Débit : 120 m³/j
- Nickel dissous entrée : 25 mg/L
- Objectif sortie : 1 mg/L
- Réactif alcalin : NaOH 30%
- pH cible initial : 10,2

**Calcul de charge journalière**

\[
M_{Ni,in} = 120 \times 25 \times 10^{-3} = 3{,}0\;kg/j
\]

\[
M_{Ni,out} = 120 \times 1 \times 10^{-3} = 0{,}12\;kg/j
\]

\[
\eta = \frac{3{,}0 - 0{,}12}{3{,}0} \times 100 = 96\%
\]

**Lecture opérationnelle**

Un tel objectif est réaliste par hydroxydation si le nickel est peu complexé. En cas d'échec malgré pH correct, le premier soupçon porte sur les chélatants ou l'ammoniac. [web:559][web:564]

### 📊 Exemple 7.2 — Cas zinc amphotère

**Données**

- Débit : 80 m³/j
- Zinc dissous : 18 mg/L
- Essais jar-test :
  - pH 8,5 → 2,0 mg/L
  - pH 9,5 → 0,6 mg/L
  - pH 11,2 → 3,5 mg/L

**Conclusion**

Le meilleur réglage est autour de pH 9,5. La hausse supplémentaire du pH redissout partiellement le zinc, comportement classique d'un métal amphotère. [web:557][web:559]

### 📊 Exemple 7.3 — Choix d'une étape de polissage

**Contexte**

- Effluent traité conforme 80% du temps mais pics de cuivre en sortie.
- Clarification correcte, mais fines résiduelles persistantes.

**Solution retenue**

Ajout d'une filtration terminale et d'un suivi renforcé du jar-test. Cette approche est cohérente avec les recommandations techniques prévoyant un polissage final lorsque les limites de rejet sont sensibles. [web:559]

---

## 7.7. Fiches terrain : tableaux métaux / pH / réactifs / performances

### 📊 Tableau 7.4 — Réactifs usuels par fonction

| Fonction | Réactifs usuels | Avantages | Vigilances |
|---|---|---|---|
| Neutralisation acide | NaOH, chaux | Simples, disponibles | Surconsommation, encrassement |
| Coagulation | FeCl3, sels d'aluminium | Coprécipitation utile | Production de boues |
| Précipitation sulfure | Na2S, équivalents | Très bas résiduels | H₂S, sécurité renforcée |
| Floculation | Polymères | Clarification améliorée | Sensibles au cisaillement |
| Polissage | Filtres, IX | Sécurise rejet | Coût et maintenance |

### 📊 Synthèse KPI — Métaux et effluents minéraux

| KPI | Unité | Normal | Alerte | Critique | Action |
|---|---|---|---|---|---|
| pH de réaction | — | Dans fenêtre métal | ±0,3 pH | Hors fenêtre | Corriger consigne |
| Métal dissous sortie | mg/L | Conforme | > 80% limite | Dépassement | Jar-test immédiat |
| Écart total/dissous | % | Cohérent | Variable | Très variable | Revoir spéciation |
| Consommation soude | kg/m³ | Stable | +15% | +30% | Chercher flux perturbateur |
| Siccité boue | % MS | Conforme site | Baisse | Très basse | Optimiser conditionnement |
| Turbidité sortie | NTU | Basse | Hausse | Forte hausse | Vérifier clarification |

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
H --> I[Filtration / IX / membrane si besoin]
```

### 🛡️ Sécurité — points HSE majeurs

- Toujours vérifier la compatibilité des réactifs avant mélange.
- Interdire toute acidification accidentelle des lignes sulfures.
- Gérer séparément les effluents cyanurés et chromiques.
- Ventiler les zones de stockage et de préparation réactifs.
- Exiger EPI, FDS à jour, douche de sécurité et procédure déversement.

Ces précautions sont cohérentes avec les risques explicitement signalés pour les traitements sulfures et les substances dangereuses des ateliers de surface. [web:561][web:564]

---

## Références croisées

- 🔗 Partie 1.4.2 — Unités et conversions.
- 🔗 Partie 3.1 — Bilans de matière et de débit.
- 🔗 Partie 3.3 — Dosage des réactifs et bilans de boues.
- 🔗 Partie 3.4 — Indices et critères d'interprétation.
- 🔗 Partie 11 — Résidus, boues et déchets.

## Journal des révisions

| Version | Date | Auteur | Modifications |
|---|---|---|---|
| REV1 | 21/05/2026 | Perplexity | Création initiale de la Partie 7 : spéciation, pH de précipitation, complexants, galvanoplastie, séparation solide-liquide, exemples et fiches terrain. |

## Checklist de validation

- [x] Fenêtres de pH et logique hydroxydes/sulfures décrites.
- [x] Risques HSE sulfures et substances spécifiques rappelés.
- [x] Références BAT et traitement de surface intégrées.
- [x] 5 fiches terrain créées.
- [x] 2 arbres de décision Mermaid ajoutés.
- [x] Tableaux KPI et « Que faire si… » intégrés.
- [x] Exemples chiffrés fournis.
