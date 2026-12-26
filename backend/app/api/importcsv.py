from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.models import User
from app.schemas import ImportPreview
from app.api.auth import get_current_user, require_admin
from app.parser import daftar_mk, tabel_bantu, jadwal_ref
from app.services.import_service import import_csv_files

router = APIRouter()


@router.post("/csv", response_model=ImportPreview, status_code=status.HTTP_200_OK)
async def import_csv(
    daftar_mk_file: UploadFile = File(None),
    tabel_bantu_file: UploadFile = File(None),
    jadwal_file: UploadFile = File(None),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    files = {}
    if daftar_mk_file:
        files["daftar_mk"] = await daftar_mk_file.read()
    if tabel_bantu_file:
        files["tabel_bantu"] = await tabel_bantu_file.read()
    if jadwal_file:
        files["jadwal"] = await jadwal_file.read()
    if not files:
        raise HTTPException(status_code=400, detail="Minimal satu file harus diunggah")
    return import_csv_files(files, db)
