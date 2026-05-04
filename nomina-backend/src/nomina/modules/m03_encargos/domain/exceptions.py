class M03Error(Exception):
    pass


class EncargoFechaInvalidaError(M03Error):
    pass


class EncargoSolapadoError(M03Error):
    pass


class TransicionEncargoInvalidaError(M03Error):
    pass
