from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher

# Initialize the modern password hasher
password_hash = PasswordHash((BcryptHasher(), ))

def hash_password(password: str) -> str:
    """Turns a plain password into a secure hash."""
    return password_hash.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Compares a plain password with the stored hash."""
    return password_hash.verify(plain_password, hashed_password)

# ... keep your JWT token functions below here exactly as they were! ...