from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field
from ai_evaluator.evaluator import MockAIEvaluator, RuleBasedEvaluator
from business_logic.strategies import CsvExporter, ReportGenerator
from config import AI_FAIL_RATE
from presentation.handlers import admin_only, current_user, get_service
from retry_fallback.service import EvaluationService

router = APIRouter(prefix="/api")


class Akun(BaseModel):
    username: str = Field(min_length=3, max_length=30, pattern=r"^\w+$")
    password: str = Field(min_length=6, max_length=50)


class TempatIn(BaseModel):
    nama: str = Field(min_length=3, max_length=100)
    alamat: str = Field(min_length=5, max_length=200)
    jam_buka: str = Field(min_length=3, max_length=30)
    harga: int = Field(ge=0, le=1_000_000)
    wifi: bool
    colokan: bool


class UlasanIn(BaseModel):
    rating: int = Field(ge=1, le=5)
    komentar: str = Field(min_length=3, max_length=300)


@router.post("/register", status_code=201)
def register(a: Akun, s=Depends(get_service)):
    return {"username": s.register(a.username, a.password).username}


@router.post("/login")
def login(a: Akun, s=Depends(get_service)):
    return s.login(a.username, a.password)


@router.get("/tempat")
def daftar(q: str = "", urut: str = "cocok", wifi: bool = False, colokan: bool = False,
           max_harga: int | None = None, s=Depends(get_service)):
    return s.daftar(q, urut, wifi, colokan, max_harga)


@router.get("/tempat/{id}")
def detail(id: int, s=Depends(get_service)):
    t = s.cari(id)
    return {**s.to_dict(t), "ulasan": [{"rating": u.rating, "komentar": u.komentar} for u in t.ulasan]}


@router.post("/tempat", status_code=201, dependencies=[Depends(admin_only)])
def tambah(data: TempatIn, s=Depends(get_service)):
    return s.simpan_tempat(data.model_dump())


@router.put("/tempat/{id}", dependencies=[Depends(admin_only)])
def ubah(id: int, data: TempatIn, s=Depends(get_service)):
    return s.simpan_tempat(data.model_dump(), id)


@router.delete("/tempat/{id}", status_code=204, dependencies=[Depends(admin_only)])
def hapus(id: int, s=Depends(get_service)):
    s.repo.delete(s.cari(id))


@router.post("/tempat/{id}/ulasan", status_code=201)
def tambah_ulasan(id: int, u: UlasanIn, user=Depends(current_user), s=Depends(get_service)):
    s.simpan_ulasan(user.id, id, u.rating, u.komentar)
    return {"pesan": "Ulasan tersimpan"}


@router.put("/tempat/{id}/ulasan")
def ubah_ulasan(id: int, u: UlasanIn, user=Depends(current_user), s=Depends(get_service)):
    s.simpan_ulasan(user.id, id, u.rating, u.komentar, ubah=True)
    return {"pesan": "Ulasan diubah"}


@router.delete("/tempat/{id}/ulasan", status_code=204)
def hapus_ulasan(id: int, user=Depends(current_user), s=Depends(get_service)):
    s.hapus_ulasan(user.id, id)


@router.post("/tempat/{id}/favorit")
def favorit(id: int, user=Depends(current_user), s=Depends(get_service)):
    return s.toggle_favorit(user.id, id)


@router.get("/favorit")
def favorit_saya(user=Depends(current_user), s=Depends(get_service)):
    ids = s.repo.favorit_of(user.id)
    return [t for t in s.daftar() if t["id"] in ids]


@router.get("/tempat/{id}/grade")
def grade(id: int, s=Depends(get_service)):
    ai = EvaluationService(MockAIEvaluator(AI_FAIL_RATE), RuleBasedEvaluator())
    return ai.evaluate(s.to_dict(s.cari(id)))


@router.get("/laporan", dependencies=[Depends(admin_only)])
def laporan(s=Depends(get_service)):
    return {**ReportGenerator().generate(s.daftar()), **s.repo.jumlah()}


@router.get("/laporan.csv", dependencies=[Depends(admin_only)])
def laporan_csv(s=Depends(get_service)):
    return Response(CsvExporter().export(s.daftar()), media_type="text/csv")

