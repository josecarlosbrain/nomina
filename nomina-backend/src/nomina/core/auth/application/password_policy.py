from __future__ import annotations

import os

from ..domain.exceptions import PasswordPolicyError

MIN_LENGTH = int(os.environ.get("AUTH_PASSWORD_MIN_LENGTH", "12"))


def validate_password(password: str, breached_set: set[str]) -> None:
    if len(password) < MIN_LENGTH:
        raise PasswordPolicyError(f"password must be at least {MIN_LENGTH} characters")
    if password in breached_set:
        raise PasswordPolicyError("password found in breached list")
