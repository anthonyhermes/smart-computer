# Électricité industrielle — domaine `electricite` (lot 9, chantier C23)

Calculs **100 % locaux et déterministes** (stdlib uniquement, aucun appel LLM) pour le
dimensionnement préliminaire d'une installation électrique basse tension :
sections de câbles, chutes de tension, disjoncteurs, moteurs asynchrones, régimes de
neutre, indices IP/IK, bancs de batteries.

> **Avertissement** : ces résultats sont un **dimensionnement préliminaire** (niveau de
> confiance 3, voir `hermes_local/core/fiche.py`) fondé sur des valeurs usuelles et des
> formules simplifiées. Les facteurs de correction de la NFC 15-100 (température,
> groupement de câbles, harmoniques, mode de pose réel...) **ne sont pas appliqués**.
> Toute installation réelle doit être **validée par un bureau d'études** selon la
> **NFC 15-100 en vigueur** et ses guides d'application.

## Fichiers

| Fichier | Rôle |
|---|---|
| `hermes_local/espaces/electricite.py` | Bibliothèque de calculs (stdlib uniquement) |
| `hermes_local/cli_electricite.py` | Commandes CLI `electricite ...` (handlers + `register(sub)`) |
| `hermes_local/espaces/electricite_skills.py` | `SKILLS_ELECTRICITE` : définitions de skills (confiance 3) pour le registre global |
| `tests/test_electricite.py` | Tests à valeurs de référence |

## Calculs disponibles

- `TABLE_SECTIONS` : intensités admissibles usuelles (A) cuivre selon la section
  (1,5 à 240 mm²) et le mode de pose (`perfore` = chemin de câbles perforé,
  `enterre` = câble enterré).
- `chute_tension(section_mm2, longueur_m, intensite_a, cuivre=True, triphase=True, cosphi=1)`
  → `{delta_u_v, delta_u_pct}` — ΔU = √3·I·L·(R·cosφ + X·sinφ) en triphasé (réf. 400 V),
  2·I·L·(...) en monophasé (réf. 230 V), avec ρ cuivre = 0,0225 Ω·mm²/m (70 °C) et
  X = 0,08 mΩ/m.
- `section_minimale(puissance_w, tension_v, longueur_m, cosphi, chute_max_pct, triphase)`
  → `{section_mm2, courant_a, ...}` — plus petite section standard respectant à la fois
  l'ampacité (mode de pose) et la chute de tension maximale.
- `disjoncteur(courant_emploi_a, type_recepteur, icc_ka)` → `{calibre_In, courbe, Icu_min_ka}`
  (moteur → courbe D, chauffage → C, éclairage → B).
- `moteur(puissance_meca_kw, tension_v=400, rendement=0.9, cosphi=0.85, triphase=True)`
  → `{P_absorbee, I_n, I_demarrage_direct (6 × I_n, plage 5-7 × I_n), etoile_triangle_possible}`.
- `court_circuit(tension_v, impedance_amont_ohm)` → Icc = U / Z.
- `regime_neutre(choix)` → description TT / TN-S / TN-C / TN-C-S / IT + protection
  différentielle associée (DDR 30 mA en TT, CPI en IT...).
- `indice_protection(local)` → IP/IK mini (sec IP20, humide IP44, extérieur IP65,
  poussiéreux IP54/IK08, atelier IP54/IK08).
- `batterie(autonomie_h, puissance_w, rendement=0.9, dod=0.8, tension_v=12)`
  → capacité en Ah : C = P·t / (U·η·DoD).

## Usage CLI

```bash
python -m hermes_local.cli electricite section --puissance 7500 --longueur 50 --cosphi 0.8 --chute-max 5
python -m hermes_local.cli electricite chute --section 2.5 --longueur 5 --intensite 16 --mono
python -m hermes_local.cli electricite disjoncteur --intensite 18.87 --type moteur --icc-ka 10
python -m hermes_local.cli electricite moteur --puissance-kw 10            # 400 V tri, η=0,9, cosφ=0,85
python -m hermes_local.cli electricite neutre --regime TT
python -m hermes_local.cli electricite ip --local humide
python -m hermes_local.cli electricite batterie --autonomie-h 8 --puissance-w 100
python -m hermes_local.cli electricite icc --tension 230 --impedance 0.046
python -m hermes_local.cli electricite table [--mode perfore]              # intensités admissibles
```

Toutes les sous-commandes acceptent `--json` (résultat brut sérialisable) ; `--tri`
sélectionne le triphasé 400 V pour `section`, `--mono` le monophasé 230 V pour `chute`
et `moteur`.

## Exemples de référence (tests)

- Moteur 10 kW, 400 V tri, cosφ = 0,85, η = 0,9 → **I_n ≈ 18,87 A**, I_dém ≈ 113 A.
- Chute 5 m, 2,5 mm², 16 A, mono 230 V, cosφ = 1 → **ΔU = 1,44 V** (0,626 %).
- 7,5 kW sur 50 m, mono 230 V, cosφ = 0,8, chute max 5 % → **section 10 mm²**.
- Disjoncteur moteur 18,87 A, Icc = 10 kA → **calibre 20 A, courbe D, Icu ≥ 10 kA**.
- Icc = 230 V / 0,046 Ω = **5 kA**. Batteries 100 W × 8 h sur 12 V (η = 0,9, DoD = 0,8)
  → **≈ 92,6 Ah**.

## Limites

- Valeurs usuelles arrondies, facteurs de correction NFC 15-100 non appliqués.
- Court-circuit : formule simplifiée Icc = U/Z (boucle de défaut supposée purement
  résistive, sans apport du réseau amont modélisé).
- Courbes de disjoncteur : choix usuels, à affiner selon le récepteur réel.
- Non conforme pour une exécution de travaux : **validation bureau d'études / NFC 15-100 requise**.
