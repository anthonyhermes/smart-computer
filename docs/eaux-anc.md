# ANC / SPANC — Assainissement non collectif ≤ 20 EH (chantier C35, lot 9x)

Domaine `eaux_anc` : dimensionnement déterministe des filières d'assainissement non
collectif ≤ 20 EH et fréquences de contrôle SPANC. **100 % local, stdlib uniquement,
aucun appel LLM dans les calculs métier** (règle C19). Python 3.12+.

> ⚠️ **Niveau de confiance 3 — dimensionnement préliminaire.** Les abaques embarqués
> sont ceux de l'arrêté du 7 septembre 2009 modifié (arrêté du 7 mars 2012), du CGCT
> (art. L.2224-8), du CCH (art. L.271-4) et du guide technique ANC. Le dimensionnement
> réglementaire définitif et le choix de filière restent du ressort du **bureau
> d'études et du SPANC**.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_anc.py` | Tables embarquées sourcées + fonctions déterministes (`AncError`) |
| `hermes_local/espaces/eaux_anc_skills.py` | `SKILLS_ANC` (3 skills, confiance 3, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_anc.py` | Tests déterministes |
| `docs/eaux-anc.md` | Ce document |

Le câblage CLI + registre global (`skills_registry.json`) est fait par le parent à
l'intégration — ce chantier ne touche à aucun fichier existant.

## Skills (confiance 3)

| Skill | Description | Paramètres principaux |
|---|---|---|
| `eaux_anc_dimensionner` | Dimensionne une installation ANC ≤ 20 EH : fosse toutes eaux + traitement de la filière choisie | `eh`, `filiere`, `permeabilite_mm_h`, `debit_eh_l_j` |
| `eaux_anc_filiere` | Choisit la filière adaptée au site (K Porchet, nappe haute, pente, surface disponible) + alternatives | `eh`, `permeabilite_mm_h`, `nappe_haute`, `pente_pct`, `surface_disponible_m2` |
| `eaux_spanc_controle` | Obligations SPANC : contrôle conception avant travaux, périodique ≤ 10 ans, diagnostic vente < 3 ans, vidange à 50 % du volume utile, redevance | `eh`, `date_dernier_controle`, `age_installation_ans`, `vente_prevue`, `niveau_boue_pct`, `travaux_prevus`, `periodicite_max_ans` |

Les handlers renvoient des dicts **JSON-sérialisables** avec clés `unites` et `sources`.

## Filières reconnues (≤ 20 EH)

| Filière (id canonique) | Principe | Perméabilité K (mm/h, Porchet) | Agrément |
|---|---|---|---|
| `fosse_epandage` | Fosse toutes eaux + tranchées d'épandage à faible profondeur (largeur 0,5 m, longueur max 30 m) | 50–500 (charge 25/40/50 L/m²/j selon K) | non |
| `fosse_filtre_sable_draine` | Fosse + filtre à sable vertical drainé, 5 m²/EH (min 20 m²), sable 0,70 m | < 10 | non |
| `fosse_filtre_sable_non_draine` | Fosse + filtre à sable vertical non drainé, 5 m²/EH (min 20 m²) | 10–50 | non |
| `fosse_tertre` | Fosse + tertre d'infiltration, 5 m²/EH au sommet (min 20 m²), hauteur ≥ 1 m | sol peu perméable / nappe haute / pente | non |
| `micro_station` | Micro-station (culture libre/fixée), volume indicatif 3 m³ pour 5 EH + 0,6 m³/EH | indépendante du sol | **oui** |
| `filtre_plante_vertical` | Filtre planté vertical (2 étages), 2,5 m²/EH (min 10 m²) | indépendante | **oui** |
| `filtre_plante_horizontal` | Filtre planté horizontal, 5 m²/EH (min 10 m²) | indépendante | **oui** |

Alias acceptés : `tertre`, `tranchees`, `micro-station`, `phytoepuration`, `roseaux`,
`filtre à sable drainé`, etc. (normalisation ASCII/espaces/tirets).

## Règles de dimensionnement embarquées

- **Fosse toutes eaux** : V = 3 m³ pour ≤ 5 EH, + 1 m³/EH au-delà (arrêté 7/09/2009 modifié) ; temps de séjour indicatif avec Q = EH × 150 L/j.
- **Épandage** : surface du fond = Q / charge admissible(K) avec 25 L/m²/j (50 ≤ K < 100), 40 (100–200), 50 (200–500) ; K < 50 mm/h → pas d'épandage en sol en place ; K ≥ 500 mm/h → déconseillé (risque nappe).
- **Choix de filière** : K < 10 → filtre à sable drainé ; 10 ≤ K < 50 → filtre à sable non drainé (tertre si nappe haute) ; 50 ≤ K < 500 → épandage ; pente > 15 % → tertre/compacte ; emprise > surface disponible → micro-station proposée en première alternative.

## SPANC — contrôles et fréquences

- **Contrôle de conception/exécution** : avant tout travaux (avis SPANC sur permis de construire), puis contrôle avant remblaiement (CGCT L.2224-8 III ; arrêté art. 3-4).
- **Contrôle périodique de bon fonctionnement et d'entretien** : périodicité fixée par le règlement de service, **≤ 10 ans** (CGCT L.2224-8 ; arrêté art. 6) — `prochaine_echeance_controle` calcule l'échéance.
- **Diagnostic vente** : obligatoire à la vente immobilière, validité **3 ans** (CCH L.271-4).
- **Vidange de fosse** : lorsque les boues atteignent **50 % du volume utile** ; vidangeur agréé + bordereau de suivi des déchets (BSD).
- **Redevance SPANC** : votée par la collectivité (montant local).

## API Python

```python
from hermes_local.espaces.eaux_anc import (
    dimensionner_anc, choisir_filiere, controle_spanc,
    dimensionner_fosse, dimensionner_epandage, dimensionner_filtre_sable,
    dimensionner_tertre, dimensionner_micro_station, dimensionner_filtre_plante,
    vidange_fosse, prochaine_echeance_controle, charge_epandage,
    normaliser_filiere, FILIERS, SOURCES, AncError,
)

dimensionner_fosse(10)
# -> {"volume_utile_m3": 8.0, "debit_m3_j": 1.5, "temps_sejour_j": 5.33, ...}

dimensionner_anc(5, "fosse_epandage", k_mm_h=100.0)
# -> {"fosse_toutes_eaux": {...3 m3...}, "traitement": {"surface_fond_m2": 18.75, ...}, ...}

choisir_filiere(5, k_mm_h=30.0, nappe_haute=True)["filiere_recommandee"]
# -> "fosse_tertre"

controle_spanc(5, date_dernier_controle="2022-06-01", vente_prevue=True, niveau_boue_pct=60.0)
# -> obligations : périodique (échéance 2032-06-01), diagnostic vente (3 ans), vidange requise, redevance
```

## Tests

```bash
pytest tests/test_eaux_anc.py -q
```

Couvre : tables embarquées, normalisation/alias, bornes EH (1–20), fosse (3 m³ à 5 EH,
8 m³ à 10 EH, 18 m³ à 20 EH), charges d'épandage et surfaces (30 m² à K=75, 18,75 m²
à K=150 pour 5 EH), filtre à sable / tertre / micro-station / filtres plantés, choix de
filière (K, nappe, pente, emprise), vidange au seuil 50 %, échéance +10 ans (y compris
29 février), obligations SPANC, structure des skills et handlers appelables
(JSON-sérialisables).

## Limites

- Abaques indicatifs (confiance 3) : le dimensionnement réglementaire définitif, l'étude
  de sol (méthode Porchet) et le choix de filière sont validés par le bureau d'études/SPANC.
- Les micro-stations et filtres plantés doivent disposer d'un **agrément ministériel** —
  le module signale l'obligation mais ne tient pas la liste des modèles agréés.
- Pas de modélisation de la nappe, des distances réglementaires (puits, limites de
  propriété, fondations — arrêté art. 5-8) ni des redevances (montants votés localement).
- Hors périmètre > 20 EH (assainissement collectif / semi-collectif).
