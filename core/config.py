from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "CEDX Agent Fleet"

    DATABASE_URL: str = "sqlite:///database/cedx.db"

    REPLAY_LLM: bool = True

    LLM_API_KEY: str
    LLM_BASE_URL: str
    LLM_MODEL_CHEAP: str 
    LLM_MODEL_STRONG: str
    LLM_MODEL_EXPENSIVE: str

    MAX_COST_PER_RECORD: float = 0.05
    MAX_AGENT_STEPS: int = 10

    OUTPUT_DIR: str = "out"
    TRANSCRIPT_DIR: str = "transcripts"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


@lru_cache
def get_settings():
    return Settings()