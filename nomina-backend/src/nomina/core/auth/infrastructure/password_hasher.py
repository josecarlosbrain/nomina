"""Password hashing helpers.

Passlib+bcrypt has incompatibilities with Python 3.14 in our environment.
Using bcrypt directly keeps the same external contract and hash format.
"""
from __future__ import annotations

import bcrypt

_ROUNDS = 12


def hash_password(plain: str) -> str:
    password = plain.encode("utf-8")
    salt = bcrypt.gensalt(rounds=_ROUNDS)
    return bcrypt.hashpw(password, salt).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False
