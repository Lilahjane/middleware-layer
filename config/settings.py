# config/settings.py
import os

class Config:
    """Application configuration."""
    SCRAPE_TIMEOUT = int(os.getenv('SCRAPE_TIMEOUT', 30))
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    ERROR_LOG_FILE = os.getenv('ERROR_LOG_FILE', 'errors.log')