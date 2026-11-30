# Partie 5 – Dossier Membranes (MF, UF, NF, OI)

> **Conventions** : 📐 Formule validée terrain · ⚠️ Point critique · 🔧 Application pratique · 📊 Donnée de référence  
> Équations numérotées **(5.x)**. Concentrations en **mg/L** sauf mention contraire.

Les procédés membranaires assurent une séparation sélective fondée sur la taille, la charge, la diffusivité et les interactions soluté–membrane. Ils sont devenus centraux en eau potable, eau de process, réutilisation et traitement d’effluents complexes. En contrepartie, ils imposent une discipline élevée sur le prétraitement, le pilotage hydraulique et le nettoyage.

---

## 5.1. Principes et définitions

La séparation membranaire repose sur le passage préférentiel de l’eau sous l’effet d’un gradient de pression, tandis que les particules, colloïdes, micro-organismes et/ou sels sont retenus selon le seuil de coupure et les propriétés de la membrane.[web:583][web:586][web:592]

| Procédé | Taille / coupure typique | Pression | Cibles principales |
|---|---|---|---|
| MF | 0,1–1 µm | faible | MES, algues, bactéries |
| UF | 0,01–0,1 µm | faible à modérée | colloïdes, bactéries, grande part des virus[web:583] |
| NF | 0,001–0,01 µm | modérée | matière organique dissoute, ions multivalents, dureté[web:586][web:592] |
| OI | non poreuse / diffusion solution | élevée | sels dissous, PFAS, nitrates, micropolluants |

📐 Le flux membranaire est :
\[
J = \frac{Q_p}{A} \quad \text{(5.1)}
\]

où \(Q_p\) est le débit de perméat (L/h ou m³/h) et \(A\) la surface membranaire.

Le taux de récupération vaut :
\[
R = \frac{Q_p}{Q_a} \times 100 \quad \text{(5.2)}
\]

avec \(Q_a\) le débit d’alimentation.

### 5.1.1 Pression transmembranaire

📐
\[
PTM = \frac{P_{entrée} + P_{sortie}}{2} - P_{perméat} \quad \text{(5.3)}
\]

En MF/UF, la PTM pilote principalement le flux à court terme. En NF/OI, le flux dépend aussi de la pression osmotique :
\[
J_w = A_w (\Delta P - \Delta \pi) \quad \text{(5.4)}
\]

⚠️ En OI, augmenter la pression n’est jamais une solution universelle : si l’eau est mal prétraitée ou proche de la saturation en sels, la hausse de pression accélère le colmatage et le scaling.

---

## 5.2. Critères de choix par application

### Eau potable
- **MF/UF** : excellentes barrières sur turbidité, bactéries, protozoaires ; utiles en remplacement d’une clarification classique sur eaux peu chargées.
- **NF** : adaptée lorsque plusieurs paramètres doivent être corrigés simultanément, comme dureté, pesticides, sulfates, certains nitrates et matière organique dissoute.[web:586]
- **OI** : nécessaire pour dessalement, PFAS sévères, nitrates élevés ou eau saumâtre.

### Eau de process
- Agroalimentaire : UF et OI pour sécuriser la qualité microbiologique et réduire la salinité.
- Microélectronique : enchaînement typique OI + EDI + polissage final.
- Pharmaceutique : eau purifiée via OI double passe ou OI + EDI selon pharmacopée.

### Réutilisation / REUT
- UF ou MBR en tertiaire, puis NF/OI selon l’usage final.
- L’objectif n’est pas seulement microbiologique mais aussi organique, minéral et micropolluants.

---

## 5.3. Prétraitements spécifiques pour membranes

Le prétraitement conditionne directement la durée de vie des membranes, la fréquence des lavages et la stabilité de production. Une eau mal préparée dégrade plus vite une membrane qu’un léger sous-dimensionnement de surface.

### 5.3.1 SDI, turbidité, particules

Le **SDI** est un indicateur clé de potentiel de colmatage particulaire. Pour l’OI, on recherche généralement **SDI₁₅ < 3**, voire < 2 pour des systèmes sensibles.

🔧 Cibles usuelles avant OI :
- turbidité < **0,1–0,2 NTU** ;
- SDI₁₅ < **3** ;
- fer dissous très faible ;
- manganèse maîtrisé ;
- aluminium résiduel limité.

### 5.3.2 Filières amont usuelles

| Eau d’alimentation | Prétraitement typique |
|---|---|
| Eau de surface turbide | Coagulation + clarification + filtration ou UF |
| Eau avec algues | Pré-oxydation raisonnée + DAF ou UF[web:400] |
| Eau souterraine ferrugineuse | Oxydation + filtration média |
| Effluent secondaire REUT | MBR ou UF + cartouche + OI |
| Eau saumâtre | Filtration multimédia / UF + antitartre + cartouche |

⚠️ Le prétraitement chimique doit être cohérent avec la membrane aval. Une surdose de coagulant peut laisser de l’aluminium résiduel, favoriser le colmatage et compliquer les CIP.

---

## 5.4. Dimensionnement de base et points de consigne

### 5.4.1 Flux de conception

Le flux de conception résulte d’un compromis entre CAPEX (surface membranaire) et OPEX (fréquence lavages, énergie, remplacements). Il doit être choisi à partir :
- de la qualité d’eau réelle et saisonnière ;
- du prétraitement effectivement maîtrisable ;
- de la température basse de référence ;
- du taux de récupération visé ;
- des contraintes de disponibilité.

📐 Correction de flux avec la température :
\[
J_{20} = \frac{J_T}{TCF} \quad \text{(5.5)}
\]

avec \(TCF\) facteur de correction thermique du constructeur. En eau froide, le flux chute significativement par augmentation de viscosité.

### 5.4.2 Récupération et concentration

Le facteur de concentration est :
\[
CF = \frac{1}{1-R} \quad \text{(5.6)}
\]

Plus \(R\) augmente, plus les sels et colloïdes se concentrent dans le concentrat, ce qui accroît le risque de scaling. En OI saumâtre, une récupération modérée est souvent plus robuste qu’une récupération maximale théorique.

### 5.4.3 Configuration

- **MF/UF** : modules capillaires ou fibres creuses, inside-out ou outside-in.
- **NF/OI** : modules spiralés, montage en pression, staging par passes.

🔧 En conception, conserver une **marge de flux** de 10–20 % par rapport au flux nominal visé en exploitation permet d’absorber l’encrassement progressif sans dégrader brutalement la disponibilité.

---

## 5.5. Colmatage : types, diagnostics, stratégies anti-colmatage

Le colmatage peut être :
- **particulaire** : MES, colloïdes, flocs ;
- **organique** : MON, huiles, tensioactifs ;
- **biologique** : biofilm ;
- **minéral (scaling)** : CaCO₃, CaSO₄, BaSO₄, silice ;
- **chimique/oxydatif** : vieillissement, chlore, solvants.

### Diagnostic par dérives de performance

| Signal | Interprétation probable |
|---|---|
| ΔP augmente, flux stable | dépôt en alimentation / colmatage particulaire |
| Flux diminue à PTM constante | colmatage progressif / biofouling |
| Rejet salin baisse | membrane dégradée ou joint défectueux |
| Nettoyages fréquents sans récupération | colmatage irréversible ou prétraitement inadéquat |

📐 Taux de colmatage simplifié :
\[
\text{Taux de dérive} = \frac{J_0 - J_t}{J_0} \times 100 \quad \text{(5.7)}
\]

⚠️ Le diagnostic correct exige toujours de distinguer les variables **normalisées** : flux normalisé, ΔP normalisée et passage salin normalisé. Comparer des données brutes non corrigées en température ou en récupération conduit à de faux diagnostics.

---

## 5.6. Nettoyages chimiques (CIP)

Le CIP a pour but de restaurer les performances sans endommager la membrane. La séquence dépend du type de colmatage.

### 5.6.1 Familles de réactifs

| Type de dépôt | Réactif dominant | Remarque |
|---|---|---|
| Tartre carbonaté / métallique | Acide citrique, HCl doux | Vérifier compatibilité membrane |
| Organique / biologique | Soude + tensioactif | Rinçage soigneux |
| Biofilm tenace | Alcalin + biocide hors production | Procédure constructeur |
| Silice / dépôt mixte | Séquences combinées | Souvent récupération partielle seulement |

### 5.6.2 Séquence type

1. Rinçage eau claire.
2. Recirculation solution alcaline.
3. Rinçage intermédiaire.
4. Recirculation solution acide.
5. Rinçage final jusqu’à neutralité.
6. Reprise progressive en production.

📐 Critère de déclenchement courant d’un CIP :
- baisse de flux normalisé > **10–15 %** ;
- hausse de ΔP > **10–15 %** ;
- hausse du passage salin > **10 %**.

⚠️ Un CIP trop tardif laisse s’installer un colmatage irréversible. Un CIP trop fréquent révèle souvent un problème amont non traité ; il ne doit pas masquer un défaut de conception du prétraitement.

---

## 5.7. Gestion des concentrats

Le concentrat contient les espèces retenues par la membrane, concentrées d’un facteur dépendant de la récupération. Il devient souvent le véritable point critique réglementaire et économique du projet.

Options de gestion :
- rejet au milieu si autorisé ;
- rejet en réseau / STEP si compatible ;
- traitement complémentaire (précipitation, adsorption, échange d’ions) ;
- évaporation / cristallisation en logique ZLD.

⚠️ Pour les PFAS ou sels spécifiques, la membrane **ne détruit rien** : elle déplace la pollution du perméat vers le concentrat. Toute conception sérieuse doit intégrer ce point dès l’avant-projet.

---

## 5.8. Fiches terrain : alarmes typiques et actions correctives

| Alerte | Cause fréquente | Vérification | Action immédiate |
|---|---|---|---|
| Montée PTM MF/UF | Colmatage particulaire | Turbidité amont, backwash | Renforcer lavage, vérifier coagulation amont |
| SDI haut avant OI | Prétraitement insuffisant | SDI, turbidité, cartouches | Corriger amont, changer cartouches |
| Hausse conductivité perméat | Fuite joint / membrane percée | Test élémentaire | Isoler train, contrôler intégrité |
| Nettoyage inefficace | Mauvais réactif ou colmatage mixte | Historique CIP | Revoir séquence, diagnostic de dépôt |
| Chute de récupération | Colmatage / pompe / vanne | Pressions et débits | Recalibrer, nettoyer, vérifier hydraulique |

---

## Intégration inter-parties

Cette partie doit être lue avec la Partie 3 pour les flux et indices, avec la Partie 4 pour les prétraitements amont, avec la Partie 8 pour les PFAS et micropolluants, avec la Partie 9 pour la REUT et le ZLD, et avec la Partie 10 pour le suivi de performance et le dépannage.
