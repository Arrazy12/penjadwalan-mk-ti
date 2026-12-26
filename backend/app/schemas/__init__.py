from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime


# ---- User / Auth ----
class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: str = "mahasiswa"


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class UserOut(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None


# ---- Dosen ----
class DosenBase(BaseModel):
    kode_dosen: str
    nama_dosen: str
    jabatan_fungsional: Optional[str] = None
    max_sks: int = 16
    sks_3: int = 0
    sks_2: int = 0
    total_sks: int = 0


class DosenCreate(DosenBase):
    pass


class DosenUpdate(BaseModel):
    kode_dosen: Optional[str] = None
    nama_dosen: Optional[str] = None
    jabatan_fungsional: Optional[str] = None
    max_sks: Optional[int] = None
    sks_3: Optional[int] = None
    sks_2: Optional[int] = None
    total_sks: Optional[int] = None


class DosenOut(DosenBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ---- Mata Kuliah ----
class MataKuliahBase(BaseModel):
    kode_mk: str
    nama_mk: str
    sks_teori: int = 0
    sks_praktikum: int = 0
    semester: str
    is_praktikum: bool = False


class MataKuliahCreate(MataKuliahBase):
    pass


class MataKuliahUpdate(BaseModel):
    kode_mk: Optional[str] = None
    nama_mk: Optional[str] = None
    sks_teori: Optional[int] = None
    sks_praktikum: Optional[int] = None
    semester: Optional[str] = None
    is_praktikum: Optional[bool] = None


class MataKuliahOut(MataKuliahBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ---- Ruang ----
class RuangBase(BaseModel):
    nama_ruang: str
    kapasitas: int = 40
    jenis_ruang: str  # Teori / Lab TI / MKU


class RuangCreate(RuangBase):
    pass


class RuangUpdate(BaseModel):
    nama_ruang: Optional[str] = None
    kapasitas: Optional[int] = None
    jenis_ruang: Optional[str] = None


class RuangOut(RuangBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ---- Pengampun MK ----
class PengampunMKBase(BaseModel):
    id_dosen: int
    id_mk: int
    kelas: str  # A / B / C


class PengampunMKCreate(PengampunMKBase):
    pass


class PengampunMKUpdate(BaseModel):
    id_dosen: Optional[int] = None
    id_mk: Optional[int] = None
    kelas: Optional[str] = None


class PengampunMKOut(PengampunMKBase):
    id: int
    dosen_nama: Optional[str] = None
    mk_nama: Optional[str] = None
    mk_kode: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ---- Sesi Jam ----
class SesiJamBase(BaseModel):
    sesi_ke: str
    waktu_mulai: str
    waktu_selesai: str
    urutan: int


class SesiJamCreate(SesiJamBase):
    pass


class SesiJamOut(SesiJamBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# ---- Jadwal Hasil ----
class JadwalHasilBase(BaseModel):
    id_pengampu: int
    id_ruang: int
    id_mk: int
    hari: str
    sesi_mulai: str
    durasi_sesi: int
    semester: str
    tahun_ajar: str


class JadwalHasilCreate(JadwalHasilBase):
    pass


class JadwalHasilOut(JadwalHasilBase):
    id: int
    dosen_nama: Optional[str] = None
    mk_nama: Optional[str] = None
    mk_kode: Optional[str] = None
    ruang_nama: Optional[str] = None
    kelas: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ---- AG Config ----
class AGConfigBase(BaseModel):
    pop_size: int = 100
    pc: float = 0.80
    pm: float = 0.05
    max_gen: int = 1000
    target_fitness: float = 1.00


class AGConfigCreate(AGConfigBase):
    pass


class AGConfigOut(AGConfigBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ---- Jadwal History ----
class JadwalHistoryOut(BaseModel):
    id: int
    semester: str
    tahun_ajar: str
    status: str
    generated_at: datetime
    total_penalti: int
    fitness: float

    model_config = ConfigDict(from_attributes=True)


# ---- Import / Generate ----
class ImportPreview(BaseModel):
    daftar_mk: Optional[dict] = None
    tabel_bantu: Optional[dict] = None
    jadwal: Optional[dict] = None
    errors: List[str] = []


class GenerateRequest(BaseModel):
    semester: Optional[str] = None
    tahun_ajar: str = "2026/2027"
    pop_size: Optional[int] = None
    pc: Optional[float] = None
    pm: Optional[float] = None
    max_gen: Optional[int] = None


class GenerateResponse(BaseModel):
    job_id: str
    status: str
    message: str
    result: Optional[dict] = None


class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: int
    fitness: Optional[float] = None
    message: Optional[str] = None
