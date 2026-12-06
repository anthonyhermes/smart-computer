# Spécification technique — C5 : clés et sauvegardes

Chantier C5 du [plan de développement](plan-developpement.md) (Lot 1).

## 1. Mesures

1. **Rotation de la clé maître** : `cli.py key rotate` — génère une nouvelle clé Fernet, re-chiffre `.master_key` et toutes les entrées `enc=1` du cache (C1) et le vault ; l'ancienne clé est conservée chiffrée (fichier `.master_key.old.enc`) jusqu'à confirmation manuelle.
2. **`backup --verify`** : restaure la sauvegarde chiffrée dans un répertoire temporaire jetable, compare les hash SHA-256 du manifeste (`securite/backup.py`), détruit le temporaire ; retourne OK/échec par fichier.
3. **Contrôle des permissions** : vérification que `.master_key`, `.api_token` sont en `chmod 600` (POSIX) ; alerte sinon.
4. **`hermes doctor`** (C16) intègre : lisibilité de la clé maître, permissions de `.hermes_local`, intégrité du dernier backup (`backup --verify` en lecture seule).

## 2. Fichiers concernés

- `hermes_local/securite/crypto.py` : utilitaire de re-chiffrement par lot.
- `hermes_local/securite/backup.py` : `verify()` (restauration à blanc en tmp).
- `hermes_local/securite/vault.py` : re-chiffrement du vault lors de la rotation.
- `hermes_local/cli.py` : sous-commandes `key rotate`, `backup verify`.

## 3. Scénarios de tests

- Rotation : toutes les entrées chiffrées restent déchiffrables avec la nouvelle clé ; l'ancienne clé seule échoue.
- `backup --verify` sur backup saine → OK ; sur backup corrompue (octet modifié) → détection par hash.
- Permissions 644 sur `.master_key` → alerte doctor.

## 4. Critères d'acceptation

100 % des scénarios de restauration testés réussissent ; 0 secret lisible hors `chmod 600` ; aucune régression des tests crypto/vault/backup existants.
