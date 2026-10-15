"""Application entry point and FastAPI server for EvoAcademy.

Initializes configuration, structured logging, FastAPI application, exception handlers,
and mounts API routing for the Evolutionary Algorithm Mentor Surrogate.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.api.routes import router as api_router
from app.core.config import get_config
from app.core.exceptions import MentorSystemError
from app.core.logging import get_logger, setup_logging

logger = get_logger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager for startup and shutdown routines."""
    setup_logging()
    config = get_config()
    logger.info("Starting %s v%s in %s mode", config.app.name, config.app.version, config.app.environment)
    logger.info("Active intents: %s", ", ".join(config.router.supported_intents))
    yield
    logger.info("Shutting down %s", config.app.name)


def create_app() -> FastAPI:
    """Application factory for the EvoAcademy FastAPI service."""
    setup_logging()
    config = get_config()

    app = FastAPI(
        title="EvoAcademy - Evolutionary Algorithm Mentor Surrogate",
        description=(
            "Research-oriented AI mentor surrogate specialized in Evolutionary Algorithms, "
            "Metaheuristic Optimization, and Natural Computing."
        ),
        version=config.app.version,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # CORS Middleware to support local frontend development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount API routes
    app.include_router(api_router)

    # Root information endpoint
    @app.get("/", tags=["Root"])
    def root() -> dict[str, str]:
        return {
            "service": config.app.name,
            "version": config.app.version,
            "status": "online",
            "docs_url": "/docs",
            "health_check": "/health",
            "ask_endpoint": "/api/v1/ask",
        }

    # Custom Exception Handlers
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = []
        for err in exc.errors():
            loc = " -> ".join(str(l) for l in err.get("loc", []))
            errors.append(f"{loc}: {err.get('msg')}")
        logger.warning("Validation error on %s %s: %s", request.method, request.url.path, errors)
        return JSONResponse(
            status_code=422,
            content={
                "error": "Validation Error",
                "details": errors,
            },
        )

    @app.exception_handler(MentorSystemError)
    async def mentor_system_exception_handler(request: Request, exc: MentorSystemError) -> JSONResponse:
        logger.error("Domain exception on %s %s: %s", request.method, request.url.path, exc.message)
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": exc.__class__.__name__,
                "message": exc.message,
                "details": exc.details,
            },
        )

    return app


app = create_app()


def main() -> int:
    """Bootstraps the development web server directly."""
    print("Starting EvoAcademy FastAPI backend on http://0.0.0.0:8000...")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)
    return 0


if __name__ == "__main__":
    main()
