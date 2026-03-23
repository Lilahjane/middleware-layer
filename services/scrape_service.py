# services/scrape_service.py
from typing import Tuple, Optional, Dict, Any
from datetime import datetime
from scrapers.recipe_scraper import scrape_recipe
from services.validation_service import validate_recipe
from services.error_service import create_error_response

def process_url(url: str, timeout: int = 30) -> Dict[str, Any]:
    """
    Orchestrate the scraping workflow:
        - scrape
        - validate
        - return success or error response
    """
    # Step 1: scrape
    recipe, error = scrape_recipe(url, timeout)
    if error:
        error_type, msg = error
        return create_error_response(error_type, msg, source_url=url)

    # Step 2: validate
    valid, validation_error = validate_recipe(recipe)
    if not valid:
        error_type, msg = validation_error
        return create_error_response(error_type, msg, source_url=url)

    # Step 3: success
    return {
        "error": False,
        "error_id": None,
        "recipe_id": None,
        "timestamp": datetime.now().isoformat(),
        "source_url": url,
        "recipe": recipe
    }