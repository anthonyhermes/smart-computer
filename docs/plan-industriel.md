# Plan industriel — Extension de l'atelier « traitement des eaux » au milieu industriel (lots 9+)

Statut : proposé. Date : lot 9 (branche `vibe/lot9-plan-industriel`). **Ce lot est documentaire : aucun code.**
Document compagnon : [ADR-0011 — domaines industriels](adr/0011-domaines-industriels.md).
Extension de [plan-developpement.md](plan-developpement.md) (chantiers C1–C21, dont C9 package eaux et C19 parcours métier livrés) et de [roadmap-atelier-eaux.md](roadmap-atelier-eaux.md).

## 0. Contexte et principes hérités

L'atelier « eaux » livré (60+ skills, 17 domaines, `hermes_local/espaces/eaux_*.py`, CLI `hermes eaux ...`, registre `espaces/registry.py`) couvre le **procédé de traitement** : bilans, thermo, dimensionnement, exploitation, métrologie. En **milieu industriel**, un outil complet de traitement des eaux doit aussi couvrir ce qui entoure le procédé : matériaux des installations, électricité des moteurs, automatisme des régulation, maintenance des équipements, électromécanique des pompes.

Principes non négociables, hérités du plan et de la roadmap eaux :

- **100 % local et déterministe** : aucun appel LLM dans les calculs métier (règle C19) ; stdlib uniquement, zéro dépendance lourde par défaut.
- **Niveaux de confiance explicites** (voir `registry.py` `NIVEAUX_CONFIANCE_TEXTE`) : 1 = exact/bilan fermé, 2 = thermo/équilibres, 3 = dimensionnement préliminaire (abaques, corrélations, régime permanent), 4 = non calé sur site. **Les nouveaux domaines industriels sont limités aux niveaux 1–3** (ADR-0011).
- **Toute sortie passe par `fiche_calcul`** (validation schéma JSON, hash golden, `tracabilite_amont`, `warnings`).
- **Unités explicites** dans les noms de paramètres et les docstrings (ex. `debit_m3_h`, `pression_bar`, `temperature_c`).
- **Tableaux de données embarqués en Python**, versionnés (source + révision + avertissement de péremption), comme `FILIERS_BIOLOGIQUES` dans `espaces/eaux.py`.
- **Un domaine = un module** : `espaces/<dom>.py` + `cli_<dom>.py` + `espaces/<dom>_skills.py` + `tests/test_<dom>.py` + `docs/<dom>.md` (ADR-0011).

## 1. Vue d'ensemble des chantiers

| ID | Chantier | Domaine (fichiers) | Idées forces | Niveaux de confiance |
|---|---|---|---|---|
| C22 | Matériaux & compatibilité produits | `materiaux` | compatibilité matériau×produit, limites T/P, poids tuyauterie, sectionnement | 1–3 |
| C23 | Électricité industrielle | `electricite` | section câble / chute de tension, protections, régime de neutre, IP/IK, moteur cosφ/η | 1–3 |
| C24 | Automatisme | `automatisme` | 4–20 mA, PID Ziegler-Nichols + simulation, Grafcet→équations, Modbus CRC16/adressage, asservissements | 1–3 |
| C25 | Maintenance | `maintenance` | MTBF/MTTR/disponibilité, Weibull, préventif optimal coût, ISO 10816, lubrification, GMAO | 1–3 |
| C26 | Électromécanique | `electromecanique` | pompe (point de fonctionnement, NPSH, P=ρgQH/η), similitude, ventilateur, réducteur, démarrage moteur | 1–3 |

Nommage des skills : préfixe `<dom>_` (ex. `materiaux_compatibilite`, `electricite_section_cable`), enregistré au registre global à l'intégration (section 4).

## 2. Chantiers détaillés

### C22 — Matériaux & compatibilité produits

**Périmètre.** Compatibilité chimique matériau × produit (acides, bases, oxydants, coagulants, désinfectants usuels en traitement des eaux : H2SO4, HCl, NaOH, NaClO, FeCl3, Al2(SO4)3, Ca(OH)2, polymères...) avec classes A–D issues de tableaux éditeurs embarqués et versionnés ; limites de température/pression des matériaux (PVC-U, PVC-C, PVDF, PTFE, PEHD, PP, inox 304L/316L, acier, fonte, élastomères EPDM/FKM/Viton®) ; poids des tuyauteries (section annulaire × densité × longueur) ; sectionnement (DN recommandé selon débit et vitesse cible, perte de charge linéaire par Darcy-Weisbach avec λ explicite, ex. Swamee-Jain).

**Fichiers** : `hermes_local/espaces/materiaux.py`, `hermes_local/cli_materiaux.py`, `hermes_local/espaces/materiaux_skills.py` (`SKILLS_MATERIAUX`), `tests/test_materiaux.py`, `docs/materiaux.md`.

**Skills proposés**

| Skill | Description | Confiance |
|---|---|---|
| `materiaux_compatibilite` | classe A–D matériau×produit×concentration×température ; hors table → « à valider », jamais inventé | 3 (abaque éditeur figé) |
| `materiaux_limite_tp` | vérifie T/P de service vs limites constructeur du matériau, marges | 3 |
| `materiaux_poids_tuyau` | poids linéaire et total (kg) : π/4·(D²−d²)·ρ·L | 1 (géométrie exacte) |
| `materiaux_sectionnement` | DN recommandé + perte de charge (Pa/m) selon débit, vitesse cible, rugosité | 3 (corrélation) |
| `materiaux_filiere_eaux` | matériaux recommandés/à éviter pour une filière eaux et ses produits dosés (lien C19, méta) | 3 |

**CLI** (pattern `cli_chimie_eaux.py`) : `hermes materiaux compatibilite --materiau pvc-u --produit NaClO --concentration-pct 12 --temperature-c 20`, `... limite-tp`, `... poids-tuyau --dn-mm 100 --epaisseur-mm 4 --densite-kg-m3 7850 --longueur-m 12`, `... sectionnement --debit-m3-h 100 --vitesse-cible-m-s 1.5 --rugosite-mm 0.0015`, `... filiere-eaux --filiere coagulation-floculation --produits "FeCl3,H2SO4"` ; options `--json`, `--fiche`, `--strict`, `--confiance-min`.

**Dépendances** : stdlib uniquement ; tableaux embarqués avec `source` + `revision` (ex. « guide de résistance chimique éditeur, rev. 2024 ») et `warnings` de péremption.

**Risques** : tableaux éditeurs datés ou incomplets (réponse « à valider » par défaut, jamais d'extrapolation) ; confusion DN mm vs pouces, PN vs pression de service ; joints/élastomères oubliés (toujours préciser le couple matériau-joint).

**Critères de validation** : tests unitaires sur bornes de table et exemples vérifiés ; golden hash par skill ; test de cohérence du registre ; `test_cli_compat` vert ; `python -c "import hermes_local.cli_materiaux"` sans câblage.

### C23 — Électricité industrielle

**Périmètre.** Chute de tension en ligne (mono/triphasé, ΔU = √3·ρ·L·I/S en triphasé, ρ cuivre ≈ 0,0225 Ω·mm²/m à 70 °C, température rendue explicite) ; section minimale de câble pour une chute admissible (abaque type NFC 15-100, cuivre/alu) ; courant nominal moteur I = P_utile/(√3·U·cosφ·η), puissances active/absorbée/réactive ; calibre de disjoncteur/fusible selon In, courbe (B/C/D) et type de démarrage ; régimes de neutre TT/TN-S/TN-C/IT (courant de 1er défaut, choix du dispositif) ; indices IP/IK minimaux par type de local ; sections normalisées (1,5…300 mm²).

**Fichiers** : `hermes_local/espaces/electricite.py`, `hermes_local/cli_electricite.py`, `hermes_local/espaces/electricite_skills.py` (`SKILLS_ELECTRICITE`), `tests/test_electricite.py`, `docs/electricite.md`.

**Skills proposés**

| Skill | Description | Confiance |
|---|---|---|
| `electricite_chute_tension` | ΔU (V et %) pour L, S, I, cosφ, ρ(T) donnés — ex. vérifié : 100 m, 35 mm², 100 A, tri 400 V → 11,13 V = 2,78 % | 1 |
| `electricite_section_cable` | section min (mm²) puis section normalisée pour P, U, cosφ, L, chute max % — ex. 22 kW, 400 V, cosφ 0,85, 80 m, 3 % → In = 37,4 A, Smin = 12,1 mm² → 16 mm² | 3 (abaque normatif) |
| `electricite_courant_moteur` | In (A), P absorbée (kW), Q réactive (kvar) depuis P utile, U, cosφ, η | 1 |
| `electricite_protection` | calibre disjoncteur/fusible, courbe, selon In et type de démarrage (DOL, étoile-triangle, démarreur, variateur) | 3 |
| `electricite_regime_neutre` | caractéristiques TT/TN-S/TN-C/IT, courant de 1er défaut, dispositif de protection associé | 3 (descriptif normatif) |
| `electricite_ip_ik` | IP/IK minimaux recommandés par type de local (humide, poussiéreux, extérieur, choc mécanique) | 3 (abaque) |

**CLI** : `hermes electricite chute-tension --longueur-m 100 --section-mm2 35 --courant-a 100 --cos-phi 0.85 --tension-v 400`, `... section-cable --puissance-kw 22 --tension-v 400 --cos-phi 0.85 --longueur-m 80 --chute-max-pct 3`, `... courant-moteur`, `... protection`, `... regime-neutre --regime TN-S`, `... ip-ik --local atelier-humide` ; `--json/--fiche/--strict`.

**Dépendances** : stdlib ; constantes (ρ cuivre/alu à T, sections normalisées, courbes) embarquées et sourcées. **Avertissement systématique** : les abaques sont indicatifs, la norme applicable (NFC 15-100 et arrêtés) reste à vérifier par le bureau d'études.

**Risques** : mono vs triphasé (√3), ρ à 20 °C vs 70 °C, cosφ mesuré vs nominal, chute admissible 3 % (moteurs) vs 5 % (éclairage) selon départ, câble alu (section ×~1,6).

**Critères de validation** : tests sur formules exactes (niveaux 1) avec exemples chiffrés ci-dessus ; golden ; cohérence croisée avec C26 (câble du moteur d'une pompe dimensionnée).

### C24 — Automatisme

**Périmètre.** Conversion 4–20 mA ↔ grandeur physique (linéaire, seuils de rupture < 3,6 mA et > 21 mA) ; réglage PID par Ziegler-Nichols classique à partir de Ku/Pu mesurés sur site (variante Tyreus-Luyben en option pour procédés intégrateurs) ; simulation temporelle déterministe d'une boucle PID (Euler explicite, pas fixe, liste de points) ; Grafcet → équations logiques (forme Xᵢ = (Xᵢ + aᵢ)·¬b̄ᵢ et activation/désactivation) ; Modbus RTU : CRC16 (poly 0xA001, init 0xFFFF, octet de poids faible transmis en premier — ex. vérifié `01 03 00 00 00 02` → CRC 0x0BC4 → `C4 0B`) et construction de trames (fonctions 03/06/16, adressage registres 0-based vs 40001 explicité) ; correcteur P/PI/PID appliqué à une erreur.

**Fichiers** : `hermes_local/espaces/automatisme.py`, `hermes_local/cli_automatisme.py`, `hermes_local/espaces/automatisme_skills.py` (`SKILLS_AUTOMATISME`), `tests/test_automatisme.py`, `docs/automatisme.md`.

**Skills proposés**

| Skill | Description | Confiance |
|---|---|---|
| `automatisme_4_20ma` | conversion courant↔valeur (min, max, unité) + détection rupture/ saturation | 1 |
| `automatisme_pid_ziegler_nichols` | Kp, Ti, Td depuis Ku, Pu (règles classiques) | 3 (heuristique calée sur mesures site) |
| `automatisme_pid_simulation` | trajectoire temporelle (consigne, perturbation, pas) — avertissement « non calée » | 3 |
| `automatisme_grafcet_equations` | équations logiques d'un Grafcet (étapes/transitions en entrée) | 1 (algèbre de Boole) |
| `automatisme_modbus_crc16` | CRC16 d'une trame hex + trame complète | 1 |
| `automatisme_modbus_trame` | trame requête (fonction, esclave, registre, valeur/nombre) + CRC | 1 |
| `automatisme_asservissement` | sortie d'un correcteur P/PI/PID pour une erreur et un pas de temps | 1 |

**CLI** : `hermes automatisme 4-20ma --courant-ma 12.4 --min 0 --max 100 --unite m3/h`, `... pid-zn --ku 8 --pu-s 120`, `... pid-simulation --kp 0.5 --ti-s 60 --td-s 15 --consigne 50 --duree-s 600 --pas-s 1`, `... grafcet --etapes "X0,X1" --transitions "X0->X1:a"`, `... modbus-crc16 --trame "010300000002"`, `... modbus-trame --fonction 3 --esclave 1 --registre 0 --nombre 2`, `... asservissement --erreur 2.5 --kp 0.5 --ki 0.01 --kd 0.1 --dt-s 1`.

**Dépendances** : stdlib uniquement. **Jamais d'exécution de code automate réel** : calculs et trames uniquement, la mise en œuvre reste du ressort de l'automaticien.

**Risques** : endianness du CRC (low byte first), adressage 0-based vs 1-based (40001), ZN instable sur procédé intégrateur pur (prévoir Tyreus-Luyben), simulation Euler explicite (pas < stabilité de la boucle).

**Critères de validation** : CRC sur trames de référence ; simulation PID sur cas connu (pas de dépassement aberrant) ; équations Grafcet testées par table de vérité ; golden ; registre cohérent.

### C25 — Maintenance

**Périmètre.** Disponibilité intrinsèque A = MTBF/(MTBF+MTTR) et indicateurs associés (MTTA, MTTF) ; loi de Weibull (β, η) : R(t) = exp(−(t/η)^β), densité, taux de défaillance, MTBF = η·Γ(1+1/β) via `math.gamma` (stdlib — ex. Γ(1,5) = √π/2) ; âge de remplacement préventif optimal par minimisation du coût par unité de temps (coût préventif vs correctif, Weibull) ; seuils vibratoires ISO 10816-3 (zones A/B/C/D selon classe de machine I–IV et vitesse efficace RMS mm/s) ; intervalles de lubrification (facteurs température, charge, vitesse) ; fiche équipement GMAO (JSON : id, type, constructeur, MTBF/MTTR, historique d'interventions).

**Fichiers** : `hermes_local/espaces/maintenance.py`, `hermes_local/cli_maintenance.py`, `hermes_local/espaces/maintenance_skills.py` (`SKILLS_MAINTENANCE`), `tests/test_maintenance.py`, `docs/maintenance.md`.

**Skills proposés**

| Skill | Description | Confiance |
|---|---|---|
| `maintenance_disponibilite` | A, MTBF, MTTR, MTTA depuis MTBF/MTTR (h) — ex. 8760 h / 4 h → A = 0,99954 | 1 |
| `maintenance_weibull` | R(t), f(t), λ(t), MTBF depuis β, η (jours) | 2 (loi statistique, paramètres ajustés) |
| `maintenance_preventif_optimal` | âge optimal de remplacement préventif (coût préventif/correctif, Weibull) | 3 (modèle de coût) |
| `maintenance_vibration_iso10816` | zone A–D depuis classe machine et vitesse RMS (mm/s) | 3 (abaque ISO 10816-3) |
| `maintenance_lubrification` | intervalle de regraissage (h) depuis base constructeur × facteurs T/charge/vitesse | 3 |
| `maintenance_fiche_equipement` | fiche GMAO structurée (JSON) pour un équipement | 1 |

**CLI** : `hermes maintenance disponibilite --mtbf-h 8760 --mttr-h 4`, `... weibull --beta 1.8 --eta-jours 900 --t-jours 365`, `... preventif-optimal --cout-preventif 500 --cout-correctif 5000 --beta 1.8 --eta-jours 900`, `... vibration --classe II --vitesse-rms-mm-s 4.5`, `... lubrification`, `... fiche-equipement --id "POMPE-01" --type pompe-centrifuge`.

**Dépendances** : stdlib (`math.gamma`) ; tableaux ISO 10816 et facteurs lubrification embarqués et sourcés.

**Risques** : β < 1 (usure précoce) vs β > 1 (vieillissement) mal interprété ; ISO 10816-3 (machines sur paliers) vs -6 (alternatives) ; unités h vs jours ; MTBF constructeur ≠ MTBF site (préférer les données de retour d'expérience).

**Critères de validation** : tests sur formules exactes (Γ(1,5) = √π/2, A = MTBF/(MTBF+MTTR)) ; zones ISO sur cas connus ; golden ; cohérence avec `eaux_archiver`/`eaux_rejouer` (fiches historisées).

### C26 — Électromécanique

**Périmètre.** Pompe centrifuge : puissance hydraulique P_h = ρ·g·Q·H et puissance à l'arbre P = P_h/η (ex. vérifié : 100 m³/h, HMT 50 m, η = 0,75 → P_h = 13,6 kW, P = 18,17 kW) ; point de fonctionnement (intersection courbe pompe H_p(Q) paramétrée et courbe réseau H_r(Q) = H_geo + K·Q², résolue par dichotomie déterministe) ; NPSH disponible (P_atm/ρg + z − pertes − p_vapeur, p_vapeur par corrélation explicite type Antoine simplifiée) vs NPSH requis (corrélation constructeur type Hydraulic Institute) avec marge mini (0,5–1 m) ; lois de similitude (Q ∝ N, H ∝ N², P ∝ N³, NPSH_r ∝ N²) ; ventilateur (lois analogues, pression totale/statique) ; réducteur (couple sortie = C_entrée × rapport × η) ; démarrage moteur (DOL ≈ 6–8·In, étoile-triangle ≈ 2–3·In, démarreur/soft-starter/variateur, courant et temps de démarrage estimés).

**Fichiers** : `hermes_local/espaces/electromecanique.py`, `hermes_local/cli_electromecanique.py`, `hermes_local/espaces/electromecanique_skills.py` (`SKILLS_ELECTROMECANIQUE`), `tests/test_electromecanique.py`, `docs/electromecanique.md`.

**Skills proposés**

| Skill | Description | Confiance |
|---|---|---|
| `electromecanique_pompe_puissance` | P_h (kW) = ρ·g·Q·H/1000 et P arbre = P_h/η | 1 |
| `electromecanique_pompe_point` | point de fonctionnement (Q, H, P) pompe × réseau (H_geo, K) | 3 |
| `electromecanique_npsh_disponible` | NPSH_d (m) depuis P_atm, z, pertes, T eau (p_vapeur explicite) | 2 |
| `electromecanique_npsh_marge` | marge NPSH_d − NPSH_r + alerte si < seuil | 1 |
| `electromecanique_similitude` | Q₂, H₂, P₂ depuis N₂ (lois exactes ; avertissement rendement supposé constant) | 1 |
| `electromecanique_ventilateur` | débit/pression/puissance selon vitesse et diamètre (lois ventilateur) | 3 |
| `electromecanique_reducteur` | couple/vitesse de sortie depuis C_entrée, rapport, η | 1 |
| `electromecanique_demarrage` | I_démarrage et T_démarrage estimés selon In et type de démarrage | 3 |

**CLI** : `hermes electromecanique pompe --debit-m3-h 100 --hmt-m 50 --rendement 0.75`, `... pompe-point --h-geo-m 10 --k-reseau 0.0008 --h-pompe-max-m 60 --h-pompe-q0 ...`, `... npsh-disponible --p-atm-pa 101325 --z-m 2 --pertes-m 1.5 --t-eau-c 20`, `... npsh-marge --npsh-disponible-m 6.5 --npsh-requis-m 3.5`, `... similitude --q1 100 --h1 50 --p1 18.2 --n1 1450 --n2 2900`, `... ventilateur`, `... reducteur --couple-entree-nm 50 --rapport 20 --rendement 0.95`, `... demarrage --in-a 37.4 --type etoile-triangle`.

**Dépendances** : stdlib ; constantes (g = 9,81 m/s², ρ eau selon T simplifiée, p_vapeur) embarquées.

**Risques** : unités (m³/h → m³/s : /3600), HMT en mCE, NPSH dispo vs requis confondus, marge NPSH insuffisante (< 0,5 m → cavitation), similitude hors plage de validité (écart de N trop grand, rendement non constant), rendement pompe variable selon Q.

**Critères de validation** : test P = ρgQH/η sur l'exemple vérifié (18,17 kW) ; point de fonctionnement cohérent (H_p(Q*) = H_r(Q*)) ; NPSH_d à 20 °C ≈ 10,33 − 2,34 − pertes ; golden ; lien avec `eaux_pompage` (C19).

## 3. Branchement sur le domaine « eaux » existant

Les domaines industriels ne dupliquent pas le procédé eaux : ils se **composent** avec lui via les `fiche_calcul` chaînées (`tracabilite_amont`) et des skills méta dédiés.

- **C22 ↔ C19/C9 (choix des matériaux d'une filière)** : `materiaux_filiere_eaux` prend en entrée la filière choisie par `eaux_filiere`/`eaux_concevoir` et les produits dosés par `eaux_dose`/`eaux_coagulation` (ex. coagulation FeCl₃ + NaClO + H₂SO₄) et retourne les matériaux de tuyauterie/cuves/joints compatibles ou à éviter (ex. NaClO + inox 316L → piqûration, préférer PVC-C/PVDF/PTFE ; H₂SO₄ concentré → PTFE/PVDF, pas de PVC-U au-delà de la limite T ; joints EPDM vs FKM selon produit).
- **C26 ↔ C19 (dimensionnement pompage)** : `eaux_pompage` (niveau 3) fournit débit/HMT → `electromecanique_pompe_point` affine le point de fonctionnement pompe × réseau → `electromecanique_pompe_puissance` donne la puissance à l'arbre.
- **Chaîne pompage complète (exemple d'intégration)** : `eaux_pompage` → `electromecanique_pompe_puissance` → `electricite_courant_moteur` (In, cosφ, η) → `electricite_section_cable` + `electricite_protection` (câble et disjoncteur du moteur) → `materiaux_sectionnement` + `materiaux_poids_tuyau` (tuyauteries aspiration/refoulement et charge au génie civil). Chaque étape produit une fiche chaînée.
- **C24 ↔ exploitation eaux** : `eaux_consignes_automate` extrait des seuils d'une fiche vers la supervision ; `automatisme_4_20ma` traduit les capteurs (niveau, débit, pH, O₂ dissous) ; `automatisme_pid_*` règle les boucles (aération, dosage) ; `automatisme_modbus_*` construit les trames vers l'automate.
- **C25 ↔ exploitation eaux** : `maintenance_vibration_iso10816` et `maintenance_lubrification` pour les pompes de relevage/dosage de la STEP ; MTBF/MTTR alimentent le plan préventif ; `maintenance_fiche_equipement` s'historise avec `eaux_archiver`/`eaux_rejouer`.

## 4. Feuille de route (lots)

| Lot | Contenu | Branche |
|---|---|---|
| **9** | **Ce lot : doc uniquement** — `docs/plan-industriel.md` + `docs/adr/0011-domaines-industriels.md` | `vibe/lot9-plan-industriel` |
| 10 | C22 matériaux & compatibilité (fondation : produits chimiques des filières eaux) | `vibe/lot10-materiaux` |
| 11 | C26 électromécanique (pompe, point de fonctionnement, NPSH ; lien direct C19 `eaux_pompage`) | `vibe/lot11-electromecanique` |
| 12 | C23 électricité industrielle (câblage/protection des moteurs ; chaîne avec C26) | `vibe/lot12-electricite` |
| 13 | C24 automatisme (4–20 mA, PID, Grafcet, Modbus ; lien `eaux_consignes_automate`) | `vibe/lot13-automatisme` |
| 14 | C25 maintenance + intégration croisée (C22↔C19, chaîne pompage complète, GMAO) | `vibe/lot14-maintenance` |

Règles par lot (héritées des règles du dépôt) : chaque lot ne touche **que** ses fichiers (`espaces/<dom>.py`, `cli_<dom>.py`, `espaces/<dom>_skills.py`, `tests/test_<dom>.py`, `docs/<dom>.md`) ; le **câblage final** (`cli.py` + `BUILTIN_SKILLS`/`CONFIANCE_PAR_SKILL`/`DOMAINES` + régénération de `skills_registry.json`) est fait par le parent à l'intégration ; PR avec CI verte avant merge ; commits conventionnels + trailer.

## 5. Règles communes d'implémentation

- Python 3.12+, docstrings/commentaires en français, calculs 100 % déterministes, unités explicites dans les signatures.
- `cli_<dom>.py` suit le pattern de `cli_chimie_eaux.py` : handlers `cmd_<dom>_*` + `register(sub)` (add_parser/add_argument/set_defaults), options `--json`, `--fiche`, `--strict`, `--confiance-min` ; le module doit s'importer sans erreur **sans être câblé** dans `cli.py` (test : `python -c "import hermes_local.cli_<dom>"`).
- `espaces/<dom>_skills.py` expose `SKILLS_<DOM> = [...]` (id, description, paramètres, fonction cible) au format inspiré de `BUILTIN_SKILLS` (`espaces/skills.py`), enregistré au registre global à l'intégration.
- Niveaux de confiance **1–3 uniquement** (ADR-0011) ; toute heuristique non calée porte un `warnings` explicite.
- stdlib uniquement ; tableaux de données embarqués en Python, versionnés (source + révision).
- `tests/test_<dom>.py` : tests unitaires déterministes + golden (hash SHA-256 comme `tests/golden_fiches.json`) ; boucle < 30 s.
- `docs/<dom>.md` : périmètre, formules (avec unités), exemples chiffrés vérifiés, limites.

## 6. Risques transverses et critères de validation

| Risque | Mitigation |
|---|---|
| Dérive des tableaux embarqués (compatibilité, ISO 10816, courbes) | source + révision figées, `warnings` de péremption, golden hash |
| Erreur d'unités (m³/h vs m³/s, bar vs Pa, °C vs K, mm² vs m²) | unités dans les noms de paramètres + docstrings + tests de conversion |
| Confusion NPSH disponible/requis, cosφ, régime de neutre | skills dédiés, exemples chiffrés vérifiés dans la doc |
| Niveau 4 exposé par erreur | ADR-0011 : niveaux 1–3 uniquement, `--strict` les filtre sinon |
| Régression CLI / registre | `test_cli_compat`, `test_skills_golden`, anti-dérive `skills_registry.json` (régénéré par le parent) |
| Calcul confié au LLM | interdit (C19) : 0 appel LLM dans les calculs métier, testé |

Critères de validation transverses par lot : boucle de tests < 30 s ; `python -c "import hermes_local.cli_<dom>"` OK sans câblage ; PR à CI verte (checks GitHub) ; chaque skill a un golden ; confiance ≤ 3 ; doc `docs/<dom>.md` à jour.

## 7. Traçabilité

- Chantiers C22–C26 nouveaux, proposés par ce plan (lot 9) ; s'inscrivent dans la phase P2 « Différencier » du plan de développement (C9/C19 livrés) et prolongent `DOMAINES_FUTURS` de `registry.py`.
- ADR-0011 fixe l'architecture de ces domaines ; ADR-0008 (package `eaux/`) reste le modèle si une distribution ciblée par domaine est un jour nécessaire.
