import hashlib
import secrets


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 120000
    ).hex()
    return digest, salt


def verify_password(password, digest, salt):
    candidate, _ = hash_password(password, salt)
    return candidate == digest
