# Tours de refroidissement (TAR) & légionellose (chantier C33, lot 9x)

Domaine `eaux_tar` : couche **réglementation / exploitation** des tours de refroidissement
(rubrique ICPE 2921), complémentaire du calcul procédé `eaux_tour` (évaporation / purge /
cycles de concentration, réutilisé **sans modification**).

Calculs **100 % déterministes**, stdlib uniquement, aucun appel LLM dans les calculs métier.
Python 3.12+. Tous les handlers renvoient des dicts JSON-sérialisables avec unités et sources.

> ⚠️ **Seuils réglementaires** : arrêtés du 14/12/2013 modifiés (rubrique 2921, régimes E et D),
> norme NF T90-431 (avril 2006). **Doses de produits indicatives** (guides professionnels /
> fiches fournisseurs, TP 11 du règlement (UE) n° 528/2012 « BPR », AMM ANSES) : à valider par
> essais sur site et selon la fiche de stratégie de traitement de l'installation. Cet outil ne
> délivre aucune garantie de conformité réglementaire.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_tar.py` | Tables réglementaires embarquées + fonctions déterministes |
| `hermes_local/espaces/eaux_tar_skills.py` | `SKILLS_TAR` (3 skills, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_tar.py` | Tests déterministes (36 tests) |
| `docs/eaux-tar.md` | Ce document |

Aucun fichier existant n'est modifié : le câblage CLI + registre global est fait par le parent
à l'intégration (convention ADR-0011/0012).

## Cadre réglementaire embarqué

- **Nomenclature ICPE 2921** (décret n° 2013-1205 du 14/12/2013) : puissance thermique évacuée
  maximale **≥ 3 000 kW → enregistrement (E)** ; **< 3 000 kW → déclaration avec contrôle
  périodique (DC)** (art. L. 512-11). Arrêtés de prescriptions générales du 14/12/2013 modifiés
  (NOR DEVP1305353A pour le seuil E, modifié par l'arrêté du 17/12/2020).
- **Seuils Legionella pneumophila** (NF T90-431, UFC/L) :
  - **< 1 000 UFC/L** : conforme (objectif de la stratégie de traitement préventif) ;
  - **[1 000 ; 100 000[ UFC/L** : alerte — actions curatives (choc biocide), recherche des causes,
    re-analyse dans **48 h à 1 semaine** ; **3 analyses consécutives** dans cette plage → information
    de l'inspection des installations classées (télécopie + courriel) ;
  - **≥ 100 000 UFC/L** : critique — **arrêt immédiat de la dispersion** via la/les tours, information
    immédiate de l'inspection (mention « URGENT & IMPORTANT - TOUR AÉRORÉFRIGÉRANTE - DÉPASSEMENT DU
    SEUIL DE 100 000 UFC/L »), **information du préfet sous 24 h**, mesures compensatoires, vérification
    par organisme indépendant dans les 6 mois, redémarrage de la dispersion uniquement après un
    résultat **< 1 000 UFC/L**.
- **Fréquence d'analyse** pendant la période de fonctionnement : **mensuelle (E)** / **bimestrielle (DC)**.
  Nouvelle installation ou changement de stratégie de traitement : hebdomadaire, a minima 2 mois,
  jusqu'à 3 analyses consécutives < 1 000 UFC/L.
- **Règle des 48 h** : tout prélèvement doit être effectué au moins 48 h après une injection de biocide.
- **ARM** : analyse de risque de prolifération/dispersion des Legionella, révisée périodiquement
  (recommandation : tous les 2 ans) et à chaque modification / dérive / cas groupés ; elle met à jour
  les plans d'entretien et de surveillance.
- **Carnet de suivi** : consignation des résultats, tableau de suivi des dérives, plan d'entretien,
  fiche de stratégie de traitement (avec produits de décomposition rejetés).
- **Biocides** : type de produit **TP 11** du règlement (UE) n° 528/2012 (BPR), AMM délivrée par
  l'ANSES ; compatibilité des molécules entre elles (ex. glutaraldéhyde incompatible amines/bisulfite).

## API Python

```python
from hermes_local.espaces.eaux_tar import (
    TarError,
    classement_icpe_2921, seuils_legionella, analyse_risque_tar,
    strategie_biocide, carnet_sanitaire,
    SEUIL_CONFORME_UFC_L, SEUIL_CRITIQUE_UFC_L, SEUIL_ENREGISTREMENT_KW,
    BIOCIDES_OXYDANTS, BIOCIDES_NON_OXYDANTS, INHIBITEURS_TARTRE, INHIBITEURS_CORROSION,
    SOURCES_REGLEMENTAIRES,
)

classement_icpe_2921(3000.0)
# -> {"regime": "E", "frequence_analyse_legionella": "mensuelle", "delai_max_prelevement_j": 30.0, ...}

seuils_legionella(100000.0, espece="legionella_pneumophila", puissance_kw=5000.0)
# -> {"bande": "critique", "conforme": False, "actions": [arrêt dispersion, info inspection, préfet 24 h, ...]}

analyse_risque_tar(temperature_c=35.0, bras_morts=True, entartrage_biofilm=True, traitement_biocide=False)
# -> {"score": 12, "niveau_risque": "tres_eleve", "actions_prioritaires": [...]}

strategie_biocide(ph=8.5, cycles=5.0, debit_circulation_m3_h=500.0, delta_t=10.0)
# -> oxydant "brome" (pH alcalin), bilan eau via eaux.tour_refroidissement (appoint 6.25 m3/h),
#    conso produits kg/j = dose_circuit/cycles x appoint_m3_j / 1000, alertes (48 h, TP 11, compatibilité)

carnet_sanitaire("800,1500,900", puissance_kw=3000.0, delai_prelevement_j=10.0, dernier_choc_j=10.0)
# -> entrées analysées, tableau des dérives, échéance (30 j en E), conforme=False (dérive), actions
```

### Détail des fonctions

| Fonction | Entrées clés | Sortie |
|---|---|---|
| `classement_icpe_2921(puissance_kw)` | puissance thermique évacuée max (kW) | régime E/DC, arrêté applicable, fréquence d'analyse, norme |
| `seuils_legionella(legionelles_ufc_l, espece, puissance_kw, ...)` | concentration UFC/L | bande conforme/alerte/critique + actions réglementaires avec délais |
| `analyse_risque_tar(...)` | facteurs de risque (T °C, bras morts, biofilm, traitement, purge, appoint, voisinage, arrêts, saisonnalité) | score, niveau de risque, facteurs actifs pondérés, actions prioritaires, révision ARM |
| `strategie_biocide(ph, temperature_c, cycles, debit_circulation_m3_h, delta_t, ...)` | chimie du circuit + bilan eau | oxydant adapté au pH (fractions HOCl/HOBr), alternance non-oxydant, anti-tartre/anti-corrosion, conso kg/j, alertes |
| `carnet_sanitaire(resultats_ufc_l, puissance_kw, delai_prelevement_j, dernier_choc_j, ...)` | chronique UFC/L + délais | entrées analysées, dérives (dont consécutives), échéance de prélèvement, validité 48 h, actions en cours, conformité globale |

Le bilan eau (évaporation, purge, appoint) est celui de `eaux.tour_refroidissement`, importé sans
modification : en régime permanent, une dose injectée dans l'appoint (g/m³) donne une concentration
en circuit ≈ dose_appoint × cycles.

## Skills (enregistrement à l'intégration par le parent)

| Skill | Confiance | Rôle |
|---|---|---|
| `eaux_tar_legionelle` | 2 | Bande réglementaire d'une analyse Legionella + actions (arrêté 14/12/2013) |
| `eaux_tar_biocide` | 3 | Stratégie biocide/anti-tartre/anti-corrosion + conso kg/j (doses indicatives à valider) |
| `eaux_tar_carnet_sanitaire` | 2 | Carnet de suivi : dérives, échéances, règle des 48 h, actions en cours |

Niveaux de confiance (voir `core.fiche.NIVEAUX_CONFIANCE`) : 2 = décision préliminaire sur tables
réglementaires embarquées ; 3 = stratégie préliminaire (doses indicatives, non calées sur site).
Paramètres avec suffixes d'unités reconnus (`legionelles_ufc_l`, `puissance_kw`, `delai_prelevement_j`,
`debit_circulation_m3_h`, `conductivite_us_cm`, …) — contrat `unite_reconnue` testé.

## Tests

```bash
pytest tests/test_eaux_tar.py tests/smoke_test.py -q   # 36 tests, 100 % local
```

Couverture : tables embarquées, classement ICPE (seuils 3 000 kW), seuils Legionella (999 / 1 000 /
99 999 / 100 000 UFC/L, espèce spp), ARM (scores et niveaux), stratégie biocide (choix oxydant selon
pH, conso depuis le bilan `eaux_tour`, choc, anti-tartre), carnet sanitaire (dérives, 3 consécutives,
échéance dépassée, règle 48 h, taux de non-conformité), structure des skills + contrat d'unités.

## Limites

- Seuils et actions : ceux de l'arrêté du 14/12/2013 modifié pour la rubrique 2921 (TAR à dispersion) ;
  les installations relevant d'autres textes (arrêté préfectoral, mesures compensatoires) restent du
  ressort de l'exploitant et de l'inspection.
- Doses de biocides indicatives (TP 11 BPR) : ni prescription de dose finale, ni garantie de conformité ;
  la fiche de stratégie de traitement de l'installation et les essais sur site priment.
- L'ARM simplifiée est un score déterministe d'aide à la décision, pas l'AMR complète signée par un
  bureau d'études (qui intègre la description de l'installation, les points critiques, etc.).
- Pas de gestion de dates absolues dans le carnet (délais relatifs en jours) ; pas de dépendance lourde
  (pas de WNTR/PySWMM ici — le bilan eau TAR reste le modèle déterministe `eaux_tour`).

## Sources

- Décret n° 2013-1205 du 14/12/2013 (nomenclature ICPE, rubrique 2921)
- Arrêté du 14/12/2013 modifié (JO 24/12/2013, NOR DEVP1305353A) — prescriptions générales 2921 seuils E et D ; modifié par l'arrêté du 17/12/2020
- Norme NF T90-431 (avril 2006) — dénombrement de Legionella
- Règlement (UE) n° 528/2012 (BPR), type de produit 11, AMM ANSES
- Guide méthodologique ARM TAR (ministère chargé de l'environnement / DGS) et guides professionnels de stratégie de traitement des TAR
