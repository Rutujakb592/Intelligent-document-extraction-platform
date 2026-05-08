"""
connection.py
-------------
Database connection setup using SQLAlchemy ORM.
Creates the engine, session factory, and base class for all models.
"""

from sqlalchemy import create_engine          # creates DB engine (connection pool)
from sqlalchemy.orm import sessionmaker, DeclarativeBase  # ORM session + base model
from app.config.settings import settings     # our pydantic-settings config
from app.logger.logger import logger         # loguru logger


# ── Base class for all ORM models ─────────────────────────────────────────────
class Base(DeclarativeBase):
    """
    All SQLAlchemy models inherit from this Base class.
    SQLAlchemy uses it to track all tables and generate schemas.
    """
    pass


# ── Create the database engine ────────────────────────────────────────────────
# connect_args is needed for SQLite only (not for PostgreSQL)
connect_args = {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}

engine = create_engine(
    settings.DATABASE_URL,          # connection string from settings
    connect_args=connect_args,      # SQLite thread safety option
    echo=settings.DEBUG,            # print SQL queries to console if DEBUG=True
)

# ── Session factory ───────────────────────────────────────────────────────────
# SessionLocal creates individual DB sessions for each request
SessionLocal = sessionmaker(
    autocommit=False,               # don't auto-commit; we control transactions
    autoflush=False,                # don't auto-flush before every query
    bind=engine,                    # bind to our engine
)


def get_db():
    """
    FastAPI dependency that provides a database session per request.
    Automatically closes the session when the request is done.

    Usage in routes:
        @router.get("/")
        def my_route(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()             # open a new session
    try:
        yield db                    # provide session to the route handler
    finally:
        db.close()                  # always close session, even if an error occurs


def create_tables() -> None:
    """
    Create all database tables defined in ORM models.
    Called once at app startup in main.py.
    """
    logger.info("Creating database tables if they don't exist...")
    Base.metadata.create_all(bind=engine)   # creates tables from model definitions
    logger.info("Database tables ready.")
