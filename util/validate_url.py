# utils/url_utils.py
import re
from urllib.parse import urlparse
from typing import Tuple, Optional

def validate_url(url: str) -> Tuple[bool, Optional[str]]:
    """
    Validate URL format.

    Returns:
        Tuple: (is_valid, error_message)
    """
    if not url or not isinstance(url, str):
        return False, "URL must be a non-empty string"

    url = url.strip()

    # Basic URL pattern check
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)

    if not url_pattern.match(url):
        return False, "Invalid URL format. Must start with http:// or https://"

    # Check for valid domain
    try:
        result = urlparse(url)
        if not result.netloc:
            return False, "URL must contain a valid domain"
    except Exception as e:
        return False, f"URL validation error: {str(e)}"

    return True, None