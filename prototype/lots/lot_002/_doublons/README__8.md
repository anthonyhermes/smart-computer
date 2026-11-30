# CAS_USAGE : traduction

Pipeline consolidé, avec verrou de traitement local.

- `code/bulk_translate.py` — 42 204 o
- `code/core/` — `privacy.py`, `router.py`, `__init__.py`
- `configs/` — `config.json`, `config.example.json`, `glossary.txt`

## Lancement

```bash
cd C:/Users/antho/iCloudDrive/ia/cas_usages/traduction

# document non sensible (Argos puis Mistral)
python code/bulk_translate.py --config configs/config.json

# document pro/perso sensible : verrou local, aucun appel réseau
python code/bulk_translate.py --config configs/config.json --local-only
```

## Options

| Option | Effet |
|---|---|
| `--config FICHIER` | configuration JSON (défaut : `config.json`) |
| `--dry-run` | extraction + découpage, aucun appel API |
| `--simulate` | traductions simulées, aucun appel API |
| `--local-only` | verrou : interdit Mistral et tout téléchargement Argos |

## Chaîne de résolution

```
cache exact -> cache flou -> segments -> Argos Translate (local) -> Mistral (API)
```

En `--local-only`, l'étape Mistral lève `LocalOnlyViolation`. Un bloc non
traduisible localement est signalé et laissé non traduit.

## Vérification

```bash
python ../../07_tools/healthcheck.py       # RESULTAT : OK
python code/bulk_translate.py --help       # exit 0, 4 options
```
