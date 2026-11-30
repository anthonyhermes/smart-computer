# Kit de collecte ICPE → intégration hermes_local

## Objectif

Récupérer, pour un département donné, la liste des installations classées ICPE
(régimes **Autorisation** et **Enregistrement** uniquement — pas les déclarations D/DC)
et leurs documents publics : arrêtés préfectoraux (autorisation, prescriptions
complémentaires, mises en demeure), fiches Seveso, et en option les rapports
d'inspection. Ces PDF/CSV passent ensuite par le flux classique hermes_local :
extraction/OCR → règles de classement → KB ChromaDB.

## Sources (publiques, sans compte)

| Donnée | Source |
|---|---|
| Communes du département | API Géo — `https://geo.api.gouv.fr/communes?codeDepartement=XX` |
| Installations par commune (rubriques, régime, Seveso, documents) | API Géorisques — `https://www.georisques.gouv.fr/api/v1/installations_classees?code_insee=XXXXX&page_size=100&page=N` |
| Document individuel (PDF) | `documentsHorsInspection[].urlFichier` → `https://www.georisques.gouv.fr/webappReport/ws/installations/document/<id>` |
| Base nationale complète (CSV/SHP, métropole + DROM) | data.gouv.fr — *Base des installations classées ICPE* ; Géorisques — base *Installations industrielles* (export par département, maj quotidienne) |

## Utilisation

```bat
python icpe/collecte_icpe.py --dept 38 --sortie C:/icpe
python icpe/collecte_icpe.py --dept 38 --sortie C:/icpe --tout          REM + rapports d'inspection
python icpe/collecte_icpe.py --dept 01 --sortie C:/icpe_test --max-communes 3   REM test rapide
```

- Script **stdlib uniquement** (Python 3.8+, aucune dépendance à installer).
- Durées indicatives : 1–3 min d'énumération des communes, puis 30 min à 2 h de
  téléchargements selon le département → lancer en nocturne.
- **Reprise idempotente** : relancer la commande après un incident ne retélécharge
  rien de déjà acquis (les fichiers existants sont ignorés).

## Arborescence produite

```
C:/icpe/
├── icpe_dept38_index.csv     # 1 ligne / installation A/E : siret, raison sociale, adresse,
│                             #   commune, régime, Seveso, état, rubriques (num|nature|alinéa|regime|qte)
├── manifest/<siret>.json     # fiche complète Géorisques (documents + rubriques + inspections)
├── docs/*.pdf                # arrêtés et documents téléchargés
└── collecte_icpe.log         # journal
```

## Intégration hermes_local (pipeline de tri)

1. **Déposer par lots** : copier `C:/icpe/docs/` par paquets (ex. 100 PDF) dans
   `~/.hermes_local/tri/input/`, puis lancer l'ingest par lot :
   ```bat
   .venv\Scripts\python.exe cli.py ingest --dossier tri/input --use-ia False
   ```
   - `use_ia=False` en masse (règles mots-clés d'abord, pas d'appel Ollama par doc).
   - Lots avec checkpoint : en cas d'arrêt, le registre `tri/indexes.json` (SHA-256)
     rend la reprise idempotente — Fix 1b déplace les doublons en `_doublons`.
2. **Règle de classement dédiée** (déjà ajoutée à `~/.hermes_local/regles_classement.json`) :
   espace `pro`, catégorie `reglementation-icpe`, mots-clés :
   `icpe`, `installation classée`, `arrêté préfectoral`, `rubrique`, `seveso`, `géorisques`.
   → les arrêtés se placent automatiquement dans `espace_pro/reglementation-icpe/`.
3. **Scans géants** (vieux arrêtés scannés) : le pipeline les oriente vers
   `prototype/_ocr_lourd/` pour OCR nocturne (RapidOCR/OpenVINO).
4. **Vérification** : `cli.py kb search "arrêté préfectoral <société>" --espace pro`
   doit retrouver les chunks ingérés.

## Limites honnêtes

- La base Géorisques ne couvre que les régimes **A** et **E** (pas D/DC).
- Une partie du stock historique d'arrêtés n'est **pas numérisée** : pour ces
  derniers, seule une demande de copie à la préfecture ou à la DREAL le permet.
- Certaines préfectures/DREAL publient aussi leurs arrêtés sur leur propre site
  (très inégal selon les départements) — à compléter au cas par cas.
