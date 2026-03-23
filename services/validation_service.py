# services/validation_service.py
from typing import Tuple, Optional, Dict, Any

def validate_recipe(recipe: Dict[str, Any]) -> Tuple[bool, Optional[Tuple[str, str]]]:
    """
    Validate a scraped recipe for completeness.

    Returns:
        (True, None) if valid
        (False, (error_type, error_message)) if invalid
    """
    # Check for empty ingredients
    ingredients = recipe.get("ingredients", [])
    if not ingredients or len(ingredients) == 0:
        return False, ("empty_ingredients", "Recipe has no ingredients")

    # Check for title
    if not recipe.get("title", "").strip():
        return False, ("validation_error", "Recipe has no title")

    # Add other validation rules as needed
    # For example, if you require at least one instruction:
    # instructions = recipe.get("instructions_list", [])
    # if not instructions:
    #     return False, ("validation_error", "Recipe has no instructions")

    return True, None