"""
MediCore ERP - Password Security
"""

import base64
import hashlib
import hmac
import os

try:
    import bcrypt
except ModuleNotFoundError:
    bcrypt = None


_BCRYPT_ROUNDS = 12
_PBKDF2_PREFIX = "pbkdf2_sha256"
_PBKDF2_ROUNDS = 260_000


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password for storage in the `users` table."""
    if bcrypt is None:
        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            salt,
            _PBKDF2_ROUNDS,
        )
        return "$".join(
            (
                _PBKDF2_PREFIX,
                str(_PBKDF2_ROUNDS),
                base64.b64encode(salt).decode("ascii"),
                base64.b64encode(digest).decode("ascii"),
            )
        )

    salt = bcrypt.gensalt(rounds=_BCRYPT_ROUNDS)
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check a plaintext password against a stored bcrypt hash."""
    if hashed_password.startswith(f"{_PBKDF2_PREFIX}$"):
        return _verify_pbkdf2(plain_password, hashed_password)

    if bcrypt is None:
        return False

    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except ValueError:
        # Raised by bcrypt if hashed_password isn't a valid bcrypt hash
        # (e.g. legacy plaintext row left over from the old scaffold).
        return False


def _verify_pbkdf2(plain_password: str, hashed_password: str) -> bool:
    try:
        _prefix, rounds, salt, digest = hashed_password.split("$", 3)
        actual = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            base64.b64decode(salt),
            int(rounds),
        )
        return hmac.compare_digest(base64.b64encode(actual).decode("ascii"), digest)
    except (ValueError, TypeError):
        return False


if __name__ == "__main__":
    sample_hash = hash_password("admin123")
    print("Hash:", sample_hash)
    print("Correct password matches:", verify_password("admin123", sample_hash))
    print("Wrong password rejected:", not verify_password("wrong", sample_hash))
