# Technical Architecture & Implementation Guide

**Project:** Middleware Pipeline (Scraping & ETL)  
**Version:** 1.0  
**Last Updated:** 2026-03-22  

---

## Table of Contents

1. [Executive Summary](#executive-summary)  
2. [Project Architecture Overview](#project-architecture-overview)  
3. [Directory Structure & Organization](#directory-structure--organization)  
4. [File-by-File Breakdown](#file-by-file-breakdown)  
5. [Current Implementation Status](#current-implementation-status)  
6. [Scalability Strategy](#scalability-strategy)  
7. [Database Integration Roadmap](#database-integration-roadmap)  
8. [Technical Decisions & Rationale](#technical-decisions--rationale)  
9. [Dependencies & Technology Stack](#dependencies--technology-stack)  
10. [Deployment & Environment Configuration](#deployment--environment-configuration)  

---

## Executive Summary

The **Middleware Pipeline** is a modular, Flask-based backend service that scrapes structured recipe data from public web pages, validates the results, and returns standardized JSON responses. Its primary purpose is to serve as a reliable data ingestion layer for a larger recipe management platform. The system currently provides a fully functional scraping API with integrated error handling, validation, and logging. It is designed with a clear separation of concerns, enabling future extensions such as a PostgreSQL database layer, queuing for high throughput, and advanced transformation pipelines. This document outlines the current architecture, implementation status, and the phased roadmap to transform the service into a production-ready data pipeline.

---

## Project Architecture Overview

The system follows a layered, pipeline‑oriented design. Each layer has a distinct responsibility, and communication flows strictly from top to bottom.

### Conceptual Data Flow

```
[ Client Request ]
       ↓
[ API Layer (routes.py) ]
       ↓
[ Orchestration Service (scrape_service.py) ]
       ↓
┌──────────────────────────────────────────┐
│  Scraping Layer (recipe_scraper.py)     │
│    ↓                                     │
│  Validation Layer (validation_service)  │
│    ↓                                     │
│  Error Service (error_service)           │
└──────────────────────────────────────────┘
       ↓
[ Logging & Response Formation ]
       ↓
[ Return to Client ]
```

### Architectural Layers

1. **API Layer** – Thin HTTP endpoints that parse requests, delegate to services, and return JSON.  
2. **Service Layer** – Orchestrates workflows, applies business logic, and composes responses.  
3. **Scraper Layer** – Pure data extraction using `recipe_scrapers` library; returns raw data or error tuples.  
4. **Validation Layer** – Enforces business rules (e.g., ingredients must be non‑empty).  
5. **Error Handling Layer** – Centralized error object creation and logging.  
6. **Utility Modules** – Reusable helpers (URL validation, safe extraction).  
7. **Configuration & Logging** – Environment‑based settings and file‑based error logging.

This separation ensures that each component can be tested, replaced, or scaled independently.

---

## Directory Structure & Organization

The project is organized into logical packages that mirror the architectural layers. The current structure is:

```
middleware-layer/
├── .venv/                     # Virtual environment (ignored)
├── api/
│   └── routes.py              # Flask endpoints (thin controllers)
├── config/
│   └── settings.py            # Centralized configuration
├── log/                       # Custom logging module
│   └── recipe_logger.py       # Logger factory and handler
├── models/
│   ├── error_model.py         # Error response dataclass
│   └── recipe_model.py        # (placeholder) Recipe response models
├── scrapers/
│   ├── recipe_scraper.py      # Core scraping logic
│   └── safe_extract.py        # Helper for safe attribute extraction
├── services/
│   ├── error_service.py       # Builds error responses
│   ├── scrape_service.py      # Orchestrates the scraping workflow
│   └── validation_service.py  # Recipe validation rules
├── util/
│   └── validate_url.py        # URL format validation
├── __init__.py                # Flask app factory
├── errors.log                 # Rotating log file
└── requirements.txt           # Python dependencies
```

**Design Principles**  
- **Separation of Concerns** – Each directory handles a single aspect of the system.  
- **Modularity** – Modules are self‑contained with well‑defined interfaces.  
- **Scalability** – The pipeline can be extended with new services (e.g., caching, queue) without affecting existing layers.  
- **Testability** – Pure functions and clear inputs/outputs make unit testing straightforward.

---

## File-by-File Breakdown

### `__init__.py`
- **Purpose**: Flask application factory.  
- **Key Functions**: `create_app()` – initializes the app, registers blueprints, and defines a basic `/status` endpoint.  
- **Dependencies**: Imports `api.routes` blueprint.  
- **Status**: ✅ Complete

### `api/routes.py`
- **Purpose**: Defines the `/scrape` endpoint and any future endpoints.  
- **Key Functions**:  
  - `scrape()` – validates input URL, calls `scrape_service.process_url()`, returns JSON response with appropriate HTTP status.  
- **Dependencies**: `services.scrape_service`, `services.error_service`, `util.validate_url`.  
- **Status**: ✅ Complete

### `config/settings.py`
- **Purpose**: Centralizes environment‑based configuration.  
- **Key Variables**:  
  - `SCRAPE_TIMEOUT`, `LOG_LEVEL`, `DEBUG`, `ERROR_LOG_FILE`  
- **Status**: ✅ Complete

### `log/recipe_logger.py`
- **Purpose**: Configures a rotating file logger for errors.  
- **Key Functions**: `get_error_logger()` – returns a `logging.Logger` instance with a `RotatingFileHandler`.  
- **Dependencies**: `config.settings` for log file path and level.  
- **Status**: ✅ Complete

### `models/error_model.py`
- **Purpose**: Defines the structure of error responses using a dataclass.  
- **Key Class**: `ErrorResponse` with fields `error`, `error_id`, `error_type`, etc.  
- **Dependencies**: None.  
- **Status**: ✅ Complete

### `models/recipe_model.py`
- **Purpose**: (Planned) Will define the structure of successful recipe responses (e.g., Pydantic models for validation).  
- **Status**: ⏳ Planned

### `scrapers/recipe_scraper.py`
- **Purpose**: Encapsulates all interactions with the `recipe_scrapers` library.  
- **Key Function**: `scrape_recipe(url, timeout) -> (recipe_dict, error_tuple)`  
- **Dependencies**: `scrapers.safe_extract.safe_scrape`.  
- **Status**: ✅ Complete

### `scrapers/safe_extract.py`
- **Purpose**: Helper to safely retrieve a field from a scraper object, returning a default on failure.  
- **Key Function**: `safe_scrape(scraper, func, default)`  
- **Dependencies**: None.  
- **Status**: ✅ Complete

### `services/error_service.py`
- **Purpose**: Creates standardized error dictionaries and logs the error.  
- **Key Function**: `create_error_response(error_type, error_message, source_url, error_id) -> dict`  
- **Dependencies**: `models.error_model.ErrorResponse`, `log.recipe_logger.error_logger`.  
- **Status**: ✅ Complete

### `services/scrape_service.py`
- **Purpose**: Orchestrates the entire scraping workflow:  
  1. Call scraper → 2. Validate recipe → 3. Return success or error response.  
- **Key Function**: `process_url(url, timeout) -> dict` (formatted as either success or error response).  
- **Dependencies**: `scrapers.recipe_scraper.scrape_recipe`, `services.validation_service.validate_recipe`, `services.error_service.create_error_response`.  
- **Status**: ✅ Complete

### `services/validation_service.py`
- **Purpose**: Applies business‑level validation to a scraped recipe.  
- **Key Function**: `validate_recipe(recipe) -> (is_valid, (error_type, error_message) or None)`  
- **Dependencies**: None.  
- **Status**: ✅ Complete

### `util/validate_url.py`
- **Purpose**: Validates URL format using regex and `urlparse`.  
- **Key Function**: `validate_url(url) -> (bool, error_message)`  
- **Dependencies**: None.  
- **Status**: ✅ Complete

### `requirements.txt`
- **Purpose**: Lists all Python dependencies with versions.  
- **Key Packages**: `Flask`, `recipe-scrapers`, `flask-cors`, etc.  
- **Status**: ✅ Complete

---

## Current Implementation Status

### ✅ Completed Components

| Component                 | Description                                                     | How It Works                                                                                                             |
| ------------------------- | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| **Scraper Layer**         | Uses `recipe_scrapers` library to fetch and parse recipe HTML.  | `scrape_recipe()` returns raw data or error tuple. All field access is wrapped with `safe_scrape()` to avoid exceptions. |
| **Validation Service**    | Checks that ingredients list is non‑empty and title is present. | `validate_recipe()` returns a boolean and an optional error reason.                                                      |
| **Error Service**         | Creates consistent error objects and logs them.                 | `create_error_response()` builds a dictionary with `error_id`, type, message, and logs the error.                        |
| **Orchestration Service** | Ties scraping, validation, and error handling together.         | `process_url()` handles all steps and returns a unified response dictionary.                                             |
| **API Endpoint**          | `/scrape` (POST) accepts URL and timeout.                       | Delegates to `process_url()` and returns JSON with appropriate HTTP status.                                              |
| **Logging**               | Rotating file logger for errors.                                | `error_logger` in `log/recipe_logger.py` writes to `errors.log`.                                                         |
| **Configuration**         | Centralized settings via environment variables.                 | `config/settings.py` reads `os.getenv` with defaults.                                                                    |
| **URL Validation**        | Basic format check before scraping.                             | `validate_url()` rejects malformed URLs.                                                                                 |

### Interaction Flow (Example)

1. Client POSTs `{"url": "https://example.com/recipe"}` to `/scrape`.  
2. `routes.py` calls `validate_url()` – if invalid, returns 400 error.  
3. `routes.py` calls `process_url()` from `scrape_service`.  
4. `process_url()` calls `scrape_recipe()`.  
   - If scraping fails (timeout, connection), `create_error_response()` returns error dict.  
5. `process_url()` calls `validate_recipe()`.  
   - If invalid (e.g., empty ingredients), `create_error_response()` returns error dict.  
6. On success, `process_url()` returns `{"error": False, "recipe": {...}}`.  
7. `routes.py` returns JSON with status 200 (success) or 400 (validation error) / 500 (scraper error).  

All errors are logged to `errors.log` with the error type and source URL.

---

## Scalability Strategy

The current architecture is designed to scale both horizontally and vertically with minimal changes.

### Concurrent Requests
- Flask can handle multiple concurrent threads; the scraping logic uses network I/O, making it suitable for a threaded WSGI server (e.g., Gunicorn).  
- **Future**: Introduce a task queue (Celery + Redis) for asynchronous processing, allowing the API to return an immediate `202 Accepted` and process jobs in the background.

### Data Volume
- The system currently processes one URL per request. For bulk scraping, the endpoint can accept multiple URLs, but this would block the server.  
- **Planned**: Bulk endpoints will be asynchronous; the orchestration service will be extended to support batch processing with configurable concurrency.

### Geographic Expansion
- The scraper library relies on HTTP requests. Adding a proxy pool or rotating user agents can be implemented in the scraper layer without affecting other modules.

### Modularity Enables Growth
- Because the API, service, and scraper layers are separate, we can:
  - Swap the scraping library or add a fallback.
  - Add caching (Redis) between the service and scraper layers.
  - Introduce a database repository without modifying the existing API.

---

## Database Integration Roadmap

The next major milestone is to persist scraped recipes and errors in a PostgreSQL database. The roadmap is divided into three phases.

### Phase 1: Schema Design & Connection (Estimated 1 week)

**Goals**  
- Define and implement the SQL schema (tables for recipes, errors, ingredients, nutrients).  
- Set up a database connection pool (SQLAlchemy or raw `psycopg2`).  
- Create repository functions (CRUD) for basic operations.  

**Success Criteria**  
- Database tables created with appropriate indexes.  
- Connection string stored in environment variables.  
- Unit tests for inserting and retrieving a single recipe.

### Phase 2: Data Validation & ID Assignment (Estimated 1 week)

**Goals**  
- Integrate recipe ID assignment into the pipeline (currently `recipe_id` is `None`).  
- Modify `process_url()` to store the recipe after successful validation.  
- Add uniqueness constraints (e.g., URL) to prevent duplicates.  
- Update the API response to include the database‑generated ID.  

**Success Criteria**  
- Each successful scrape results in a database record.  
- Duplicate URLs are rejected with a clear error.  
- `recipe_id` returned in the response is the actual primary key from the database.

### Phase 3: Retrieval & Transformation (Estimated 2 weeks)

**Goals**  
- Implement endpoints for retrieving paginated recipes (`GET /recipes`).  
- Add filtering by cuisine, dietary restrictions, etc.  
- Create data transformation layer (e.g., normalizing ingredients into a separate table).  
- Introduce a background task for post‑processing (e.g., enriching nutrients).  

**Success Criteria**  
- `/recipes` endpoint returns paginated results with metadata.  
- Ingredient data is normalized and queryable.  
- Full‑text search available on recipe titles and instructions.

### Long‑Term Enhancements (Post‑MVP)
- Full ETL pipeline with scheduled scraping.  
- Integration with external APIs (nutritional databases).  
- Real‑time monitoring and alerting.

---

## Technical Decisions & Rationale

| Decision                                     | Rationale                                                                                                                                           |
| -------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Modular architecture**                     | Allows independent development, testing, and scaling of each layer. Facilitates team collaboration.                                                 |
| **Error service as single source of truth**  | Centralizes error formatting and logging, ensuring consistency across endpoints and preventing scattered error logic.                               |
| **Safe extraction in scraper layer**         | Keeps the scraper resilient to missing fields without polluting other layers with exception handling.                                               |
| **Validation service separate from scraper** | Business rules (e.g., empty ingredients = error) are part of the domain, not the scraping implementation. This makes validation configurable later. |
| **Flask with blueprints**                    | Lightweight, easy to test, and scales to multiple endpoints via blueprints. Future microservices could be split without rewriting the core.         |
| **Logging to file**                          | Rotating file logs are sufficient for the current scale; later we can add structured logging (JSON) and ship to a central service.                  |
| **Environment‑based configuration**          | Follows twelve‑factor app principles; no hard‑coded values.                                                                                         |

---

## Dependencies & Technology Stack

| Category          | Technology      | Version | Purpose                          |
| ----------------- | --------------- | ------- | -------------------------------- |
| **Language**      | Python          | 3.10+   | Core programming language        |
| **Web Framework** | Flask           | 2.2+    | API server                       |
| **Scraping**      | recipe-scrapers | latest  | Extracts structured recipe data  |
| **CORS**          | Flask-CORS      | latest  | Cross‑origin resource sharing    |
| **HTTP Client**   | (built‑in)      | –       | Used by recipe-scrapers          |
| **Database**      | PostgreSQL      | 14+     | Persistent storage (future)      |
| **ORM**           | SQLAlchemy      | 2.0+    | Database abstraction (future)    |
| **Task Queue**    | Celery          | 5.2+    | Asynchronous processing (future) |
| **Logging**       | Python logging  | –       | Rotating file handler            |

The current `requirements.txt` includes:
```
Flask==2.3.2
recipe-scrapers==14.53.0
flask-cors==4.0.0
```

---

## Deployment & Environment Configuration

### Environment Variables

The application reads the following environment variables:

| Variable         | Default     | Description                                     |
| ---------------- | ----------- | ----------------------------------------------- |
| `SCRAPE_TIMEOUT` | 30          | Default timeout (seconds) for scraping requests |
| `LOG_LEVEL`      | INFO        | Logging level (DEBUG, INFO, WARNING, ERROR)     |
| `ERROR_LOG_FILE` | errors.log  | Path to the error log file                      |
| `FLASK_DEBUG`    | False       | Enables Flask debug mode                        |
| `FLASK_APP`      | __init__.py | Entry point for Flask CLI                       |
| `DATABASE_URL`   | (none)      | PostgreSQL connection string (Phase 1)          |

### Deployment Options

**Development**  
- Run `python __init__.py` or `flask run` from the project root.  
- The built‑in server is suitable for testing only.

**Production**  
- Use a WSGI server like Gunicorn or uWSGI.  
- Example with Gunicorn:  
  ```bash
  gunicorn --bind 0.0.0.0:5000 --workers 4 __init__:create_app()
  ```
- Place behind a reverse proxy (Nginx) for load balancing and static file serving.  
- Use systemd or Docker for process management.

**Containerization**  
A `Dockerfile` can be created to package the application, with environment variables passed at runtime.

### Monitoring & Logging
- Errors are logged to `errors.log`. In production, this should be rotated and sent to a central logging service (e.g., ELK stack).  
- Health check endpoint `/status` returns 200 when the application is running. It can be used by orchestration tools (Kubernetes) for liveness probes.

---

## Next Steps & Conclusion

The Middleware Pipeline has a solid foundation: a clean, modular design with complete scraping, validation, error handling, and logging. The immediate next step is to implement **Phase 1 of the database integration**, which will add persistence and enable more complex queries and analytics.

This architecture ensures that future enhancements—whether adding a queue, expanding to multiple data sources, or building a full ETL pipeline—can be integrated with minimal disruption to existing components. The document serves as the single source of truth for development, code reviews, and onboarding new team members.

---

*For any questions or updates, please contact the project maintainer.*