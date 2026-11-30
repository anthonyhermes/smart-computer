# Charter d'Utilisation du Pipeline IA Local (RGPD)

## 1. Objet et périmètre

Ce charter définit les règles d'utilisation du pipeline IA local dédié au traitement automatique de documents techniques et scientifiques dans le domaine du traitement des eaux.

**Objectif :** Automatiser l'extraction, la classification, l'indexation et la recherche de documents techniques (PDF, XLSX) dans un environnement 100% local, à faible coût et conforme au RGPD.

**Périmètre d'activité :**
- Batch d'environnel 2+ documents/semaine
- 20 fichiers initiaux (volumétrie croissante)
- Langues : FR/EN/PT/ES
- Niveaux de sensibilité : A (confiné), B (anonymisé), C (public)

---

## 2. Architecture et environnement

### 2.1 Matériel

| Composant | Spécification | Rôle |
|-----------|---------------|------|
| CPU | Intel i7-1255U (10 cœurs) | Extraction, classification, embedding |
| Mémoire | 16 Go (15,7 Go utilisables) | Traitement des documents |
| GPU | Intel Iris Xe (non utilisable) | Non utilisé par l'IA locale |
| Disque | 477 Go total, ~72 Go libres | Stockage des données et index |

### 2.2 Logiciels

| Logiciel | Version | Rôle |
|----------|---------|------|
| Ollama | v0.40.14 (service) | Modèles LLM et embeddings |
| Qwen2.5:3b-instruct-q4_K_M | 1.9 Go | Classification, extraction de contenu |
| bge-m3 | 1.2 Go | Embeddings multilingues |
| Tesseract 5 | v5.4.0 | OCR pour documents numérisés |
| PyMuPDF (fitz) | - | Extraction de texte PDF |
| Openpyxl | - | Lecture de fichiers XLSX |
| ChromaDB | v1.5.9 | Stockage et recherche sémantique |
| SQLite | - | Base de données de gestion |

---

## 3. Règles de confidentialité et RGPD

### 3.1 Niveaux de classification

| Niveau | Description | Règles de traitement |
|--------|-------------|----------------------|
| **A** | Données personnelles, données financières réglementées | 100% local, aucun cloud, chiffrement au repos, aucun transfert externe |
| **B** | Données confidentielles (internes) | Traitement local, anonymisation partielle, logs sans contenu |
| **C** | Documents techniques publiques | Traitement sans restriction, accord cloud possible |

### 3.2 Mesures de sécurité

- **Chiffrement disque :** BitLocker actif (configuration d'origine)
- **Swap :** Désactivé (pas de données sensibles en mémoire swap)
- **Unsaved OneDrive :** Dossiers sensibles exclus de la synchro OneDrive
- **Stockage :** Manifestes dans `IA-documents/`, jamais sur OneDrive
- **Logs :** Pas de contenu documentaire dans les logs (seulement métadonnées)
- **Nettoyage :** Fichiers temporaires dans `05_tmp/` supprimés après traitement

### 3.3 Gestion des rejets

Aucune donnée sensible n'est envoyée à l'extérieur du poste de travail. L'infrastructure est totalement isolée du réseau.

---

## 4. Procédure de traitement

### 4.1 Ajout de nouveaux documents

1. **Copier les fichiers** dans `01_inbox/`
2. **Créer le fichier manifeste** `.meta.json` :
   - `niveau` : A, B ou C
   - `perimetre` : P1, P2 ou P3
   - `source` : chemin source (optionnel)
   - `date_document` : date de création (optionnel)
   - `langue` : liste des langues [FR, EN, PT, ES]
   - `sha256` : hachage SHA256 du fichier
   - `taille_octets` : taille du fichier
3. **Exécuter le pipeline** :
   ```bash
   cd IA-documents
   python pipeline.py
   ```
   ou en mode estimation :
   ```bash
   python pipeline.py --estimer
   ```

### 4.2 Flux de traitement

```
01_inbox/ → extraction → classification LLM → indexation ChromaDB → résultats SQLite
```

### 4.3 Nettoyage automatique

- `05_tmp/` : fichiers temporaires supprimés après chaque exécution
- `02_processed/` : fichiers traités déplacés après succès
- `03_index/` : index ChromaDB persistants

---

## 5. Gestion des erreurs et incidents

### 5.1 Types d'erreurs courantes

| Erreur | Cause | Réponse |
|--------|-------|---------|
| `Mémoire insuffisante` | RAM < 4 Go libre | Réduire le batch ou fermer autres applications |
| `Espace disque insuffisant` | < 15 Go libres | Libérer de l'espace disque |
| `Ollama ne répond pas` | Service arrêté | Redémarrer le service Ollama |
| `PDF corrompu` | Fichier invalide | Exclure manuellement, signaler |
| `OCR échec` | Tesseract non configuré | Vérifier `tessdata_dir` dans config.yaml |

### 5.2 Sécurité

Tout problème de sécurité ou de fuite de données doit être signalé immédiatement à l'utilisateur.

---

## 6. Gestion des rôles et responsabilités

| Rôle | Responsabilité |
|------|------------------|
| Utilisateur | Validation des documents, classification, gestion des rejets |
| Administrateur | Mise à jour du pipeline, sauvegardes, surveillance |
| Audit | Vérification du respect du RGPD et des règles de confidentialité |

---

## 7. Conservation et retirage

- **Conservation :** Documents conservés à vie (retrait annuel automatique)
- **Retrait :** Chaque utilisateur peut retirer son document via l'interface de gestion
- **Suppression :** Fichiers et index supprimés conformément au RGPD

---

## 8. Évolutions futures prévues

- Intégration de fichiers supplémentaires dans les flux (images, TXT, RTF)
- Amélioration de la précision de la classification multilingue
- Interface utilisateur de gestion des documents
- Système de rappel automatique pour vérifications annuelles

---

## 9. Période d'application

Ce charter est valable à compter de la validation du pipeline IA local. Il sera révisé annuellement ou en cas de changement structurel important.

---

## 10. Signatures de validation

| Rôle | Nom | Signature | Date |
|------|-----|-----------|------|
| Utilisateur | | | |
| Administrateur | | | |
| Audit | | | |

*(À compléter par les parties prenantes lors de la mise en œuvre)*
