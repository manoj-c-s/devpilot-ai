class DomainException(Exception):

    def __init__(self, message: str, code: str = "DOMAIN_ERROR"):
        self.message = message
        self.code = code
        super().__init__(self.message)


class InfrastructureException(DomainException):

    def __init__(self, message: str, code: str = "INFRASTRUCTURE_ERROR"):
        super().__init__(message=message, code=code)


class ServiceUnavailableException(InfrastructureException):

    def __init__(self, message: str = "Service unavailable", details: dict | None = None):
        self.details = details or {}
        super().__init__(message=message, code="SERVICE_UNAVAILABLE")
