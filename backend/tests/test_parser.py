import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.parser.daftar_mk import parse_daftar_mk, _split_sks
from app.parser.tabel_bantu import parse_tabel_bantu
from app.parser.jadwal_ref import parse_jadwal_ref

DATA = os.path.join(os.path.dirname(__file__), "..", "..", "RAW DATA")


def test_split_sks():
    assert _split_sks("3") == (3, 0)
    assert _split_sks("2+1") == (2, 1)
    assert _split_sks("2") == (2, 0)
    assert _split_sks("") == (0, 0)


def test_daftar_mk_parse():
    with open(os.path.join(DATA, "Daftar MK.csv"), "rb") as f:
        r = parse_daftar_mk(f.read())
    assert r["errors"] == []
    assert len(r["mata_kuliah"]) == 43
    praktikum = [m for m in r["mata_kuliah"] if m["is_praktikum"]]
    assert any("Proses Manufaktur" in m["nama_mk"] for m in praktikum)
    # sks 2+1 split
    pm = [m for m in r["mata_kuliah"] if m["nama_mk"] == "Proses Manufaktur + Praktikum"][0]
    assert pm["sks_teori"] == 2
    assert pm["sks_praktikum"] == 1
    # semester forward-fill: blank semester rows inherit previous
    assert all(m["semester"] in ("II", "IV", "VII", "PILIHAN") for m in r["mata_kuliah"])


def test_tabel_bantu_parse():
    with open(os.path.join(DATA, "Tabel Bantu.csv"), "rb") as f:
        r = parse_tabel_bantu(f.read())
    assert len(r["dosen"]) == 21
    suci = [d for d in r["dosen"] if "Suci Ayu" in d["nama_dosen"]][0]
    assert suci["total_sks"] == 18
    assert any("melebihi batas" in e for e in r["errors"])


def test_jadwal_ref_parse():
    with open(os.path.join(DATA, "JADWAL MK SEMESTER 2024-2025 GANJIL.csv"), "rb") as f:
        r = parse_jadwal_ref(f.read())
    assert set(r["rooms"]) == {"U2A - 106", "U2A - 212", "U2A - 310", "U2A - 413",
                               "U2A - 414", "Lab TI", "MKU"}
    assert len(r["dosen_codes"]) > 0
    assert r["dosen_codes"]["SOFI"].upper().startswith("SOFIYANURRIYANTI")
