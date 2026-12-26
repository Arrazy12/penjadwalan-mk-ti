from app.workers.celery_app import celery_app
from app.services.ga_engine import run_ga
from app.db.database import SessionLocal
from app.models import (
    PengampunMK, MataKuliah, Ruang, JadwalHistory, JadwalHasil, User, Dosen
)
from app.core.config import settings
import time


@celery_app.task(bind=True)
def generate_jadwal_task(self, job_id: str, semester, tahun_ajar,
                         pop_size=None, pc=None, pm=None, max_gen=None):
    db = SessionLocal()
    try:
        cfg = db.query(__import__("app.models", fromlist=["AGConfig"]).AGConfig).order_by(
            __import__("app.models", fromlist=["AGConfig"]).AGConfig.id.desc()
        ).first()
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

        def progress_cb(gen, fitness, penalty):
            self.update_state(state="PROGRESS",
                              meta={"progress": min(99, int(gen / config["max_gen"] * 100)),
                                    "fitness": fitness, "penalty": penalty,
                                    "message": f"Generasi {gen}"})

        result = run_ga(p_list, r_list, config, semester=semester, tahun_ajar=tahun_ajar,
                        progress_cb=progress_cb)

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

        # Need dosen/mk/ruang names for result
        dosen_map = {d.id: d for d in db.query(Dosen).all()}
        mk_map = {m.id: m for m in db.query(MataKuliah).all()}
        ruang_map = {r.id: r for r in db.query(Ruang).all()}

        for g in result["genes"]:
            peng = db.query(PengampunMK).filter(PengampunMK.id == g["pengampu_id"]).first()
            if not peng:
                continue
            jh = JadwalHasil(
                id_pengampu=peng.id,
                id_ruang=g["ruang_id"],
                id_mk=g["mk_id"],
                hari=g["hari"],
                sesi_mulai=g["sesi_mulai"],
                durasi_sesi=g["durasi_sesi"],
                semester=g["semester"],
                tahun_ajar=tahun_ajar,
            )
            db.add(jh)
        db.commit()

        result["job_id"] = job_id
        result["status"] = "SUCCESS"
        return result
    except Exception as exc:  # noqa
        import traceback
        traceback.print_exc()
        self.update_state(state="FAILURE", meta={"message": str(exc)})
        raise
    finally:
        db.close()
