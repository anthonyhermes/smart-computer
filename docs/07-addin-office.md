# 07 — Complément Office (volet « Hermes » dans Word/Excel/PowerPoint 2019)

Objectif : donner la consigne **depuis le document**, comme Copilot, mais avec
**Hermes Local** : un volet latéral (task pane) dans Office 2019 Pro Plus, 100 %
local (serveur loopback 127.0.0.1, token requis), aucune donnée ne quitte la machine.

> Copilot (Microsoft) n'existe pas sur Office 2019 : ce complément est l'équivalent local.

## Architecture

```
Word 2019 (volet "Hermes", Office.js, sideload du manifeste)
   │  1. getSelectedDataAsync  → lit la sélection du document
   │  2. POST /api/office/assist {consigne, selection}  ──Bearer token──▶  server.py (127.0.0.1:11435)
   │                                                                        │ office_addin.assist() → hermes_local.core.ia_local (cache → Ollama → …)
   │  3. setSelectedDataAsync(reponse) ← réinsère la réponse dans le document ◀┘
   ▼
addins/hermes.html servi par GET /addin/hermes.html (statique, same-origin, pas de CORS)
```

- `hermes_local/interfaces/office_addin.py` : `build_manifest()` (manifeste XML), `assist()` (consigne + sélection → chat local), `safe_addin_path()` (liste blanche anti-traversal), `fetch_office_js()`.
- `addins/hermes.html` : volet ES5 (le WebView d'Office 2019 est IE11 : pas de `fetch`, `Promise`, arrow functions). office.js chargé d'abord en local (`addins/office.js`), sinon CDN Microsoft.
- `hermes_local/interfaces/server.py` : `GET /addin/<nom>` sert les fichiers statiques **sans token Bearer** (aucun secret ; le volet charge l'URL du manifeste sans header) mais avec le même contrôle Host/Origin loopback. Toute donnée passe par `/api/*` **avec token**. `POST /api/office/assist` est en lecture seule (disponible même avec `LOCAL_API_ALLOW_WRITE=False`).
- Skill `office_assist` exposé aussi via `cli.py skills run office_assist` et `POST /api/skills/run`.

## Installation (une fois)

```bash
# 1. Serveur local actif (dans un terminal dédié)
python cli.py serve --port 11435

# 2. Manifeste pour Word (excel/powerpoint : --app excel|powerpoint)
python cli.py addin manifest --app word --sortie hermes-word.xml

# 3. (Optionnel mais recommandé) office.js en local → volet 100 % hors-ligne
python cli.py addin office-js        # réseau sur cet appel explicite uniquement
```

Sideload du manifeste dans Office 2019 (Word) :

- **Centre de confidentialité** : Fichier > Options > Centre de gestion de la confidentialité > Paramètres du Centre > Catalogues de compléments approuvés → ajouter le dossier contenant `hermes-word.xml` (ou l'URL `file://` du manifeste), puis Fichier > Obtenir des compléments > Mes compléments > Hermes.
- **Ou registre** (par app) : `HKCU\Software\Microsoft\Office\16.0\Word\TrustedCatalogs\HermesLocal` → valeur par défaut = chemin/URL du manifeste.
- Prérequis : `python cli.py serve` doit tourner (le volet pointe sur `http://127.0.0.1:11435/addin/hermes.html`, autorisé car localhost est exempté de l'obligation HTTPS des compléments).

## Utilisation dans Word

1. Sélectionnez un passage du document.
2. Volet **Hermes** (ruban Accueil > Compléments, ou Mes compléments) : collez le **token** (`<smart-computer>/.hermes_local/.api_token`, une fois par session).
3. Cliquez **« Lire la sélection »**, tapez votre consigne (ou un raccourci : Corriger / Résumer / Traduire EN / Expliquer), puis **« Envoyer à Hermes »**.
4. **« Insérer dans le document »** remplace la sélection par la réponse (`setSelectedDataAsync`, CoercionType.Text).

Sans Office, pour tester la chaîne : `python cli.py addin test "résume ce texte" --selection "..."` (ou `--fichier extrait.txt`).

## Sécurité (héritée du dépôt)

- Serveur **loopback uniquement** (refus de 0.0.0.0), token Bearer sur chaque `/api/*`, contrôle Host/Origin (anti-CSRF/DNS-rebinding), pas de CORS, rate limiting, logs sans contenu des prompts.
- Le volet statique `/addin/*` ne contient aucun secret ; l'insertion dans le document se fait **côté client** via Office.js, jamais via un endpoint d'écriture.
- `LOCAL_API_ALLOW_WRITE=False` par défaut : `/api/office/assist` ne touche à aucun état local (génération seule, comme `/api/chat`).
- office.js local (`addins/office.js`, gitignoré) pour ne rien charger depuis Internet au démarrage du volet.

## Dépannage Office 2019

- **Volet vide / « Office.js absent »** : vérifiez que `serve` tourne sur le port du manifeste ; re-générez le manifeste si le port a changé (`addin manifest --port ...`). En secours, le volet tente le CDN Microsoft.
- **401** : token invalide — recopiez `<smart-computer>/.hermes_local/.api_token` dans le champ token.
- **403 Host** : le manifeste pointe sur une autre adresse que 127.0.0.1/localhost — regénérez-le.
- **Erreur d'insertion** : sélectionnez d'abord du texte (ou placez le curseur) ; `setSelectedDataAsync` écrit à la sélection/cursor.
- **WebView IE11** : la page est écrite en ES5 volontairement ; ne pas y coller de JS moderne.
