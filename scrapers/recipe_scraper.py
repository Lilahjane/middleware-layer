# scrapers/recipe_scraper.py
import socket
from typing import Tuple, Optional, Dict, Any
from recipe_scrapers import scrape_html
from scrapers.safe_extract import safe_scrape

def scrape_recipe(url: str, timeout: int = 30) -> Tuple[Optional[Dict[str, Any]], Optional[Tuple[str, str]]]:
    """
    Scrape a recipe from the given URL.

    Returns:
        - On success: (recipe_dict, None)
        - On error: (None, (error_type, error_message))
    """
    old_timeout = socket.getdefaulttimeout()
    socket.setdefaulttimeout(timeout)
    try:
        try:
            scraper = scrape_html(html=None, org_url=url, online=True, supported_only=True)
        finally:
            socket.setdefaulttimeout(old_timeout)
    except socket.timeout:
        return None, ("timeout", f"Request to {url} timed out after {timeout} seconds")
    except ConnectionError as e:
        return None, ("connection_error", f"Connection error: {str(e)}")
    except Exception as e:
        return None, ("scraper_error", f"Scraper error: {str(e)}")

    # Extract fields safely
    recipe = {
        "author": safe_scrape(scraper, scraper.author, ""),
        "canonical_url": safe_scrape(scraper, scraper.canonical_url, ""),
        "category": safe_scrape(scraper, scraper.category, ""),
        "cook_time": safe_scrape(scraper, scraper.cook_time, ""),
        "cooking_method": safe_scrape(scraper, scraper.cooking_method, ""),
        "cuisine": safe_scrape(scraper, scraper.cuisine, ""),
        "description": safe_scrape(scraper, scraper.description, ""),
        "dietary_restrictions": safe_scrape(scraper, scraper.dietary_restrictions, ""),
        "host": safe_scrape(scraper, scraper.host, ""),
        "image": safe_scrape(scraper, scraper.image, ""),
        "ingredients": safe_scrape(scraper, scraper.ingredients, []),
        "instructions_list": safe_scrape(scraper, scraper.instructions_list, []),
        "keywords": safe_scrape(scraper, scraper.keywords, []),
        "language": safe_scrape(scraper, scraper.language, ""),
        "nutrients": safe_scrape(scraper, scraper.nutrients, {}),
        "prep_time": safe_scrape(scraper, scraper.prep_time, ""),
        "ratings": safe_scrape(scraper, scraper.ratings, ""),
        "ratings_count": safe_scrape(scraper, scraper.ratings_count, ""),
        "reviews": safe_scrape(scraper, scraper.reviews, []),
        "site_name": safe_scrape(scraper, scraper.site_name, ""),
        "title": safe_scrape(scraper, scraper.title, ""),
        "total_time": safe_scrape(scraper, scraper.total_time, ""),
        "yields": safe_scrape(scraper, scraper.yields, ""),
        "url": url,
    }

    return recipe, None