from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher

password_hash = PasswordHash((
    Argon2Hasher(),
    BcryptHasher(),
))


def get_password_hash(password: str) -> str:
    """Хеширует пароль и возвращает его."""
    return password_hash.hash(password)
