# Réseaux avancés — WNTR/EPANET (AEP) & PySWMM (assainissement) (chantier C28, lot 9x)

Activation, en **import différé** (pattern `eaux_watertap.py`), des domaines futurs
`reseau_avance` (WNTR/EPANET) et `assainissement` (PySWMM) listés dans
`registry.DOMAINES_FUTURS` (voir `docs/analyse-marche-gaps.md` §3, ligne C28, P0/P1).

> ⚠️ Les skills de simulation (`eaux_epanet_modele`, `eaux_pyswmm_modele`) sont de
> **confiance 4** : modèles non calés sur site. Un avertissement explicite est émis
> dans chaque résultat — caler sur des mesures de pression/débit/niveau avant toute
> décision d'investissement ou réglementaire.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_reseau.py` | Parseur INP (stdlib) + inventaire EPANET + schéma directeur + simulation WNTR/EPANET (import différé) |
| `hermes_local/espaces/eaux_assainissement.py` | Inventaire SWMM + méthode rationnelle + volume de ruissellement + injection de pluie de projet (stdlib) + simulation PySWMM (import différé) |
| `hermes_local/espaces/eaux_reseau_skills.py` | `SKILLS_RESEAU` : `eaux_epanet_modele`, `eaux_schema_directeur` |
| `hermes_local/espaces/eaux_assainissement_skills.py` | `SKILLS_ASSAINISSEMENT` : `eaux_pyswmm_modele` |
| `tests/test_eaux_reseau.py`, `tests/test_eaux_assainissement.py` | Tests (fallback toujours exécutés, simulation réelle si WNTR/PySWMM présents via `importorskip`) |

Le câblage CLI (`cli.py`) et l'enregistrement dans le registre global
(`BUILTIN_SKILLS`, `CONFIANCE_PAR_SKILL`, `DOMAINES`, régénération de
`skills_registry.json`) sont faits **par le parent à l'intégration** — ce chantier
ne touche à aucun fichier existant.

## Installation (dépendances optionnelles)

Stdlib uniquement par défaut. Les moteurs de simulation s'installent à la demande :

```bash
pip install wntr      # réseaux AEP (WNTR embarque le moteur EPANET, aucun solveur externe requis)
pip install pyswmm    # assainissement (PySWMM embarque la bibliothèque SWMM)
```

Sans la dépendance, le skill est **indisponible avec un message clair** : le handler
lève `ReseauError("WNTR non installé — skill eaux_epanet_modele indisponible : pip install wntr ...")`
(resp. `AssainissementError` pour PySWMM). `disponibilite_wntr()` / `disponibilite_pyswmm()`
permettent de tester la présence du moteur sans lever d'erreur.

## Skills

| Skill | Description | Paramètres | Confiance |
|---|---|---|---|
| `eaux_epanet_modele` | Charge un INP EPANET avec WNTR, lance la simulation hydraulique (moteur EPANET embarqué ou WNTR), extrait pressions (mCE) / têtes (m) min-max par nœud, débits (m³/s) et vitesses (m/s) max par tronçon, demande max (m³/h) | `chemin_fichier` (str), `duree_h` (float, défaut 24), `pas_h` (float, défaut 1) | 4 |
| `eaux_pyswmm_modele` | Charge un INP SWMM avec PySWMM, injecte au besoin une averse rectangulaire de projet (`pluie_mm_h` sur `duree_h`), lance la simulation : volumes rejetés aux exutoires (m³), ruissellement total (m³), **débordements** aux nœuds (m³), débits max des conduits (m³/s) | `chemin_fichier` (str), `pluie_mm_h` (float, défaut 0 = pluie de l'INP), `duree_h` (float, défaut 6) | 4 |
| `eaux_schema_directeur` | Schéma directeur synthétique depuis un INP (AEP ou SWMM, détecté automatiquement) : inventaire, indicateurs clés et actions recommandées. **Stdlib, toujours disponible** | `chemin_fichier` (str) | 3 |

Tous les handlers renvoient des dicts JSON-sérialisables avec `unites` et `sources`.

## API Python

```python
from hermes_local.espaces.eaux_reseau import (
    lire_sections_inp, inventaire_epanet, schema_directeur,
    simuler_hydraulique, disponibilite_wntr,
)
from hermes_local.espaces.eaux_assainissement import (
    inventaire_swmm, debit_pointe_rational, volume_ruissellement,
    injetter_pluie, simuler_pyswmm, disponibilite_pyswmm,
)

# --- toujours disponible (stdlib) ---
sections = lire_sections_inp("reseau.inp")          # {"JUNCTIONS": [[...], ...], ...}
inv = inventaire_epanet("reseau.inp")               # effectifs, longueur, DN, demande (m³/j)
sd = schema_directeur("reseau.inp")                 # type AEP/SWMM + indicateurs + actions
q = debit_pointe_rational(surface_ha=2.0, coefficient_ruissellement=0.5, intensite_mm_h=50.0)
# -> {"debit_pointe_l_s": 138.89, "debit_pointe_m3_h": 0.5, ...}   (Q = C·i·A/0,36)
v = volume_ruissellement(surface_ha=2.0, coefficient_ruissellement=0.5, pluie_mm=30.0)
# -> {"volume_ruissellement_m3": 300.0, ...}                          (V = C·P·A·10)
inj = injetter_pluie("reseau_swmm.inp", pluie_mm_h=10.0, duree_h=2.0)  # INP dérivé + RG_HERMES/TS_HERMES

# --- moteurs, import différé ---
simuler_hydraulique("reseau.inp", duree_h=24.0, pas_h=1.0, moteur="epanet")  # WNTR requis
simuler_pyswmm("reseau_swmm.inp", pluie_mm_h=10.0, duree_h=2.0)               # PySWMM requis
```

## Détails de calcul & unités

- **Conversion d'unités** : l'unité de débit du fichier INP (`[OPTIONS] UNITS` EPANET,
  `FLOW_UNITS` SWMM) est lue dans le fichier ; les résultats du moteur EPANET (unités
  du INP) sont convertis en SI via les tables embarquées `FACTEURS_DEBIT_M3_S`,
  `FACTEURS_VOLUME_M3`, `PIED_EN_M`, `POUCE_EN_MM`, `ACRE_EN_HA`. Le moteur WNTR
  natif (`moteur="wntr"`) produit déjà du SI. Toutes les sorties déclarent leurs
  `unites` (mCE, m, m³/s, m/s, m³, ha...).
- **Pressions** : `pression_m = tête_m − cote_m` (mCE), calculée explicitement pour
  rester indépendante de la convention d'unités du moteur.
- **Pluie de projet injectée** (`injetter_pluie`) : averse **rectangulaire**
  (intensité constante `pluie_mm_h` pendant `duree_h`), pluviomètre `RG_HERMES`
  rattaché à tous les sous-bassins d'un INP dérivé temporaire — pas de modification
  du fichier source.
- **Méthode rationnelle** : `Q(L/s) = C · i(mm/h) · A(ha) / 0,36` (valide petits
  bassins < ~200 ha) ; volume de ruissellement `V(m³) = C · P(mm) · A(ha) · 10`.

## Tests

```bash
python -m pytest tests/test_eaux_reseau.py tests/test_eaux_assainissement.py -q
```

- Fallback (toujours exécutés, WNTR/PySWMM absents du venv) : parseur INP, inventaires,
  schéma directeur (AEP + SWMM), méthode rationnelle, volume de ruissellement, injection
  de pluie, structure des skills (noms, `write=False`, confiance 3–4, paramètres à
  suffixe d'unité reconnu), erreurs explicites « WNTR/PySWMM non installé — skill
  indisponible ».
- Simulation réelle : `pytest.importorskip("wntr")` / `pytest.importorskip("pyswmm")`
  (exécutée uniquement si le moteur est installé, ex. job CI dédié).

## Limites

- Confiance 4 pour les deux simulations (non calé sur site) ; confiance 3 pour le
  schéma directeur et l'hydraulique urbaine stdlib.
- La pluie injectée est rectangulaire (pas d'hyétogramme Chicago / alternating block).
- WNTR/PySWMM non installés par défaut : zéro dépendance lourde hors extras.
- L'extraction PySWMM des statistiques (débordements, rejets) est défensive
  (`statistics` ou attributs directs selon la version de PySWMM).
- Le dimensionnement réglementaire définitif (NF EN 752, arrêtés locaux) reste du
  ressort du bureau d'études ; ces skills produisent des fiches traçables.
