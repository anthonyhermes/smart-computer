# ADR-0010 — Dépôt externe hermes-skills : registre signé Ed25519, SHA256SUMS et vérification client (C10 P3)

Statut : accepté. Date : v0.8 (lot8f-depot-skills).

## Contexte

ADR-0009 a posé la signature Ed25519 des manifests (contenu signé = JSON canonique `sort_keys=True`
hors champ `signature`) et la vérification du registre (`verifier_registre`, modes legacy/strict),
ainsi que le format de pack `hermes-skills-pack` comme brique de publication. Il restait à définir
**où** vivent les skills signés publiés et **comment** un client les vérifie de bout en bout :
un dépôt externe dédié, avec intégrité vérifiable hors du dépôt principal.

Contraintes :
- le dépôt `smart-computer` reste la source de vérité du code, mais le registre embarqué
  `hermes_local/espaces/skills_registry.json` doit rester non signé et byte-identique à
  `registry.exporter_registre_json()` (test anti-dérive `test_registre_json_non_derive`) ;
- un dépôt de skills ne doit contenir **aucun secret** (clé privée exclue) ;
- un client doit pouvoir vérifier l'intégrité (SHA-256) puis l'authenticité (Ed25519) sans
  dépendre du dépôt principal.

## Décision

- **Dépôt GitHub privé dédié** `anthonyhermes/hermes-skills` (créé hors dépôt principal, auto-init
  avec README). La séparation isole la surface d'attaque : modifier un skill publié exige un push
  sur ce dépôt, tracé et protégé (branche `main` protégée, review requise côté GitHub).
- **Format du dépôt**, généré par `scripts/export_registre_signe.py` depuis
  `hermes_local/espaces/skills_registry.json` :
  - `skills/<id>.json` : manifeste d'un skill + champ `signature` (Ed25519, hex), signé par
    `hermes_local.espaces.skills.signer_manifest` (API publique, `espaces/skills.py` non modifié) ;
  - `registre.json` : registre complet dont chaque entrée est signée (`signer_registre_data`),
    portant `cle_publique` (hex, 32 octets) et une **signature globale** Ed25519 (champ
    `signature` du registre, couvrant tout le registre hors ce champ) + `format:
    "hermes-skills-registre"` ;
  - `SHA256SUMS` : empreintes SHA-256 de `README.md`, `registre.json` et chaque `skills/<id>.json`
    (chemins relatifs `./...`, séparateur deux espaces — vérifiable avec `sha256sum -c SHA256SUMS`) ;
  - `README.md` : mode d'emploi généré (clé publique, commandes de vérification).
- **Export déterministe** : aucun horodatage dans les fichiers générés ; mêmes registre + clé
  ⇒ mêmes octets ⇒ mêmes SHA256SUMS (reproductible, re-export idempotent : aucun commit si rien
  n'a changé).
- **Publication** : `HERMES_SKILLS_REPO=<url du dépôt>` renseigné ⇒ le script clone (ou fetch +
  reset) le dépôt dans `--cible`, y exporte, commit (`chore(skills): export du registre signé
  Ed25519`) et pousse (`git push origin HEAD:main`). Sans `HERMES_SKILLS_REPO` : export local seul
  dans `--cible` (défaut `./hermes-skills-export`).
- **Vérification côté client** (dépôt cloné) :
  ```sh
  sha256sum -c SHA256SUMS                                        # intégrité des fichiers
  python cli.py skill verify --registre registre.json --strict   # signatures Ed25519
  ```
  `skill verify --strict` (ADR-0009) vérifie chaque entrée signée contre `cle_publique` et rejette
  toute entrée non signée ; la signature globale de `registre.json` se vérifie avec
  `verifier_signature(registre, registre["signature"], registre["cle_publique"])`. Ordre de
  confiance : SHA256SUMS (intégrité transport) puis Ed25519 (authenticité + intégrité du contenu).

## Gestion des clés

- La **clé privée Ed25519** vit uniquement dans le secret CI `HERMES_SKILLS_PRIVATE_KEY`
  (GitHub Actions secret du dépôt `smart-computer`) — jamais committée, jamais dans
  `hermes-skills`. Sans cette variable, `export_registre_signe.py` génère une paire à la volée :
  clé publique publiée dans `registre.json`/`README.md`, clé privée affichée **une seule fois**
  sur stderr (à transférer dans le secret CI).
- La **clé publique** est embarquée dans `registre.json` (`cle_publique`), couverte par la
  signature globale, et recopiée dans le `README.md` du dépôt pour information.
- **Rotation** : générer une nouvelle paire (`generer_paire_cles()`), remplacer le secret CI, puis
  ré-exporter + pousser (`HERMES_SKILLS_REPO=... python scripts/export_registre_signe.py --cible
  hermes-skills`). Le nouveau commit remplace `cle_publique` et toutes les signatures ; l'historique
  git conserve les anciennes versions (vérifiables avec leurs anciennes clés publiques). Révoquer
  une clé = ne plus faire confiance à sa `cle_publique` côté client (liste de confiance) et la
  retirer du README ; les commits signés avec l'ancienne clé restent détectables comme tels.
- Pas de HSM/KMS : l'acteur de confiance est la CI du dépôt `smart-computer` (seule détentrice de
  la clé privée), qui pousse vers `hermes-skills`.

## Conséquences

- `espaces/skills.py` **n'est pas modifié** : le script n'utilise que son API publique
  (`generer_paire_cles`, `cle_publique_hex`, `signer_manifest`, `signer_registre_data`,
  `verifier_signature`, `verifier_registre`). Aucune régression d'API.
- Le registre embarqué reste non signé (contrainte anti-dérive conservée) ; seuls les exports vers
  `hermes-skills` sont signés.
- Coût : 62 signatures Ed25519 à l'export + 62 vérifications côté client (quelques ms) ; SHA256SUMS
  couvre 65 fichiers.
- Limites connues : la signature couvre le **manifest** (métadonnées du skill), pas le code du
  handler — un hash du code par skill devra compléter ce format dans une itération ultérieure ;
  `SHA256SUMS` n'est pas signé (il est couvert indirectement : toute modification d'un fichier listé
  casse la vérification, et `registre.json` signé ancre la `cle_publique`). La protection contre la
  suppression d'un fichier dans `SHA256SUMS` repose sur la signature globale de `registre.json`
  (qui liste toutes les entrées attendues).
- Le dépôt `hermes-skills` est créé **privé** par défaut (`private: true`) : les skills peuvent
  embarquer des descriptions sensibles ; la publication publique reste une décision explicite.
