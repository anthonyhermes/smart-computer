# Modèle de menace — Hermes Local (1 page)

Document de référence pour les signalements : [SECURITY.md](../SECURITY.md) (racine).
Décisions d'architecture liées : ADR-0001 à ADR-0007 dans [docs/adr/](../adr/).

## Actifs (ce qu'on protège)

| Actif | Où | Protection |
| --- | --- | --- |
| Documents et données personnelles (espace privé, vault, finances, journal) | `<smart-computer>/.hermes_local/` | Chiffrement Fernet/AES (`securite/crypto.py`, ADR-0003), clé maître chmod 600 |
| Clés API (MISTRAL_API_KEY, etc.) | Variables d'environnement uniquement | Jamais dans le dépôt, jamais dans les logs ; retirées de l'env de la sandbox |
| Intégrité du code exécuté | `securite/sandbox.py` | Niveaux `basic`/`strict` (ADR-0007) : rlimits, socket bloqué, filtre AST, confinement OS |
| API loopback (port 11435) | Serveur local | bind 127.0.0.1, token obligatoire, contrôle du Host, pas de CORS, rate-limit |
| Intégrité des releases | Assets des tags `v*` | `SHA256SUMS` + signature cosign (OIDC keyless) ou GPG, vérifiable via `scripts/verify_release.sh` |
| Confidentialité des prompts envoyés à une API distante (opt-in) | `espace_prive/veille/api_calls.jsonl` | Hash du prompt, jamais le contenu |

## Adversaires (menaces prises en compte)

1. **Malware local** : un autre processus sur la machine tente de lire les
   données chiffrées ou d'espionner l'API loopback → chiffrement au repos,
   token par requête, bind loopback strict.
2. **LLM hostile / prompt injection** : un document ou une page web contient
   des instructions visant à faire exécuter du code ou exfiltrer des secrets
   → code LLM exécuté uniquement en niveau `strict` (ou refusé, SandboxError),
   sandbox sans réseau ni secrets, résultats tagués `source="llm"` (ADR-0007).
3. **Dépendance compromise** (supply chain) : une dépendance pip modifiée
   → `pip-audit` en CI (job `security`), gitleaks (pas de secrets commités),
   planchers `>=` documentés, stockage vectoriel local uniquement.
4. **Exfiltration** : fuite de données via cache, logs, mémoire ou base de
   connaissances → env réduit dans la sandbox, pas de réseau, logs sans
   contenu sensible, rétention locale.

## Limites (hors modèle de menace)

- **Accès physique** à la machine ou compte **root/administrateur** : un
  attaquant avec ces accès peut tout lire (mémoire, disque, processus) —
  aucune application locale ne peut s'en défendre seule.
- **Side-channels matériels/temporels** (Spectre & co.) : hors périmètre.
- Le **filtre AST n'est pas une frontière de sécurité** (contournable) : le
  confinement réel est le sous-processus + rlimits + (niveau `strict`)
  confinement OS. Voir ADR-0007.
- Le chiffrement protège au repos ; une session déverrouillée expose les
  données en mémoire vive.

## Procédure de divulgation

1. **Ne pas ouvrir d'issue publique.** Signaler en privé via
   <https://github.com/anthonyhermes/smart-computer/security/advisories/new>.
2. Accusé de réception sous **72 h** ; diagnostic puis correctif publié
   (release signée) avant divulgation publique, sauf urgence.
3. Crédit du rapporteur dans les notes de release (sauf demande d'anonymat).

## Liens

- Politique : [SECURITY.md](../SECURITY.md) (racine), [.github/SECURITY.md](../../.github/SECURITY.md)
- ADR : [ADR-0001](../adr/0001-architecture-quatre-couches.md) (architecture),
  [ADR-0002](../adr/0002-stockage-vectoriel.md) (stockage vectoriel local),
  [ADR-0003](../adr/0003-chiffrement-fernet.md) (chiffrement),
  [ADR-0004](../adr/0004-fournisseurs-ia.md) (fournisseurs IA),
  [ADR-0005](../adr/0005-decoupage-core.md) (découpage core),
  [ADR-0006](../adr/0006-multiutilisateur-connecteurs.md) (profils/connecteurs),
  [ADR-0007](../adr/0007-sandbox-strict.md) (sandbox strict)
