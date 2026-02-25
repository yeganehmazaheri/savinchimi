from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()


class Settings(BaseModel):
    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # DB
    DB_PATH: str = os.getenv("DB_PATH", "data/app.db")

    # ZAI
    ZAI_API_KEY: str = os.getenv("ZAI_API_KEY", "1a133757ea914cf1b9ab4b13d4b179a8.e6kqh4ORQdlOKyTY")
    ZAI_MODEL: str = os.getenv("ZAI_MODEL", "glm-4.5-flash")
    ZAI_BASE_URL: str = os.getenv("ZAI_BASE_URL", "https://api.z.ai/api/paas/v4")

    # RAG
    ANSWERS_PATH: str = os.getenv("ANSWERS_PATH", "app/documents/answers.txt")
    TOP_K: int = int(os.getenv("TOP_K", "3"))


settings = Settings()
