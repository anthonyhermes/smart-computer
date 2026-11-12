# Arborescence de tri des documents (Mermaid)

Pipeline `cli.py ingest` : inbox unique → extraction du contenu → classification
(règles perso prioritaires, puis règles par défaut, puis IA 100 % locale) →
déplacement pro/privé → indexation KB par espace (ou chiffrement `.enc` si sensible).

Catégories affichées = règles actives (`ingestion.toutes_regles()`) au moment de la
génération ; les règles perso (`~/.hermes_local/regles_classement.json`) ajoutent
des catégories et des dossiers (`cli.py init`) à la volée.

```mermaid
flowchart TD
    INBOX["📥 INBOX unique<br/>~/.hermes_local/inbox/<br/>dépôt manuel ou scheduler ingest_dossier"]

    INBOX --> EXT["1 · EXTRACTION du contenu<br/>PDF / DOCX / PPTX / HTML / TXT / MD<br/>OCR tesseract si PDF scanné ou image<br/>classement sur le CONTENU, pas sur le nom"]

    EXT --> RULES{"2 · RÈGLES par mots-clés et racines<br/>sur contenu + nom de fichier<br/>1. perso prioritaires : regles_classement.json<br/>2. défaut : REGLES de ingestion.py"}
    RULES -->|"meilleur score > 0"| CLS[/"espace · catégorie · sensible<br/>méthode : mots-clés"/]
    RULES -->|"aucun match"| IA["🤖 IA locale Ollama UNIQUEMENT<br/>garde-fou 100 % local, jamais d'API externe"]
    IA -->|"JSON valide"| CLS
    IA -->|"échec ou texte vide"| DEF["🛡️ défaut sûr<br/>prive / autres / non sensible"]
    DEF --> CLS

    CLS --> SENS{"sensible ?<br/>fiscal · banque · paie · médical<br/>ou règle perso sensible = true"}
    SENS -->|"non"| MOVE
    SENS -->|"oui"| ENC["🔒 4 · CHIFFREMENT au repos<br/>.enc via LocalCrypto (Fernet)<br/>clé maîtresse ~/.hermes_local/.master_key (chmod 600)<br/>clair supprimé de l'inbox<br/>NON indexé (kb add manuel possible)"]

    subgraph DEPL["3 · DÉPLACEMENT"]
        MOVE -->|"espace = pro"| DPRO["espace_pro / documents / (catégorie)"]
        MOVE -->|"espace = prive"| DPRIV["espace_prive / (catégorie)"]
        ENC --> DPRIV
    end

    DPRO --> KBPRO["5 · INDEXATION KB<br/>collection hermes_kb_pro<br/>métadonnées espace + catégorie"]
    DPRIV --> KBPRIV["5 · INDEXATION KB<br/>collection hermes_kb_prive"]

    KBPRO --> SEARCH["🔎 recherche : cli.py kb search / ask --espace pro|prive<br/>cli.py ingest --collection X force une collection unique"]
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
        CV_fiscal["fiscal (SENSIBLE : chiffré .enc, non indexé)"]
        CV_banque["banque (SENSIBLE : chiffré .enc, non indexé)"]
        CV_paie["paie (SENSIBLE : chiffré .enc, non indexé)"]
        CV_medical["medical (SENSIBLE : chiffré .enc, non indexé)"]
        CV_administratif["administratif"]
        CV_finances["finances"]
        CV_voyages["voyages"]
        CV_notes["notes"]
        CV_autres["autres (défaut sûr)"]
    end

    DPRO -.-> CATPRO
    DPRIV -.-> CATPRIV

    APERCU["👁️ aperçu sans déplacer :<br/>cli.py classer fichier.pdf [--no-ia]<br/>cli.py ingest --dry-run<br/>cli.py init crée l'arborescence · cli.py espaces l'affiche"]
    INBOX -.-> APERCU
```

## Commandes utiles

```bash
python cli.py init                 # crée l'arborescence pro/privé
python cli.py espaces              # affiche l'arborescence réelle (nb de fichiers)
python cli.py classer doc.pdf      # classe par le contenu, sans déplacer
python cli.py classer --regles     # liste les règles actives
python cli.py ingest --dry-run     # simule le tri de l'inbox
python cli.py ingest               # tri réel : déplacer + indexer + chiffrer
python cli.py kb search "..." --espace pro
```
