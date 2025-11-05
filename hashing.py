from passlib.context import CryptContext

# Use a clear variable name (pwd_ctx) and provide a small helper class with
# explicit staticmethods so callers can use Hash.bcrypt(...) and
# Hash.verify(plain, hashed) without ambiguity.
# Use bcrypt_sha256 to avoid bcrypt's 72-byte input limit: passlib will
# pre-hash long passwords with SHA256 before applying bcrypt.
pwd_ctx = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")


class Hash:
    @staticmethod
    def bcrypt(password: str) -> str:
        """Hash a plain-text password and return the hashed string."""
        return pwd_ctx.hash(password)

    @staticmethod
    def verify(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain-text password against a hashed password."""
        return pwd_ctx.verify(plain_password, hashed_password)