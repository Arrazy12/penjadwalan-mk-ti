from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models import User, JadwalHasil, PengampunMK, MataKuliah, Ruang, Dosen
from app.api.auth import get_current_user, require_admin
import io
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
from fastapi.responses import StreamingResponse

router = APIRouter()


@router.get("/excel")
def export_excel(
    semester: str = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(JadwalHasil)
    if semester:
        q = q.filter(JadwalHasil.semester == semester)
    rows = q.all()
    wb = Workbook()
    ws = wb.active
    ws.title = "Jadwal MK"
    ws.append(["ID", "MK", "Kode MK", "Dosen", "Ruang", "Hari", "Sesi", "Durasi", "Semester", "Tahun Ajaran", "Kelas"])
    for j in rows:
        peng = db.query(PengampunMK).filter(PengampunMK.id == j.id_pengampu).first()
        dosen = db.query(Dosen).filter(Dosen.id == peng.id_dosen).first() if peng else None
        mk = db.query(MataKuliah).filter(MataKuliah.id == j.id_mk).first()
        ruang = db.query(Ruang).filter(Ruang.id == j.id_ruang).first()
        ws.append([
            j.id, mk.nama_mk if mk else "", mk.kode_mk if mk else "",
            dosen.nama_dosen if dosen else "", ruang.nama_ruang if ruang else "",
            j.hari, j.sesi_mulai, j.durasi_sesi, j.semester, j.tahun_ajar,
            peng.kelas if peng else "",
        ])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=jadwal_mk.xlsx"},
    )


@router.get("/pdf")
def export_pdf(
    semester: str = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    q = db.query(JadwalHasil)
    if semester:
        q = q.filter(JadwalHasil.semester == semester)
    rows = q.all()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4))
    data = [["MK", "Kode MK", "Dosen", "Ruang", "Hari", "Sesi", "Durasi", "Semester", "Kelas"]]
    for j in rows:
        peng = db.query(PengampunMK).filter(PengampunMK.id == j.id_pengampu).first()
        dosen = db.query(Dosen).filter(Dosen.id == peng.id_dosen).first() if peng else None
        mk = db.query(MataKuliah).filter(MataKuliah.id == j.id_mk).first()
        ruang = db.query(Ruang).filter(Ruang.id == j.id_ruang).first()
        data.append([
            mk.nama_mk if mk else "", mk.kode_mk if mk else "",
            dosen.nama_dosen if dosen else "", ruang.nama_ruang if ruang else "",
            j.hari, j.sesi_mulai, str(j.durasi_sesi), j.semester,
            peng.kelas if peng else "",
        ])
    t = Table(data)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
    ]))
    doc.build([t])
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=jadwal_mk.pdf"},
    )
