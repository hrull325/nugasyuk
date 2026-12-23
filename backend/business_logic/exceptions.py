class DomainError(Exception):
    status = 400


class NotFoundError(DomainError):
    status = 404


class DuplicateError(DomainError):
    status = 409


class AuthError(DomainError):
    status = 401


class ForbiddenError(DomainError):
    status = 403


class TemporaryServiceError(Exception):
    """Kegagalan sementara yang boleh dicoba ulang."""
