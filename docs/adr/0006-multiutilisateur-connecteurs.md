# ADR-0006 — Profils séparés et connecteurs locaux en lecture seule (C20, Lot 6)

Statut : proposé (P2 étude + prototype, P3 opérationnel). Date : Lot 6.

## Contexte
Extension à plusieurs profils/utilisateurs et à des sources externes locales (fichiers, calendrier, e-mail).

## Décision (P2)
- **Séparation stricte par profil** : chiffrement indépendant, contrôles d'accès, versions documentaires, espaces séparés.
- **Connecteurs en LECTURE SEULE d'abord** (surface d'attaque minimale) : `hermes_local/connecteurs/` avec permissions granulaires par connecteur et journal d'audit de chaque accès.
- Le multi-utilisateur opérationnel (P3) s'appuie sur ce prototype + signature des skills (C10).

## Conséquences
Aucun connecteur d'écriture avant validation explicite ; chaque accès est journalisé.
