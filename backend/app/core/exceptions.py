"""Custom exception classes."""


class AppException(Exception):
    """Base exception for application errors."""

    def __init__(self, message: str, status_code: int = 500) -> None:
        """Initialize exception with message and status code."""
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class NotFoundException(AppException):
    """Exception for resource not found errors."""

    def __init__(self, message: str = "Resource not found") -> None:
        """Initialize with 404 status code."""
        super().__init__(message, status_code=404)


class UnauthorizedException(AppException):
    """Exception for unauthorized access errors."""

    def __init__(self, message: str = "Unauthorized") -> None:
        """Initialize with 401 status code."""
        super().__init__(message, status_code=401)


class ForbiddenException(AppException):
    """Exception for forbidden access errors."""

    def __init__(self, message: str = "Forbidden") -> None:
        """Initialize with 403 status code."""
        super().__init__(message, status_code=403)


class BadRequestException(AppException):
    """Exception for bad request errors."""

    def __init__(self, message: str = "Bad request") -> None:
        """Initialize with 400 status code."""
        super().__init__(message, status_code=400)


class ConflictException(AppException):
    """Exception for conflict errors."""

    def __init__(self, message: str = "Conflict") -> None:
        """Initialize with 409 status code."""
        super().__init__(message, status_code=409)


class ValidationException(AppException):
    """Exception for validation errors."""

    def __init__(self, message: str = "Validation error") -> None:
        """Initialize with 422 status code."""
        super().__init__(message, status_code=422)


class ServiceUnavailableException(AppException):
    """Exception for service unavailable errors."""

    def __init__(self, message: str = "Service temporarily unavailable") -> None:
        """Initialize with 503 status code."""
        super().__init__(message, status_code=503)
