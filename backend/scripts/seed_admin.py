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

# Load .env (if present) from the backend directory so ADMIN_* defaults are picked up
try:
    from dotenv import load_dotenv
    _backend_dir = Path(__file__).resolve().parent.parent
    load_dotenv(_backend_dir / ".env")
except Exception:
    pass

# Ensure the project root is importable regardless of where this script is run from
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core import security  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.db.database import Base, SessionLocal, engine  # noqa: E402
from app.models import User, UserRole  # noqa: E402


def main() -> None:
    username = os.getenv("ADMIN_USERNAME", settings.ADMIN_USERNAME)
    email = os.getenv("ADMIN_EMAIL", settings.ADMIN_EMAIL)
    password = os.getenv("ADMIN_PASSWORD", settings.ADMIN_PASSWORD)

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
        print("")
        print("Log in at http://localhost:8000/auth/login (or the frontend /login).")
        print(f"Default password: {password}")
        print("!! CHANGE THIS PASSWORD before any non-local deployment.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
