from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from app.db.database import get_db
from app.models import AGConfig, User
from app.schemas import (
    AGConfigOut, AGConfigCreate, GenerateRequest, GenerateResponse, JobStatus
)
from app.api.auth import get_current_user, require_admin
from app.workers.tasks import generate_jadwal_task, run_generation
import os
import uuid

router = APIRouter()


@router.get("/config", response_model=AGConfigOut)
def get_config(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    cfg = db.query(AGConfig).order_by(AGConfig.id.desc()).first()
    if not cfg:
        cfg = AGConfig()
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return cfg


@router.post("/config", response_model=AGConfigOut, status_code=status.HTTP_201_CREATED)
def set_config(cfg_in: AGConfigCreate, db: Session = Depends(get_db), _: User = Depends(require_admin)):
    cfg = AGConfig(**cfg_in.model_dump())
    db.add(cfg)
    db.commit()
    db.refresh(cfg)
    return cfg


@router.post("/generate", response_model=GenerateResponse, status_code=status.HTTP_202_ACCEPTED)
def generate(
    req: GenerateRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    job_id = str(uuid.uuid4())

    # Vercel has no Celery worker: run inside the request, within a time budget.
    if os.getenv("VERCEL"):
        try:
            result = run_generation(db, req.semester, req.tahun_ajar, req.pop_size,
                                    req.pc, req.pm, req.max_gen, time_limit=15)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        return GenerateResponse(job_id=job_id, status="SUCCESS",
                                message="Jadwal selesai dibuat", result=result)

    generate_jadwal_task.apply_async(
        args=[job_id, req.semester, req.tahun_ajar, req.pop_size, req.pc, req.pm, req.max_gen],
        task_id=job_id,
    )
    return GenerateResponse(job_id=job_id, status="queued", message="Generate jadwal telah dimulai")


@router.get("/status/{job_id}", response_model=JobStatus)
def status_job(job_id: str, _: User = Depends(get_current_user)):
    from app.workers.celery_app import celery_app
    res = celery_app.AsyncResult(job_id)
    info = res.info if isinstance(res.info, dict) else {}
    return JobStatus(
        job_id=job_id,
        status=res.state,
        progress=info.get("progress", 0),
        fitness=info.get("fitness"),
        message=info.get("message") or (str(res.info) if res.state == "FAILURE" else None),
    )


@router.get("/result/{job_id}")
def result_job(job_id: str, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    from app.workers.celery_app import celery_app
    res = celery_app.AsyncResult(job_id)
    if res.state != "SUCCESS":
        raise HTTPException(status_code=400, detail=f"Job belum selesai: {res.state}")
    return res.result
