# Arborescence de tri des documents (Mermaid)

Section **tri** dédiée : entrée unique `~/.hermes_local/tri/input/` (l'ancienne
`~/.hermes_local/inbox/` est migrée automatiquement par `cli.py init` / `ingest`),
puis tri automatique par `cli.py ingest` : extraction du contenu → classification
(règles perso prioritaires, puis règles par défaut, puis IA 100 % locale) →
déplacement pro/privé → indexation KB par espace → protection des sensibles.

**Documents sensibles (fiscal, banque, paie, médical) — mode par défaut `dossier`**
: le fichier part **en clair** dans `espace_prive/verrouille/<categorie>/` dont le
**dossier est verrouillé (chmod 700)** — le verrouillage porte sur le dossier, pas
sur chaque document — et il est **indexé dans la KB privée** (`hermes_kb_prive`) :
il reste donc accessible une fois trié (ouverture directe + `kb search --espace prive`).
Mode historique `fichier` (`cli.py ingest --mode-sensible fichier` ou
`HERMES_SENSIBLE_MODE=fichier`) : chiffrement `.enc` par fichier, non indexé.

Catégories affichées = règles actives (`ingestion.toutes_regles()`) au moment de la
génération ; les règles perso (`~/.hermes_local/regles_classement.json`) ajoutent
des catégories et des dossiers (`cli.py init`) à la volée.

```mermaid
flowchart TD
    INBOX["📥 TRI / entrée unique<br/>~/.hermes_local/tri/input/<br/>dépôt manuel, scan --copier-inbox ou scheduler ingest_dossier"]

    INBOX --> EXT["1 · EXTRACTION du contenu<br/>PDF / DOCX / PPTX / HTML / TXT / MD<br/>OCR RapidOCR (pack latin) si PDF scanné ou image<br/>classement sur le CONTENU, pas sur le nom"]

    EXT --> RULES{"2 · RÈGLES par mots-clés et racines<br/>sur contenu + nom de fichier<br/>1. perso prioritaires : regles_classement.json<br/>2. défaut : REGLES de ingestion.py"}
    RULES -->|"meilleur score > 0"| CLS[/"espace · catégorie · sensible<br/>méthode : mots-clés"/]
    RULES -->|"aucun match"| IA["🧠 IA locale Ollama UNIQUEMENT<br/>garde-fou 100 % local, jamais d'API externe"]
    IA -->|"JSON valide"| CLS
    IA -->|"échec ou texte vide"| DEF["🛡️ défaut sûr<br/>prive / autres / non sensible"]
    DEF --> CLS

    CLS --> SENS{"sensible ?<br/>fiscal · banque · paie · médical<br/>ou règle perso sensible = true"}
    SENS -->|"non"| MOVE
    SENS -->|"oui · mode dossier (défaut)"| LOCK["🔒 4 · DOSSIER VERROUILLÉ<br/>espace_prive/verrouille/&lt;categorie&gt;/<br/>chmod 700 sur le dossier<br/>fichier EN CLAIR, accessible<br/>indexé dans hermes_kb_prive"]
    SENS -->|"oui · mode fichier (--mode-sensible fichier)"| ENC["🔐 chiffrement au repos<br/>.enc via LocalCrypto (Fernet)<br/>clé maîtresse ~/.hermes_local/.master_key (chmod 600)<br/>clair supprimé de l'entrée<br/>NON indexé (kb add manuel possible)"]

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
