from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.db.database import get_db
from app.models import (
    JadwalHasil, PengampunMK, MataKuliah, Ruang, Dosen, User
)
from app.schemas import JadwalHasilOut, JadwalHasilCreate
from app.api.auth import get_current_user, require_admin

router = APIRouter()


def _to_out(j: JadwalHasil, db: Session) -> JadwalHasilOut:
    peng = db.query(PengampunMK).filter(PengampunMK.id == j.id_pengampu).first()
    dosen = db.query(Dosen).filter(Dosen.id == peng.id_dosen).first() if peng else None
    mk = db.query(MataKuliah).filter(MataKuliah.id == j.id_mk).first()
    ruang = db.query(Ruang).filter(Ruang.id == j.id_ruang).first()
    return JadwalHasilOut(
        id=j.id, id_pengampu=j.id_pengampu, id_ruang=j.id_ruang, id_mk=j.id_mk,
        hari=j.hari, sesi_mulai=j.sesi_mulai, durasi_sesi=j.durasi_sesi,
        semester=j.semester, tahun_ajar=j.tahun_ajar,
        dosen_nama=dosen.nama_dosen if dosen else None,
        mk_nama=mk.nama_mk if mk else None,
        mk_kode=mk.kode_mk if mk else None,
        ruang_nama=ruang.nama_ruang if ruang else None,
        kelas=peng.kelas if peng else None,
    )


@router.get("", response_model=List[JadwalHasilOut])
def list_jadwal(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
    semester: Optional[str] = None,
    ruang: Optional[str] = None,
    dosen: Optional[str] = None,
):
    q = db.query(JadwalHasil)
    if semester:
        q = q.filter(JadwalHasil.semester == semester)
    if ruang:
        q = q.join(Ruang).filter(Ruang.nama_ruang == ruang)
    if dosen:
        q = q.join(PengampunMK).join(Dosen).filter(Dosen.nama_dosen.ilike(f"%{dosen}%"))
    rows = q.all()
    return [_to_out(j, db) for j in rows]


@router.get("/matrix")
def jadwal_matrix(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
    semester: Optional[str] = None,
):
    q = db.query(JadwalHasil)
    if semester:
        q = q.filter(JadwalHasil.semester == semester)
    rows = q.all()
    hari_list = ["SENIN", "SELASA", "RABU", "KAMIS", "JUMAT"]
    matrix = {h: {} for h in hari_list}
    for j in rows:
        _to_out(j, db)
        peng = db.query(PengampunMK).filter(PengampunMK.id == j.id_pengampu).first()
        dosen = db.query(Dosen).filter(Dosen.id == peng.id_dosen).first() if peng else None
        mk = db.query(MataKuliah).filter(MataKuliah.id == j.id_mk).first()
        ruang = db.query(Ruang).filter(Ruang.id == j.id_ruang).first()
        entry = {
            "id": j.id,
            "mk": mk.nama_mk if mk else "",
            "mk_kode": mk.kode_mk if mk else "",
            "dosen": dosen.nama_dosen if dosen else "",
            "ruang": ruang.nama_ruang if ruang else "",
            "kelas": peng.kelas if peng else "",
            "sesi": j.sesi_mulai,
            "durasi": j.durasi_sesi,
        }
        matrix.setdefault(j.hari, {})[j.sesi_mulai] = entry
    return {"hari": hari_list, "matrix": matrix}


@router.post("/override", status_code=status.HTTP_200_OK)
def override_jadwal(
    jadwal_id: int,
    id_ruang: int,
    hari: str,
    sesi_mulai: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    j = db.query(JadwalHasil).filter(JadwalHasil.id == jadwal_id).first()
    if not j:
        raise HTTPException(status_code=404, detail="Jadwal tidak ditemukan")
    # Hard constraint check: ruang bentrok
    conflict = (
        db.query(JadwalHasil)
        .filter(
            JadwalHasil.id != jadwal_id,
            JadwalHasil.id_ruang == id_ruang,
            JadwalHasil.hari == hari,
            JadwalHasil.sesi_mulai == sesi_mulai,
        )
        .first()
    )
    if conflict:
        raise HTTPException(status_code=409, detail="Ruang sudah digunakan pada sesi tersebut")
    j.id_ruang = id_ruang
    j.hari = hari
    j.sesi_mulai = sesi_mulai
    db.commit()
    return {"message": "Override berhasil"}


@router.post("", response_model=JadwalHasilOut, status_code=status.HTTP_201_CREATED)
def create_jadwal(j: JadwalHasilCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    obj = JadwalHasil(**j.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return _to_out(obj, db)
