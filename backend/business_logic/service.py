"""Aturan bisnis. Repository disuntikkan lewat constructor (DIP)."""
import base64
import hashlib
import hmac
import os
import time
from business_logic.exceptions import AuthError, DomainError, DuplicateError, NotFoundError
from business_logic.strategies import RANKING
from config import SECRET_TOKEN
from data_access.models import Favorit, Tempat, Ulasan, User


def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return f"{salt.hex()}${digest.hex()}"


def _sign(body):
    return hmac.new(SECRET_TOKEN.encode(), body.encode(), hashlib.sha256).hexdigest()


def buat_token(user_id):
    body = base64.urlsafe_b64encode(f"{user_id}:{int(time.time()) + 86400}".encode()).decode()
    return f"{body}.{_sign(body)}"


def baca_token(token):
    try:
        body, sig = token.split(".")
        if not hmac.compare_digest(sig, _sign(body)):
            raise ValueError
        user_id, exp = base64.urlsafe_b64decode(body).decode().split(":")
        if int(exp) < time.time():
            raise ValueError
        return int(user_id)
    except ValueError:
        raise AuthError("Silakan login kembali") from None


class Service:
    def __init__(self, repo):
        self.repo = repo

    def register(self, username, password):
        if self.repo.user_by_name(username):
            raise DuplicateError("Username sudah dipakai")
        return self.repo.save(User(username=username, password_hash=hash_password(password)))

    def login(self, username, password):
        user = self.repo.user_by_name(username)
        if not user or not hmac.compare_digest(
                hash_password(password, bytes.fromhex(user.password_hash.split("$")[0])), user.password_hash):
            raise AuthError("Username atau password salah")
        return {"token": buat_token(user.id), "username": user.username, "role": user.role}

    @staticmethod
    def to_dict(t):
        rating = sum(u.rating for u in t.ulasan) / len(t.ulasan) if t.ulasan else 0
        data = {k: getattr(t, k) for k in ("id", "nama", "alamat", "jam_buka", "harga", "wifi", "colokan")}
        return {**data, "rating": round(rating, 1)}

    def daftar(self, q="", urut="cocok", wifi=False, colokan=False, max_harga=None):
        if urut not in RANKING:
            raise DomainError("Pilihan urutan tidak dikenal")
        q = q.lower()
        data = [self.to_dict(t) for t in self.repo.all_tempat()
                if (q in t.nama.lower() or q in t.alamat.lower())
                and (not wifi or t.wifi) and (not colokan or t.colokan)
                and (max_harga is None or t.harga <= max_harga)]
        return RANKING[urut].urutkan(data)

    def cari(self, tempat_id):
        tempat = self.repo.get(Tempat, tempat_id)
        if not tempat:
            raise NotFoundError("Tempat tidak ditemukan")
        return tempat

    def simpan_tempat(self, data, tempat_id=None):
        tempat = self.cari(tempat_id) if tempat_id else Tempat()
        lain = self.repo.tempat_by_nama(data["nama"])
        if lain and lain.id != tempat_id:
            raise DuplicateError("Nama tempat sudah ada")
        for key, value in data.items():
            setattr(tempat, key, value)
        return self.to_dict(self.repo.save(tempat))

    def simpan_ulasan(self, user_id, tempat_id, rating, komentar, ubah=False):
        self.cari(tempat_id)
        ulasan = self.repo.ulasan_by(user_id, tempat_id)
        if ulasan and not ubah:
            raise DuplicateError("Kamu sudah mengulas tempat ini")
        if ubah and not ulasan:
            raise NotFoundError("Ulasan belum ada")
        ulasan = ulasan or Ulasan(user_id=user_id, tempat_id=tempat_id)
        ulasan.rating, ulasan.komentar = rating, komentar
        self.repo.save(ulasan)

    def hapus_ulasan(self, user_id, tempat_id):
        ulasan = self.repo.ulasan_by(user_id, tempat_id)
        if not ulasan:
            raise NotFoundError("Ulasan belum ada")
        self.repo.delete(ulasan)

    def toggle_favorit(self, user_id, tempat_id):
        self.cari(tempat_id)
        fav = self.repo.get(Favorit, (user_id, tempat_id))
        if fav:
            self.repo.delete(fav)
        else:
            self.repo.save(Favorit(user_id=user_id, tempat_id=tempat_id))
        return {"favorit": not fav}
