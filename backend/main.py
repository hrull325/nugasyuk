from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError
from audit_log.tracker import LogEntry, MemoryLogTracker
from business_logic.exceptions import DomainError
from config import FRONTEND_ORIGIN
from data_access.models import AuditLog, SessionLocal
from data_access.repository import Repository
from presentation import handlers
from presentation.routes import router

app = FastAPI(title="NugasYuk API")
tracker = MemoryLogTracker()


@app.middleware("http")
async def audit(request: Request, call_next):
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        if request.method != "OPTIONS":
            entry = LogEntry(request.client.host, f"{request.method} {request.url.path}"[:200], status)
            tracker.record_log(entry)
            try:
                with SessionLocal() as db:
                    Repository(db).save(AuditLog(**entry._asdict()))
            except SQLAlchemyError:
                print("Audit log gagal disimpan ke database")


app.add_middleware(CORSMiddleware, allow_origins=[FRONTEND_ORIGIN], allow_methods=["*"], allow_headers=["*"])
app.add_exception_handler(DomainError, handlers.domain_error)
app.add_exception_handler(Exception, handlers.system_error)
app.include_router(router)


@app.get("/api/audit", dependencies=[Depends(handlers.admin_only)])
def audit_report(s=Depends(handlers.get_service)):
    riwayat = [{"waktu": x.waktu, "ip": x.ip_address, "endpoint": x.endpoint, "status": x.status_code}
               for x in s.repo.logs()]
    return {**tracker.summary(), "riwayat": riwayat}
