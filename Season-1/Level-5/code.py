"""Password hashing and token generation using operating-system randomness."""
import hashlib
import hmac
import os
import secrets

class Random_generator:
    def generate_token(self, length=8, alphabet="0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        if length < 1 or not alphabet:
            raise ValueError("Invalid token parameters")
        return "".join(secrets.choice(alphabet) for _ in range(length))

    def generate_salt(self, rounds=12):
        return secrets.token_bytes(16)

class SHA256_hasher:
    def password_hash(self, password, salt):
        if not isinstance(salt, bytes) or len(salt) < 16:
            raise ValueError("Invalid salt")
        digest = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
        return "scrypt$" + salt.hex() + "$" + digest.hex()

    def password_verification(self, password, password_hash):
        try:
            algorithm, salt, digest = password_hash.split("$")
            if algorithm != "scrypt":
                return False
            expected = self.password_hash(password, bytes.fromhex(salt))
            return hmac.compare_digest(expected, password_hash)
        except (ValueError, TypeError):
            return False

class MD5_hasher(SHA256_hasher):
    """Compatibility interface using the current password hashing scheme."""
    def password_hash(self, password, salt=None):
        return super().password_hash(password, salt if salt is not None else secrets.token_bytes(16))

PRIVATE_KEY = os.environ.get("PRIVATE_KEY")
PUBLIC_KEY = os.environ.get("PUBLIC_KEY")
SECRET_KEY = os.environ.get("SECRET_KEY")
PASSWORD_HASHER = "SHA256_hasher"
