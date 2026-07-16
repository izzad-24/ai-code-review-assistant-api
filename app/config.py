from pydantic_settings import BaseSettings
from functools import lru_cache

# Environment variables
class Settings(BaseSettings):
    # Groq API
    groq_api_key: str
    groq_model: str = "llama-3.3-70b-versatile"
    groq_temperature: float = 0.1

    # App metadata
    app_name: str = "AI Code Review Assistant"
    app_version: str = "1.0.0"
    debug: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


# Single shared instance — everything imports this
settings = get_settings()