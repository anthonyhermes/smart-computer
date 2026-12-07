# Réactifs & stocks des eaux (chantier C32, lot 9x)

Gestion des **réactifs de traitement des eaux et de leurs stocks** : prévision de
consommation depuis les bilans amont, seuils de réapprovisionnement et stock mini,
coût des réactifs en **EUR/m³** et **EUR/kg de polluant éliminé**, et référentiel
**FDS** embarqué (FeCl₃, NaOCl, chaux hydratée, polymères, charbon actif en poudre).

100 % local, **stdlib uniquement**, déterministe — aucun appel LLM dans les calculs
métier. Python 3.12+. Chaînage amont : les doses (mg/L) viennent des skills
`eaux_dose` / `eaux_coagulation` / jar-test, les charges (kg/j) de `eaux_bilan`.

> ⚠️ **Données indicatives** : prix d'achat (marchés publics 2024) et FDS embarquées
> à valider systématiquement avec les **fournisseurs** et les **FDS officielles**
> (règlement (CE) n° 1272/2008 « CLP »). Ce module fait des bilans et des règles de
> gestion, pas le dimensionnement du procédé.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_reactifs.py` | Référentiel produits embarqué + 4 fonctions déterministes |
| `hermes_local/espaces/eaux_reactifs_skills.py` | `SKILLS_REACTIFS` (4 skills, enregistrés à l'intégration) |
| `tests/test_eaux_reactifs.py` | Tests déterministes |
| `docs/eaux-reactifs.md` | Ce document |

Le câblage CLI + registre global (`cli.py`, `skills_registry.json`) est fait par le
parent à l'intégration — ce lot ne touche à aucun fichier existant.

## API Python

```python
from hermes_local.espaces.eaux_reactifs import (
    liste_reactifs, reactif_info, fiche_fds, parse_paires,
    prevision_conso, seuil_reappro, cout_reactifs,
)

# 1. Prévision de conso depuis les bilans (débit m3/j x doses mg/L)
prevision_conso(1000.0, {"FeCl3": 30.0, "NaOCl": 5.0}, horizon_j=30.0,
                stock_actuel_kg={"FeCl3": 450.0})
# -> par réactif : conso_produit_kg_j, conso_matiere_active_kg_j (x teneur %),
#    conso sur l'horizon, autonomie_j, rupture_avant_horizon, stock_projete_kg

# 2. Seuils de réappro et stock mini (règle de gestion déterministe)
seuil_reappro({"FeCl3": 30.0, "NaOCl": 5.0}, delai_livraison_j=7.0, securite_j=7.0,
              couverture_j=90.0, stock_actuel_kg={"FeCl3": 200.0, "NaOCl": 10.0})
# -> stock_mini_kg = conso x sécurité ; seuil_reappro_kg = conso x (délai + sécurité)
#    commande_a_declencher, qte_conseillee_kg arrondie au conditionnement,
#    achat_groupe_suggere si >= 2 réactifs sous le seuil

# 3. Coût des réactifs : EUR/j, EUR/m3, EUR/kg polluant éliminé
cout_reactifs(1000.0, {"FeCl3": 30.0, "NaOCl": 5.0}, polluant="DCO",
              c_in_mg_l=450.0, c_out_mg_l=50.0, prix_eur_kg=None)  # prix surchargeables
# -> cout_total_eur_j, cout_eur_m3, cout_eur_kg_polluant_elimine,
#    détail par réactif (conso, prix, part %)

# 4. Référentiel FDS embarqué
fiche_fds("javel")     # un produit (alias acceptés) ; fiche_fds("") -> tout le référentiel
liste_reactifs()       # liste des produits (prix indicatifs, conditionnements)
reactif_info("FeCl3")  # fiche produit complète (stockage, conditionnements, FDS)
```

Alias acceptés : `chlorure ferrique`/`ferrique` → `FeCl3`, `javel`/`hypochlorite de
sodium` → `NaOCl`, `chaux`/`Ca(OH)2` → `Ca(OH)2`, `floculant`/`PAM` → `Polymere`,
`charbon actif`/`CAP` → `CAP`.

## Skills (enregistrement par le parent)

| Skill | Confiance | Rôle |
|---|---|---|
| `eaux_stock_prevision` | 2 | Prévision de conso (kg/j, kg/horizon) depuis débit + doses `doses_mg_l="FeCl3=30,NaOCl=5"`, autonomie du stock |
| `eaux_seuil_reappro` | 2 | Seuils de réappro / stock mini depuis `consos_kg_j`, délai fournisseur, sécurité, quantité à commander, achat groupé |
| `eaux_cout_reactifs` | 2 | Coût EUR/j, EUR/m³, EUR/kg polluant éliminé, détail par réactif |
| `eaux_fds` | 1 | FDS embarquée d'un produit (CAS, pictogrammes, H/P, EPI, stockage, incompatibilités) ; `produit=""` = tout le référentiel |

Tous `write=False`, handlers renvoient des dicts JSON-sérialisables avec unités
(suffixes `_kg_j`, `_m3_j`, `_eur_j`, `_eur_m3`, ...) et sources explicites.

## Référentiel produits embarqué

| Code | Produit | Forme | Teneur | Prix indicatif | Fonction |
|---|---|---|---|---|---|
| `FeCl3` | Chlorure ferrique | liquide ~40 % | 40 % m/m | 0,30 EUR/kg | coagulant |
| `NaOCl` | Hypochlorite de sodium (javel) | liquide | ~13 % chlore actif | 0,20 EUR/kg | désinfection / oxydation |
| `Ca(OH)2` | Chaux hydratée | poudre | ~92 % | 0,20 EUR/kg | neutralisation / alcalinisation |
| `Polymere` | Polyacrylamide (floculant) | poudre/émulsion | 100 % | 3,00 EUR/kg | floculation |
| `CAP` | Charbon actif en poudre | poudre | 100 % | 2,00 EUR/kg | adsorption micropolluants |

Chaque entrée embarque aussi : masse molaire (g/mol), densité (kg/L, liquides),
conditionnements (kg), consignes de stockage, et la FDS type CLP (CAS, pictogrammes
GHS, mentions H, conseils P, EPI, incompatibilités — ex. NaOCl **jamais avec un
acide**, EUH031 dégagement de Cl₂).

## Exemples de résultats

```python
prevision_conso(1000.0, {"FeCl3": 30.0}, horizon_j=30.0, stock_actuel_kg={"FeCl3": 450.0})
# FeCl3: conso_produit_kg_j=30.0, conso_matiere_active_kg_j=12.0,
#        conso_produit_kg_horizon=900.0, autonomie_j=15.0, rupture_avant_horizon=True

cout_reactifs(1000.0, {"FeCl3": 30.0, "NaOCl": 5.0}, polluant="DCO", c_in_mg_l=450.0, c_out_mg_l=50.0)
# cout_total_eur_j=10.0, cout_eur_m3=0.01 EUR/m3,
# cout_eur_kg_polluant_elimine=0.025 EUR/kg DCO (charge éliminée = 400 kg/j)
```

## Limites

- Les **doses (mg/L)** sont des données amont (jar-test, `eaux_dose`) : le module
  fait le bilan massique exact à partir de ces doses, il ne les prédit pas.
- Les **prix** sont indicatifs (marchés publics 2024) et surchargeables par paramètre.
- Les **FDS** sont des fiches type CLP indicatives : la FDS officielle du fournisseur
  fait foi (vérifier pictogrammes, H/P, EPI, stockage sur site).
- Les **seuils** sont une règle de gestion standard (délai + sécurité) ; les caler sur
  le contrat fournisseur (délai réel, pénalités de rupture) et le conditionnement.
- Niveaux de confiance 1–3 uniquement (pas de niveau 4 « non calé sur site »).
