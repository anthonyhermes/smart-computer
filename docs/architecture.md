# Architecture d'ensemble — comment imbriquer les outils

Principe directeur (voir [README](README.md)) : **Hermes (NOUS) comme interface**,
tout le travail récurrent en **local**, gratuit et sécurisé. Cette page décrit
l'imbrication des dépôts et outils du PC autour d'un **seul socle de données**.

## Les rôles

| Outil | Dépôt / emplacement | Rôle | Données propres |
|---|---|---|---|
| **Hermes Local** (`smart-computer`) | dépôt `smart-computer` | Socle souverain : espaces pro/privé, chiffrement, cache, KB/RAG, skills déterministes (eaux, photos), daemon, MCP, CLI | **oui** — `.hermes_local` (source de vérité unique) |
| **Hermes Agent** | dépôt `hermes-agent-test` (fork Nous Research) | Cerveau conversationnel / orchestration | config via `HERMES_HOME` → `<smart-computer>/.hermes` |
| **Hermes WebUI** | dépôt `hermes-webui-personal` (fork) | Front web de l'agent (navigateur/téléphone), loopback + token | non — pur client de l'API agent |
| **hermes-skills** | dépôt **privé** | Distribution des skills signés Ed25519 (chantier C10) | non — origine de confiance, vérifiée par `skill verify` |
| **photo-tri** (legacy) | `C:\Users\antho\photo-tri` (local) | Tri photo historique | son propre cache JSON — à importer ou archiver |
| **prototype `ia/`** (legacy) | dossier `ia/` du PC, miroir dans `prototype/` | Prototype historique | à migrer via `scripts/migrate_into_smart_computer.sh` |

## Règles d'imbrication

1. **Un seul clone de `smart-computer` sur le PC.** Tout y est contenu :
   `.hermes`, `.hermes_local`, `.venv`, `.ollama/models`, `.local` — aucun fichier
   hors du dossier du dépôt. Ne jamais cloner le dépôt deux fois (deux
   `.hermes_local` = deux sources de vérité divergentes).
2. **Une seule source de vérité des données** : `<smart-computer>/.hermes_local`
   (`HERMES_BASE_DIR`). Les autres outils n'y stockent rien.
3. **Hermes Agent** est installé à côté, avec `HERMES_HOME=<smart-computer>/.hermes`
   (config, sessions, skills de l'agent dans le socle).
4. **Connexion agent ↔ local par MCP stdio** : `python cli.py mcp servir` expose
   8 outils 100 % local (skills en Patron A + `kb_recherche`, `kb_question`,
   `memoire_recall`, `memoire_remember`, `recherche_globale`, `contexte_prompt`).
   La synchro mémoire Hermes ↔ local se fait par `memoire sync` (export/import JSON,
   anti-doublon).
5. **WebUI** pointe sur l'API locale de l'agent (loopback uniquement, token) :
   aucun stockage propre, aucune donnée qui ne transite pas par le socle.
6. **Skills signés** : `hermes-skills` (privé) est la seule origine de confiance ;
   `skill verify` (Ed25519) côté smart-computer avant tout chargement.
7. **Legacy** : `photo-tri` et le prototype `ia/` restent en lecture seule ; leurs
   caches peuvent alimenter le domaine `photos` de smart-computer
   (`photos scan` reprend un cache existant). Migration des anciennes données :
   `scripts/migrate_into_smart_computer.sh` (mode `check` d'abord, `--apply` ensuite,
   jamais bloquant, suppression de la source uniquement après copie vérifiée).

## Ordre d'installation sur un PC

```
1. git clone smart-computer  →  ./scripts/setup_hermes.sh   (socle : venv, uv, Ollama, clés)
2. ./scripts/migrate_into_smart_computer.sh                (check) puis --apply
3. ./scripts/verify.sh  +  python cli.py doctor
4. installer Hermes Agent avec HERMES_HOME=<smart-computer>/.hermes
5. brancher la WebUI sur l'API locale de l'agent
6. enregistrer hermes-skills comme source de skills signés (skill verify)
7. (optionnel) importer le cache photo-tri via photos scan
```

## Schéma

```
                 ┌──────────────────────────────┐
                 │        Hermes WebUI          │  front web (loopback)
                 └─────────────┬────────────────┘
                               │ API locale
                 ┌─────────────▼────────────────┐
   MCP stdio ┌──┤  Hermes Agent (cerveau)      │──┐ HERMES_HOME → .hermes
   (8 outils)│  │  config/sessions/mémoire    │  │
             │  └─────────────┬────────────────┘  │
             │                │ mcp servir          │
             │  ┌─────────────▼──────────────────┐ │  ┌──────────────┐
             └──┤  smart-computer (SOCLE)        ├─┘  │ hermes-skills│
                │  .hermes_local = source unique  │    │ (privé,      │
                │  .venv / .ollama / daemon /     │    │  signés      │
                │  domaines eaux+photos / MCP     │◄───┤  Ed25519)    │
                └─────────────────────────────────┘    └──────────────┘
        legacy (lecture seule) : photo-tri, prototype ia/
```

## Règle de vérité

Toute affirmation sur un état (fichier, service, base, migration) doit être
appuyée par une sortie d'outil réelle — voir la règle de vérité de
[docs/README.md](README.md).
