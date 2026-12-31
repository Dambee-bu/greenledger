
from functools import lru_cache

import sqlalchemy
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "GreenLedger"
    app_env: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    db_host: str = "localhost"
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_name: str = "greenledger"
    db_user: str = "greenledger"
    db_password: str = "greenledger_dev_password"

    raw_data_path: str = "data/raw"

    s3_enabled: bool = False
    s3_bucket_name: str = ""
    s3_region: str = "af-south-1"
    s3_prefix: str = "bronze"

    @property
    def database_url(self) -> URL:
        return URL.create(
            drivername=(
                "postgresql+psycopg"
                if sqlalchemy.__version__.startswith("2.")
                else "postgresql+psycopg2"
            ),
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
