import logging
from fastapi import Depends, Header
from fastapi.responses import JSONResponse
from business_logic.exceptions import AuthError, DomainError, ForbiddenError
from business_logic.service import Service, baca_token
from data_access.models import SessionLocal, User
from data_access.repository import Repository


def get_db():
    with SessionLocal() as db:
        yield db


def get_service(db=Depends(get_db)):
    return Service(Repository(db))


def current_user(authorization: str = Header(""), service=Depends(get_service)):
    user = service.repo.get(User, baca_token(authorization.removeprefix("Bearer ")))
    if not user:
        raise AuthError("Silakan login kembali")
    return user


def admin_only(user=Depends(current_user)):
    if user.role != "admin":
        raise ForbiddenError("Khusus admin")
    return user


def domain_error(_, exc: DomainError):
    return JSONResponse({"error": "bisnis", "detail": str(exc)}, status_code=exc.status)


def system_error(_, exc):
    logging.error("Kesalahan sistem: %s", type(exc).__name__)
    return JSONResponse({"error": "sistem", "detail": "Terjadi kesalahan pada server"}, status_code=500)
