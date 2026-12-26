from app.workers.celery_app import celery_app
from app.services.ga_engine import run_ga
from app.db.database import SessionLocal
from app.models import (
    PengampunMK, MataKuliah, Ruang, JadwalHistory, JadwalHasil, AGConfig
)
from app.core.config import settings


def run_generation(db, semester, tahun_ajar, pop_size=None, pc=None, pm=None,
                   max_gen=None, progress_cb=None, time_limit=None):
    """Run the GA and save the schedule. Used by Celery and by the direct (Vercel) mode."""
    cfg = db.query(AGConfig).order_by(AGConfig.id.desc()).first()
    config = {
        "pop_size": pop_size or (cfg.pop_size if cfg else settings.AG_POP_SIZE),
        "pc": pc or (cfg.pc if cfg else settings.AG_PC),
        "pm": pm or (cfg.pm if cfg else settings.AG_PM),
        "max_gen": max_gen or (cfg.max_gen if cfg else settings.AG_MAX_GEN),
        "target_fitness": (cfg.target_fitness if cfg else settings.AG_TARGET_FITNESS),
    }

    # Build pengampuns with MK details
    pengampuns = (
        db.query(PengampunMK, MataKuliah)
        .join(MataKuliah, PengampunMK.id_mk == MataKuliah.id)
        .all()
    )
    if semester:
        pengampuns = [x for x in pengampuns if x.MataKuliah.semester == semester]

    p_list = []
    for p, mk in pengampuns:
        p_list.append({
            "id": p.id,
            "id_mk": mk.id,
            "id_dosen": p.id_dosen,
            "kelas": p.kelas,
            "sks": (mk.sks_teori or 0) + (mk.sks_praktikum or 0),
            "is_praktikum": bool(mk.is_praktikum),
            "semester": mk.semester,
        })

    if not p_list:
        raise ValueError("Belum ada data pengampu untuk semester ini. Impor CSV atau isi Pengampun MK dulu.")

    ruangs = db.query(Ruang).all()
    r_list = [
        {
            "id": r.id,
            "nama_ruang": r.nama_ruang,
            "kapasitas": r.kapasitas,
            "jenis_ruang": r.jenis_ruang,
        }
        for r in ruangs
    ]
    if not r_list:
        raise ValueError("Belum ada data ruang. Impor CSV jadwal atau tambahkan ruang dulu.")

    on_progress = None
    if progress_cb:
        def on_progress(gen, fitness, penalty):
            progress_cb(gen, fitness, penalty, config["max_gen"])

    result = run_ga(p_list, r_list, config, semester=semester, tahun_ajar=tahun_ajar,
                    progress_cb=on_progress, time_limit=time_limit)

    # Persist result
    db.query(JadwalHasil).delete()
    hist = JadwalHistory(
        semester=semester or "ALL",
        tahun_ajar=tahun_ajar,
        status="generated",
        total_penalti=result["total_penalti"],
        fitness=result["best_fitness"],
    )
    db.add(hist)
    db.flush()

    valid_ids = {row[0] for row in db.query(PengampunMK.id).all()}
    for g in result["genes"]:
        if g["pengampu_id"] not in valid_ids:
            continue
        db.add(JadwalHasil(
            id_pengampu=g["pengampu_id"],
            id_ruang=g["ruang_id"],
            id_mk=g["mk_id"],
            hari=g["hari"],
            sesi_mulai=g["sesi_mulai"],
            durasi_sesi=g["durasi_sesi"],
            semester=g["semester"],
            tahun_ajar=tahun_ajar,
        ))
    db.commit()
    return result


@celery_app.task(bind=True)
def generate_jadwal_task(self, job_id: str, semester, tahun_ajar,
                         pop_size=None, pc=None, pm=None, max_gen=None):
    db = SessionLocal()

    def progress_cb(gen, fitness, penalty, total):
        self.update_state(state="PROGRESS",
                          meta={"progress": min(99, int(gen / total * 100)),
                                "fitness": fitness, "penalty": penalty,
                                "message": f"Generasi {gen}"})

    try:
        result = run_generation(db, semester, tahun_ajar, pop_size, pc, pm, max_gen,
                                progress_cb=progress_cb)
        result["job_id"] = job_id
        result["status"] = "SUCCESS"
        return result
    finally:
        db.close()
