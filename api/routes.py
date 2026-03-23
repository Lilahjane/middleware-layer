# api/routes.py
from flask import Blueprint, request, jsonify
from services.scrape_service import process_url
from services.error_service import create_error_response
from util.validate_url import validate_url

scrape_bp = Blueprint('scrape', __name__)

@scrape_bp.route('/scrape', methods=['POST'])
def scrape():
    """Scrape a single recipe from URL."""
    data = request.get_json()
    if not data:
        return jsonify(create_error_response(
            "validation_error",
            "Request body must be valid JSON"
        )), 400

    url = data.get('url', '').strip()
    timeout = data.get('timeout', 30)

    # Validate URL
    valid, error_msg = validate_url(url)
    if not valid:
        return jsonify(create_error_response(
            "validation_error",
            error_msg,
            source_url=url
        )), 400

    # Process
    result = process_url(url, timeout)
    status_code = 200 if not result.get("error") else 400
    return jsonify(result), status_code

# You can also add other endpoints like /assign-recipe-id, /bulk-scrape, etc.
# But keep them minimal, delegating to services.