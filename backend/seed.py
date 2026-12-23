import os
from business_logic.service import hash_password
from data_access.models import SessionLocal, User
from data_access.repository import Repository

password = os.getenv("ADMIN_PASSWORD")
if not password or len(password) < 6:
    raise SystemExit("Isi ADMIN_PASSWORD (min. 6 karakter) di .env")
with SessionLocal() as db:
    repo = Repository(db)
    if not repo.user_by_name("admin"):
        repo.save(User(username="admin", password_hash=hash_password(password), role="admin"))
    print("Akun admin siap")
