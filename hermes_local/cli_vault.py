"""Commandes vault, rotation de clé et vérification de backup extraites de cli.py (chantier C7, lot8a).

cli.py importe ces handlers et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys

def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))

def _get_vault(args):
    from hermes_local.securite.vault import Vault
    return Vault(db_path=getattr(args, "db", None))


def cmd_vault_add(args) -> int:
    from hermes_local.securite.vault import VaultError
    try:
        e = _get_vault(args).add(args.nom, login=args.login or "", mot_de_passe=args.password,
                                 url=args.url or "", notes=args.notes or "", tags=args.tag or [])
    except VaultError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1
    print(f"✓ Entrée [{e['id']}] {e['nom']}" + (" (mot de passe généré)" if e.get("mot_de_passe_genere") else ""))
    return 0


def cmd_vault_get(args) -> int:
    from hermes_local.securite.vault import VaultError
    try:
        e = _get_vault(args).get(args.id)
    except VaultError as ex:
        print(f"Erreur : {ex}", file=sys.stderr)
        return 1
    _print_json(e)
    return 0


def cmd_vault_list(args) -> int:
    for e in _get_vault(args).list():
        print(f"[{e['id']}] {e['nom']} — login: {e['login'] or '-'} url: {e['url'] or '-'}")
    return 0


def cmd_vault_search(args) -> int:
    for e in _get_vault(args).search(args.query):
        print(f"[{e['_score']:.2f}] [{e['id']}] {e['nom']} {e['url']}")
    return 0


def cmd_vault_rm(args) -> int:
    ok = _get_vault(args).delete(args.id)
    print("Entrée supprimée." if ok else f"Entrée {args.id} introuvable.")
    return 0 if ok else 1


def cmd_vault_gen(args) -> int:
    from hermes_local.securite.vault import generer_mot_de_passe
    print(generer_mot_de_passe(args.longueur))
    return 0


def cmd_key_rotate(args) -> int:
    """C5 : rotation de la clé maître + re-chiffrement du cache enc=1."""
    from hermes_local.securite.crypto import rotate_master_key, check_key_permissions, LocalCrypto
    from hermes_local.core.ia_local import IACache, IAConfig
    old_key = None
    kf = IAConfig.CACHE_DB  # clé lue depuis le fichier avant rotation
    from hermes_local.core.config import Config
    if Config.MASTER_KEY_FILE.exists():
        old_key = Config.MASTER_KEY_FILE.read_text(encoding="ascii").strip()
    res = rotate_master_key()
    new_key = Config.MASTER_KEY_FILE.read_text(encoding="ascii").strip()
    out = {"rotation": res}
    if old_key and not args.no_reencrypt:
        out["cache_reencrypt"] = IACache(db_path=IAConfig.CACHE_DB).reencrypt(old_key, new_key)
    out["alertes_permissions"] = check_key_permissions()
    _print_json(out)
    return 0


def cmd_backup_verify(args) -> int:
    """C5 : vérification d'une sauvegarde par restauration à blanc."""
    from hermes_local.securite.backup import verify_backup
    res = verify_backup(args.dossier)
    _print_json(res)
    return 0 if res["ok"] else 1


def register(sub) -> None:
    """Enregistre les sous-commandes de ce domaine sur le parser principal."""
    p = sub.add_parser("vault", help="Coffre-fort de mots de passe local (chiffré au repos)")
    v_sub = p.add_subparsers(dest="vault_cmd", required=True)
    v_add = v_sub.add_parser("add", help="Ajouter une entrée")
    v_add.add_argument("nom")
    v_add.add_argument("--login", default="")
    v_add.add_argument("--password", help="Mot de passe (généré si absent)")
    v_add.add_argument("--url", default="")
    v_add.add_argument("--notes", default="")
    v_add.add_argument("--tag", action="append")
    v_add.add_argument("--db")
    v_add.set_defaults(func=cmd_vault_add)
    v_get = v_sub.add_parser("get", help="Lire une entrée (déchiffre le secret)")
    v_get.add_argument("id")
    v_get.add_argument("--db")
    v_get.set_defaults(func=cmd_vault_get)
    v_list = v_sub.add_parser("list", help="Lister (sans déchiffrer)")
    v_list.add_argument("--db")
    v_list.set_defaults(func=cmd_vault_list)
    v_search = v_sub.add_parser("search", help="Rechercher")
    v_search.add_argument("query")
    v_search.add_argument("--db")
    v_search.set_defaults(func=cmd_vault_search)
    v_rm = v_sub.add_parser("rm", help="Supprimer une entrée")
    v_rm.add_argument("id")
    v_rm.add_argument("--db")
    v_rm.set_defaults(func=cmd_vault_rm)
    v_gen = v_sub.add_parser("gen", help="Générer un mot de passe")
    v_gen.add_argument("--longueur", type=int, default=20)
    v_gen.set_defaults(func=cmd_vault_gen)

    p = sub.add_parser("key", help="Gestion de la clé maître (C5)")
    k_sub = p.add_subparsers(dest="key_cmd", required=True)
    k_rot = k_sub.add_parser("rotate", help="Pivoter la clé maître + re-chiffrer le cache")
    k_rot.add_argument("--no-reencrypt", action="store_true", help="Ne pas re-chiffrer le cache enc=1")
    k_rot.set_defaults(func=cmd_key_rotate)
