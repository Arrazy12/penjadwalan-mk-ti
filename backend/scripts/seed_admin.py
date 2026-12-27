"""
Seed an administrator account so you can log in immediately.

Usage (from the backend/ directory):
    python scripts/seed_admin.py

Credentials are read from environment variables with safe dev defaults.
CHANGE the password before any non-local deployment.

Environment variables:
    ADMIN_USERNAME   (default: admin)
    ADMIN_EMAIL      (default: admin@example.com)
    ADMIN_PASSWORD   (default: ChangeMe123!)
"""

import os
import sys
from pathlib import Path

from dotenv import dotenv_values, load_dotenv
from sqlalchemy.engine import make_url

backend_dir = Path(__file__).resolve().parent.parent
env_file = backend_dir / ".env"
if not env_file.is_file():
    raise RuntimeError(f"Required environment file not found: {env_file}")

database_url = dotenv_values(env_file).get("DATABASE_URL")
if not database_url:
    raise RuntimeError(f"DATABASE_URL is missing from {env_file}")

sys.path.insert(0, str(backend_dir))
load_dotenv(env_file, override=True)
os.environ["DATABASE_URL"] = database_url

database_host = make_url(database_url).host
if not database_host or database_host.lower() in {"localhost", "127.0.0.1", "::1"}:
    raise RuntimeError("DATABASE_URL must point to the configured remote database, not localhost")

from app.core import security  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.db.database import Base, SessionLocal, engine  # noqa: E402
from app.models import User, UserRole  # noqa: E402


def main() -> None:
    username = os.getenv("ADMIN_USERNAME", settings.ADMIN_USERNAME)
    email = os.getenv("ADMIN_EMAIL", settings.ADMIN_EMAIL)
    password = os.getenv("ADMIN_PASSWORD", settings.ADMIN_PASSWORD)
    if password == "ChangeMe123!":
        raise RuntimeError("Set a unique ADMIN_PASSWORD in backend/.env before seeding a remote database.")

    # Create tables if they do not exist (idempotent). Prefer `alembic upgrade head`
    # in production; this is a convenience for local setup.
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == username).first()
        if existing:
            print(f"Admin '{username}' already exists. Skipping creation.")
            print(f"  id={existing.id} email={existing.email} role={existing.role}")
            return

        user = User(
            username=username,
            email=email,
            password_hash=security.get_password_hash(password),
            role=UserRole.admin,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print("Admin created successfully.")
        print(f"  username: {user.username}")
        print(f"  email:    {user.email}")
        print(f"  role:     {user.role}")
        print(f"  id:       {user.id}")
        print("Log in at http://localhost:8000/auth/login (or the frontend /login).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
