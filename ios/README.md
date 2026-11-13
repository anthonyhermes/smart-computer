# Hermes Local — app iPhone (iOS 16+, TestFlight)

App iOS **100 % locale** qui embarque le cœur de Hermes Local sur iPhone (testée sur
simulateur **iPhone 14**) : espaces **pro / privé**, tâches, notes, agenda, base de
connaissances avec recherche plein texte, et **coffre de mots de passe chiffré**.

Principes (non négociables, comme sur PC) :

- **Aucun réseau** : l'app n'effectue aucune requête HTTP. Aucune donnée ne quitte l'iPhone.
- **Aucune dépendance tierce** : uniquement des frameworks Apple (SwiftUI, SQLite3 système, CryptoKit, Keychain, UIKit).
- **Chiffrement** : AES-256-GCM (`CryptoKit`), clé maîtresse 256 bits générée à la première
  utilisation et stockée dans le **Keychain** (`kSecAttrAccessibleWhenUnlockedThisDeviceOnly`,
  non sauvegardée dans iCloud). Le dossier de la base a la **Data Protection** classe `complete`.
- **Espace privé chiffré au repos** : tout le contenu de l'espace privé est scellé avant écriture
  en base et n'est déchiffré qu'en mémoire. L'index plein texte **FTS5 n'existe que pour l'espace
  pro** : aucun contenu privé n'est jamais indexé en clair.
- **Export chiffré** : `.hlbak` = JSON des tables scellé en AES-256-GCM (transmissible par AirDrop /
  mail / iCloud, illisible sans la clé de l'appareil).

> iPhone 14 (A16) n'est **pas** éligible à Apple Intelligence : cette v0 n'embarque donc **pas de
> LLM on-device**. La recherche dans la base de connaissances est un **plein texte local (FTS5)** ;
> le chat avec modèle local reste sur le PC (Ollama), Hermes (NOUS) restant l'interface.

## Arborescence

```
ios/
├── project.yml                  # spec XcodeGen → génère HermesLocal.xcodeproj (non versionné)
├── PrivacyInfo.xcprivacy        # manifeste de confidentialité (aucune collecte, aucun tracking)
├── README.md                    # ce guide
├── HermesLocal/                 # sources de l'app (SwiftUI)
│   ├── HermesLocalApp.swift     # entrée @main + onglets + sélecteur Pro/Privé
│   ├── Modeles.swift            # Espace, statuts, entités, format d'export
│   ├── BaseDeDonnees.swift      # wrapper SQLite3 système (schéma, requêtes préparées)
│   ├── Depot.swift              # CRUD + chiffrement par espace + FTS5 + export/import .hlbak
│   ├── Chiffrement.swift        # AES-256-GCM + clé Keychain
│   ├── ModeleApp.swift          # état partagé (espace courant, depot)
│   └── Vues/                    # Tâches, Notes, Agenda, Connaissances, Coffre, Réglages
└── HermesLocalTests/            # tests XCTest (base en mémoire, Keychain du simulateur)
```

Correspondance avec le PC : `taches.py` ↔ Tâches · `notes` ↔ Notes · `agenda.py` ↔ Agenda ·
`knowledge_base.py` ↔ Connaissances (FTS5 local au lieu d'embeddings) · `crypto.py` ↔
Chiffrement (AES-GCM natif au lieu de Fernet) · `vault.py` ↔ Coffre.

## Générer le projet Xcode (sur le Mac)

```bash
brew install xcodegen
cd ios
xcodegen generate        # crée HermesLocal.xcodeproj (ignoré par git)
open HermesLocal.xcodeproj
```

Dans Xcode : sélectionne ton **équipe Apple** (Signing & Capabilities, "Automatically manage
signing"), laisse la cible de déploiement à **iOS 16.0**, puis lance sur ton iPhone 14
branché en USB (ou en Wi-Fi après appairage) : *Product > Run*.

## Tests

```bash
cd ios
xcodebuild test -scheme HermesLocal -destination 'platform=iOS Simulator,name=iPhone 14'
```

Les tests (`HermesLocalTests/`) couvrent : chiffrement AES-GCM (aller-retour, altération
refusée), stockage privé chiffré au repos, absence d'index FTS en clair pour le privé,
recherche FTS5 pro, coffre chiffré, et export/import `.hlbak` chiffré. Ils tournent aussi
en CI (voir `.github/workflows/ios.yml`, runner `macos-15`, simulateur iPhone 14).

## Déployer sur TestFlight (pas à pas)

TestFlight exige un **compte Apple Developer Program** (99 $/an) — aucun moyen de distribuer
une app iOS perso sans ce compte.

1. **App Store Connect** ([appstoreconnect.apple.com](https://appstoreconnect.apple.com)) :
   crée l'app « Hermes Local », avec le bundle ID **`com.anthonyhermes.hermeslocal`**
   (identique à `project.yml`). Aucun capability spéciale n'est nécessaire.
2. **Conformité export** : l'app utilise uniquement les API de chiffrement **standard d'Apple**
   (CryptoKit AES-GCM, Keychain, Data Protection), déclarée via
   `ITSAppUsesNonExemptEncryption = false` dans l'Info.plist générée → **pas de review export**
   (répondre « Non » à la question de chiffrement non exempt).
3. **Archive** dans Xcode : destination *Any iOS Device (arm64)*, *Product > Archive*, puis
   *Distribute App > App Store Connect > Upload* (ou l'app **Transporter**).
4. **Build** : après traitement (quelques minutes), le build apparaît dans
   *App Store Connect > Hermes Local > TestFlight*.
5. **Testeurs** :
   - **Internes** (jusqu'à 100, rôles App Store Connect) : installent immédiatement.
   - **Externes** (jusqu'à 10 000, ex. toi-même sur iPhone 14) : soumis à la **Beta App Review**
     (remplir description, captures d'écran, coordonnées de contact ; délai ~1–2 jours).
6. **Installation** : le testeur installe l'app **TestFlight** depuis l'App Store, accepte
   l'invitation, puis installe le build. Les mises à jour sont notifiées dans TestFlight ;
   un build **expire après 90 jours** (pousser un nouveau build = incrémenter
   `CURRENT_PROJECT_VERSION` dans `project.yml`).

### Upload en CI (optionnel)

Le job `upload-testflight` de [`.github/workflows/ios.yml`](../.github/workflows/ios.yml)
(se déclenche manuellement, `workflow_dispatch`) archive et upload via `xcrun altool`.
Secrets GitHub à créer (App Store Connect > Users and Access > Keys, rôle **App Manager**,
télécharger la clé `.p8` une seule fois) :

- `APP_STORE_CONNECT_API_KEY_ID` (Key ID)
- `APP_STORE_CONNECT_API_ISSUER_ID` (Issuer ID)
- `APP_STORE_CONNECT_API_KEY_B64` (contenu de la clé `.p8` encodé en base64)
- `APPLE_TEAM_ID` (Team ID, pour l'export)

La signature en CI nécessite d'installer le certificat de distribution et le profil
(ex. via `fastlane match` ou des secrets de certificats) — non inclus dans cette v0.

## Limites connues (v0)

- Pas de synchronisation automatique avec le PC : export/import manuel `.hlbak` chiffré (Réglages).
- Pas de LLM on-device (iPhone 14 non éligible Apple Intelligence) : recherche FTS5 locale uniquement.
- Pas de notifications locales pour l'agenda (ajoutable via `UserNotifications`).
- Pas d'import `.ics` / Obsidian / Todoist (dispo côté PC dans `imports.py` / `agenda.py`).
