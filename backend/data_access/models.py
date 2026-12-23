from datetime import datetime
from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from config import DATABASE_URL

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
if DATABASE_URL.startswith("sqlite"):
    event.listen(engine, "connect", lambda c, _: c.execute("PRAGMA foreign_keys=ON"))
SessionLocal = sessionmaker(engine)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(10), default="mahasiswa")


class Tempat(Base):
    __tablename__ = "tempat"
    id: Mapped[int] = mapped_column(primary_key=True)
    nama: Mapped[str] = mapped_column(String(100), unique=True)
    alamat: Mapped[str] = mapped_column(String(200))
    jam_buka: Mapped[str] = mapped_column(String(30))
    harga: Mapped[int]
    wifi: Mapped[bool]
    colokan: Mapped[bool]
    ulasan: Mapped[list["Ulasan"]] = relationship(cascade="all, delete-orphan")
    favorit: Mapped[list["Favorit"]] = relationship(cascade="all, delete-orphan")


class Ulasan(Base):
    __tablename__ = "ulasan"
    __table_args__ = (UniqueConstraint("user_id", "tempat_id"), CheckConstraint("rating BETWEEN 1 AND 5"))
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    tempat_id: Mapped[int] = mapped_column(ForeignKey("tempat.id"))
    rating: Mapped[int]
    komentar: Mapped[str] = mapped_column(String(300))


class Favorit(Base):
    __tablename__ = "favorit"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    tempat_id: Mapped[int] = mapped_column(ForeignKey("tempat.id"), primary_key=True)


class AuditLog(Base):
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    ip_address: Mapped[str] = mapped_column(String(45))
    endpoint: Mapped[str] = mapped_column(String(200))
    status_code: Mapped[int]
    waktu: Mapped[datetime] = mapped_column(default=datetime.now)
