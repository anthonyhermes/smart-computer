# hermes-eaux

Package métier autonome de l'**atelier traitement des eaux** de Hermes Local
(chantier C9, lot 7c1). Il ne contient **aucun code de calcul** : il ré-exporte
l'API publique de `hermes_local.espaces.eaux*` et expose une CLI dédiée
(`hermes-eaux`). Voir `docs/adr/0008-package-eaux.md` pour la décision
d'architecture.

## Périmètre

Tous les calculs sont **100 % déterministes et 100 % local** (aucun appel à un
modèle d'IA, aucune donnée transmise) :

- **Calculs de base** (`eaux.py`) : dépassements de limites de rejet, bilans de
  charges (kg/j), doses de réactifs par stœchiométrie vérifiée, comparaison
  pondérée des filières biologiques, production de boues, tours de
  refroidissement, eau de chaudière, charbon actif (Freundlich)…
- **Couche physique / dimensionnement** (`eaux_dim.py`) : décanteur Hazen, DAF,
  floculation (G.t), pertes de charge, pompage/NPSH, LSI/RSI, UF, UV, SOR, ZLD,
  MBBR, SBR, PHREEQC (si installé), filière complète…
- **Métier réglementaire** (`eaux_metier.py`) : cohérence d'analyse (bilan
  ionique, LQ), conformité de rejet, nutriments, note de calcul.
- **Parcours C19** (`eaux_parcours.py`) : analyse automatisée d'un rejet
  industriel depuis un CSV de mesures (dry-run par défaut).
- **Ingestion labo** (`eaux_ingestion.py`) : parsing d'exports CSV SANDRE,
  ingestion idempotente (empreinte SHA-256) dans la base site.
- **Exploitation STEP** (`eaux_exploitation.py`) : débitmétrie, nitrification/
  dénitrification, sulfures, jar test, réconciliation, consignes automate…
- **Phase 3** (`eaux_phase3.py`) : dynamique, colmatage, incertitude, pinch,
  ACV, fiches de calcul archivées/rejouées, balayage de paramètres.
- **Rapports** (`eaux_report.py`) : note de calcul HTML (PDF via weasyprint si
  installé) depuis une fiche_calcul JSON.
- **Modèles WaterTAP 0D** (`eaux_watertap.py`, dépendance optionnelle) : osmose
  inverse, nanofiltration, digestion anaérobie ADM1, bassins ASM1/ASM2d,
  clarificateur, échange d'ions. Nécessitent `watertap` + `pyomo` + un solveur
  IPOPT (`pip install ./eaux[watertap]`).

## Installation

```bash
pip install ./eaux            # depuis la racine du dépôt (dépend de hermes-local)
# ou, avec les modèles WaterTAP :
pip install "./eaux[watertap]"
```

Sans installation, le package fonctionne aussi depuis la racine du dépôt :
`import eaux` et `python -m eaux ...` (la racine est sur `sys.path`).

## Usage

```bash
hermes-eaux --help
hermes-eaux depassement --parametre S --mesure 2.3 --limite 0.5 --json
hermes-eaux bilan --debit 1000 --concentrations DCO=450,S=2.3 --json
hermes-eaux dose --equation "Fe + S -> FeS" --cible S --reactif Fe \
    --mesure 2.3 --limite 0.5 --debit 1000 --json
hermes-eaux comparer --poids cout_exploitation=3,qualite_rejet=5
hermes-eaux boues --debit 1000 --mes-in 300 --mes-out 20 --json
hermes-eaux dim decanteur_hazen --params debit_m3_h=50
hermes-eaux tour --debit 500 --delta-t 10 --cycles 5 --json
hermes-eaux parcours-eaux mesures.csv            # dry-run par défaut
hermes-eaux parcours-eaux mesures.csv --apply    # exécution
hermes-eaux labo parser export_labo.csv --json
hermes-eaux labo ingester export_labo.csv --site STEP-VALLEE-01
hermes-eaux rapport --fiche-fichier fiche.json --format html --sortie rapport.html
hermes-eaux osmose --debit 1.0 --salinite 35 --json   # nécessite ./eaux[watertap]

# Équivalent sans installation du script console :
python -m eaux depassement --parametre S --mesure 2.3 --limite 0.5 --json
```

En Python :

```python
import eaux

res = eaux.depassement("Sulfures", 2.3, 0.5, formule="S")
print(res["depasse"], res["ratio"])
print(eaux.bilan_charges(1000.0, {"DCO": 450.0})["total_kg_j"])
```

Toutes les sorties acceptent `--json` ; les erreurs de calcul remontent sur
stderr avec un code de retour de 1.
