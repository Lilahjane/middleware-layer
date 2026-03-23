# services/error_service.py
# services/error_service.py
from models.error_model import ErrorResponse
from log.recipe_logger import error_logger  

def create_error_response(
    error_type: str,
    error_message: str,
    source_url: str = None,
    error_id: str = None 
) -> dict:
    """
    Build a standardized error response dictionary.
    Also logs the error.
    """
    error = ErrorResponse(
        error_id=error_id,
        error_type=error_type,
        error_message=error_message,
        source_url=source_url
    )
    error_logger.error(f"{error_type}: {error_message} | URL: {source_url}")
    return error.to_dict()