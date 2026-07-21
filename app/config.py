from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

# Environment variables
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Groq API
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"
    groq_temperature: float = 0.1

    # App metadata
    app_name: str = "AI Code Review Assistant"
    app_version: str = "1.0.0"
    debug: bool = True

@lru_cache()
def get_settings() -> Settings:
    return Settings()


# Single shared instance — everything imports this
settings = get_settings()