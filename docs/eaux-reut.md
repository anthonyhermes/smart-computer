# REUT — réutilisation des eaux usées traitées & bilan de reuse (chantier C39, lot 9x)

Module `eaux_reut` : **classes de qualité par usage** (arrêté REUT), **barrières
sanitaires** et **bilan de reuse d'eau industrielle** (complète `eaux_pinch` de
`eaux_phase3.py` par une cascade *par classe de qualité*, le pinch faisant la
cascade *par concentration*).

100 % déterministe, 100 % local, **stdlib uniquement** (aucune dépendance lourde,
aucun import différé nécessaire ici). Python 3.12+. Docstrings en français,
handlers renvoient des dicts JSON-sérialisables avec unités et sources.

> ⚠️ **Cadre réglementaire en évolution** : les tables embarquées sont indicatives
> (règlement (UE) 2020/741, décret n° 2023-835 du 29/08/2023 codifié C. env.
> R. 211-123 à R. 211-137, arrêtés du 14/12/2023 (espaces verts) et du 18/12/2023
> (irrigation), décret n° 2024-769 du 08/07/2024 + arrêté du 08/07/2024 pour les
> usages industriels/IAA). **Valider avec les textes en vigueur et l'arrêté
> préfectoral du projet** — le plan de gestion des risques (PGDR) fait foi.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_reut.py` | Tables embarquées + 3 fonctions déterministes |
| `hermes_local/espaces/eaux_reut_skills.py` | `SKILLS_REUT` (3 skills, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_reut.py` | Tests déterministes |
| `docs/eaux-reut.md` | Ce document |

Le câblage CLI + registre global (`cli.py`, `skills.py`, `skills_registry.json`)
est fait **par le parent à l'intégration** — ce lot ne touche à aucun fichier
existant.

## Skills (confiance 2–3)

| Skill | Confiance | Rôle |
|---|---|---|
| `eaux_reut_classe_qualite` | 2 | Classe atteinte (A > B > C > D, « H » = hors classe) selon les seuils embarqués + usages compatibles |
| `eaux_reut_bilan` | 3 | Bilan de reuse : sources (débit + classe) vs demandes par usage → eau neuve, rejets, taux de reuse ; cascade `eaux_pinch` en complément si `limite_reuse_mg_l > 0` |
| `eaux_reut_barrieres` | 2 | Barrières sanitaires d'un usage : conformité, barrières physiques/exploitation, traitements complémentaires si classe insuffisante |

## API Python

```python
from hermes_local.espaces.eaux_reut import (
    classe_qualite, bilan_reuse, barrieres,
    SEUILS_CLASSE, USAGES, CLASSE_ORDRE, SOURCES_TABLES, EauxReutError,
)

# Classe atteinte par une eau de STEP (E. coli 500 UFC/100 mL -> classe C)
classe_qualite(ecoli_ufc_100ml=500.0, dbo5_mg_l=20.0, mes_mg_l=15.0)
# -> {"classe_atteinte": "C", "conforme_reut": True, "usages_compatibles": [...], ...}

# Avec un usage : autorisation ou non
classe_qualite(ecoli_ufc_100ml=50.0, usage="irrigation_cultures_crues")
# -> classe B atteinte < A requise -> {"usage_autorise": False, ...}

# Bilan de reuse industriel (JSON en entrée, m3/j)
bilan_reuse(
    demandes_json='[{"usage": "irrigation_cultures_crues", "debit_m3_j": 30},'
                  ' {"usage": "lavage_voirie", "debit_m3_j": 60}]',
    sources_json='[{"nom": "STEP", "debit_m3_j": 100, "classe": "B", "dco_mg_l": 20},'
                 ' {"nom": "process", "debit_m3_j": 50, "classe": "A", "dco_mg_l": 5}]',
    limite_reuse_mg_l=30.0,   # active la cascade pinch (eaux_phase3) en complément
)
# -> {"taux_reuse_pct": 100.0, "eau_neuve_m3_j": 0.0, "rejet_m3_j": 60.0,
#     "detail_demandes": [...], "cascade_pinch": {...}, ...}

# Barrières sanitaires d'un usage
barrieres("refroidissement_tar", classe="B")
# -> classe C requise, conforme=False, traitements complémentaires (filtration, UV, chlore)
#    + barrières physiques (signalétique, disconnection AEP, distances, aérosols)
#    + exigences d'exploitation (analyses, arrêt si dépassement, carnet, PGDR)
```

## Tables embarquées (source + révision dans `SOURCES_TABLES`)

- **Classes A–D** (`SEUILS_CLASSE`) : E. coli (UFC/100 mL : 10 / 100 / 1 000 / 10 000),
  DBO5 (10 / 25 mg/L), MES (10 / 35 mg/L), turbidité (≤ 5 NTU, classe A seule),
  phages ARN F et spores de *C. perfringens* (10 → 10 000 UFP/100 mL), Legionella
  (< 1 000 UFC/L si risque d'aérosols) et nématodes intestinaux (≤ 1 œuf/L si
  pâturage/fourrage frais) — paramètres conditionnels.
- **Usages** (`USAGES`) : 12 usages (irrigation cultures crues/cuites, fourrage,
  ensilage, cultures industrielles, sylviculture, espaces verts publics/fermés,
  lavage voirie, refroidissement TAR, lavage équipements, process IAA contact)
  avec classe minimale requise et drapeau aérosols.
- **Barrières** : traitement (filtration, UV, chlore, quaternaire), physiques
  (signalétique « eau non potable », disconnection du réseau AEP, réseau identifié,
  distances de sécurité, aérosols), exploitation (analyses de routine, arrêt si
  dépassement, carnet sanitaire, PGDR, personnel formé).

## Stratégie du bilan de reuse

1. demandes triées par **classe requise décroissante** ;
2. chaque demande prélève d'abord sur la source de **plus basse classe suffisante**
   (préserve les hautes classes pour les usages exigeants) ;
3. le reste non couvert = **eau neuve**, le reste des sources = **rejet** ;
4. si `limite_reuse_mg_l > 0` et `dco_mg_l` fourni sur toutes les sources :
   `eaux_phase3.pinch` (import local) calcule la **cascade par concentration** en
   complément, embarquée sous `cascade_pinch` — le bilan par classe fait foi.

## Tests

```bash
cd /tmp/sc-c39 && BASE_DIR=/tmp/hb-c39 HERMES_BASE_DIR=/tmp/hb-c39 CACHE_DIR=/tmp/hc-c39 \
  .venv/Scripts/python.exe -m pytest tests/test_eaux_reut.py tests/smoke_test.py -q
```

Couverture : tables (classes A–D, croissance des seuils, turbidité A seule),
classe atteinte (A, C, H, turbidité, paramètres conditionnels Legionella/nématodes,
usage autorisé ou non), bilan (cascade par classe, eau neuve, classe_min explicite,
cascade pinch, erreurs JSON/débits/classes), barrières (conforme/non conforme,
aérosols), skills (structure, confiance 2–3, handlers JSON-sérialisables,
import du module sans dépendance lourde).

## Limites

- Seuils indicatifs, cadre en évolution (décret n° 2024-769 + arrêté du 08/07/2024
  pour les usages industriels/IAA non encore intégré en détail) : **pas une
  validation réglementaire** — l'arrêté préfectoral et le PGDR du projet font foi.
- Bilan de cascade en régime permanent (niveau 3, non calé sur site) : ne modélise
  ni les stockages tampon ni les pertes en réseau.
- `eaux_pinch` reste la brique « cascade par concentration » ; les deux bilans sont
  complémentaires et exposés côte à côte dans `eaux_reut_bilan`.
