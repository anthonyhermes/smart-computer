# Eau ultrapure & EDI (chantier C43, lot 9d)

Domaine `eaux_ultrapure` : électrodéionisation (EDI) et chaînes d'eau ultrapure (UPW)
pour **semi-conducteurs** (SEMI F63), **pharma** (USP <645> / EP 2.2.20, PW/WFI) et
**power** (ASTM D1193 type I). Pur Python **stdlib**, 100 % local et déterministe —
aucun appel LLM dans les calculs métier. Python 3.12+.

> ⚠️ **Pré-dimensionnement (niveaux 3-4, non calé sur site)** : les rendements de rejet
> et corrélations sont des hypothèses usuelles. Valider avec les **fiches fournisseurs**
> (Ovivo, Veolia, Suez…) et les normes applicables (ASTM D1193, ISO 3696, USP <645>,
> SEMI F63) avant toute décision de chantier.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/eaux_ultrapure.py` | Calculs déterministes (résistivité, EDI 0D, UV, chaîne UPW) |
| `hermes_local/espaces/eaux_ultrapure_skills.py` | `SKILLS_ULTRAPURE` (3 skills, enregistrés à l'intégration par le parent) |
| `tests/test_eaux_ultrapure.py` | Tests déterministes |
| `docs/eaux-ultrapure.md` | Ce document |

Le câblage CLI / registre global (`cli.py`, `skills_registry.json`) est fait par le
parent — ce chantier ne touche à aucun fichier existant.

## Skills (confiance 3-4, `write=False`)

| Skill | Description | Confiance |
|---|---|---|
| `eaux_resistivite` | Conversion ρ (MΩ·cm) ↔ κ (µS/cm), correction à T de référence (α ≈ 2 %/°C), conformité vs spec | 3 |
| `eaux_edi` | EDI 0D : courant limite, TDS sortie, rendement, concentrât, kW, kWh/m³ | 3 |
| `eaux_chaine_ultrapure` | Bilan RO → EDI → UV 185 nm → lit mixte : qualité étage par étage, conformité, rejets, énergie | 4 |

Specs embarquées (`SPECS_ULTRAPURE`, valeurs indicatives à 25 °C) : `semi_f63`
(ρ ≥ 18,2 MΩ·cm, TOC < 1 µg/L, SiO2 < 0,5 µg/L), `astm_type1` (κ ≤ 0,056 µS/cm),
`astm_type2` (κ ≤ 1 µS/cm), `iso_grade1` (κ ≤ 0,1 µS/cm), `usp_pw` (κ ≤ 1,3 µS/cm,
TOC < 500 µg/L, endotoxines < 0,25 EU/mL). Alias : `upw`, `f63`, `pharma`, `pw`…

## API Python

```python
from hermes_local.espaces.eaux_ultrapure import (
    resistivite_theorique_eau_pure, conversion_resistivite, resistivite,
    conformite_ultrapure, edi, uv_oxydation_toc, chaine_ultrapure,
    SPECS_ULTRAPURE,
)

# Limite théorique de l'eau pure : ~18,24 MΩ·cm à 25 °C (Kw, λ(H+)/λ(OH-))
resistivite_theorique_eau_pure(25.0)
# -> {"conductivite_us_cm": 0.0548, "resistivite_mohm_cm": 18.2482, ...}

# Conversion + correction de température + conformité vs SEMI F63
resistivite(conductivite_us_cm=0.05, temperature_mesure_c=20.0)
# -> conductivite_reference_us_cm = 0.05/0.9, conforme = False (18,0 < 18,2)

# EDI 0D : 100 m3/h à 10 mg/L, 2 A/m2, 200 m2 de membranes
edi()
# -> courant_limite ~1,24 A/m2, régime "sur-limite" (dissociation de l'eau),
#    tds_sortie ~1,28 mg/L, 90 m3/h de diluat, 60 kW, 0,67 kWh/m3

# Bilan de chaîne ultrapure complète (RO 2 passes -> EDI -> UV 185 nm -> lit mixte)
chaine_ultrapure(debit_m3_h=100.0, tds_alim_mg_l=300.0, toc_alim_ug_l=500.0,
                 sio2_alim_ug_l=500.0, spec="semi_f63")
# -> resistivite finale ~18,25 MΩ·cm, conforme SEMI F63, bilan débits fermé,
#    ~9 kWh/m3 produit
```

### Réutilisation des modèles WaterTAP existants (import différé)

`chaine_ultrapure(..., avec_watertap=True)` réutilise les skills existants
**`eaux_osmose`** et **`eaux_echange_ions`** (WaterTAP 0D, non modifiés) pour affiner
les étages RO et lit mixte. Sans WaterTAP/IPOPT installé, le bilan déterministe
ci-dessus reste produit, avec une note explicite (`watertap.disponible = False`).

## Modèles (résumé)

- **Résistivité** : conversion exacte ρ [MΩ·cm] = 1/κ [µS/cm] ; correction thermique
  κ(Tref) = κ(T)/[1 + α·(T − Tref)] (α ≈ 0,02 /°C) ; limite théorique ancrée à
  18,24 MΩ·cm à 25 °C (Kw = 10⁻¹⁴, λ(H+) = 349,8, λ(OH−) = 198,3 S·cm²/mol), dépendance
  en température via Kw(T) (κ ∝ √Kw).
- **EDI 0D** : courant limite i_lim = F·(D/δ)·C (couche limite de Nernst, D ≈ 1,5e-9 m²/s,
  δ hypothèse 20 µm) ; sels retirés = I/(F·z), η = min(I/(F·Q·C), η_max) ;
  P = U·I avec U = tension_cellule × nombre de cellules ; au-delà de i_lim,
  dissociation de l'eau (régénération in situ H+/OH−, favorable au retrait
  silice/bore, risque de précipitation côté concentrât).
- **UV 185 nm** : cinétique 1er ordre C = C0·exp(−k·D), k ≈ 0,03 cm²/mJ (hypothèse).
- **Chaîne** : κ finale = κ(eau pure 25 °C) + λ(NaCl éq. 126,4 S·cm²/mol) × sels résiduels.

## Tests

```bash
python -m pytest tests/test_eaux_ultrapure.py tests/smoke_test.py -q
```

## Limites

- Niveaux 3-4 : pré-dimensionnement non calé sur site (pas de courbe I-V réelle du stack,
  pas de modèle de concentration polaire, rendements de rejet forfaitaires).
- La résistivité mesurée dépend fortement du **CO2 dissous** (dégazage / résine anion
  forte en aval) et de la température de mesure — d'où la correction à 25 °C.
- WaterTAP (RO/IX 0D) reste optionnel et en import différé ; sans IPOPT, repli
  déterministe avec note explicite.
