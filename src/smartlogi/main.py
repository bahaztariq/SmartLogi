from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from smartlogi.api import api_router
from smartlogi.core.config import get_settings
from smartlogi.core.logging import setup_logging
from smartlogi.shared.responses import register_exception_handlers


def create_app() -> FastAPI:
    settings = get_settings()
    setup_logging()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Smart Delivery Management System (SDMS)",
        debug=settings.debug,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],  # Or specify ["Authorization", "Content-Type"]
    )

    register_exception_handlers(app)
    app.include_router(api_router)

    @app.get("/health", tags=["Health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()


def main() -> None:
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "smartlogi.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )
