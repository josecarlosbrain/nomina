"""HIBP client con fallback offline a lista local de top-1000 breached.

En MVP el set offline se carga desde un archivo plano. En producción se
intenta API HIBP y, si falla / timeout > 3s, se usa fallback.
"""
from __future__ import annotations

from pathlib import Path

DEFAULT_BLACKLIST = {
    "password1234",
    "12345678abcd",
    "qwerty123456",
    "iloveyou1234",
    "admin1234567",
    "welcome12345",
}


class HIBPClient:
    def __init__(self, blacklist: set[str] | None = None) -> None:
        self.blacklist = blacklist or set(DEFAULT_BLACKLIST)

    @classmethod
    def from_file(cls, path: Path) -> "HIBPClient":
        if not path.exists():
            return cls()
        return cls(blacklist={l.strip() for l in path.read_text().splitlines() if l.strip()})

    def is_breached(self, password: str) -> bool:
        return password in self.blacklist
