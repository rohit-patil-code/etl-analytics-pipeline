import logging
import sys
from config.settings import LOG_FILE_PATH

def setup_logger(name: str = "ETL_Pipeline") -> logging.Logger:
    """
    Configures and returns a logger instance with both console and file handlers.
    """
    logger = logging.getLogger(name)
    
    # Avoid adding duplicate handlers if logger is already configured
    if logger.hasHandlers():
        return logger

    logger.setLevel(logging.INFO)

    # Log Formatter
    formatter = logging.Formatter(
        fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File Handler
    try:
        file_handler = logging.FileHandler(LOG_FILE_PATH, encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        # Fallback if file handler setup fails
        logger.warning(f"Failed to configure file logging handler: {e}")

    return logger

# Global logger instance for simple importing across modules
logger = setup_logger()
