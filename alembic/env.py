import os
import sys
from pathlib import Path
from logging.config import fileConfig

from dotenv import dotenv_values, load_dotenv
from sqlalchemy import engine_from_config, pool
from sqlalchemy.engine import make_url
from alembic import context

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

backend_dir = Path(__file__).resolve().parents[1] / "backend"
env_file = backend_dir / ".env"
if not env_file.is_file():
    raise RuntimeError(f"Required environment file not found: {env_file}")

database_url = dotenv_values(env_file).get("DATABASE_URL")
if not database_url:
    raise RuntimeError(f"DATABASE_URL is missing from {env_file}")

backend_path = str(backend_dir)
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

load_dotenv(env_file, override=True)
os.environ["DATABASE_URL"] = database_url

database_host = make_url(database_url).host
if not database_host or database_host.lower() in {"localhost", "127.0.0.1", "::1"}:
    raise RuntimeError("DATABASE_URL must point to the configured remote database, not localhost")

from app.core.config import settings

if settings.DATABASE_URL != database_url:
    raise RuntimeError("Application settings did not load DATABASE_URL from backend/.env")

config.set_main_option("sqlalchemy.url", settings.DATABASE_URL.replace("%", "%%"))

import app.models  # noqa: F401
from app.db.database import Base
target_metadata = Base.metadata


def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    config.set_main_option("sqlalchemy.url", settings.DATABASE_URL.replace("%", "%%"))
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
