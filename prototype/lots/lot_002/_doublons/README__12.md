# Traitement des Eaux — Base documentaire RAG

Arborescence conçue pour l'indexation et la récupération augmentée (RAG) de documents techniques sur le traitement des eaux.

---

## Structure des dossiers

### 01_Normes_Reglementation
Documents réglementaires et normatifs de référence.
- **Directives_Europeennes** — Directives EU (ex. 2020/2184 eau potable, 91/271 eaux usées)
- **Legislation_Nationale** — Lois, décrets, arrêtés nationaux (Code de la santé publique, etc.)
- **Normes_ISO_EN** — Normes ISO et EN relatives à la qualité et au traitement des eaux
- **Arretes_Circulaires** — Arrêtés préfectoraux, circulaires ministérielles

### 02_Fiches_Techniques
Documentation technique des équipements, produits et procédés.
- **Equipements/**
  - `Filtration_Membranes` — UF, NF, OI, filtres à sable, cartouches
  - `Desinfection_UV_Chloration` — Lampes UV, chlorateurs, ozonateurs
  - `Pompes_Hydraulique` — Pompes doseuses, surpresseurs, vannes
  - `Instrumentation_Capteurs` — pH-mètres, turbidimètres, débitmètres, sondes
- **Produits_Chimiques/**
  - `Coagulants_Floculants` — Sulfate d'aluminium, FeCl3, polyélectrolytes
  - `Desinfectants_Oxydants` — Chlore, hypochlorite, dioxyde de chlore, ozone
  - `Reactifs_Laboratoire` — Réactifs d'analyse, étalons
- **Procedes/**
  - `Traitement_Physique` — Décantation, filtration, tamisage, flottation
  - `Traitement_Chimique` — Coagulation-floculation, neutralisation, oxydation
  - `Traitement_Biologique` — Boues activées, bioréacteurs, lagunage

### 03_Procedures_Manuels
Documents opérationnels et de maintenance.
- **Modes_Operatoires** — Procédures étape par étape, instructions de travail
- **Manuels_Exploitation** — Manuels constructeurs, guides d'exploitation
- **Plans_Maintenance** — Gammes de maintenance préventive et curative
- **Securite_HSE** — Fiches de données sécurité (FDS), protocoles HSE, EPI

### 04_Eau_Potable
Documents spécifiques à la production et distribution d'eau potable.
- **Captage_Production** — Ressources, forages, stations de traitement AEP
- **Distribution_Reseau** — Réseau de distribution, réservoirs, surpression
- **Controle_Qualite** — Plans de contrôle sanitaire, résultats analyses

### 05_Eaux_Usees
Documents relatifs à l'assainissement et au traitement des eaux résiduaires.
- **Collecte_Assainissement** — Réseaux, postes de refoulement, déversoirs
- **STEP_Boues_Activees** — Stations d'épuration, filières boues, biogaz
- **Rejet_Milieu_Naturel** — Arrêtés de rejet, suivi milieu récepteur

### 06_Eaux_Industrielles
Documents pour le traitement des eaux dans les procédés industriels.
- **Eau_de_Process** — Eau déminéralisée, eau ultra-pure, eau de refroidissement
- **Traitement_Effluents** — Traitement avant rejet, prétraitement
- **Recyclage_Reutilisation** — Circuits fermés, réutilisation des eaux traitées

### 07_Eaux_Pluviales_Surface
Gestion des eaux pluviales et des eaux de surface.
- **Gestion_Eaux_Pluviales** — Bassins de rétention, noues, toitures végétalisées
- **Traitement_Eaux_Surface** — Captages superficiels, rivières, lacs

### 08_RAG_Metadata
Répertoire réservé aux fichiers de métadonnées pour le pipeline RAG.
- Index de documents, mappings de chunks, configurations d'embedding

---

## Bonnes pratiques de nommage pour le RAG

Pour optimiser la récupération par votre système RAG, nommez vos fichiers selon ce format :

```
[CODE_DOMAINE]_[SUJET]_[VERSION/DATE].pdf
```

Exemples :
- `EP_Norme_NF_EN_15883_Filtration_v2024.pdf`
- `EU_Directive_2020-2184_EauPotable.pdf`
- `FT_Filtre_Sable_Rapid_Constructeur_A.pdf`
- `PO_ModeOp_Chloration_Station_Nord_v3.pdf`

---

*Base créée le 2026-04-19 — Traitement des Eaux RAG*
