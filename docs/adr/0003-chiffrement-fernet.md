# ADR-0003 — Fernet (AES-128-CBC + HMAC) pour le chiffrement local

Statut : accepté. Date : v0.6.

## Contexte
Fichiers sensibles, vault, cache (C1), sauvegardes : besoin d'un chiffrement authentifié, local, sans nouvelle dépendance lourde.

## Décision
`cryptography` (Fernet), clé maître dans `.hermes_local/.master_key` (chmod 600), alternative par mot de passe (PBKDF2-HMAC-SHA256). libsodium reste une option documentée non retenue pour l'instant. Le chiffrement intégral de la base cache (SQLCipher) est reporté à décision ultérieure (C1).

## Conséquences
Rotation de clé = re-chiffrement des entrées `enc=1` (C5) ; jamais de clé dans le dépôt.
