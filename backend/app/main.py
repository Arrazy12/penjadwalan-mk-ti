from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import engine, Base
from app.api import auth, master, timetable, ag, importcsv, export

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Website Penjadwalan MK - Algoritma Genetika", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(master.router, prefix="/master", tags=["master-data"])
app.include_router(timetable.router, prefix="/jadwal", tags=["timetable"])
app.include_router(ag.router, prefix="/ag", tags=["ag"])
app.include_router(importcsv.router, prefix="/import", tags=["import"])
app.include_router(export.router, prefix="/export", tags=["export"])


@app.get("/health")
def health():
    return {"status": "ok"}
