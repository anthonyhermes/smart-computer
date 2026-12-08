"""
Chiffrement local des fichiers sensibles (espace privé, base de connaissances).

Schéma : Fernet (AES-128-CBC + HMAC-SHA256) via le package `cryptography`.

Résolution de la clé maître (dans l'ordre) :
    1. argument `key` passé au constructeur
    2. variable d'environnement HERMES_MASTER_KEY
    3. keyring de l'OS (si HERMES_KEYRING=1 et package `keyring` installé) :
       la clé ne repose alors plus dans le dossier des données
    4. fichier `key_file` (défaut : Config.MASTER_KEY_FILE, surchargeable via
       HERMES_MASTER_KEY_FILE ; créé avec chmod 600 / ACL restreinte)

Alternative par mot de passe : `LocalCrypto(password="...")` dérive la clé
par PBKDF2-HMAC-SHA256 ; le sel aléatoire est stocké dans l'en-tête du fichier
chiffré (préfixe b"HPWD" + 16 octets de sel).

Jamais de clé écrite en clair dans le dépôt : le fichier .master_key doit
rester dans .gitignore (dossier ~/.hermes_local hors dépôt).

Compatibilité : Python 3.12+
"""

import base64
import logging
import os
import stat
from pathlib import Path
from typing import Any, Dict, Optional, Union

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

ENC_SUFFIX = ".enc"
PASSWORD_MAGIC = b"HPWD"
BINARY_MAGIC = b"HBIN"  # préfixe des fichiers binaires chiffrés (base64 du token Fernet)
SALT_SIZE = 16
DEFAULT_KEY_FILE = Config.MASTER_KEY_FILE
KEYRING_SERVICE = "hermes-local"
KEYRING_USERNAME = "master_key"


def _keyring_actif() -> bool:
    """Keyring OS utilisé uniquement si explicitement demandé (HERMES_KEYRING=1)."""
    return os.environ.get("HERMES_KEYRING", "").lower() in ("1", "true", "yes", "oui")


def _lire_keyring() -> Optional[str]:
    if not _keyring_actif():
        return None
    try:
        import keyring
    except ImportError:
        return None
    try:
        return keyring.get_password(KEYRING_SERVICE, KEYRING_USERNAME)
    except Exception as e:  # backend keyring indisponible (ex: pas de session)
        logger.warning("Keyring indisponible (%s) : repli sur le fichier clé", e)
        return None


def _ecrire_keyring(cle: str) -> bool:
    if not _keyring_actif():
        return False
    try:
        import keyring
    except ImportError:
        return False
    try:
        keyring.set_password(KEYRING_SERVICE, KEYRING_USERNAME, cle)
        return True
    except Exception as e:
        logger.warning("Écriture keyring impossible (%s) : clé conservée dans le fichier", e)
        return False


def _restreindre_fichier(path: Union[str, Path]) -> None:
    """Restreint un fichier secret au propriétaire :
    chmod 600 (POSIX) ou icacls (Windows, où chmod est sans effet réel)."""
    path = Path(path)
    if os.name == "nt":
        import subprocess
        try:
            subprocess.run(
                ["icacls", str(path), "/inheritance:r", "/grant:r",
                 f"{os.environ.get('USERNAME', 'user')}:(R,W)"],
                capture_output=True, check=False)
        except OSError:
            pass
        return
    try:
        path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


def migrer_cle_vers_keyring(key_file: Optional[Union[str, Path]] = None) -> Dict[str, Any]:
    """Copie la clé maître du fichier vers le keyring de l'OS (HERMES_KEYRING=1).

    Le fichier local est conservé (pas de suppression automatique) : la source
    de vérité devient le keyring tant que HERMES_KEYRING=1.
    """
    key_file = Path(key_file or DEFAULT_KEY_FILE)
    if not key_file.exists():
        raise CryptoError(f"Pas de clé maître à migrer : {key_file}")
    cle = key_file.read_text(encoding="ascii").strip()
    ok = _ecrire_keyring(cle)
    return {"key_file": str(key_file), "keyring": ok}


class CryptoError(Exception):
    """Erreur de chiffrement/déchiffrement."""


def _require_cryptography():
    try:
        from cryptography.fernet import Fernet, InvalidToken
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
        return Fernet, InvalidToken, hashes, PBKDF2HMAC
    except ImportError as e:
        raise CryptoError(
            "Le package 'cryptography' est requis : uv pip install cryptography"
        ) from e


class LocalCrypto:
    """Chiffrement/déchiffrement local de textes et de fichiers."""

    def __init__(self, key: Optional[str] = None,
                 key_file: Optional[Union[str, Path]] = None,
                 password: Optional[str] = None):
        Fernet, self._InvalidToken, hashes, PBKDF2HMAC = _require_cryptography()
        self._Fernet = Fernet
        self._hashes = hashes
        self._PBKDF2HMAC = PBKDF2HMAC
        self._password = password
        self._key_file = Path(key_file) if key_file else DEFAULT_KEY_FILE
        self._fernet = self._resolve_fernet(key)

    @staticmethod
    def generate_key() -> str:
        """Génère une nouvelle clé maître Fernet (base64 urlsafe)."""
        Fernet, _, _, _ = _require_cryptography()
        return Fernet.generate_key().decode("ascii")

    def _resolve_fernet(self, key: Optional[str]):
        raw = key or os.environ.get("HERMES_MASTER_KEY") or _lire_keyring()
        if not raw and self._key_file.exists():
            raw = self._key_file.read_text(encoding="ascii").strip()
        if not raw:
            raw = self.generate_key()
            if not _ecrire_keyring(raw):
                self._key_file.parent.mkdir(parents=True, exist_ok=True)
                self._key_file.write_text(raw + "\n", encoding="ascii")
                _restreindre_fichier(self._key_file)
            logger.info("Nouvelle clé maître créée : %s",
                        "keyring OS" if _keyring_actif() else self._key_file)
        try:
            return self._Fernet(raw.encode("ascii") if isinstance(raw, str) else raw)
        except (ValueError, TypeError) as e:
            raise CryptoError(f"Clé maître invalide ({self._key_file}) : {e}") from e

    def _fernet_for_password(self, password: str, salt: bytes):
        kdf = self._PBKDF2HMAC(
            algorithm=self._hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=480_000
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))
        return self._Fernet(key)

    def encrypt_text(self, text: str, password: Optional[str] = None) -> str:
        """Chiffre un texte. Retourne le token Fernet (base64)."""
        data = text.encode("utf-8")
        if password:
            salt = os.urandom(SALT_SIZE)
            token = self._fernet_for_password(password, salt).encrypt(data)
            return (PASSWORD_MAGIC + salt + token).hex()
        return self._fernet.encrypt(data).decode("ascii")

    def decrypt_text(self, token: str, password: Optional[str] = None) -> str:
        """Déchiffre un token produit par encrypt_text (clé maître ou mot de passe)."""
        token = token.strip()
        try:
            if self._looks_hex_password(token):
                raw = bytes.fromhex(token)
                if not raw.startswith(PASSWORD_MAGIC):
                    raise CryptoError("Format chiffré inconnu")
                salt = raw[len(PASSWORD_MAGIC):len(PASSWORD_MAGIC) + SALT_SIZE]
                body = raw[len(PASSWORD_MAGIC) + SALT_SIZE:]
                pwd = password or self._password
                if not pwd:
                    raise CryptoError("Mot de passe requis pour déchiffrer")
                return self._fernet_for_password(pwd, salt).decrypt(body).decode("utf-8")
            return self._fernet.decrypt(token.encode("ascii")).decode("utf-8")
        except self._InvalidToken as e:
            raise CryptoError("Déchiffrement impossible (mauvaise clé ou données altérées)") from e
        except (ValueError, TypeError) as e:
            raise CryptoError(f"Token invalide : {e}") from e

    @staticmethod
    def _looks_hex_password(token: str) -> bool:
        return len(token) > 64 and all(c in "0123456789abcdefABCDEF" for c in token)

    def encrypt_bytes(self, data: bytes, password: Optional[str] = None) -> bytes:
        """Chiffre des octets (binaire sûr). Retourne le token Fernet (bytes)."""
        if password:
            salt = os.urandom(SALT_SIZE)
            token = self._fernet_for_password(password, salt).encrypt(data)
            return PASSWORD_MAGIC + salt + token
        return self._fernet.encrypt(data)

    def decrypt_bytes(self, token: bytes, password: Optional[str] = None) -> bytes:
        """Déchiffre des octets produits par encrypt_bytes (clé maître ou mot de passe)."""
        try:
            if token.startswith(PASSWORD_MAGIC):
                salt = token[len(PASSWORD_MAGIC):len(PASSWORD_MAGIC) + SALT_SIZE]
                body = token[len(PASSWORD_MAGIC) + SALT_SIZE:]
                pwd = password or self._password
                if not pwd:
                    raise CryptoError("Mot de passe requis pour déchiffrer")
                return self._fernet_for_password(pwd, salt).decrypt(body)
            return self._fernet.decrypt(token)
        except self._InvalidToken as e:
            raise CryptoError("Déchiffrement impossible (mauvaise clé ou données altérées)") from e
        except (ValueError, TypeError) as e:
            raise CryptoError(f"Token invalide : {e}") from e

    def encrypt_file(self, src, dst=None, password: Optional[str] = None) -> Path:
        """
        Chiffre un fichier (texte UTF-8 ou binaire : PDF, image...). dst défaut : src + '.enc'.

        Texte : token Fernet en clair (format historique, rétrocompatible).
        Binaire : préfixe HBIN + token Fernet (encrypt_bytes) en base64.
        Le fichier chiffré est créé avec les permissions 600.
        """
        src = Path(src)
        if not src.exists():
            raise FileNotFoundError(f"Fichier introuvable : {src}")
        dst = Path(dst) if dst else src.with_name(src.name + ENC_SUFFIX)
        data = src.read_bytes()
        try:
            texte = data.decode("utf-8")
        except UnicodeDecodeError:
            token = base64.urlsafe_b64encode(self.encrypt_bytes(data, password=password))
            dst.write_text(BINARY_MAGIC.decode("ascii") + token.decode("ascii") + "\n", encoding="ascii")
        else:
            dst.write_text(self.encrypt_text(texte, password=password) + "\n", encoding="ascii")
        _restreindre_fichier(dst)
        return dst

    def decrypt_file(self, src, dst=None, password: Optional[str] = None) -> Path:
        """
        Déchiffre un fichier .enc (texte ou binaire). dst défaut : src sans le suffixe .enc.
        Le fichier déchiffré est créé avec les permissions 600.
        """
        src = Path(src)
        if not src.exists():
            raise FileNotFoundError(f"Fichier introuvable : {src}")
        dst = Path(dst) if dst else src.with_name(src.name[:-len(ENC_SUFFIX)] if src.name.endswith(ENC_SUFFIX) else src.name + ".dec")
        token = src.read_text(encoding="ascii").strip()
        if token.startswith(BINARY_MAGIC.decode("ascii")):
            data = self.decrypt_bytes(base64.urlsafe_b64decode(token[len(BINARY_MAGIC):]), password=password)
            dst.write_bytes(data)
        else:
            dst.write_text(self.decrypt_text(token, password=password), encoding="utf-8")
        _restreindre_fichier(dst)
        return dst

    @staticmethod
    def is_encrypted_file(path) -> bool:
        """Détecte si un fichier est chiffré (token Fernet ou en-tête HPWD)."""
        path = Path(path)
        try:
            head = path.read_bytes()[:200]
        except OSError:
            return False
        text = head.decode("ascii", errors="ignore").strip()
        if text.startswith("gAAAAA") or text.startswith(BINARY_MAGIC.decode("ascii")):
            return True
        if LocalCrypto._looks_hex_password(text):
            try:
                return bytes.fromhex(text).startswith(PASSWORD_MAGIC)
            except ValueError:
                return False
        return False


def rotate_master_key(key_file: Optional[Union[str, Path]] = None,
                       new_key: Optional[str] = None) -> Dict[str, Any]:
    """C5 : rotation de la clé maître.

    L'ancienne clé est conservée chiffrée avec la nouvelle (`.master_key.old.enc`,
    chmod 600) jusqu'à confirmation manuelle. Les données chiffrées (cache enc=1,
    vault) doivent ensuite être re-chiffrées (IACache.reencrypt / Vault.rotate_key).
    """
    Fernet, _, _, _ = _require_cryptography()
    key_file = Path(key_file or DEFAULT_KEY_FILE)
    old_raw = None
    if key_file.exists():
        old_raw = key_file.read_text(encoding="ascii").strip()
    new_raw = new_key or Fernet.generate_key().decode("ascii")
    Fernet(new_raw.encode("ascii"))  # valide la nouvelle clé
    if old_raw:
        old_enc = Fernet(new_raw.encode("ascii")).encrypt(old_raw.encode("ascii")).decode("ascii")
        old_file = key_file.with_name(key_file.name + ".old.enc")
        old_file.write_text(old_enc + "\n", encoding="ascii")
        _restreindre_fichier(old_file)
    key_file.parent.mkdir(parents=True, exist_ok=True)
    key_file.write_text(new_raw + "\n", encoding="ascii")
    _restreindre_fichier(key_file)
    logger.info("Clé maître pivotée : %s", key_file)
    return {"key_file": str(key_file), "ancienne_conservee": bool(old_raw)}


def check_key_permissions(key_file: Optional[Union[str, Path]] = None) -> list:
    """C5 : alerte si la clé maêtre ou le token API local est lisible par d'autres (POSIX)."""
    from hermes_local.core.config import Config
    alertes = []
    if os.name != "posix":
        return alertes
    for f in (Path(key_file or DEFAULT_KEY_FILE), Config.LOCAL_API_TOKEN_FILE):
        if f.exists():
            mode = stat.S_IMODE(f.stat().st_mode)
            if mode & 0o077:
                alertes.append(f"{f} : permissions {oct(mode)} (attendu 600)")
    return alertes


crypto = LocalCrypto()


def encrypt_file(src, dst=None, password: Optional[str] = None) -> Path:
    return crypto.encrypt_file(src, dst=dst, password=password)


def decrypt_file(src, dst=None, password: Optional[str] = None) -> Path:
    return crypto.decrypt_file(src, dst=dst, password=password)


def encrypt_text(text: str, password: Optional[str] = None) -> str:
    return crypto.encrypt_text(text, password=password)


def decrypt_text(token: str, password: Optional[str] = None) -> str:
    return crypto.decrypt_text(token, password=password)
