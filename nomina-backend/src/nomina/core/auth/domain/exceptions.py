class AuthError(Exception):
    pass


class PasswordPolicyError(AuthError):
    pass


class InvalidCredentialsError(AuthError):
    pass


class AccountLockedError(AuthError):
    pass


class ConfirmationTooFastError(AuthError):
    pass


class ConfirmationExpiredError(AuthError):
    pass


class ConfirmationAlreadyUsedError(AuthError):
    pass
