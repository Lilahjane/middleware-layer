# logging/recipe_logger.py
import logging
from logging.handlers import RotatingFileHandler
from config.settings import Config

def get_error_logger():
    """Configure and return a logger for recipe errors."""
    logger = logging.getLogger('recipe_errors')
    logger.setLevel(Config.LOG_LEVEL)

    # Avoid adding multiple handlers if called again
    if not logger.handlers:
        handler = RotatingFileHandler(
            Config.ERROR_LOG_FILE,
            maxBytes=10_000_000,
            backupCount=5
        )
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger

error_logger = get_error_logger() 