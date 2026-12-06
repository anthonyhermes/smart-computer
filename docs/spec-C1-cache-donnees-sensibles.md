# Spécification technique — C1 : Cache et données sensibles

Chantier C1 du [plan de développement](plan-developpement.md) (Lot 1 « Protéger les données »).
Objectif : qu'aucune donnée sensible ne soit jamais écrite en clair dans `ia_cache.db`, par défaut et sans action de l'utilisateur.

## 1. Constat actuel (vérifié dans le code)

`IACache` (`hermes_local/core/ia_local.py:112`) écrit en clair dans SQLite :

- `text_responses.prompt` / `response` (chat, traductions) — `set_text` ligne 223 ;
- `fuzzy_cache.source_text` / `target_text` — `set_fuzzy` ligne 320 (le cache flou stocke le texte source en clair) ;
- `embeddings.text` — `set_embedding` ligne 269.

Seul le hash (SHA-256) est non réversible. Le mode `--sensible` de la CLI existe mais désactive purement le cache (`cli.py:425-486`, `use_cache=not args.no_cache and not sensible`) : il ne protège pas les usages sans flag.

## 2. Périmètre — données concernées

| Donnée | Sensible ? | Traitement |
|---|---|---|
| `prompt` / `response` (chat) | si PII détectées ou origine `espace_prive` | chiffré |
| `source_text` / `target_text` (fuzzy) | idem | chiffré |
| `embeddings.text` | idem (le vecteur lui-même ne l'est pas) | texte chiffré, vecteur en clair |
| hashs SHA-256 | non (non réversibles) | restent en clair, servant de clé primaire |
| `model`, `source`, `timestamp`, `metadata`, stats | non | en clair |

Détection de sensibilité, dans l'ordre :
1. **Flag explicite** passé par l'appelant (ex. ingestion d'un document venant de `espace_prive/` ou du sas `verrouille/`) ;
2. **PII** : `securite/privacy.py::detect_pii` (email, téléphone, IBAN, SIRET/SIREN, URL, n° de document) — toute détection ≥ 1 ;
3. **Mots-clés** : `privacy.py::CONFIDENTIAL_KEYWORDS` / `is_confidential` sur le texte ou le nom de fichier d'origine.

## 3. Politique de cache

Nouvelle variable `HERMES_CACHE_POLICY` (`hermes_local/core/config.py`) :

| Valeur | Comportement | Défaut |
|---|---|---|
| `encrypted` | contenu sensible chiffré (Fernet), contenu non sensible en clair | **défaut** |
| `clear` | tout en clair (opt-in explicite, documenté comme exception) | non |
| `ephemeral` | aucune écriture persistante dans le cache (équivalent `--sensible` mais global) | non |

Décision retenue (ajustement validé) : on chiffre **les valeurs sensibles au niveau champ**, pas la base entière. SQLCipher reste une option ultérieure, à trancher via ADR — Fernet et SQLCipher ne protègent pas les mêmes choses (champs vs base + index).

## 4. Architecture cible

- **Chiffrement** : réutilisation de `LocalCrypto` (`securite/crypto.py`) — Fernet/AES, clé maître résolue dans l'ordre argument → `HERMES_MASTER_KEY` → `.hermes_local/.master_key` (chmod 600, hors dépôt). Aucune nouvelle dépendance.
- **Marquage** : colonne `enc INTEGER NOT NULL DEFAULT 0` ajoutée par migration (`ALTER TABLE ... ADD COLUMN`) sur `text_responses`, `fuzzy_cache`, `embeddings` ; les valeurs chiffrées portent le préfixe `ENC:` pour distinguer au read sans ambiguïté.
- **Lecture rétrocompatible** : `get_text` / `get_fuzzy` / `get_embedding` déchiffrent si `enc=1` ou préfixe `ENC:`, lisent en clair sinon (les anciennes entrées restent valides).
- **Écriture** : `set_text` / `set_fuzzy` / `set_embedding` appliquent la politique : `ephemeral` → no-op ; `clear` → clair ; `encrypted` → chiffrement si sensible (détection §2), clair sinon. La détection PII est exécutée **avant toute écriture**.
- **Dégradation** : clé absente/invalide → `CryptoError` interceptée : log + cache miss, jamais de crash ; en `ephemeral`, pas de cache du tout.
- **Permissions** : le chmod 600 existant du fichier (`ia_local.py` `_init_db`) est conservé.

## 5. Fichiers à modifier

| Fichier | Modification |
|---|---|
| `hermes_local/core/config.py` | `CACHE_POLICY` + lecture `HERMES_CACHE_POLICY` (défaut `encrypted`) |
| `hermes_local/core/ia_local.py` | `IAConfig.load_from_env` ; `IACache.__init__` instancie `LocalCrypto` lazily ; migration colonnes `enc` ; `set_*`/`get_*` chiffrées ; helper `_is_sensitive(text, hint)` branché sur `privacy.detect_pii` + flag appelant |
| `hermes_local/knowledge/knowledge_base.py` | propage un flag `sensitive=True` lors de l'indexation de documents issus de `espace_prive/` / `verrouille/` (les chunks héritent du flag) |
| `hermes_local/cli.py` | `--sensible` existant = raccourci vers `ephemeral` pour la commande ; `status` affiche la politique active |
| `tests/test_cache.py`, `tests/test_privacy.py`, nouveau `tests/test_cache_sensible.py` | scénarios §7 |

## 6. Gestion des clés

- Réutilisation telle quelle de la résolution `LocalCrypto` (pas de nouveau mécanisme).
- Rotation de clé : **hors périmètre v1** — listée comme évolution (C5) avec re-chiffrement des entrées `enc=1` via migration guidée.
- La clé n'est jamais loguée ni écrite dans le cache.

## 7. Scénarios de tests

1. Roundtrip chiffré : `set_text` avec PII (ex. IBAN) → `get_text` identique ; la valeur brute en base contient `ENC:` et aucun fragment du clair.
2. Texte sans PII en policy `encrypted` → stocké en clair (perf), relu correctement.
3. Policy `ephemeral` → `set_text`/`set_fuzzy` n'écrivent rien (base vide), `get_*` → None.
4. Policy `clear` (opt-in) → tout en clair, comportement identique à l'actuel.
5. Rétrocompatibilité : base ancienne sans colonne `enc` → migration auto ; entrées claires lisibles.
6. Clé invalide (`HERMES_MASTER_KEY` faux) → `CryptoError` interceptée, cache miss, pas d'exception propagée.
7. Fuzzy : `set_fuzzy` avec SIRET → `source_text` chiffré en base ; `get_fuzzy` retrouve la traduction.
8. Non-régression : les 10 tests existants de `test_cache.py` passent inchangés.

## 8. Critères d'acceptation

- Scan du fichier `ia_cache.db` après écritures sensibles : aucune PII ni contenu `espace_prive` en clair (vérifié par lecture brute du fichier, pas seulement via l'API).
- `HERMES_CACHE_POLICY` défaut = `encrypted` ; `clear` exige une valeur explicite.
- Suite complète : 409 tests existants passent + nouveaux tests C1 ; aucun changement d'interface CLI.
- Indicateur transversal : **aucune régression fonctionnelle sur les commandes existantes** (sorties et codes de retour comparés avant/après).

## 9. Hors périmètre (reportés)

- SQLCipher / chiffrement intégral de la base → décision ADR (C11).
- TTL et purge du cache flou → chantier C6.
- Rotation de clé maître → chantier C5.
