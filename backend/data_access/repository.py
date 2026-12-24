from sqlalchemy import func, select
from data_access.models import AuditLog, Favorit, Tempat, Ulasan, User


class Repository:
    def __init__(self, db):
        self.db = db

    def get(self, model, key):
        return self.db.get(model, key)

    def all_tempat(self):
        return self.db.scalars(select(Tempat)).all()

    def tempat_by_nama(self, nama):
        return self.db.scalar(select(Tempat).where(Tempat.nama == nama))

    def user_by_name(self, username):
        return self.db.scalar(select(User).where(User.username == username))

    def ulasan_by(self, user_id, tempat_id):
        return self.db.scalar(select(Ulasan).where(Ulasan.user_id == user_id, Ulasan.tempat_id == tempat_id))

    def favorit_of(self, user_id):
        return self.db.scalars(select(Favorit.tempat_id).where(Favorit.user_id == user_id)).all()

    def jumlah(self):
        return {"jumlah_pengguna": self.db.scalar(select(func.count(User.id))),
                "jumlah_ulasan": self.db.scalar(select(func.count(Ulasan.id)))}

    def logs(self, limit=50):
        return self.db.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(limit)).all()

    def save(self, obj):
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, obj):
        self.db.delete(obj)
        self.db.commit()
        