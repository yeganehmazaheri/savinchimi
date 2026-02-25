from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .routes.health import router as health_router
from .routes.chat import router as chat_router
from .routes.export import router as export_router

from .database.db import init_db
from .documents.index_builder import build_index


def create_app() -> FastAPI:
    app = FastAPI(title="Chatbot Backend", version="1.0.0")

    # CORS (فعلاً بازتر؛ بعداً محدودش می‌کنیم)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Startup: دیتابیس و ایندکس
    @app.on_event("startup")
    def _startup():
        init_db()
        build_index()

    # Routers
    app.include_router(health_router)
    app.include_router(chat_router, prefix="/chat", tags=["chat"])
    app.include_router(export_router, prefix="/export", tags=["export"])

    return app
