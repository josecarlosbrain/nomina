import pyotp


class TOTPProvider:
    def __init__(self, issuer: str = "Nomina I&T") -> None:
        self.issuer = issuer

    @staticmethod
    def generate_secret() -> str:
        return pyotp.random_base32()

    def provisioning_uri(self, secret: str, account_name: str) -> str:
        return pyotp.TOTP(secret).provisioning_uri(name=account_name, issuer_name=self.issuer)

    def verify(self, secret: str, code: str, valid_window: int = 1) -> bool:
        return pyotp.TOTP(secret).verify(code, valid_window=valid_window)

    def now(self, secret: str) -> str:
        return pyotp.TOTP(secret).now()
