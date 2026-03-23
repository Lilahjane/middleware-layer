# scrapers/safe_extract.py
from typing import Any, Callable, Optional

def safe_scrape(scraper: Any, func: Callable, default: Any = "") -> Any:
    """
    Safely extract a field from a scraper object.
    If the field is missing or an exception occurs, return default.
    """
    try:
        result = func()
        return result if result is not None else default
    except Exception:
        return default