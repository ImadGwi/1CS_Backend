# exceptions.py
from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base exception for application"""
    def __init__(self, status_code: int, detail: str):
        super().__init__(status_code=status_code, detail=detail)


class NotFoundException(AppException):
    """Resource not found"""
    def __init__(self, resource: str, identifier: str = None):
        detail = f"{resource} not found"
        if identifier:
            detail = f"{resource} with id '{identifier}' not found"
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


class InvalidCredentialsException(AppException):
    """Invalid authentication credentials"""
    def __init__(self , detail : str = None):
        if not detail:
            detail = "Invalid credentials"
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail
        )


class UnauthorizedException(AppException):
    """User not authorized"""
    def __init__(self, detail: str = "Not authorized"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


class ValidationException(AppException):
    """Validation error"""
    def __init__(self, detail: str):
        super().__init__(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=detail)


class ConflictException(AppException):
    """Resource conflict (duplicate)"""
    def __init__(self, resource: str, field: str = None):
        detail = f"{resource} already exists"
        if field:
            detail = f"{resource} with {field} already exists"
        super().__init__(status_code=status.HTTP_409_CONFLICT, detail=detail)


class BadRequestException(AppException):
    """Bad request"""
    def __init__(self, detail: str  = "Bad request"):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)