import os
import sys

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.db.database import Base  # noqa: E402
from app.models import Dosen, MataKuliah, PengampunMK  # noqa: E402
from app.services.import_service import import_csv_files  # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "..", "..", "RAW DATA")


def _read(name):
    with open(os.path.join(DATA, name), "rb") as f:
        return f.read()


@pytest.fixture()
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()
    try:
        yield db
    finally:
        db.close()


def _import(db, *files):
    payload = {}
    for name in files:
        key = "daftar_mk" if "Daftar" in name else "tabel_bantu"
        payload[key] = _read(name)
    import_csv_files(payload, db)


def test_import_links_dosen_to_mk_regardless_of_order(session):
    """Regression: the OLD bug imported Daftar MK before Tabel Bantu, so no dosen
    existed to link and the schedule came out empty. The fix makes linking
    order-independent."""
    _import(session, "Daftar MK.csv", "Tabel Bantu.csv")
    assert session.query(Dosen).count() > 0, "no dosen imported"
    assert session.query(MataKuliah).count() > 0, "no mata kuliah imported"
    pengampun = session.query(PengampunMK).count()
    assert pengampun > 0, f"no pengampun links created (schedule would be empty): {pengampun}"


def test_import_idempotent_when_called_twice(session):
    _import(session, "Daftar MK.csv", "Tabel Bantu.csv")
    first_count = session.query(PengampunMK).count()
    _import(session, "Daftar MK.csv", "Tabel Bantu.csv")
    second_count = session.query(PengampunMK).count()
    assert second_count == first_count, "re-import created duplicate pengampun links"


def test_split_import_recovers_when_dosen_arrive_later(session):
    """Upload Daftar MK first (no dosen yet), then Tabel Bantu, then re-import
    Daftar MK: the link pass must create the pengampun once dosen exist."""
    _import(session, "Daftar MK.csv")
    assert session.query(Dosen).count() == 0
    _import(session, "Tabel Bantu.csv")
    assert session.query(Dosen).count() > 0
    _import(session, "Daftar MK.csv")  # re-run link pass now that dosen exist
    assert session.query(PengampunMK).count() > 0, "link pass did not recover relations"
