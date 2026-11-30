import stat
import sys

import pytest

# NTFS ne gère que le bit read-only : les sémantiques POSIX chmod 0o600
# n'y sont pas disponibles (stat retournera 0o666).
WINDOWS = sys.platform == "win32"

cryptography = pytest.importorskip("cryptography")

from hermes_local.securite.crypto import LocalCrypto, CryptoError


def test_roundtrip_texte_avec_cle(tmp_path):
    key = LocalCrypto.generate_key()
    c = LocalCrypto(key=key, key_file=tmp_path / ".key")
    token = c.encrypt_text("donnée secrète éèê")
    assert token != "donnée secrète éèê"
    assert LocalCrypto(key=key).decrypt_text(token) == "donnée secrète éèê"


@pytest.mark.skipif(WINDOWS, reason="chmod 0o600 non supporté par NTFS")
def test_cle_maitre_persistee_dans_fichier(tmp_path):
    key_file = tmp_path / ".master_key"
    c1 = LocalCrypto(key_file=key_file)
    assert key_file.exists()
    mode = stat.S_IMODE(key_file.stat().st_mode)
    assert mode == 0o600
    token = c1.encrypt_text("secret")
    c2 = LocalCrypto(key_file=key_file)
    assert c2.decrypt_text(token) == "secret"


def test_roundtrip_avec_mot_de_passe(tmp_path):
    c = LocalCrypto(key_file=tmp_path / ".key", password="mon-mot-de-passe")
    token = c.encrypt_text("contenu privé", password="mon-mot-de-passe")
    assert LocalCrypto(password="mon-mot-de-passe").decrypt_text(token) == "contenu privé"


def test_mauvais_mot_de_passe(tmp_path):
    c = LocalCrypto(password="bon")
    token = c.encrypt_text("secret", password="bon")
    with pytest.raises(CryptoError):
        LocalCrypto(password="mauvais").decrypt_text(token)


def test_mauvaise_cle_maitre(tmp_path):
    c = LocalCrypto(key=LocalCrypto.generate_key())
    token = c.encrypt_text("secret")
    with pytest.raises(CryptoError):
        LocalCrypto(key=LocalCrypto.generate_key()).decrypt_text(token)


@pytest.mark.skipif(WINDOWS, reason="chmod 0o600 non supporté par NTFS")
def test_roundtrip_fichier(tmp_path):
    src = tmp_path / "note.txt"
    src.write_text("contenu sensible", encoding="utf-8")
    c = LocalCrypto(key_file=tmp_path / ".key")
    enc = c.encrypt_file(src)
    assert enc.name == "note.txt.enc"
    assert LocalCrypto.is_encrypted_file(enc)
    assert stat.S_IMODE(enc.stat().st_mode) == 0o600
    dec = c.decrypt_file(enc, dst=tmp_path / "note_dec.txt")
    assert dec.read_text(encoding="utf-8") == "contenu sensible"


@pytest.mark.skipif(WINDOWS, reason="chmod 0o600 non supporté par NTFS")
def test_roundtrip_fichier_binaire(tmp_path):
    """Un PDF/binaire (non UTF-8) est chiffré avec le préfixe HBIN et restauré à l'identique."""
    src = tmp_path / "scan.pdf"
    payload = b"%PDF-1.4\x00\xff\xfe binaire \x80\x81"
    src.write_bytes(payload)
    c = LocalCrypto(key_file=tmp_path / ".key")
    enc = c.encrypt_file(src)
    assert enc.name == "scan.pdf.enc"
    assert enc.read_text(encoding="ascii").startswith("HBIN")
    assert LocalCrypto.is_encrypted_file(enc)
    assert stat.S_IMODE(enc.stat().st_mode) == 0o600
    dec = c.decrypt_file(enc)
    assert dec.name == "scan.pdf"
    assert dec.read_bytes() == payload
    assert stat.S_IMODE(dec.stat().st_mode) == 0o600


def test_roundtrip_binaire_avec_mot_de_passe(tmp_path):
    src = tmp_path / "img.png"
    payload = bytes(range(256))
    src.write_bytes(payload)
    c = LocalCrypto(key_file=tmp_path / ".key", password="pw")
    enc = c.encrypt_file(src, password="pw")
    assert LocalCrypto.is_encrypted_file(enc)
    dec = LocalCrypto(password="pw").decrypt_file(enc, dst=tmp_path / "out.png")
    assert dec.read_bytes() == payload


@pytest.mark.skipif(WINDOWS, reason="chmod 0o600 non supporté par NTFS")
def test_decrypt_fichier_texte_permissions_600(tmp_path):
    src = tmp_path / "note.txt"
    src.write_text("secret", encoding="utf-8")
    c = LocalCrypto(key_file=tmp_path / ".key")
    enc = c.encrypt_file(src)
    dec = c.decrypt_file(enc, dst=tmp_path / "out.txt")
    assert stat.S_IMODE(dec.stat().st_mode) == 0o600
    assert dec.read_text(encoding="utf-8") == "secret"


def test_fichier_non_chiffre_pas_detecte(tmp_path):
    f = tmp_path / "clair.txt"
    f.write_text("texte en clair", encoding="utf-8")
    assert not LocalCrypto.is_encrypted_file(f)


def test_fichier_chiffre_au_mot_de_passe_detecte(tmp_path):
    src = tmp_path / "doc.txt"
    src.write_text("x", encoding="utf-8")
    c = LocalCrypto(password="pw")
    enc = c.encrypt_file(src, password="pw")
    assert LocalCrypto.is_encrypted_file(enc)


def test_decrypt_sans_mot_de_passe_requis(tmp_path):
    c = LocalCrypto(password="pw")
    token = c.encrypt_text("secret", password="pw")
    with pytest.raises(CryptoError):
        LocalCrypto(key_file=tmp_path / ".key").decrypt_text(token)
