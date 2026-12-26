import re
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models import Dosen, MataKuliah, Ruang, PengampunMK, SesiJam
from app.parser import daftar_mk, tabel_bantu, jadwal_ref


def _normalize_dosen_name(nama: Optional[str]) -> str:
    """Normalize a dosen name for tolerant matching.

    Lowercases, removes title periods, and collapses whitespace so that
    'Ir. Suci Ayu Lestari, S.T., M.T' matches 'Ir. Suci Ayu Lestari, S.T., M.T.'.
    """
    if not nama:
        return ""
    s = nama.lower().replace(".", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def import_csv_files(files: Dict[str, bytes], db: Session):
    result = {"daftar_mk": None, "tabel_bantu": None, "jadwal": None, "errors": []}

    # Import dosen FIRST so that mata kuliah -> pengampun linking can resolve them.
    if "tabel_bantu" in files:
        parsed = tabel_bantu.parse_tabel_bantu(files["tabel_bantu"])
        result["tabel_bantu"] = {"preview": parsed["preview"], "errors": parsed["errors"]}
        _import_dosen(db, parsed["dosen"])
        db.flush()  # SessionLocal uses autoflush=False
        result["errors"].extend(parsed["errors"])

    if "daftar_mk" in files:
        parsed = daftar_mk.parse_daftar_mk(files["daftar_mk"])
        result["daftar_mk"] = {"preview": parsed["preview"], "errors": parsed["errors"]}
        _import_mata_kuliah(db, parsed["mata_kuliah"])
        db.flush()
        # Reconcile pengampun links regardless of import order / partial re-imports.
        _link_pengampun_for_mks(db, parsed["mata_kuliah"])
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
    """Create/update MataKuliah rows. Pengampun links are handled separately so the
    operation is independent of import order (dosen may be imported in any pass)."""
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


def _link_pengampun_for_mks(db: Session, parsed_mks: List[Dict[str, Any]]):
    """Create PengampunMK rows for every (mata kuliah, dosen, kelas) reference found in
    Daftar MK, matching dosen by exact or normalized name. Idempotent: skips links that
    already exist. This is what guarantees the schedule is not empty after import."""
    for m in parsed_mks:
        mk = db.query(MataKuliah).filter(MataKuliah.kode_mk == m["kode_mk"]).first()
        if mk is None:
            continue
        for k in m.get("kelas", []):
            dosen = _find_dosen_by_name(db, k.get("nama_dosen"))
            if dosen is None:
                continue
            letter = k.get("kelas") or "A"
            # Skip if this exact link already exists (idempotent re-import).
            exists = (
                db.query(PengampunMK)
                .filter(PengampunMK.id_mk == mk.id, PengampunMK.id_dosen == dosen.id, PengampunMK.kelas == letter)
                .first()
            )
            if exists is not None:
                continue
            # If this dosen already teaches this MK under another kelas, skip to avoid duplicates.
            dup = (
                db.query(PengampunMK)
                .filter(PengampunMK.id_mk == mk.id, PengampunMK.id_dosen == dosen.id)
                .first()
            )
            if dup is not None:
                continue
            db.add(PengampunMK(id_dosen=dosen.id, id_mk=mk.id, kelas=letter))
            db.flush()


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


def _find_dosen_by_name(db: Session, nama: Optional[str]) -> Optional[Dosen]:
    if not nama:
        return None
    exact = db.query(Dosen).filter(Dosen.nama_dosen == nama).first()
    if exact is not None:
        return exact
    target = _normalize_dosen_name(nama)
    for d in db.query(Dosen).all():
        if _normalize_dosen_name(d.nama_dosen) == target:
            return d
    return None
