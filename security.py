"""Password hashes and a signed device challenge.

Passwords use PBKDF2-HMAC-SHA256. A personnel device proves it holds its
secret by returning HMAC-SHA256(secret, nonce). Both are in the Python
standard library.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets

ITERATIONS = 60_000


def hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return salt.hex(), digest.hex()


def verify_password(password: str, salt_hex: str, digest_hex: str) -> bool:
    _, digest = hash_password(password, bytes.fromhex(salt_hex))
    return hmac.compare_digest(digest, digest_hex)


def new_device_secret() -> str:
    return secrets.token_hex(32)


def sign_challenge(secret_hex: str, nonce: str) -> str:
    return hmac.new(bytes.fromhex(secret_hex), nonce.encode(), hashlib.sha256).hexdigest()


def challenge_matches(secret_hex: str, nonce: str, signature: str) -> bool:
    expected = sign_challenge(secret_hex, nonce)
    return hmac.compare_digest(expected, signature)
