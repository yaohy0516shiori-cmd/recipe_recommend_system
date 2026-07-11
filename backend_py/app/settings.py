from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str=(
        "postgresql://postgres:postgres@localhost:5433/recipe"
    )

    model_config=SettingsConfigDict(env_file=".env",env_file_encoding="utf-8",extra="ignore")

@lru_cache
def get_settings():
    return Settings()

settings=get_settings()