import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.services.ga_engine import run_ga


def _build_data(n_pengampu=6):
    pengampuns = []
    ruangs = [
        {"id": 10, "nama_ruang": "U2A-106", "kapasitas": 40, "jenis_ruang": "Teori"},
        {"id": 11, "nama_ruang": "U2A-212", "kapasitas": 40, "jenis_ruang": "Teori"},
        {"id": 12, "nama_ruang": "Lab TI", "kapasitas": 30, "jenis_ruang": "Lab TI"},
    ]
    for i in range(1, n_pengampu + 1):
        pengampuns.append({
            "id": i, "id_mk": i, "id_dosen": ((i - 1) % 3) + 1, "kelas": "A",
            "sks": 2, "is_praktikum": (i % 4 == 0), "semester": "II",
        })
    return pengampuns, ruangs


def test_ga_reaches_zero_hard_violations():
    pengampuns, ruangs = _build_data(6)
    config = {"pop_size": 40, "pc": 0.8, "pm": 0.05, "max_gen": 300, "target_fitness": 1.0}
    res = run_ga(pengampuns, ruangs, config, semester="II", tahun_ajar="2026/2027")
    assert res["hard_violations"] == 0, res
    assert res["best_fitness"] > 0.9, res


def test_ga_praktikum_in_lab():
    pengampuns, ruangs = _build_data(8)
    config = {"pop_size": 40, "pc": 0.8, "pm": 0.05, "max_gen": 300, "target_fitness": 1.0}
    res = run_ga(pengampuns, ruangs, config, semester="II", tahun_ajar="2026/2027")
    ruang_jenis = {r["id"]: r["jenis_ruang"] for r in ruangs}
    for g in res["genes"]:
        # find is_praktikum by matching mk id (every 4th is praktikum)
        if g["mk_id"] % 4 == 0:
            assert ruang_jenis[g["ruang_id"]] == "Lab TI", g
