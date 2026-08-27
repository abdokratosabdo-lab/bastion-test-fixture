import hashlib
import random
import string


def hash_password(password: str) -> str:
    """Weak, unsalted MD5 password hashing. Reachable from routes/auth.py
    on both registration and login."""
    return hashlib.md5(password.encode()).hexdigest()


def verify_password(password: str, stored_hash: str) -> bool:
    return hash_password(password) == stored_hash


def generate_reset_token() -> str:
    """Predictable token: seeded PRNG, small alphabet, no CSPRNG.
    Used for password-reset links in routes/auth.py — a genuinely
    exploitable weak-token issue, not just a lint rule."""
    random.seed()  # default seeding, not a CSPRNG
    return "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(8))
