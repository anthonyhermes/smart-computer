# Autosurveillance réglementaire STEP & télédéclaration SANDRE/DERU (chantier C27, lot 9x)

Module `eaux_reglementaire` : produire localement, de façon **100 % déterministe** (stdlib
uniquement, aucun appel LLM dans les calculs), les livrables de l'autosurveillance d'une
station d'épuration (STEP) : **bilan 24 h**, **RSDE**, **calendrier d'autosurveillance**,
**rapport annuel du délégataire (RAD)** et **conformité DERU** (directive 91/271/CEE reprise
par la directive (UE) 2024/3019). Python 3.12+.

> ⚠️ **Toutes les tables réglementaires embarquées sont indicatives** (fréquences, seuils
> GEREP/NQE, échéances DERU 2, codes Sandre). L'**arrêté préfectoral du site** et le
> **référentiel Sandre** (www.sandre.eaufrance.fr) prévalent. Les skills produisent des
> fiches traçables (unités + sources), **pas des validations réglementaires** ; la
> télédéclaration SANDRE/OSUR reste à effectuer via le portail officiel.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_reglementaire.py` | 5 fonctions déterministes + tables embarquées sourcées |
| `hermes_local/espaces/eaux_reglementaire_skills.py` | `SKILLS_REGLEMENTAIRE` (5 skills, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_reglementaire.py` | Tests déterministes + fixtures SANDRE factices (CSV écrits en `tmp_path`) |
| `docs/eaux-reglementaire.md` | Ce document |

## Réutilisation des briques amont (import, sans modification)

- `eaux_ingestion.parser_export_labo` (skill `eaux_ingerer_labo`) : parsing des exports labo
  CSV/TSV Sandre, valeurs censurées « < LQ », code remarque Sandre 10, conversions d'espèces.
  Le bilan 24 h délègue à ce parser quand le CSV ne comporte pas de colonne `heure`.
- `eaux_metier.conformite_rejet` (skill `eaux_conforme`) : évaluation concentrations vs limites
  + rendements + flux, réutilisée par `bilan_24h`, `rapport_annuel` et `conformite_deru`.

## Skills (niveaux de confiance 1–2)

| Skill | Confiance | Rôle |
|---|---|---|
| `eaux_bilan_24h` | 1 | Bilan 24 h (arrêté 21/07/2015 modifié) : mesures horaires JSON ou CSV Sandre → volume, débit moyen, concentrations moyennes **pondérées au débit**, flux kg/j, conformité (via `eaux_conforme`) |
| `eaux_rsde` | 2 | RSDE (arrêté 31/01/2008 révisé + note technique 12/08/2016) : substances quantifiées / `< LQ`, flux g/j et kg/an, seuils GEREP, 5 × NQE-CMA, liste des substances retenues en surveillance pérenne |
| `eaux_calendrier_autosurveillance` | 2 | Fréquences selon la charge brute (kg DBO5/j) : classe C1–C5, bilan 24 h vs mesure ponctuelle, débit continu, RSDE si ≥ 10 000 EH, dates suggérées par année |
| `eaux_rapport_annuel` | 2 | RAD délégataire assemblé localement : bilans réalisés vs requis, taux de conformité, rendements/flux annuels, RSDE, boues, incidents, travaux |
| `eaux_conformite_deru` | 1 | Conformité annexe I DERU (concentration **ou** rendement, via `eaux_conforme`), nutriments en zone sensible, obligations DERU 2 (quaternaire art. 8, neutralité énergétique art. 11) |

## API Python

```python
import json
from hermes_local.espaces.eaux_reglementaire import (
    bilan_24h, rsde, calendrier_autosurveillance, rapport_annuel, conformite_deru,
    parser_mesures_csv,
    CLASSES_CAPACITE, SUBSTANCES_RSDE, SUBSTANCES_QUATERNAIRE_DERU2,
    LIMITES_DERU_ANNEXE_I, DERU2_OBLIGATIONS, SOURCES, ReglementaireError,
)

# 1. Bilan 24 h depuis des télémesures horaires (JSON)
mesures = json.dumps([{"heure": h, "debit_m3_h": 80.0, "dco_mg_l": 30.0 + h} for h in range(24)])
r = bilan_24h(valeurs=mesures, debut="2026-03-15", id_site="STEP-VALLEE-01",
              limite_dco_mg_l=90.0, dco_in_mg_l=450.0)
# -> volume_m3=1920, debit_moyen_m3_j=1920, dco moyen pondéré=41.5 mg/L, flux=79.68 kg/j,
#    conformite (déléguée à eaux_conforme) avec rendements et dépassements

# ou depuis un CSV horaire Sandre (colonnes Date;Heure;Point;Code parametre;Resultat;Unite)
r = bilan_24h(chemin_fichier="telemesures_24h.csv", id_site="STEP-VALLEE-01")
# sans colonne heure, le CSV est traité comme un export labo (parser d'eaux_ingerer_labo)

# 2. RSDE : campagne de recherche de substances dangereuses (µg/L)
r = rsde(valeurs=json.dumps([
    {"code_sandre": "1387", "valeur": 0.05, "unite": "µg/L", "lq": 0.01},   # Hg quantifié
    {"code_sandre": "1490", "valeur": "< 0.1", "unite": "µg/L"},            # Diuron < LQ
]), debit_m3_j=4200.0)
# -> par substance : quantifiee, flux_g_j, flux_kg_an, depasse_seuil_declaration,
#    diagnostic_complementaire_5x_nqe ; substances_retenues_surveillance_perenne

# 3. Calendrier d'autosurveillance (charge brute en kg DBO5/j)
c = calendrier_autosurveillance(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0,
                                valeurs='{"annee": 2026}')
# -> classe C4 (50 000 EH), bilan_24h, 12 bilans/an (dco), dates suggérées, RSDE applicable

# 4. Rapport annuel du délégataire
rad = rapport_annuel(valeurs=json.dumps({
    "annee": 2026, "nom_exploitant": "...", "charge_dbo5_kg_j": 3000.0,
    "volume_traite_m3": 1500000,
    "bilans": [{"date": "2026-01-15", "debit_m3_j": 4200, "dco_in_mg_l": 450, "dco_out_mg_l": 30,
                "dbo5_in_mg_l": 200, "dbo5_out_mg_l": 5, "mes_in_mg_l": 300, "mes_out_mg_l": 8}],
    "limites": {"dco": 90, "dbo5": 25, "mes": 30}, "rendement_min_pct": 80,
    "boues_t_ms": 120, "incidents": [], "travaux": []}))
# -> sections autosurveillance/conformité/rendements/rejets/RSDE/boues + indicateurs

# 5. Conformité DERU (annexe I + obligations DERU 2)
d = conformite_deru(charge_dbo5_kg_j=3000.0, debit_m3_j=4200.0, valeurs=json.dumps({
    "annee": 2026, "dco_in_mg_l": 450, "dco_out_mg_l": 30,
    "dbo5_in_mg_l": 200, "dbo5_out_mg_l": 5, "mes_in_mg_l": 300, "mes_out_mg_l": 8,
    "zone_sensible": True, "ntot_out_mg_l": 12, "ptot_out_mg_l": 1.5,
    "substances_quaternaire": [{"nom": "carbamazépine", "entree_ug_l": 1.2, "sortie_ug_l": 0.1}],
    "energie_renouvelable_produite_pct": 30}))
# -> annexe_I_secondaire (via eaux_conforme), nutriments zone sensible, quaternaire art. 8
#    (rendement moyen >= 80 % sur >= 6 des 12 substances indicatrices), neutralité art. 11
```

Tous les résultats sont des dicts JSON-sérialisables avec clés `unites` et `sources`.

## Tables embarquées (sourcées, indicatives)

- `SOURCES` : arrêté du 21/07/2015 modifié (JORFTEXT000031052756, chapitre III + annexe II),
  arrêté du 31/01/2008 révisé + note technique RSDE du 12/08/2016, directive (UE) 2024/3019
  (JOUE L 2024/3019 du 12/12/2024).
- `CLASSES_CAPACITE` : classes C1–C5 selon la charge brute (kg DBO5/j) → type de prélèvement
  (bilan 24 h au-delà de 600 kg/j ≈ 10 000 EH), débit continu, fréquences/an indicatives.
- `SUBSTANCES_RSDE` : 17 substances (métaux, pesticides, HAP, PCB, alkylphénols, phtalates)
  avec seuil de déclaration GEREP (kg/an) et NQE-CMA (µg/L) indicatifs.
- `LIMITES_DERU_ANNEXE_I` : DCO 125 mg/L / 70 %, DBO5 25 mg/L / 70 %, MES 35 mg/L / 90 %
  (60 mg/L / 70 % en dessous de 10 000 EH) — conforme si concentration ≤ limite **ou**
  rendement ≥ minimum.
- `LIMITES_NUTRIENTS_ZONE_SENSIBLE` : Ntot 15/10 mg/L, Ptot 2/1 mg/L selon taille.
- `SUBSTANCES_QUATERNAIRE_DERU2` : les 12 substances indicatrices (2 catégories) de l'annexe I,
  partie B, tableau 3 de la directive 2024/3019.
- `DERU2_OBLIGATIONS` : quaternaire (≥ 150 000 EH, échéances 2033/2036/2039/2045 ; extension
  ≥ 10 000 EH en zones sensibles), rendement ≥ 80 % sur ≥ 6 substances, neutralité énergétique
  ≥ 10 000 EH d'ici le 31/12/2045, transposition nationale au plus tard le 31/07/2027.

## Conventions de calcul

- **Bilan 24 h** : volume = Σ débits horaires (m3/h × 1 h) ; si heures manquantes, volume
  extrapolé (× 24/n) avec warning ; concentration moyenne **pondérée au débit**
  (Σ Q·C / Σ Q) ; flux (kg/j) = volume (m3) × C (mg/L) / 1000. Mesure ponctuelle (export labo
  sans heure) : volume estimé = débit (m3/h) × 24 h.
- **Valeurs censurées « < LQ »** : convention LQ/2 (cohérente avec `eaux_coherence_analyse`),
  code remarque Sandre 10 accepté, préfixe cellule « < x » accepté.
- **RSDE** : flux (g/j) = débit (m3/j) × 1000 L × C (µg/L) / 1e6 ; flux annuel = × 365 / 1000
  (kg/an) ; substance « retrouvée » si quantifiée (≥ LQ) ; diagnostic complémentaire si
  C > 5 × NQE-CMA ou flux annuel > seuil GEREP.
- **1 EH = 60 g DBO5/j** pour l'estimation de capacité.

## Limites

- Fréquences, seuils et échéances embarqués **indicatifs** : l'arrêté préfectoral du site,
  la transposition nationale de la DERU 2 et le référentiel Sandre prévalent (warning
  systématique dans les résultats).
- Pas de télédéclaration effective (pas d'appel réseau) : le module prépare les données et
  les fiches ; l'envoi SANDRE/OSUR se fait via le portail officiel.
- Pas de gestion des situations inhabituelles (art. 2 de l'arrêté 21/07/2015) : le calcul
  suppose un régime normal.
