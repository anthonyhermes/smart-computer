# ADR-0009 — Signature Ed25519 des skills et registre contrôlé (C10 P3)

Statut : accepté. Date : v0.7 (lot7c-skills-signes).

## Contexte

Le registre de skills (`hermes_local/espaces/skills_registry.json`) est généré depuis le code
(`registry.exporter_registre`) et vérifié en CI, mais rien n'empêche une modification non autorisée
d'un manifeste de skill (description, paramètres, niveau de confiance) entre la génération et
l'exposition au LLM. Les skills `write=true` rendent cette intégrité importante. Objectif C10 P3 :
poser un mécanisme de signature pour préparer un dépôt externe de skills (`hermes-skills`).

## Décision

- **Ed25519** via la bibliothèque `cryptography` (déjà dépendance du projet, ADR-0003) : aucune
  nouvelle dépendance, signatures courtes (64 octets), vérification rapide.
- **Contenu signé** : JSON canonique (`json.dumps(..., sort_keys=True, ensure_ascii=False)`) du
  manifest **sans** le champ `"signature"` — la signature est donc embarquable dans le manifest
  lui-même sans circularité.
- **Schéma du registre** : champ optionnel `"signature"` (hex) par entrée + `"cle_publique"`
  (hex, 32 octets) au niveau du registre. Champs optionnels : le registre embarqué reste non signé
  tant qu'aucune clé n'est publiée (rétrocompatibilité totale).
- **Vérification** (`hermes_local.espaces.skills.verifier_registre(chemin, strict)`) :
  - mode **legacy** (`strict=False`, défaut) : les entrées non signées sont tolérées et marquées
    `non_signe: true` ; une signature présente mais invalide (ou une `cle_publique` absente alors
    qu'une signature existe) est rejetée dans tous les modes ;
  - mode **strict** : toute entrée non signée est une erreur (`ok=false`).
- **Outils** :
  - `scripts/signer_registre.py` : signe toutes les entrées d'un registre (en place ou `--sortie`),
    clé privée lue dans `HERMES_SKILLS_PRIVATE_KEY` (hex) ou paire générée à la volée (clé publique
    affichée, clé privée affichée une seule fois sur stderr) ;
  - `python cli.py skill verify [--registre P] [--strict] [--json]` et
    `python cli.py skill pack [--registre P] [--sortie P|-]` (pack `hermes-skills-pack` :
    registre signé + clé publique + signature globale du pack).

## Gestion des clés

- La clé privée Ed25519 vit **uniquement** dans le secret CI `HERMES_SKILLS_PRIVATE_KEY`
  (GitHub Actions secret) — jamais dans le dépôt, jamais dans un fichier commité.
- La clé publique est publiée dans le registre signé (`cle_publique`) et dans chaque pack ; elle
  peut être distribuée librement (vérification seule).
- **Rotation** : générer une nouvelle paire (`generer_paire_cles()`), remplacer le secret CI, puis
  re-signer (`signer_registre.py`) et re-publier. Les anciens packs restent vérifiables tant que
  leur clé publique est conservée ; révoquer une clé = retirer sa clé publique de la liste de
  confiance côté dépôt `hermes-skills`.
- Pas de HSM ni de KMS : l'acteur de confiance est la CI du dépôt (qui construit le pack signé).

## Préparation du dépôt externe hermes-skills

Le format de pack (`fabriquer_pack` / `verifier_pack`) est la brique de publication : un dépôt
`hermes-skills` contiendra des packs signés ; le client local vérifie la signature globale du pack
puis chaque entrée du registre embarqué en mode strict avant chargement. Aucun skill non signé
n'est chargeable depuis un dépôt externe en mode strict.

## Conséquences

- Le registre embarqué `skills_registry.json` **reste non signé** dans le dépôt : il doit rester
  identique byte-à-byte à `registry.exporter_registre_json()` (test anti-dérive
  `test_registre_json_non_derive`). Signer le registre embarqué en place casserait ce test :
  la signature en place est réservée aux releases / dépôts externes (documenté dans le docstring
  de `scripts/signer_registre.py`).
- `verifier_registre()` garde son contrat existant (`ok`, `skills`, `erreurs`) et ajoute les clés
  `strict`, `cle_publique`, `signatures`, `non_signe` — pas de régression d'API
  (tests/test_lot4.py inchangé et vert).
- Coût : une vérification Ed25519 par entrée (62 entrées ≈ quelques ms) — négligeable devant le
  chargement du registre.
- La signature couvre le manifest mais **pas le code du handler** : un dépôt externe devra
  compléter par un hash du code du skill (hors périmètre de cet ADR, prévu pour hermes-skills).
