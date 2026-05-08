"""
logger.py
---------
Centralized logging setup using Loguru.
Import `logger` from this module in every service/route for consistent logging.
Loguru provides structured, colorful, easy-to-read logs.
"""

import sys                          # sys.stderr: where logs are written
from loguru import logger           # loguru: beautiful structured logging library


def setup_logger() -> None:
    """
    Configure Loguru logger with a standard format.
    Called once at app startup in main.py.
    """

    # Remove the default Loguru handler so we can add our own
    logger.remove()

    # Add a new handler that writes to the console (stderr)
    # Format: timestamp | log level | module name | log message
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "   # timestamp in green
               "<level>{level: <8}</level> | "                   # log level padded
               "<cyan>{name}</cyan> | "                          # module name in cyan
               "<white>{message}</white>",                        # actual message
        level="INFO",               # Only log INFO and above (INFO, WARNING, ERROR)
        colorize=True,              # Enable colored output in terminal
    )

    # Also write logs to a file for persistence
    logger.add(
        "logs/app.log",             # Log file path
        rotation="10 MB",           # Start a new file when current reaches 10 MB
        retention="7 days",         # Keep logs for 7 days then delete
        level="DEBUG",              # Write all levels including DEBUG to file
        format="{time} | {level} | {name} | {message}",
    )


# Re-export loguru's logger so other modules just do:
# from app.logger.logger import logger
__all__ = ["logger", "setup_logger"]
