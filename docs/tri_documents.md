# Arborescence de tri des documents (Mermaid)

Section **tri** dédiée : entrée unique `<smart-computer>/.hermes_local/tri/input/` (l'ancienne
`<smart-computer>/.hermes_local/inbox/` est migrée automatiquement par `cli.py init` / `ingest`),
puis tri automatique par `cli.py ingest` : extraction du contenu → classification
(règles perso prioritaires, puis règles par défaut, puis rapprochement avec les
entités Hermes connues — contacts/projets du moteur de tri strict —, puis IA
100 % locale) → déplacement pro/privé → indexation KB par espace → protection
des sensibles.

**Documents sensibles (fiscal, banque, paie, médical) — mode par défaut `dossier`**
: le fichier part **en clair** dans `espace_prive/verrouille/<categorie>/` dont le
**dossier est verrouillé (chmod 700)** — le verrouillage porte sur le dossier, pas
sur chaque document — et il est **indexé dans la KB privée** (`hermes_kb_prive`) :
il reste donc accessible une fois trié (ouverture directe + `kb search --espace prive`).
Mode historique `fichier` (`cli.py ingest --mode-sensible fichier` ou
`HERMES_SENSIBLE_MODE=fichier`) : chiffrement `.enc` par fichier, non indexé.

Catégories affichées = règles actives (`ingestion.toutes_regles()`) au moment de la
génération ; les règles perso (`<smart-computer>/.hermes_local/regles_classement.json`) ajoutent
des catégories et des dossiers (`cli.py init`) à la volée.

```mermaid
flowchart TD
    INBOX["📥 TRI / entrée unique<br/><smart-computer>/.hermes_local/tri/input/<br/>dépôt manuel, scan --copier-inbox ou scheduler ingest_dossier"]

    INBOX --> EXT["1 · EXTRACTION du contenu<br/>PDF / DOCX / PPTX / HTML / TXT / MD<br/>OCR RapidOCR (pack latin) si PDF scanné ou image<br/>classement sur le CONTENU, pas sur le nom"]

    EXT --> RULES{"2 · RÈGLES par mots-clés et racines<br/>sur contenu + nom de fichier<br/>1. perso prioritaires : regles_classement.json<br/>2. défaut : REGLES de ingestion.py"}
    RULES -->|"meilleur score > 0"| CLS[/"espace · catégorie · sensible<br/>méthode : mots-clés"/]
    RULES -->|"aucun match"| ENT{"2b · RAPPROCHEMENT ENTITÉS<br/>contacts / projets connus (tri.py)<br/>mêmes seuils que le tri strict<br/>TRI_MIN_CONFIDENCE_AXE · TRI_MIN_SCORE_GAP"}
    ENT -->|"match clair"| CLS
    ENT -->|"doute (seuil · écart · pro/privé)"| SAS["⏸️ SAS de validation tri/attente/validation/<br/>fichier INTACT + sidecar .tri.json (candidats, scores, propositions)<br/>→ cli.py tri valider"]
    ENT -->|"aucun candidat"| IA["🧠 IA locale Ollama UNIQUEMENT<br/>garde-fou 100 % local, jamais d'API externe"]
    IA -->|"JSON valide"| CLS
    IA -->|"échec ou texte vide"| DEF["🛡️ défaut sûr<br/>prive / autres / non sensible"]
    DEF --> CLS

    SAS -.->|"tri valider (dossier EXISTANT)"| CLS

    CLS --> SENS{"sensible ?<br/>fiscal · banque · paie · médical<br/>ou règle perso sensible = true"}
    SENS -->|"non"| MOVE
    SENS -->|"oui · mode dossier (défaut)"| LOCK["🔒 4 · DOSSIER VERROUILLÉ<br/>espace_prive/verrouille/&lt;categorie&gt;/<br/>chmod 700 sur le dossier<br/>fichier EN CLAIR, accessible<br/>indexé dans hermes_kb_prive"]
    SENS -->|"oui · mode fichier (--mode-sensible fichier)"| ENC["🔐 chiffrement au repos<br/>.enc via LocalCrypto (Fernet)<br/>clé maîtresse <smart-computer>/.hermes_local/.master_key (chmod 600)<br/>clair supprimé de l'entrée<br/>NON indexé (kb add manuel possible)"]

    subgraph DEPL["3 · DÉPLACEMENT"]
        MOVE -->|"espace = pro"| DPRO["espace_pro / documents / (catégorie)"]
        MOVE -->|"espace = prive, non sensible"| DPRIV["espace_prive / (catégorie)"]
        LOCK --> DPRIVLOCK["espace_prive / verrouille / (catégorie)  🔒"]
        ENC --> DPRIV
    end

    DPRO --> KBPRO["5 · INDEXATION KB<br/>collection hermes_kb_pro<br/>métadonnées espace + catégorie"]
    DPRIV --> KBPRIV["5 · INDEXATION KB<br/>collection hermes_kb_prive"]
    DPRIVLOCK --> KBPRIV

    KBPRO --> SEARCH["🔎 recherche : cli.py kb search / ask --espace pro|prive<br/>(les sensibles triés restent accessibles : fichiers en clair dans verrouille/ + KB privée)<br/>cli.py ingest --collection X force une collection unique"]
    KBPRIV --> SEARCH

    subgraph CATPRO["Catégories PRO (défaut + perso)"]
        direction LR
        CP_contrats["contrats"]
        CP_devis_factures["devis-factures"]
        CP_reunions["reunions"]
        CP_rapports["rapports"]
        CP_clients["clients"]
        CP_projets["projets"]
    end
    subgraph CATPRIV["Catégories PRIVÉ (+ défaut : autres)"]
        direction LR
        CV_fiscal["fiscal → verrouille/ 🔒"]
        CV_banque["banque → verrouille/ 🔒"]
        CV_paie["paie → verrouille/ 🔒"]
        CV_medical["medical → verrouille/ 🔒"]
        CV_administratif["administratif"]
        CV_finances["finances"]
        CV_voyages["voyages"]
        CV_notes["notes"]
        CV_autres["autres (défaut sûr)"]
    end

    DPRO -.-> CATPRO
    DPRIV -.-> CATPRIV
    DPRIVLOCK -.-> CATPRIV

    APERCU["👁️ aperçu sans déplacer :<br/>cli.py classer fichier.pdf [--no-ia]<br/>cli.py ingest --dry-run<br/>cli.py init crée l'arborescence (tri/input, verrouille/ en 700) · cli.py espaces l'affiche avec la section [tri]"]
    INBOX -.-> APERCU
```

## Commandes utiles

```bash
python cli.py init                 # crée l'arborescence (tri/input, verrouille/ verrouillé 700)
python cli.py espaces              # affiche l'arborescence réelle, section [tri] en tête (destinations avec fichiers triés en vert)
python cli.py classer doc.pdf      # classe par le contenu, sans déplacer
python cli.py classer --regles     # liste les règles actives
python cli.py ingest --dry-run     # simule le tri de tri/input
python cli.py ingest               # tri réel : déplacer + indexer + verrouiller les sensibles (mode dossier)
python cli.py ingest --mode-sensible fichier   # mode historique : .enc par fichier, non indexé
python cli.py kb search "..." --espace prive   # retrouve même les relevés triés en verrouille/
```

## Rapprochement entités dans l'ingestion classique (`cli.py ingest`)

Si aucune règle ne matche, l'ingestion interroge le rapprochement entités du
moteur de tri strict (`tri.py` : contacts et projets Hermes connus) **avant**
l'IA locale — une correspondance claire avec une entité connue est plus fiable
qu'un classement IA. Priorité complète : **1. règles perso → 2. règles par
défaut → 3. entités connues → 4. IA locale → 5. défaut sûr**.

- **Match clair** : classement dans une catégorie existante (`projets` / `clients`),
  aucun dossier nominatif créé, aucun fichier renommé à ce stade.
- **Doute** (confiance sous `TRI_MIN_CONFIDENCE_AXE`, écart sous
  `TRI_MIN_SCORE_GAP`, ou hésitation pro/privé niveau 1) : le fichier part
  **INTACT** (nom d'origine) dans le sas `tri/attente/validation/` avec un
  sidecar `.tri.json` au format du tri strict (`source: ingest-entites`,
  candidats + scores + propositions). Il est donc visible par
  `cli.py tri attente` (POURQUOI du doute) et tranché par `cli.py tri valider`
  (indexé exactement une fois, décision journalisée dans `tri/decisions.jsonl`).
- Les seuils et le doute pro/privé sont **les mêmes** que ceux du tri strict
  (`Config.TRI_MIN_CONFIDENCE_AXE`, `Config.TRI_MIN_SCORE_GAP`) : une seule
  calibration à maintenir.
- Le scheduler `ingest_dossier` (sans `tri_strict`) en bénéficie
  automatiquement : les correspondances ambiguës vont au sas au lieu d'un
  classement à l'aveugle.
- `cli.py ingest --dry-run` reste inchangé (aucun déplacement) ; l'IA locale
  n'est plus consultée quand une entité a matché (clair ou douteux).

## Tri strict (`cli.py tri`) — aucun dossier créé ni document indexé sans validation

Moteur complémentaire (`hermes_local/knowledge/tri.py`) pour un tri prudent :
Hermes (la CLI) est le **seul point d'entrée** pour créer et valider catégories
et sous-catégories — l'IA locale ne crée jamais de dossier à partir d'un mot-clé.

Priorisation : 1. règles perso (`regles_classement.json`) → 2. règles métiers par
défaut → 3. correspondance avec un contact/projet connu → 4. **validation si
doute** → 5. proposition de nouvelle catégorie → 6. secours `prive/autres`.

- **Seuils configurables** (`Config.TRI_MIN_CONFIDENCE` = 0.75,
  `Config.TRI_MIN_SCORE_GAP` = 0.15, surchargeables via
  `HERMES_TRI_MIN_CONFIDENCE` / `HERMES_TRI_MIN_SCORE_GAP`) : si la meilleure
  confiance est sous le seuil, ou si l'écart entre les deux meilleurs scores est
  inférieur au gap, le document passe en état `a_valider`.
- **Arbitrage** si plusieurs axes matchent : priorité stricte
  **Projet > Personne > Thème** pour le chemin physique ; les autres axes sont
  conservés en métadonnées (tags).
- **Structure cible** : `espace_pro/documents/Clients/<Prenom Nom>/`,
  `espace_pro/documents/Projets/<Nom>/`, `espace_prive/Personnes/<Nom>/<Identite|Banque_Fiscal|Sante|Paie>/`,
  `espace_prive/Projets/<Nom>/`, et le sas **`tri/attente/validation/`**
  (verrouillé chmod 700).
- **Comportement strict** : en cas de doute, aucun dossier n'est ajouté, aucune
  écriture dans un dossier non confirmé, aucune indexation — le document reste
  dans le sas `attente/validation/` (sidecar `.tri.json`, liste « à valider » ;
  idem pour le scheduler : `ingest_dossier` avec `{"tri_strict": true}`).
- **Sensibles** (fiscal/banque/paie/médical) : la protection existante est
  appliquée **dès l'analyse du sas** (verrouille/ verrouillé, ou `.enc` en mode
  `fichier`) — jamais de séjour non protégé dans le sas ; analyse 100 % locale,
  aucun contenu en clair dans les logs.
- **Nommage** des fichiers cibles : `AAAA-MM-JJ_Categorie_Emetteur.ext` (date du
  document si trouvée dans le contenu, sinon date du fichier).
- **Dédup SHA-256** (`tri/indexes.json`) : un document validé puis déplacé depuis
  le sas est indexé **exactement une seule fois**, sans réveiller le détecteur
  de nouveaux fichiers.

```bash
python cli.py tri analyser doc.pdf --no-ia --json   # propositions, sans rien déplacer
python cli.py tri traiter [--dossier DIR] [--dry-run] [--json]   # tri strict de tri/input
python cli.py tri attente [--json]                  # liste "à valider" (sas)
python cli.py tri valider <fichier> --dans "espace_pro/documents/Projets/Site Web"   # dossier EXISTANT
python cli.py tri valider <fichier> --categorie "Investissements" --espace pro       # créer la catégorie Y
python cli.py tri valider <fichier> --categorie administratif --espace prive --axe personne --nom Marie
python cli.py tri valider <fichier> --attente       # laisser en attente
python cli.py tri categorie add "Nom" --espace pro|prive [--axe projet|personne|theme]  # création explicite
```

États : `classe`, `a_valider`, `attente`, `nouvelle_categorie`.

### Points de vigilance verrouillés (décision pro/privé, calibration, sas, hash)

- **Niveau 1 explicite = l'espace pro/privé** : les MÊMES seuils de doute
  s'appliquent à ce premier niveau (meilleurs scores pro et privé proches ->
  `doute_espace`, état `a_valider`, propositions dans les deux espaces). Le
  niveau 2 (Projet > Personne > Thème) ne s'applique que DANS l'espace retenu.
- **Seuils par axe + calibration** : `Config.TRI_MIN_CONFIDENCE_AXE`
  (`{"projet": 0.60, "personne": 0.60, "theme": 0.75}`, env
  `HERMES_TRI_MIN_CONFIDENCE_AXE` en JSON) — un match exact sur un contact connu
  est plus fiable qu'un match flou sur un thème. Valeurs à calibrer sur un
  échantillon annoté de vrais documents ; la distribution des scores est
  journalisée dans `tri/scores.jsonl` pour retuner.
- **Sensibilité découplée du seuil de confiance** : `Config.TRI_SENSIBLE_MIN_SCORE`
  (0.3, env `HERMES_TRI_SENSIBLE_MIN_SCORE`) — détection à haut rappel : un seul
  mot-clé sensible suffit à protéger (verrouille/), quel que soit le score de
  classement.
- **Renommage uniquement au placement final** : un fichier en attente reste
  INTACT (nom d'origine) dans le sas. Date : du document si trouvée
  (`date_source="document"`), sinon date d'ingestion marquée
  `date_source="ingestion"`. Collision -> suffixe `_02`, nom d'origine conservé
  en métadonnée `nom_original`.
- **Cycle de vie du sas** : TTL `Config.TRI_ATTENTE_TTL_JOURS` (30 j, env
  `HERMES_TRI_ATTENTE_TTL_JOURS`) avec alerte dans `cli.py tri attente`
  (qui affiche aussi le POURQUOI du doute : candidats + scores) ; `cli.py tri
  purger` déplace les expirés vers `prive/autres` — jamais de suppression.
  Logs du moteur au hash uniquement (test : aucun nom de fichier en clair).
- **Hash** : stabilité du fichier vérifiée AVANT (anti hash prématuré :
  `Config.TRI_FICHIER_STABLE_S`, fichier instable laissé dans l'entrée) ;
  registre persistant `tri/indexes.json` (survit aux redémarrages) ; vrai
  doublon = copie + suffixe + référence croisée `doublon_de`, indexé une fois.
- **Audit + boucle de retour** : chaque décision journalisée dans
  `tri/decisions.jsonl` (règle, scores, seuils, `version=tri-strict/1`) ;
  `cli.py tri reclasser <fichier> --dans <dossier existant> [--regle-categorie C
  --regle-espace pro|prive --mot-cle m ...]` reclassifie un document déjà classé
  (registre mis à jour) et alimente `regles_classement.json`.

```bash
python cli.py tri attente [--ttl-jours N] [--json]   # pourquoi du doute + alertes TTL
python cli.py tri purger [--ttl-jours N] [--dry-run]  # expirés -> prive/autres
python cli.py tri reclasser <fichier> --dans "espace_pro/documents/Projets/Site Web" \
    --regle-categorie projets --regle-espace pro --mot-cle "site web"
```
