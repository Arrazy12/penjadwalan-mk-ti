from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base
import enum


class UserRole(str, enum.Enum):
    admin = "admin"
    dosen = "dosen"
    mahasiswa = "mahasiswa"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, index=True, nullable=False)
    email = Column(String(200), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.mahasiswa, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    dosen = relationship("Dosen", back_populates="user", uselist=False)


class Dosen(Base):
    __tablename__ = "dosen"

    id = Column(Integer, primary_key=True, index=True)
    kode_dosen = Column(String(20), unique=True, index=True, nullable=False)
    nama_dosen = Column(String(200), nullable=False)
    jabatan_fungsional = Column(String(100), nullable=True)
    max_sks = Column(Integer, default=16, nullable=False)
    sks_3 = Column(Integer, default=0, nullable=False)
    sks_2 = Column(Integer, default=0, nullable=False)
    total_sks = Column(Integer, default=0, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    user = relationship("User", back_populates="dosen")
    pengampun = relationship("PengampunMK", back_populates="dosen")


class MataKuliah(Base):
    __tablename__ = "mata_kuliah"

    id = Column(Integer, primary_key=True, index=True)
    kode_mk = Column(String(20), unique=True, index=True, nullable=False)
    nama_mk = Column(String(200), nullable=False)
    sks_teori = Column(Integer, default=0, nullable=False)
    sks_praktikum = Column(Integer, default=0, nullable=False)
    semester = Column(String(20), nullable=False)
    is_praktikum = Column(Boolean, default=False, nullable=False)

    pengampun = relationship("PengampunMK", back_populates="mata_kuliah")
    jadwal = relationship("JadwalHasil", back_populates="mata_kuliah")


class Ruang(Base):
    __tablename__ = "ruang"

    id = Column(Integer, primary_key=True, index=True)
    nama_ruang = Column(String(100), unique=True, index=True, nullable=False)
    kapasitas = Column(Integer, default=40, nullable=False)
    jenis_ruang = Column(String(20), nullable=False)  # Teori / Lab TI / MKU

    jadwal = relationship("JadwalHasil", back_populates="ruang")


class PengampunMK(Base):
    __tablename__ = "pengampun_mk"

    id = Column(Integer, primary_key=True, index=True)
    id_dosen = Column(Integer, ForeignKey("dosen.id"), nullable=False)
    id_mk = Column(Integer, ForeignKey("mata_kuliah.id"), nullable=False)
    kelas = Column(String(5), nullable=False)  # A / B / C

    dosen = relationship("Dosen", back_populates="pengampun")
    mata_kuliah = relationship("MataKuliah", back_populates="pengampun")
    jadwal = relationship("JadwalHasil", back_populates="pengampu")


class SesiJam(Base):
    __tablename__ = "sesi_jam"

    id = Column(Integer, primary_key=True, index=True)
    sesi_ke = Column(String(5), nullable=False)  # I, II, ..., X
    waktu_mulai = Column(String(10), nullable=False)  # HH.MM
    waktu_selesai = Column(String(10), nullable=False)
    urutan = Column(Integer, nullable=False)  # 1..10 for ordering


class JadwalHasil(Base):
    __tablename__ = "jadwal_hasil"

    id = Column(Integer, primary_key=True, index=True)
    id_pengampu = Column(Integer, ForeignKey("pengampun_mk.id"), nullable=False)
    id_ruang = Column(Integer, ForeignKey("ruang.id"), nullable=False)
    id_mk = Column(Integer, ForeignKey("mata_kuliah.id"), nullable=False)
    hari = Column(String(20), nullable=False)
    sesi_mulai = Column(String(5), nullable=False)
    durasi_sesi = Column(Integer, nullable=False)
    semester = Column(String(20), nullable=False)
    tahun_ajar = Column(String(20), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    pengampu = relationship("PengampunMK", back_populates="jadwal")
    ruang = relationship("Ruang", back_populates="jadwal")
    mata_kuliah = relationship("MataKuliah", back_populates="jadwal")


class AGConfig(Base):
    __tablename__ = "ag_config"

    id = Column(Integer, primary_key=True, index=True)
    pop_size = Column(Integer, default=100, nullable=False)
    pc = Column(Float, default=0.80, nullable=False)
    pm = Column(Float, default=0.05, nullable=False)
    max_gen = Column(Integer, default=1000, nullable=False)
    target_fitness = Column(Float, default=1.00, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class JadwalHistory(Base):
    __tablename__ = "jadwal_history"

    id = Column(Integer, primary_key=True, index=True)
    semester = Column(String(20), nullable=False)
    tahun_ajar = Column(String(20), nullable=False)
    status = Column(String(50), default="draft", nullable=False)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    total_penalti = Column(Integer, default=0, nullable=False)
    fitness = Column(Float, default=0.0, nullable=False)
