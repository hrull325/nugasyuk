import os

os.environ.update(DATABASE_URL="sqlite:///./test.db", SECRET_TOKEN="rahasia-uji", AI_FAIL_RATE="0")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.exc import IntegrityError  # noqa: E402
from ai_evaluator.evaluator import GradingSummary, MockAIEvaluator, RuleBasedEvaluator  # noqa: E402
from audit_log.tracker import LogEntry, MemoryLogTracker  # noqa: E402
from business_logic.exceptions import TemporaryServiceError  # noqa: E402
from business_logic.strategies import RANKING  # noqa: E402
from data_access.models import Base, SessionLocal, Ulasan, User, engine  # noqa: E402
from main import app  # noqa: E402
from retry_fallback.service import EvaluationService  # noqa: E402

client = TestClient(app)
DATA = {"nama": "Kafe Uji", "alamat": "Jalan Uji 1", "jam_buka": "08-22", "harga": 15000,
        "wifi": True, "colokan": True}
TEMPAT = {**DATA, "rating": 4.0}


@pytest.fixture(autouse=True)
def database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def login(username, admin=False):
    akun = {"username": username, "password": "rahasia123"}
    client.post("/api/register", json=akun)
    if admin:
        with SessionLocal() as db:
            db.query(User).filter_by(username=username).update({"role": "admin"})
            db.commit()
    return {"Authorization": "Bearer " + client.post("/api/login", json=akun).json()["token"]}


def test_crud_dan_validasi():
    admin = login("bos", admin=True)
    assert client.post("/api/tempat", json=DATA, headers=admin).status_code == 201
    assert client.post("/api/tempat", json=DATA, headers=admin).status_code == 409
    assert client.post("/api/tempat", json={**DATA, "harga": -1}, headers=admin).status_code == 422
    assert client.put("/api/tempat/1", json={**DATA, "harga": 9000}, headers=admin).json()["harga"] == 9000
    assert client.get("/api/tempat").status_code == 200
    assert client.delete("/api/tempat/1", headers=admin).status_code == 204
    assert client.get("/api/tempat/1").status_code == 404


def test_hak_akses_dan_satu_ulasan():
    admin, mhs = login("bos", admin=True), login("andi")
    assert client.post("/api/tempat", json=DATA, headers=mhs).status_code == 403
    client.post("/api/tempat", json=DATA, headers=admin)
    ulasan = {"rating": 5, "komentar": "Nyaman"}
    assert client.post("/api/tempat/1/ulasan", json=ulasan, headers=mhs).status_code == 201
    assert client.post("/api/tempat/1/ulasan", json=ulasan, headers=mhs).status_code == 409


def test_foreign_key():
    with SessionLocal() as db, pytest.raises(IntegrityError):
        db.add(Ulasan(user_id=99, tempat_id=99, rating=3, komentar="x"))
        db.commit()


def test_audit_tracker():
    t = MemoryLogTracker()
    for status in (200, 404, 500, 200):
        t.record_log(LogEntry("1.1.1.1", "/x", status))
    assert t.get_frequency_by_status() == {200: 2, 404: 1, 500: 1}
    assert len(t.unique_ips) == 1


@pytest.mark.parametrize("ranking", RANKING.values())
def test_lsp(ranking):
    assert len(ranking.urutkan([TEMPAT, TEMPAT])) == 2


class Gagal(MockAIEvaluator):
    def __init__(self, kali):
        super().__init__()
        self.kali = kali

    def evaluate(self, tempat):
        if self.kali:
            self.kali -= 1
            raise TemporaryServiceError("sibuk")
        return super().evaluate(tempat)


@pytest.mark.parametrize("gagal,sumber,jeda", [(0, "utama", []), (2, "utama", [1, 2]), (9, "cadangan", [1, 2, 4])])
def test_retry_fallback(gagal, sumber, jeda):
    tidur = []
    hasil = EvaluationService(Gagal(gagal), RuleBasedEvaluator(), tidur.append).evaluate(TEMPAT)
    assert (hasil["sumber"], tidur) == (sumber, jeda)


def test_output_tidak_valid():
    with pytest.raises(ValueError):
        GradingSummary(grade="Z", similarity_score=2, notes="")
