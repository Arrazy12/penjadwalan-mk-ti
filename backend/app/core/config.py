from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/jadwal_mk"
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    AG_POP_SIZE: int = 100
    AG_PC: float = 0.80
    AG_PM: float = 0.05
    AG_MAX_GEN: int = 1000
    AG_TARGET_FITNESS: float = 1.00
    FRONTEND_URL: str = "http://localhost:3000"

    # Seed admin credentials (used by scripts/seed_admin.py; optional)
    ADMIN_USERNAME: str = "admin"
    ADMIN_EMAIL: str = "admin@example.com"
    ADMIN_PASSWORD: str = "ChangeMe123!"

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
