# OmegaT ↔ Mistral — Traduction brute-force automatique

Outil en ligne de commande qui traduit des documents source **tout de suite** (pas segment par segment)
via l'API Mistral, et stocke les résultats dans une base de données, avec une boucle de rétroaction
pour améliorer la qualité des traductions avec l'usage.

## Pourquoi un outil séparé et pas OmegaT seul ?

OmegaT est un outil de **traduction assistée** (segment par segment, validation manuelle). Pour un flot
de travail qui doit traduire des gros volumes automatiquement, plateforme périphérique, et
l'alimenter en retour, un script dédié est plus adapté. Ce script couvre exactement le besoin :

- lecture batch de fichiers (txt / md / html / docx / pptx / pdf),
- découpage en blocs compatibles contexte Mistral,
- traduction directe par l'API Mistral (format OpenAI),
- stockage dans une base SQLite,
- rétroaction : les corrections sont enregistrées dans la base et réinjectées dans les futurs prompts.

## Fichiers du projet

| Fichier | Rôle |
|---|---|
| `bulk_translate.py` | Script principal (extraction → découpage → API → base) |
| `config.example.json` | Exemple de fichier de configuration (à copier en `config.json`) |
| `glossary.txt` | Terminologie à respecter (optionnel) |
| `input/` | Dossier de réception des documents source |
| `translations.db` | Base SQLite de travail (créée automatiquement) |

## Installation

```bash
# Le script utilise requests, python-docx et beautifulsoup4.
# Une seule commande (uv ou directement python) :
uv pip install --python "C:\Users\antho\AppData\Local\hermes\installs\1bf459ecfa47a7c7\environments\f6eb4eed444041f3979176b9ee68baee\venv\Scripts\python.exe" requests python-docx beautifulsoup4
# (ou l'installer via votre gestionnaire habituel si vous préférez)
```

Vérifiez que `python bulk_translate.py` s'exécute sans erreur d'import.

## Configuration

1. Copiez `config.example.json` → `config.json`.
2. Remplacez `mistral_api_key` par votre clé de l'API Mistral (console.mistral.ai).
3. Adaptez `model` (ex. `mistral-small-2312`), les langues, `input_dir`, `db_path`, `glossary_path`.

La clé est stockée en clair dans `config.json` : protégez le fichier en conséquence.

## Traducteur local Open-Source (recommandé avant l'API)

Avant d'appeler l'API Mistral, le script tente un traducteur **local Open-Source** pour réduire les coûts.

- **`Argos Translate`** (recommandé) : pip-only, modèles CTranslate2, tourne en local (hors ligne).
- Installation (une fois par machine) :
  ```bash
  # Windows (avec venv activé) :
  pip install argostranslate==1.11.0
  argospm update
  argospm install translate-fr_en     # paire fr->en (adapter à votre paire)
  ```
- La fonction `translate_with_argos()` dans `bulk_translate.py` effectue la traduction locale.
  Si le modèle est absent ou en erreur, la colonne `source` vaut `local` et le script passe à l'API.

## Ordre de traduction (chaîne de dégradation)

Lors de la traduction d'un bloc, le script teste dans cet ordre :

1. **Base de données** (`segments` où `sha256` de la source correspond) : réutilisation de
   la traduction existante sans appel API (idempotence + réutilisation intelligente).
2. **Traducteur local Open-Source** (`Argos Translate`) : nouvelle traduction sans appel API.
3. **API Mistral** : dernier recours. Seul l'API Mistral consomme des crédits.

## Utilisation

```bash
# Mode simulation (aucun appel réseau) — idéal pour valider le pipeline + la base
python bulk_translate.py --simulate

# Traduction réelle (appelle l'API Mistral)
python bulk_translate.py
```

Options :

| Option | Rôle |
|---|---|
| `--config <fichier>` | Fichier de configuration (par défaut `config.json`) |
| `--dry-run` | Teste l'extraction/découpage sans appeler l'API |
| `--simulate` | Utilise des traductions simulées (aucun appel API) |
| `--input <dossier>` | Dossier de documents source (alternative à la config) |

## Base de données

La base SQLite est créée dans `db_path` (par défaut `translations.db`). Les tables :

- `documents` — un ligne par fichier source (clé unique `source_file` → pas de doublons).
- `segments` — texte source / traduction / status. La colonne `sha256` garantit que le
  même texte source n'est traduit qu'une seule fois (idempotence).
- `feedback` — corrections ou sur Droits d'auteur : stocke l'original (`source_text`),
  la correction (`corrected`) et l'ID du segment.

## Réutilisation intelligente (fuzzy reuse)

Quand `fuzzy_reuse` est activé (config `fuzzy_reuse: true`, `fuzzy_threshold` par défaut 0.97),
le script compare chaque nouveau bloc à ceux déjà traduits. S'il dépasse le seuil de similarité,
il réutilise la traduction existante sans appel API. Cela réduit fortement les coûts sur
des documents qui évoluent (marges, fautes de frappe, réécritures légères).

## Boucle d'amélioration

1. Lors d'une traduction, le script récupère les corrections récentes enregistrées en base
   (`feedback`, `max_feedback_examples` par défaut 6) et les injecte dans le prompt Mistral en
   tant qu'exemples.
2. Si vous corrigez une traduction, enregistrez la correction dans `feedback` pour qu'elle affinerai
   la prochaine traduction du même type de contenu.
3. Le glossaire (`glossary_path`) est injecté systématiquement dans le prompt afin de respecter la
   terminologie.

## Limitations

- L'API Mistral a des limites de débit (429) : le script possède un backoff automatique (`max_retries`,
  `retry_backoff`).
- Les documents qui dépassent la fenêtre du contexte sont coupés en blocs (taille `chunk_chars`).
- La détection de langue est forcée (`source_lang` → `target_lang`) : le modèle ne détecte pas la
  langue source, c'est le script qui la lui indique.
