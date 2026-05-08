"""
main.py
-------
FastAPI application entry point.
Creates the app, registers routes, sets up logging and DB on startup.

Run with:
  uvicorn app.main:app --reload
Then open: http://localhost:8000/docs
"""

from fastapi import FastAPI                         # FastAPI: the web framework
from fastapi.middleware.cors import CORSMiddleware  # CORS: allow Streamlit to call this API

from app.config.settings import settings            # app settings (name, version, debug)
from app.logger.logger import logger, setup_logger  # loguru logger
from app.database.connection import create_tables   # creates DB tables on startup
from app.api.routes import router                   # our API route handlers


# ── Initialize logger ─────────────────────────────────────────────────────────
# Must be called before anything else so all logs use the correct format
setup_logger()


# ── Create FastAPI app ────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,           # shown in /docs UI
    version=settings.APP_VERSION,      # shown in /docs UI
    description="Intelligent Document Extraction Platform using OCR + LLM",
    docs_url="/docs",                  # Swagger UI available at /docs
    redoc_url="/redoc",                # ReDoc UI available at /redoc
)


# ── CORS Middleware ───────────────────────────────────────────────────────────
# Allows the Streamlit frontend (running on port 8501) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # allow all origins (restrict in production)
    allow_methods=["*"],        # allow all HTTP methods
    allow_headers=["*"],        # allow all headers
)


# ── Startup event ─────────────────────────────────────────────────────────────
@app.on_event("startup")
def on_startup():
    """
    Runs once when the server starts.
    Creates DB tables if they don't exist yet.
    """
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    create_tables()             # ensure all ORM models have tables in the DB
    logger.info("Application startup complete.")


# ── Register routes ───────────────────────────────────────────────────────────
# All routes from routes.py are mounted here under the /api prefix
app.include_router(router)


# ── Root health check ─────────────────────────────────────────────────────────
@app.get("/", tags=["health"])
def health_check():
    """
    Simple health check endpoint.
    Returns app name and status so you can verify the server is running.
    """
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
    }
