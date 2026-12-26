from sqlalchemy.orm import Session
from typing import Dict, Any, List
from app.models import Dosen, MataKuliah, Ruang, PengampunMK, SesiJam
from app.parser import daftar_mk, tabel_bantu, jadwal_ref


def import_csv_files(files: Dict[str, bytes], db: Session):
    result = {"daftar_mk": None, "tabel_bantu": None, "jadwal": None, "errors": []}

    if "daftar_mk" in files:
        parsed = daftar_mk.parse_daftar_mk(files["daftar_mk"])
        result["daftar_mk"] = {"preview": parsed["preview"], "errors": parsed["errors"]}
        _import_mata_kuliah(db, parsed["mata_kuliah"])
        result["errors"].extend(parsed["errors"])

    if "tabel_bantu" in files:
        parsed = tabel_bantu.parse_tabel_bantu(files["tabel_bantu"])
        result["tabel_bantu"] = {"preview": parsed["preview"], "errors": parsed["errors"]}
        _import_dosen(db, parsed["dosen"])
        result["errors"].extend(parsed["errors"])

    if "jadwal" in files:
        parsed = jadwal_ref.parse_jadwal_ref(files["jadwal"])
        result["jadwal"] = {"rooms": parsed["rooms"], "dosen_codes": parsed["dosen_codes"], "errors": parsed["errors"]}
        _import_ruang(db, parsed["rooms"])
        _import_sesi(db)
        result["errors"].extend(parsed["errors"])

    db.commit()
    return result


def _import_mata_kuliah(db: Session, mks: List[Dict[str, Any]]):
    for m in mks:
        existing = db.query(MataKuliah).filter(MataKuliah.kode_mk == m["kode_mk"]).first()
        if existing:
            existing.nama_mk = m["nama_mk"]
            existing.sks_teori = m["sks_teori"]
            existing.sks_praktikum = m["sks_praktikum"]
            existing.semester = m["semester"]
            existing.is_praktikum = m["is_praktikum"]
            continue
        obj = MataKuliah(
            kode_mk=m["kode_mk"],
            nama_mk=m["nama_mk"],
            sks_teori=m["sks_teori"],
            sks_praktikum=m["sks_praktikum"],
            semester=m["semester"],
            is_praktikum=m["is_praktikum"],
        )
        db.add(obj)
        db.flush()
        # Create pengampun entries from kelas dosen names
        for k in m.get("kelas", []):
            dosen = _find_dosen_by_name(db, k["nama_dosen"])
            if not dosen:
                continue
            kelas = _next_kelas_for(db, m["id"], m["kode_mk"])
            peng = PengampunMK(id_dosen=dosen.id, id_mk=obj.id, kelas=kelas)
            db.add(peng)


def _import_dosen(db: Session, dosens: List[Dict[str, Any]]):
    for d in dosens:
        existing = db.query(Dosen).filter(Dosen.kode_dosen == d["kode_dosen"]).first()
        if existing:
            existing.nama_dosen = d["nama_dosen"]
            existing.jabatan_fungsional = d["jabatan_fungsional"]
            existing.sks_3 = d["sks_3"]
            existing.sks_2 = d["sks_2"]
            existing.total_sks = d["total_sks"]
            continue
        obj = Dosen(
            kode_dosen=d["kode_dosen"],
            nama_dosen=d["nama_dosen"],
            jabatan_fungsional=d["jabatan_fungsional"],
            sks_3=d["sks_3"],
            sks_2=d["sks_2"],
            total_sks=d["total_sks"],
            max_sks=16,
        )
        db.add(obj)


def _import_ruang(db: Session, rooms: List[str]):
    jenis_map = {
        "Lab TI": "Lab TI",
        "MKU": "MKU",
    }
    for r in rooms:
        existing = db.query(Ruang).filter(Ruang.nama_ruang == r).first()
        if existing:
            continue
        jenis = jenis_map.get(r, "Teori")
        kapasitas = 30 if jenis == "Lab TI" else (200 if r.startswith("MKU") else 40)
        db.add(Ruang(nama_ruang=r, kapasitas=kapasitas, jenis_ruang=jenis))


def _import_sesi(db: Session):
    sesis = [
        ("I", "08.00", "08.50", 1),
        ("II", "08.50", "09.40", 2),
        ("III", "09.40", "10.30", 3),
        ("IV", "10.30", "11.20", 4),
        ("V", "11.20", "12.10", 5),
        ("VI", "12.10", "13.00", 6),
        ("VII", "13.50", "14.40", 7),
        ("VIII", "14.40", "15.30", 8),
        ("IX", "15.30", "16.20", 9),
        ("X", "16.20", "17.10", 10),
    ]
    for s in sesis:
        existing = db.query(SesiJam).filter(SesiJam.sesi_ke == s[0]).first()
        if not existing:
            db.add(SesiJam(sesi_ke=s[0], waktu_mulai=s[1], waktu_selesai=s[2], urutan=s[3]))


def _find_dosen_by_name(db: Session, nama: str):
    if not nama:
        return None
    return db.query(Dosen).filter(Dosen.nama_dosen == nama).first()


def _next_kelas_for(db: Session, mk_id: int, kode_mk: str) -> str:
    existing = db.query(PengampunMK).filter(PengampunMK.id_mk == mk_id).all()
    kelas_used = {p.kelas for p in existing}
    for k in ["A", "B", "C"]:
        if k not in kelas_used:
            return k
    return "A"
