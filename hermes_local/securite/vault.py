"""
Vault de secrets / gestionnaire de mots de passe local (Hermes Local).

Les secrets sont chiffrés au repos avec LocalCrypto (clé maître locale,
Config.MASTER_KEY_FILE) et stockés en JSON (Config.VAULT_FILE).
La commande `list` ne déchiffre jamais rien.

Compatibilité : Python 3.12+
"""

import json
import logging
import secrets
import string
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config
from hermes_local.securite.crypto import LocalCrypto, CryptoError

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.VAULT_FILE


class VaultError(Exception):
    """Erreur de vault."""


def generer_mot_de_passe(longueur: int = 20) -> str:
    """Génère un mot de passe aléatoire robuste (secrets, stdlib)."""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*-_=+"
    return "".join(secrets.choice(alphabet) for _ in range(max(8, longueur)))


class Vault:
    """Coffre-fort local de secrets (chiffrés au repos)."""

    def __init__(self, db_path: Optional[Path] = None, crypto: Optional[LocalCrypto] = None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.crypto = crypto or LocalCrypto()
        self.entries: List[Dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                self.entries = json.loads(self.db_path.read_text(encoding="utf-8")).get("entries", [])
            except json.JSONDecodeError as e:
                logger.error("Vault illisible (%s), démarrage à vide", e)
                self.entries = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"entries": self.entries}, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )
        self.db_path.chmod(0o600)

    def add(self, nom: str, login: str = "", mot_de_passe: Optional[str] = None,
            url: str = "", notes: str = "", tags: Optional[List[str]] = None) -> Dict[str, Any]:
        """Ajoute une entrée (génère un mot de passe si non fourni)."""
        mdp = mot_de_passe or generer_mot_de_passe()
        entry = {
            "id": uuid.uuid4().hex[:8],
            "nom": nom.strip(),
            "login": login,
            "secret": self.crypto.encrypt_text(mdp),
            "url": url,
            "notes": notes,
            "tags": tags or [],
            "created_at": datetime.now().isoformat(timespec="seconds")
        }
        self.entries.append(entry)
        self._save()
        return self._public(entry) | {"mot_de_passe_genere": mot_de_passe is None}

    def get(self, entree_id: str, copier: bool = False) -> Dict[str, Any]:
        """Retourne une entrée AVEC le secret déchiffré."""
        entry = self._find(entree_id)
        if not entry:
            raise VaultError(f"Entrée introuvable : {entree_id}")
        out = self._public(entry)
        try:
            out["secret"] = self.crypto.decrypt_text(entry["secret"])
        except CryptoError as e:
            raise VaultError(str(e)) from e
        return out

    def list(self) -> List[Dict[str, Any]]:
        """Liste les entrées SANS déchiffrer les secrets."""
        return [self._public(e) for e in self.entries]

    def search(self, query: str) -> List[Dict[str, Any]]:
        from hermes_local.knowledge.recherche import score_mots_cles
        out = []
        for e in self.entries:
            texte = " ".join([e["nom"], e["login"], e["url"], e["notes"], " ".join(e["tags"])])
            s = score_mots_cles(query, texte)
            if s > 0:
                p = self._public(e)
                p["_score"] = round(s, 4)
                out.append(p)
        return sorted(out, key=lambda d: -d["_score"])

    def update(self, entree_id: str, **fields) -> Dict[str, Any]:
        entry = self._find(entree_id)
        if not entry:
            raise VaultError(f"Entrée introuvable : {entree_id}")
        for cle in ("nom", "login", "url", "notes"):
            if cle in fields:
                entry[cle] = fields[cle]
        if "tags" in fields:
            entry["tags"] = list(fields["tags"])
        if "mot_de_passe" in fields and fields["mot_de_passe"]:
            entry["secret"] = self.crypto.encrypt_text(fields["mot_de_passe"])
        self._save()
        return self._public(entry)

    def delete(self, entree_id: str) -> bool:
        entry = self._find(entree_id)
        if not entry:
            return False
        self.entries.remove(entry)
        self._save()
        return True

    def _find(self, entree_id: str) -> Optional[Dict[str, Any]]:
        for e in self.entries:
            if e["id"] == entree_id or e["id"].startswith(entree_id):
                return e
        return None

    @staticmethod
    def _public(entry: Dict[str, Any]) -> Dict[str, Any]:
        return {k: v for k, v in entry.items() if k != "secret"}

    def rotate_key(self, old_key: str, new_key: str) -> Dict[str, Any]:
        """C5 : re-chiffre tous les secrets avec une nouvelle clé maître."""
        old_crypto = LocalCrypto(key=old_key)
        new_crypto = LocalCrypto(key=new_key)
        n, erreurs = 0, []
        for e in self.entries:
            try:
                clair = old_crypto.decrypt_text(e["secret"])
                e["secret"] = new_crypto.encrypt_text(clair)
                n += 1
            except CryptoError as ex:
                erreurs.append(f"{e.get('nom', '?')}: {ex}")
        self.crypto = new_crypto
        self._save()
        return {"rechiffrees": n, "erreurs": erreurs}

    def stats(self) -> Dict[str, Any]:
        return {"total": len(self.entries), "db_path": str(self.db_path)}
