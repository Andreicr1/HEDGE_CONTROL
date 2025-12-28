import os
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    app_name: str = "Hedge Control API"
    environment: str = Field(default="dev")
    database_url: str = Field(
        default=os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://postgres:postgres@localhost:5432/hedge_control",
        )
    )
    api_prefix: str = "/api"
    enable_docs: bool = True
    secret_key: str = Field(default=os.getenv("SECRET_KEY", "change-me"))
    access_token_expire_minutes: int = 60
    algorithm: str = "HS256"
    webhook_secret: str = Field(default=os.getenv("WEBHOOK_SECRET", ""))

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
