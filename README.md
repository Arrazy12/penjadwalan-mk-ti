# Website Penjadwalan Mata Kuliah Berbasis Algoritma Genetika

Sistem informasi penjadwalan perkuliahan otomatis berbasis web untuk Program Studi Teknik Industri, menggunakan Algoritma Genetika.

## Struktur Repositori

```
backend/          # FastAPI + SQLAlchemy + Celery (Python)
frontend/         # Next.js 14 + Tailwind (App Router)
alembic.ini       # DB migration config
docker-compose.yml# PostgreSQL + Redis + Backend + Worker + Frontend
RAW DATA/         # Data master asli (CSV)
PRD/              # Spesifikasi produk
```

## Tech Stack (MVP)

- **Frontend**: Next.js 14 (App Router), Tailwind CSS, shadcn/ui-style komponen
- **Backend**: Python FastAPI, SQLAlchemy 2.0, Alembic
- **Worker**: Celery + Redis (generate jadwal asinkron)
- **Database**: PostgreSQL
- **Auth**: JWT + bcrypt
- **Export**: Excel (openpyxl), PDF (reportlab)
- **GA Engine**: Python murni (kromosom, hard/soft constraint, roulette wheel, 2-point crossover, mutasi repetitif)

## Persyaratan

- Python 3.12 (rekomendasi; kompatibel dengan 3.10+)
- PostgreSQL
- Redis
- Node.js 20+ (frontend)

> Catatan: `passlib` tidak lagi digunakan — autentikasi memakai `bcrypt` secara langsung (lebih kompatibel dengan Python 3.12 dan bcrypt 4.x).

## Menjalankan Backend (tanpa Docker)

```bash
cd backend
cp .env.example .env
# sesuaikan DATABASE_URL jika perlu
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Backend berjalan di `http://localhost:8000`. Dokumentasi API otomatis di `/docs`.

## Menjalankan Worker

```bash
cd backend
celery -A app.workers.celery_app worker --loglevel=info
```

## Menjalankan Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend berjalan di `http://localhost:3000`.

## Dengan Docker Compose

```bash
docker-compose up --build
```

## Akun Default

Tidak ada akun bawaan. Daftarkan akun admin melalui `POST /auth/register` (perlu autentikasi admin) atau tambahkan langsung ke tabel `users` di database.

## Uji Backend

```bash
cd backend
pip install pytest
pytest tests/ -v
```

## Rencana Implementasi (4 Fase)

1. **Fase 1** (Minggu 1-2): Fondasi, master data, parser CSV, auth, DB — **selesai**
2. **Fase 2** (Minggu 3-5): Engine AG + worker Celery — **selesai**
3. **Fase 3** (Minggu 6-7): UI/UX, timetable, override, ekspor — **selesai (scaffolding)**
4. **Fase 4** (Minggu 8): Pengujian & deployment

## Catatan Implementasi

- Delimiter CSV: titik koma (`;`), parser toleran baris kosong / sel bergabung.
- SKS "2+1" dipisah menjadi sks_teori + sks_praktikum; praktikum dipaksa ke Lab TI.
- Semester kolom kosong diisi dengan forward-fill.
- Satu dosen (Ir. Suci Ayu Lestari) total 18 SKS melebihi batas 16 — ditandai sebagai peringatan saat impor.
- File `Pembagian_MK.csv` tidak tersedia; data dosen diambil dari `Daftar MK.csv` (kolom KELAS) dan `Tabel Bantu.csv`.
