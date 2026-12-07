"""Commandes securite/vault/backup extraites de cli.py (chantier C7, premier domaine).

cli.py importe ces handlers : l'interface CLI reste identique.
"""
import json
import sys
from pathlib import Path


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def cmd_encrypt(args) -> int:
    from hermes_local.securite.crypto import LocalCrypto
    c = LocalCrypto(password=args.password)
    dst = c.encrypt_file(args.fichier, dst=args.sortie, password=args.password)
    print(f"Fichier chiffré : {dst}")
    return 0


def cmd_privacy(args) -> int:
    from hermes_local.securite.privacy import detect_pii, redact_pii, is_confidential
    if args.text:
        texte = args.text
        chemin = None
    elif args.fichier:
        chemin = args.fichier
        texte = Path(args.fichier).read_text(encoding="utf-8", errors="replace")
    else:
        print("Précisez --text ou --fichier", file=sys.stderr)
        return 2
    findings = detect_pii(texte)
    result = {
        "entree": chemin or "--text",
        "confidentiel": is_confidential(chemin) if chemin else False,
        "nb_pii": len(findings),
        "pii": findings,
    }
    if args.json:
        _print_json(result)
    else:
        print(f"Entrée : {result['entree']} — confidentiel : {result['confidentiel']}")
        print(f"PII détectées : {len(findings)} (valeurs masquées)")
        for f in findings:
            print(f"  - {f['type']} @ {f['position']} : {f['valeur_masquee']}")
        if args.redact:
            print("\nTexte redacté :")
            print(redact_pii(texte))
    return 0


def cmd_decrypt(args) -> int:
    from hermes_local.securite.crypto import BINARY_MAGIC, CryptoError, LocalCrypto
    c = LocalCrypto(password=args.password)
    try:
        if args.stdout:
            token = Path(args.fichier).read_text(encoding="ascii").strip()
            if token.startswith(BINARY_MAGIC.decode("ascii")):
                print("Fichier binaire : --stdout impossible, utilisez --sortie.", file=sys.stderr)
                return 2
            print(c.decrypt_text(token, password=args.password))
            return 0
        dst = c.decrypt_file(args.fichier, dst=args.sortie, password=args.password)
    except CryptoError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"Fichier déchiffré : {dst}")
    return 0


def cmd_grep_enc(args) -> int:
    """Recherche dans les fichiers chiffrés .enc : déchiffrement en mémoire, aucun clair n'est écrit."""
    import base64

    from hermes_local.core.config import Config
    from hermes_local.securite.crypto import BINARY_MAGIC, ENC_SUFFIX, CryptoError, LocalCrypto
    from hermes_local.knowledge.recherche import score_mots_cles

    c = LocalCrypto(password=args.password)
    dossier = Path(args.dossier) if args.dossier else Path(Config.PRIVE_DIR)
    if not dossier.is_dir():
        print(f"Dossier introuvable : {dossier}", file=sys.stderr)
        return 2
    trouve = []
    erreurs = 0
    binaires = 0
    for enc in sorted(dossier.rglob(f"*{ENC_SUFFIX}")):
        try:
            token = enc.read_text(encoding="ascii").strip()
            if token.startswith(BINARY_MAGIC.decode("ascii")):
                data = c.decrypt_bytes(base64.urlsafe_b64decode(token[len(BINARY_MAGIC):]),
                                       password=args.password)
                try:
                    texte = data.decode("utf-8")
                except UnicodeDecodeError:
                    binaires += 1
                    continue
            else:
                texte = c.decrypt_text(token, password=args.password)
        except (CryptoError, ValueError, OSError):
            erreurs += 1
            continue
        for i, ligne in enumerate(texte.splitlines(), 1):
            if score_mots_cles(args.requete, ligne) > 0:
                trouve.append({"fichier": str(enc), "ligne": i, "texte": ligne.strip()[:300]})
    if args.json:
        _print_json({"requete": args.requete, "dossier": str(dossier),
                     "resultats": trouve, "erreurs": erreurs, "binaires_ignores": binaires})
    else:
        for r in trouve:
            print(f"{r['fichier']}:{r['ligne']}: {r['texte']}")
        print(f"— {len(trouve)} ligne(s) trouvée(s) dans {dossier} "
              f"({erreurs} illisible(s), {binaires} binaire(s) ignoré(s))", file=sys.stderr)
    return 0


def cmd_decrypt_dir(args) -> int:
    """Déchiffre tous les .enc d'un dossier vers un répertoire de travail (défaut: temporaire 0700)."""
    import tempfile

    from hermes_local.securite.crypto import ENC_SUFFIX, CryptoError, LocalCrypto
    c = LocalCrypto(password=args.password)
    dossier = Path(args.dossier)
    if not dossier.is_dir():
        print(f"Dossier introuvable : {dossier}", file=sys.stderr)
        return 2
    if args.sortie:
        sortie = Path(args.sortie)
        if sortie.exists() and any(sortie.iterdir()) and not args.force:
            print(f"--sortie {sortie} existe et n'est pas vide (utilisez --force).", file=sys.stderr)
            return 2
        sortie.mkdir(parents=True, exist_ok=True)
    else:
        sortie = Path(tempfile.mkdtemp(prefix="hermes_session_"))
    sortie.chmod(0o700)  # le répertoire de travail ne doit jamais être listable par d'autres
    n = 0
    erreurs = 0
    liens = 0
    for enc in sorted(dossier.rglob(f"*{ENC_SUFFIX}")):
        if enc.is_symlink():  # ne jamais suivre un lien hors du dossier
            liens += 1
            continue
        dst = sortie / enc.relative_to(dossier).with_suffix("")
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.parent.chmod(0o700)
        try:
            c.decrypt_file(enc, dst=dst, password=args.password)
            n += 1
        except (CryptoError, OSError) as e:
            erreurs += 1
            print(f"✗ {enc} : {e}", file=sys.stderr)
    print(f"✓ {n} fichier(s) déchiffré(s) dans {sortie} (répertoire 0700, fichiers 0600)"
          + (f" — {erreurs} échec(s), {liens} lien(s) ignoré(s)" if (erreurs or liens) else ""))
    print("⚠️  du clair est présent dans ce répertoire : supprimez-le après usage.", file=sys.stderr)
    return 1 if erreurs else 0


def cmd_encrypt_dir(args) -> int:
    """Rechiffre en .enc tous les fichiers d'un dossier (répertoire de travail), option --supprimer-clair."""
    from hermes_local.securite.crypto import ENC_SUFFIX, CryptoError, LocalCrypto
    c = LocalCrypto(password=args.password)
    dossier = Path(args.dossier)
    if not dossier.is_dir():
        print(f"Dossier introuvable : {dossier}", file=sys.stderr)
        return 2
    n = 0
    erreurs = 0
    liens = 0
    for f in sorted(dossier.rglob("*")):
        if not f.is_file() or f.name.endswith(ENC_SUFFIX) or f.name.startswith("."):
            continue
        if f.is_symlink():  # ne jamais chiffrer/supprimer via un lien hors du dossier
            liens += 1
            continue
        try:
            c.encrypt_file(f, password=args.password)
            n += 1
            if args.supprimer_clair:
                f.unlink()
        except (CryptoError, OSError) as e:
            erreurs += 1
            print(f"✗ {f} : {e}", file=sys.stderr)
    print(f"✓ {n} fichier(s) chiffré(s) dans {dossier}" + (" (clairs supprimés)" if args.supprimer_clair else "")
          + (f" — {erreurs} échec(s), {liens} lien(s) ignoré(s)" if (erreurs or liens) else ""))
    return 1 if erreurs else 0



def cmd_backup_run(args) -> int:
    from hermes_local.securite.backup import backup
    res = backup(dest=args.dest)
    print(f"✓ Sauvegarde chiffrée : {res['fichiers']} fichier(s), {res['taille_octets']} octets → {res['dossier']}")
    return 0


def cmd_backup_list(args) -> int:
    from hermes_local.securite.backup import list_backups
    for b in list_backups(args.dest):
        print(f"- {b['dossier']} ({b['date']}, {b['fichiers']} fichier(s))")
    return 0


def cmd_backup_restore(args) -> int:
    from hermes_local.securite.backup import restore
    res = restore(args.dossier, target=args.cible)
    print(f"✓ {res['restaures']} fichier(s) restauré(s) vers {res['cible']}")
    for e in res["erreurs"]:
        print(f"  ⚠ {e}", file=sys.stderr)
    return 0 if not res["erreurs"] else 1


