from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    bot_token: SecretStr
    database_url: str = "sqlite+aiosqlite:///./orders.db"
    log_level: str = "INFO"
    admin_ids_raw: str = Field(default="", validation_alias="ADMIN_IDS")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def admin_ids(self) -> frozenset[int]:
        if not self.admin_ids_raw.strip():
            return frozenset()

        try:
            return frozenset(
                int(value.strip())
                for value in self.admin_ids_raw.split(",")
                if value.strip()
            )
        except ValueError as error:
            raise ValueError(
                "ADMIN_IDS must be a comma-separated list of integers"
            ) from error


@lru_cache
def get_settings() -> Settings:
    return Settings()
