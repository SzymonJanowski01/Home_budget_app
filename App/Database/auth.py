import hashlib
import os
import hmac
import base64

SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1

SALT_LENGTH = 16
KEY_LENGTH = 32

def hash_password(password: str) -> tuple[str, str]:
    if not password:
        raise ValueError("Password cannot be empty")

    salt = os.urandom(SALT_LENGTH)

    derived_key = hashlib.scrypt(
        password=password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=KEY_LENGTH
    )

    password_hash = base64.b64encode(derived_key).decode("ascii")
    salted_encoded = base64.b64encode(salt).decode("ascii")

    return password_hash, salted_encoded

def verify_password(password: str, password_hash: str, salt: str) -> bool:
    try:
        salt_bytes = base64.b64decode(salt, validate=True)
        expected_hash = base64.b64decode(password_hash, validate=True)

        if len(salt_bytes) != SALT_LENGTH or len(expected_hash) != KEY_LENGTH:
            return False

        derived_key = hashlib.scrypt(
            password=password.encode("utf-8"),
            salt=salt_bytes,
            n=SCRYPT_N,
            r=SCRYPT_R,
            p=SCRYPT_P,
            dklen=KEY_LENGTH
        )

        return hmac.compare_digest(derived_key, expected_hash)
    except (ValueError, TypeError):
        return False