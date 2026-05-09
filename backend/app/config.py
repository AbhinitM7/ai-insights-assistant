from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    gemini_api_key: str
    database_url: str = "sqlite+aiosqlite:///./data/insights.db"
    chroma_persist_dir: str = "./data/chroma"
    csv_data_dir: str = "./data/csv"
    pdf_data_dir: str = "./data/pdfs"
    app_name: str = "AI Insights Assistant"
    debug: bool = False

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()