class RubKeyError(Exception):
    def __init__(self, message="rubkey error"):
        self.message = message
        super().__init__(self.message)


class NetworkError(RubKeyError):
    pass


class APIError(RubKeyError):
    def __init__(self, message, method=None, status=None, detail=None, data=None):
        self.method = method
        self.status = status
        self.detail = detail
        self.data = data
        super().__init__(message)


class AuthError(APIError):
    pass


class InvalidToken(RubKeyError):
    pass


class InvalidInput(RubKeyError):
    pass


class HandlerError(RubKeyError):
    pass


class StopHandler(Exception):
    pass
