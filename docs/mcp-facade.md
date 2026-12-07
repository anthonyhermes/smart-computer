# Façade MCP de smart-computer — Patron A (deux méta-outils)

Objectif : rendre les skills `eaux_*` (et le registre complet) consommables depuis
n'importe quel agent compatible MCP, **sans perdre** le routage à deux étages ni
l'audit `fiche_calcul` + SQLite. Transport : **stdio uniquement** (100 % local,
aucun binding réseau).

## Pourquoi deux méta-outils et pas 100 outils à plat

Au-delà d'une trentaine d'outils, `tools/list` injecte tous les schémas JSON dans le
contexte du LLM : dégradation du tool calling sur les modèles locaux compacts
(3B–8B) et latence de pré-remplissage. Le Patron A déplace l'étage 1 côté serveur :

| Méta-outil MCP | Rôle | Coût contexte |
|---|---|---|
| `lister_skills_candidats(intention, domaine, cas_usage, confiance_max)` | Routage déterministe (0 token LLM) → 3 à 5 schémas pertinents | fixe (2 outils) |
| `executer_skill_calcul(nom_skill, parametres_json, archiver)` | Solveur déterministe + archivage SQLite + `audit_id` | résultat de la fiche |

## Utilisation

```bash
uv pip install 'mcp>=1.0'                 # paquet optionnel (import différé)
python cli.py mcp servir                  # serveur MCP stdio (deux méta-outils)
python cli.py mcp lister --intention "calage nitrification SRT" --json   # test étage 1
python cli.py mcp executer eaux_bilan --params '{"debit_m3_j":100.0,"concentrations":"dco=400"}'
```

Configuration client MCP (ex. Hermes / Claude Desktop) : commande `python cli.py mcp servir`
dans le dossier du dépôt, transport stdio.

## Garanties conservées

- **Routage 2 étages** : `lister_skills_candidats` s'appuie sur
  `registry.selectionner_skills` / `domaine_disponible` (mêmes règles que le banc
  d'essai LLM : mots-clés métier, filtre confiance, méta-outil de découverte).
- **Zéro hallucination** : seul `executer_skill_calcul` touche aux calculs ; le LLM
  ne voit jamais les formules, seulement les schémas des candidats.
- **Audit** : chaque exécution produit une `fiche_calcul` (JSON Schema 2020-12)
  archivée dans `.hermes/fiches_calcul.db` ; `audit_id = id_fiche`, rejouable via
  `eaux_rejouer` / `eaux_rejeu_site` et visible dans le cockpit Streamlit.
- **Défense en profondeur** : les skills d'écriture (`write=true`) ne sont jamais
  exposés via MCP ; `run_skill(..., allow_write=False)`.

## Patron B (modèles plus grands, clients avec groupes d'outils)

Pour un découpage par domaine avec FastMCP, envelopper chaque fonction d'un skill
avec le décorateur d'audit commun (`executer_skill_calcul` avec `archiver=True`)
avant `@mcp.tool()` — chaque appel alimente alors le même journal SQLite et le même
cockpit qu'un appel interne. Non livré par défaut : réservé aux clients qui gèrent
déjà leurs propres groupes d'outils.

## Fichiers

- `hermes_local/interfaces/mcp_server.py` : cœur testable sans paquet `mcp`
  (`lister_skills_candidats`, `executer_skill_calcul`) + `creer_serveur()` (FastMCP
  1.x, repli MCPServer 2.x) + `servir_stdio()`.
- `hermes_local/cli_mcp.py` : sous-commandes `mcp servir|lister|executer`.
- `tests/test_mcp_facade.py` : tests sans dépendance au paquet `mcp`.
