"""
settings.py
-----------
Application configuration management using pydantic-settings.
All environment variables are read from a .env file or system environment.
Uses pydantic-settings for type-safe, validated configuration.
"""

from pydantic_settings import BaseSettings  # pydantic-settings: reads .env file


class Settings(BaseSettings):
    """
    Central config class — all app settings live here.
    Values are automatically loaded from the .env file.
    """

    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME: str = "Document Extraction Platform"  # Name shown in API docs
    APP_VERSION: str = "1.0.0"                      # API version
    DEBUG: bool = False                              # Enable debug mode

    # ── Database ─────────────────────────────────────────────────────────────
    # PostgreSQL connection string; falls back to local SQLite for easy dev
    DATABASE_URL: str = "sqlite:///./documents.db"
    # Example PostgreSQL value:
    # DATABASE_URL=postgresql://user:password@localhost:5432/docextract

    # ── OCR ──────────────────────────────────────────────────────────────────
    # Path to tesseract executable on Windows
    TESSERACT_CMD: str = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    # ── LLM (OpenAI) ─────────────────────────────────────────────────────────
    OPENAI_API_KEY: str = ""          # OpenAI secret key (set in .env)
    OPENAI_MODEL: str = "gpt-3.5-turbo"  # Which model to use for extraction

    # ── File Upload ───────────────────────────────────────────────────────────
    MAX_FILE_SIZE_MB: int = 10        # Maximum allowed upload size in MB
    UPLOAD_DIR: str = "uploads"       # Directory where uploads are saved

    class Config:
        """Tell pydantic-settings to load from a .env file."""
        env_file = ".env"             # File to read environment variables from
        env_file_encoding = "utf-8"   # Encoding of the .env file


# ── Singleton instance ────────────────────────────────────────────────────────
# Import this everywhere instead of creating a new Settings() each time.
settings = Settings()
