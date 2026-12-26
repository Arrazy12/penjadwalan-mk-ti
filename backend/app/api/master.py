from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List
from app.db.database import get_db
from app.models import (
    Dosen, MataKuliah, Ruang, PengampunMK, SesiJam, User, UserRole
)
from app.schemas import (
    DosenOut, DosenCreate, DosenUpdate,
    MataKuliahOut, MataKuliahCreate, MataKuliahUpdate,
    RuangOut, RuangCreate, RuangUpdate,
    PengampunMKOut, PengampunMKCreate, PengampunMKUpdate,
    SesiJamOut, SesiJamCreate,
    UserOut,
)
from app.api.auth import get_current_user, require_admin

router = APIRouter()


def _admin(user: User = Depends(get_current_user)):
    return require_admin(user)


# ---------- Dosen ----------
@router.get("/dosen", response_model=List[DosenOut])
def list_dosen(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Dosen).all()


@router.post("/dosen", response_model=DosenOut, status_code=status.HTTP_201_CREATED)
def create_dosen(d: DosenCreate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    if db.query(Dosen).filter(Dosen.kode_dosen == d.kode_dosen).first():
        raise HTTPException(status_code=400, detail="Kode dosen sudah terdaftar")
    obj = Dosen(**d.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/dosen/{dosen_id}", response_model=DosenOut)
def update_dosen(dosen_id: int, d: DosenUpdate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = db.query(Dosen).filter(Dosen.id == dosen_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Dosen tidak ditemukan")
    for k, v in d.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/dosen/{dosen_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dosen(dosen_id: int, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = db.query(Dosen).filter(Dosen.id == dosen_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Dosen tidak ditemukan")
    db.delete(obj)
    db.commit()
    return None


# ---------- Mata Kuliah ----------
@router.get("/mata-kuliah", response_model=List[MataKuliahOut])
def list_mk(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(MataKuliah).all()


@router.post("/mata-kuliah", response_model=MataKuliahOut, status_code=status.HTTP_201_CREATED)
def create_mk(m: MataKuliahCreate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    if db.query(MataKuliah).filter(MataKuliah.kode_mk == m.kode_mk).first():
        raise HTTPException(status_code=400, detail="Kode MK sudah terdaftar")
    obj = MataKuliah(**m.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/mata-kuliah/{mk_id}", response_model=MataKuliahOut)
def update_mk(mk_id: int, m: MataKuliahUpdate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = db.query(MataKuliah).filter(MataKuliah.id == mk_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    for k, v in m.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/mata-kuliah/{mk_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mk(mk_id: int, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = db.query(MataKuliah).filter(MataKuliah.id == mk_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    db.delete(obj)
    db.commit()
    return None


# ---------- Ruang ----------
@router.get("/ruang", response_model=List[RuangOut])
def list_ruang(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(Ruang).all()


@router.post("/ruang", response_model=RuangOut, status_code=status.HTTP_201_CREATED)
def create_ruang(r: RuangCreate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    if db.query(Ruang).filter(Ruang.nama_ruang == r.nama_ruang).first():
        raise HTTPException(status_code=400, detail="Nama ruang sudah terdaftar")
    obj = Ruang(**r.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.put("/ruang/{ruang_id}", response_model=RuangOut)
def update_ruang(ruang_id: int, r: RuangUpdate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = db.query(Ruang).filter(Ruang.id == ruang_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Ruang tidak ditemukan")
    for k, v in r.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/ruang/{ruang_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ruang(ruang_id: int, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = db.query(Ruang).filter(Ruang.id == ruang_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Ruang tidak ditemukan")
    db.delete(obj)
    db.commit()
    return None


# ---------- Pengampun MK ----------
@router.get("/pengampun-mk", response_model=List[PengampunMKOut])
def list_pengampun(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    rows = (
        db.query(PengampunMK)
        .options(joinedload(PengampunMK.dosen), joinedload(PengampunMK.mata_kuliah))
        .all()
    )
    out = []
    for r in rows:
        out.append(PengampunMKOut(
            id=r.id, id_dosen=r.id_dosen, id_mk=r.id_mk, kelas=r.kelas,
            dosen_nama=r.dosen.nama_dosen if r.dosen else None,
            mk_nama=r.mata_kuliah.nama_mk if r.mata_kuliah else None,
            mk_kode=r.mata_kuliah.kode_mk if r.mata_kuliah else None,
        ))
    return out


@router.post("/pengampun-mk", response_model=PengampunMKOut, status_code=status.HTTP_201_CREATED)
def create_pengampun(p: PengampunMKCreate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = PengampunMK(**p.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return _to_out(obj, db)


@router.put("/pengampun-mk/{pengampun_id}", response_model=PengampunMKOut)
def update_pengampun(pengampun_id: int, p: PengampunMKUpdate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = db.query(PengampunMK).filter(PengampunMK.id == pengampun_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Pengampun tidak ditemukan")
    for k, v in p.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return _to_out(obj, db)


@router.delete("/pengampun-mk/{pengampun_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pengampun(pengampun_id: int, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = db.query(PengampunMK).filter(PengampunMK.id == pengampun_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Pengampun tidak ditemukan")
    db.delete(obj)
    db.commit()
    return None


def _to_out(obj: PengampunMK, db: Session) -> PengampunMKOut:
    dosen = db.query(Dosen).filter(Dosen.id == obj.id_dosen).first()
    mk = db.query(MataKuliah).filter(MataKuliah.id == obj.id_mk).first()
    return PengampunMKOut(
        id=obj.id, id_dosen=obj.id_dosen, id_mk=obj.id_mk, kelas=obj.kelas,
        dosen_nama=dosen.nama_dosen if dosen else None,
        mk_nama=mk.nama_mk if mk else None,
        mk_kode=mk.kode_mk if mk else None,
    )


# ---------- Sesi Jam ----------
@router.get("/sesi-jam", response_model=List[SesiJamOut])
def list_sesi(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.query(SesiJam).order_by(SesiJam.urutan).all()


@router.post("/sesi-jam", response_model=SesiJamOut, status_code=status.HTTP_201_CREATED)
def create_sesi(s: SesiJamCreate, db: Session = Depends(get_db), _: User = Depends(_admin)):
    obj = SesiJam(**s.model_dump())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj
