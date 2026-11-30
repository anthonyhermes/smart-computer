# ia\ — centre de l'activité IA

Point d'entrée unique. Code vivant, configuration, méthodologie et données
lourdes sont ici.

## Démarrage

```bash
./07_tools/ia.sh 07_tools/healthcheck.py     # doit afficher RESULTAT : OK
./07_tools/ia.sh cas_usages/traduction/code/bulk_translate.py --config configs/config.json
```

`07_tools/ia.sh` est le lanceur officiel : il exécute le script avec le venv
du projet (`ia/.venv`, Python 3.12) et convertit les chemins MSYS en `C:/...`.
L'env Hermes (Python 3.14) n'a aucune dépendance du pipeline — on l'appelle
comme un exécutable externe, sans rien partager. `./07_tools/ia.sh --venv`
affiche le chemin du python utilisé.

`healthcheck.py` teste les paquets tiers **dans le venv du projet**, pas dans
l'interpréteur qui le lance : le résultat est identique depuis Hermes, cron ou
un python système.

## Structure

Voir `ARBORESCENCE.md`.

## Principes

| Principe | Application |
|---|---|
| Léger | Rien de volumineux à la racine ; le lourd va dans `C:\ia_runtime\00_lourd\` (hors iCloud) |
| Universel | `METHODOLOGIE/` sert tous les usages, pas seulement la traduction |
| Encapsulé | `00_lourd/` isole données lourdes et sensibles, sur le disque local |
| Reproductible | `08_env/paths.json` fixe les chemins, `07_tools/healthcheck.py` valide |
| Sécurisé | Aucun secret en clair ; règle de sensibilité dans `METHODOLOGIE/01_secrets.md` |

## État réel vérifié le 2026-11-11

| Élément | État |
|---|---|
| `healthcheck.py` | exit 0 — 14 dossiers, 8 fichiers, 4 outils, 3 paquets (testés dans `ia/.venv`), heavy_root OK |
| `07_tools/ia.sh` | lanceur officiel — venv projet, conversion MSYS→`C:/`; `--venv` affiche le python |
| `bulk_translate.py` | 33 328 o — rapidfuzz, pymupdf, guardrail paire, post-validation |
| `00_lourd/` | hors iCloud → `C:\ia_runtime\00_lourd\` |
| `10_archive/professionnel-20261105/` | 18 fichiers, 8,55 Mo + manifeste |
| `registry/` | 119 entrées (117 ingestions KB + 2 requêtes) |
| Base KB | `kb_public` 124 836 chunks · `kb_prive` 0 · `kb_technique` 124 836 (secours) |
| Migration bge-m3 | en cours — cible `vector_db_bgem3`, ~62 h restantes |
| Évaluation embeddings | bge-m3 Hit Rate @5 = 77,5 % vs 10,9 % pour l'embedding ONNX 384d (+66,7 pt) |

## Limites connues

1. ~~Pas de mode local verrouillé~~ — **résolu le 2026-11-05** : option
   `--local-only` implémentée et testée (0 appel réseau, y compris quand Argos
   ne couvre pas la paire). Voir `METHODOLOGIE/01_secrets.md`.
2. **`00_lourd/local/` vide** — la voie « traitement strictement local » n'est
   pas outillée.
3. **`00_lourd/` hors iCloud = hors sauvegarde cloud** — `C:\ia_runtime\` n'est
   pas synchronisé ; la sauvegarde repose sur `09_backup/` (deux archives du
   2026-11-06 seulement, pas de sauvegarde récente de la base KB).
4. **`kb_prive` est vide** — la séparation public/privé est en place et testée,
   mais aucun document interne n'y est encore indexé. Les deux fichiers métier
   (NDD BAE `.xlsm`, Refresco `.xlsx`) restent dans `kb/non_pdf/`.
5. **Migration bge-m3 non terminée** — la recherche de production tourne encore
   sur l'embedding ONNX 384d (Hit Rate @5 = 10,9 %). Le gain de +66,7 pt n'est
   effectif qu'à la fin de la migration.
6. **`kb_technique` conservée** — collection de secours à supprimer après
   validation du nouveau corpus ; elle double le volume de `vector_db` (3,5 Go).
7. **Le Memento Degrémont n'a pas de pagination** — ré-ingéré depuis le `.docx`
   natif (2 523 chunks, sections propres), les citations se font par section et
   non par page.
8. **Moteurs hors de `ia/`** — Argos, OmegaT, Hermes, Ollama sont des binaires
   externes, déclarés dans `08_env/paths.json`, non déplacés.
