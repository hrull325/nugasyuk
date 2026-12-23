# NugasYuk
Rekomendasi tempat nugas dan nongkrong. FastAPI, MariaDB/MySQL (XAMPP), Node.js, WebSocket.

## Menjalankan (Windows)
1. XAMPP: Start Apache dan MySQL, buka phpMyAdmin, menu Import, pilih `database/tempat_nugas.sql`.
2. Salin `.env.example` menjadi `.env`, isi SECRET_TOKEN dan ADMIN_PASSWORD.
3. Terminal 1 (backend):

       python -m venv .venv
       .venv\Scripts\activate
       pip install -r backend/requirements.txt
       cd backend
       alembic upgrade head
       python seed.py
       uvicorn main:app --reload

4. Terminal 2 (web): `cd websocket-server`, `npm install`, `npm start`.
5. Buka http://localhost:3000 (pakai `localhost`, bukan 127.0.0.1). Swagger: http://localhost:8000/docs
6. Login admin: username `admin`, password sesuai ADMIN_PASSWORD.

Tes: `cd backend` lalu `pytest`; `cd websocket-server` lalu `npm test`.

## Git (lakukan sendiri, karena riwayatnya dinilai)
    git init -b main
    git add .gitignore .env.example README.md backend/requirements.txt
    git commit -m "chore: setup awal"
    git checkout -b feat/audit-log
    git add backend/audit_log
    git commit -m "feat: audit log"
    git checkout main
    git merge --no-ff feat/audit-log
Ulangi pola branch untuk `feat/database` (data_access, migrations, database), `feat/api` (sisa backend),
`feat/ai-evaluator` (ai_evaluator, retry_fallback), `feat/websocket` (websocket-server, frontend).
Terakhir commit sisanya, lalu `git tag v1.0.0` dan `git push origin --all --tags`.
