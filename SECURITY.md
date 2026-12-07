# Politique de sécurité — Hermes Local (smart-computer)

Hermes Local est un assistant **100 % local** : vos documents, clés et modèles
ne quittent jamais votre machine par défaut. Cette page explique comment
signaler une vulnérabilité de manière responsable.

## Divulgation responsable (responsible disclosure)

**Ne créez PAS d'issue publique** pour une vulnérabilité.

- **Contact** : ouvrez un **Security Advisory privé** sur ce dépôt :
  <https://github.com/anthonyhermes/smart-computer/security/advisories/new>
  (onglet *Security* → *Report a vulnerability*). C'est le canal préféré, chiffré
  et suivi.
- **Délai de réponse** : accusé de réception sous **72 h** (3 jours), puis un
  diagnostic et, si la faille est confirmée, un correctif ou une mesure
  d'atténuation dans les meilleurs délais. Nous visons un correctif publié
  avant toute divulgation publique, sauf urgence.
- **Crédit** : avec votre accord, vous serez cité·e dans les notes de release
  du correctif (demandez explicitement l'anonymat sinon).
- **Bounty** : projet personnel sans programme de récompense ; un merci public
  et une mention dans `docs/RELEASES.md`.

## Périmètre

**Dans le périmètre** (à signaler) :

- Exécution de code ou fuite de secrets via la **sandbox** (`hermes_local/securite/sandbox.py`, niveaux `basic`/`strict`) ;
- **Chiffrement** de l'espace privé (`hermes_local/securite/crypto.py`, vault, backups) ;
- **API loopback** (`hermes_local/core/...` serveur local : bind, token, rate-limit, CORS) ;
- Fuite de données personnelles via cache, logs, mémoire ou base de connaissances ;
- **Prompt injection** transformé en action dangereuse (écriture de fichiers, exécution de code) ;
- Signature/intégrité des releases (voir `scripts/verify_release.sh` et le workflow `release.yml`).

**Hors périmètre** (merci de ne pas les signaler comme vulnérabilités) :

- Accès **physique** à la machine, compte **root/administrateur**, ou side-channels matériels : voir les limites dans [docs/securite/modele-de-menace.md](docs/securite/modele-de-menace.md) ;
- Déni de service purement local (plantage de son propre processus) ;
- Vulnérabilités de dépendances tierces déjà suivies par `pip-audit` dans la CI (job `security`) — signalez-les plutôt en amont ;
- Comportement « l'assistant a fait une bêtise » sans faille de sécurité mesurable.

## Bonnes pratiques côté utilisateur

- Gardez la branche à jour (`scripts/update.sh`) : les correctifs de sécurité passent par les releases signées (`SHA256SUMS` + signature cosign/GPG) ;
- Vérifiez une release localement : `./scripts/verify_release.sh SHA256SUMS` ;
- Ne partagez jamais `.hermes_local/.master_key`, `.api_token` ou vos clés API ;
- Le code généré par un LLM est exécuté en niveau `strict` (confinement OS) ou refusé — voir [ADR-0007](docs/adr/0007-sandbox-strict.md).

## Modèle de menace

Voir [docs/securite/modele-de-menace.md](docs/securite/modele-de-menace.md) pour les actifs, adversaires et limites, et les décisions d'architecture liées : [ADR-0001](docs/adr/0001-architecture-quatre-couches.md) à [ADR-0007](docs/adr/0007-sandbox-strict.md).
