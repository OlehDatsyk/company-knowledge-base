"""
Application entrypoint.

Creates and configures the FastAPI app: logging, CORS, exception handlers,
routers, and the static frontend dashboard. Run with:

    uvicorn app.main:app --reload
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import chat, documents, health, search
from app.core.config import get_settings
from app.core.exceptions import KnowledgeBaseError
from app.core.logging_config import configure_logging, get_logger

settings = get_settings()
configure_logging(settings)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s v%s (env=%s)", settings.app_name, settings.app_version, settings.app_env)
    settings.ensure_directories()
    if not settings.openai_api_key:
        logger.warning(
            "OPENAI_API_KEY is not set. Uploading and chat features will fail until it is configured in .env."
        )
    yield
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    description=(
        "Enterprise Retrieval-Augmented Generation (RAG) knowledge base. "
        "Upload internal documentation and search it using natural language, "
        "with grounded, cited answers powered by OpenAI."
    ),
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(KnowledgeBaseError)
async def knowledge_base_exception_handler(request: Request, exc: KnowledgeBaseError) -> JSONResponse:
    logger.warning("Handled application error on %s: %s", request.url.path, exc.message)
    return JSONResponse(status_code=exc.status_code, content={"error": exc.__class__.__name__, "detail": exc.message})


API_PREFIX = "/api/v1"
app.include_router(health.router, prefix=API_PREFIX)
app.include_router(documents.router, prefix=API_PREFIX)
app.include_router(search.router, prefix=API_PREFIX)
app.include_router(chat.router, prefix=API_PREFIX)

# Static frontend dashboard
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", include_in_schema=False)
async def root() -> FileResponse:
    """Serve the dashboard single-page application."""
    return FileResponse("app/static/index.html")
