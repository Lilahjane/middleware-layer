# Technical Architecture Document  
**Data Pipeline – Middleware Layer**

---

## 1. Architecture & Design Document

### Executive Summary

The Middleware Layer serves as the backbone of a recipe data platform. It ingests user‑provided URLs, scrapes structured recipe data using the `recipe_scrapers` library, validates the data against business rules, stores it in a PostgreSQL database, and exposes the data through a REST API for downstream consumption (e.g., a frontend application). The system is built for modularity, testability, and scalability, with clear separation of concerns across API, service, scraper, and data access layers. Key design principles include single responsibility, dependency inversion (services depend on abstractions), and an orchestrated pipeline that decouples data acquisition from validation and persistence.

### Directory Structure & Rationale

The project is organised to separate responsibilities and allow independent evolution of each layer. Below is the current structure with explanations:

```
middleware-layer/
├── __init__.py                     # Flask app factory
├── config/                         # Configuration management
│   ├── __init__.py
│   └── settings.py                 # Environment‑based settings
├── api/                            # HTTP endpoints (thin layer)
│   ├── __init__.py
│   └── routes.py                   # Flask blueprints – only request parsing & response
├── services/                       # Business logic orchestration
│   ├── __init__.py
│   ├── scrape_service.py           # Orchestrates scraping workflow
│   ├── validation_service.py       # Recipe validation rules
│   └── error_service.py            # Standardised error creation & logging
├── scrapers/                       # External data acquisition
│   ├── __init__.py
│   ├── recipe_scraper.py           # Wrapper around recipe_scrapers library
│   └── safe_extract.py             # Helper for safe field extraction
├── models/                         # Data models (Pydantic / dataclasses)
│   ├── __init__.py
│   ├── recipe_model.py             # Recipe response shape
│   └── error_model.py              # Error response schema
├── utils/                          # Pure helpers
│   ├── __init__.py
│   └── url_utils.py                # URL validation
├── logger/                         # Custom logging (avoid naming conflict)
│   ├── __init__.py
│   └── recipe_logger.py            # Rotating file logger
├── database/                       # (Future) Data persistence
│   ├── __init__.py
│   ├── connection.py               # SQLAlchemy engine & session
│   ├── models/                     # SQLAlchemy ORM models
│   │   ├── recipe.py
│   │   ├── raw.py
│   │   ├── error.py
│   │   ├── display_ingredients.py
│   │   └── nutrients.py
│   └── repositories/               # CRUD operations per entity
│       ├── recipe_repository.py
│       ├── error_repository.py
│       └── ...
└── migrations/                     # Alembic version control for DB schema
    └── versions/
```

**Rationale**  
- **`api/`**: Endpoints only translate HTTP requests to service calls. This makes them easy to test with mock services and keeps them unaware of scraping or database details.  
- **`services/`**: Contains the business logic. The orchestration service (`scrape_service`) coordinates the pipeline, while validation and error services encapsulate domain rules.  
- **`scrapers/`**: Isolated scraping logic. The scraper returns raw data or an error tuple; it does not know about validation or API responses.  
- **`models/`**: Plain data structures (dataclasses) used for serialisation. This separation allows the API and services to share a consistent schema without coupling to ORM models.  
- **`database/`**: (Planned) All database concerns live here: connection management, ORM models, and repository classes that abstract SQLAlchemy operations. This isolates SQL logic from the services.  
- **`migrations/`**: Alembic scripts track schema changes in version control, enabling reproducible deployments.  
- **`config/`**: Centralised configuration avoids hard‑coded values across modules.  
- **`logger/`**: Custom logging module (renamed to avoid conflict with Python’s `logging`). All logging goes through a single entry point, making it easy to change output destinations later.  

This layout follows **separation of concerns** and **dependency inversion**: higher‑level modules (services) depend on abstractions (e.g., repository interfaces), not on concrete implementations.

### Component Overview

| Component                            | Purpose               | Responsibilities                                       | Dependencies                                                                       | Pipeline Role                                                     |
| ------------------------------------ | --------------------- | ------------------------------------------------------ | ---------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| **`api/routes.py`**                  | HTTP interface        | Parse JSON, call services, return responses            | `services.scrape_service`, `services.error_service`, `utils.url_utils`             | Entry point; transforms HTTP request into service call.           |
| **`services/scrape_service.py`**     | Orchestration         | Coordinates scraping → validation → response building  | `scrapers.recipe_scraper`, `services.validation_service`, `services.error_service` | Core pipeline orchestrator.                                       |
| **`scrapers/recipe_scraper.py`**     | Data acquisition      | Fetch HTML, extract structured data using library      | `recipe_scrapers`, `safe_extract`                                                  | Produces raw recipe dictionary or error.                          |
| **`services/validation_service.py`** | Business rules        | Enforce minimum data requirements (ingredients, title) | None (pure functions)                                                              | Validates recipe integrity; decides if it’s suitable for storage. |
| **`services/error_service.py`**      | Error standardisation | Build consistent error objects, log errors             | `models.error_model`, `logger.recipe_logger`                                       | Converts exceptions/errors into uniform response shape.           |
| **`models/`**                        | Data schemas          | Define JSON response structures                        | None                                                                               | Provides type safety and serialisation contracts.                 |
| **`utils/url_utils.py`**             | Helpers               | Validate URL format                                    | None                                                                               | Pre‑scraping validation.                                          |
| **`logger/recipe_logger.py`**        | Logging               | Write errors to rotating file                          | `config.settings`                                                                  | Centralised error logging.                                        |

### Data Pipeline Flow

Below is an ASCII representation of the end‑to‑end pipeline from URL input to persisted recipe:

```
┌──────────────┐
│   Frontend   │
│ (UI / Client)│
└──────┬───────┘
       │ POST /api/scrape
       ▼
┌───────────────────────────────────────────────────────────────────────┐
│                             API LAYER                                 │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │  routes.py                                                      │ │
│  │  - Validate URL format (url_utils)                              │ │
│  │  - Call scrape_service.process_url()                            │ │
│  │  - Return JSON (success/error)                                 │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└───────────────────────────────┬───────────────────────────────────────┘
                                │
                                ▼
┌───────────────────────────────────────────────────────────────────────┐
│                           SERVICE LAYER                               │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │  scrape_service.process_url()                                   │ │
│  │   1. Call recipe_scraper.scrape_recipe()                       │ │
│  │   2. If error → build error via error_service → return         │ │
│  │   3. Call validation_service.validate_recipe()                 │ │
│  │   4. If invalid → build error via error_service → return       │ │
│  │   5. Return success response (without recipe_id)               │ │
│  └─────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │  validation_service.validate_recipe()                          │ │
│  │    - Check ingredients not empty                               │ │
│  │    - Check title exists                                        │ │
│  │    - Return (bool, (error_type, msg))                         │ │
│  └─────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │  error_service.create_error_response()                         │ │
│  │    - Create ErrorResponse dataclass                            │ │
│  │    - Log error via logger                                      │ │
│  │    - Return error dict                                         │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└───────────────────────────────┬───────────────────────────────────────┘
                                │
                                ▼
┌───────────────────────────────────────────────────────────────────────┐
│                            SCRAPER LAYER                              │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │  recipe_scraper.scrape_recipe()                                │ │
│  │    - Set socket timeout                                        │ │
│  │    - Call scrape_html() from recipe_scrapers                   │ │
│  │    - Use safe_extract() for each field                         │ │
│  │    - Return (recipe_dict, None) or (None, (error_type, msg))   │ │
│  └─────────────────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────────────────┘

                     (Future: after successful scrape)

       ┌────────────────────────────────────────────────────────────────┐
       │                      DATABASE LAYER                            │
       │  ┌──────────────────────────────────────────────────────────┐ │
       │  │  /assign-recipe-id endpoint                              │ │
       │  │    - Receives recipe JSON                                │ │
       │  │    - Generates UUID                                      │ │
       │  │    - Insert raw recipe into `raw` table (JSONB)         │ │
       │  │    - Insert normalized data into `recipe`,              │ │
       │  │      `display_ingredients`, `nutrients`                  │ │
       │  │    - Return recipe_id to client                          │ │
       │  └──────────────────────────────────────────────────────────┘ │
       └────────────────────────────────────────────────────────────────┘
```

### Database Integration Strategy

The next phase will introduce persistent storage. The strategy is incremental:

1. **Schema Design**  
   - Use PostgreSQL (or a similar relational database) for transactional integrity.  
   - Follow the previously defined tables:  
     - `raw`: stores the original scraped JSONB (source).  
     - `recipe`: core normalized data (title, author, times, etc.).  
     - `display_ingredients`: one‑to‑many table for ingredient strings (normalized).  
     - `nutrients`: one‑to‑one (or one‑to‑many) table for nutritional info.  
     - `error`: logs failed scraping attempts with error details.

2. **ORM & Migrations**  
   - Use **SQLAlchemy** as the ORM to abstract database interactions and provide type safety.  
   - Use **Alembic** for schema migrations. All schema changes are scripted and versioned.

3. **Connection Management**  
   - SQLAlchemy engine configured with connection pooling (e.g., `pool_size=10`, `max_overflow=20`).  
   - A `database/connection.py` module will provide a scoped session per request (Flask‑SQLAlchemy or custom context manager).

4. **Repository Pattern**  
   - Encapsulate CRUD operations in repository classes (e.g., `RecipeRepository`).  
   - Services depend on repository interfaces, not SQLAlchemy directly. This allows swapping to other databases or mocking in tests.

5. **Data Integrity**  
   - Use database constraints: foreign keys (e.g., `display_ingredients.recipe_id` references `recipe.recipe_id`), `NOT NULL` where appropriate.  
   - `recipe.url` should be unique to prevent duplicates.  
   - Use transactions (via SQLAlchemy’s session) to ensure atomicity when inserting multiple related tables.

6. **ID Assignment**  
   - The `/assign-recipe-id` endpoint will:  
     - Receive the validated recipe JSON (output of `/scrape`).  
     - Generate a UUID (e.g., `rec_<uuid>`).  
     - Insert into `raw` first (to have a permanent record), then into normalized tables within a single transaction.  
     - Return the recipe_id to the client.  
   - This two‑step process (scrape then assign ID) ensures that recipes are validated before being stored.

7. **Retrieval Pipeline**  
   - Expose `GET /recipes?page=1&limit=20` and `GET /recipes/<recipe_id>` endpoints.  
   - The service layer will use repositories to fetch data and convert ORM objects to the same response model used by `/scrape`.  
   - Pagination will use SQLAlchemy’s `limit`/`offset` with proper indexing on `created_at` for efficient sorting.

8. **Migration Plan**  
   - Start with an empty database.  
   - Create initial Alembic revision from the designed schema.  
   - Apply migrations via `flask db upgrade` during deployment.  
   - For future changes, generate new revisions via `flask db migrate`.

### Scaling Considerations

- **Horizontal Scaling**: The API and services are stateless; multiple instances can run behind a load balancer. The database will become the bottleneck; consider read replicas and connection pooling.  
- **Concurrent Scraping**: The current synchronous scraper may be slow. Future enhancements can introduce a task queue (e.g., Celery + Redis) to handle scraping asynchronously, returning a task ID to the client.  
- **Caching**: Use Redis to cache successful scrape results by URL, reducing redundant external calls.  
- **Data Volume**: The `raw` table may grow quickly; consider partitioning by date or moving old records to cold storage.  
- **Error Logging**: With many requests, a centralized logging system (e.g., ELK stack) can replace the file logger for better search and analysis.

### Error Handling & Logging Strategy

- **Current**:  
  - The `error_service` creates a standardized error dictionary and logs the error via a rotating file logger.  
  - Exceptions are caught at the scraping and service layers, converted to error responses, and never propagate to the API layer as unhandled exceptions.  
- **Extension**:  
  - In the database layer, errors during insertion will also be logged and can optionally be stored in the `error` table for auditing.  
  - For async tasks, errors will be captured and stored with the task ID.  
  - Introduce log levels (INFO for successful scrapes, WARNING for missing optional fields, ERROR for failures).  
  - Integrate with structured logging (JSON format) for easier ingestion by log aggregators.

---

## 2. Best Practices & Development Guidelines

### Naming Conventions

- **Files**: snake_case (e.g., `recipe_scraper.py`, `error_service.py`).  
- **Classes**: PascalCase (e.g., `ErrorResponse`, `RecipeRepository`).  
- **Functions/Methods**: snake_case with verb‑noun structure (e.g., `scrape_recipe`, `create_error_response`).  
- **Constants**: UPPER_SNAKE_CASE (e.g., `SCRAPE_TIMEOUT`).  
- **Private helpers**: Prefix with underscore (e.g., `_safe_get`).  
- **Database Tables**: snake_case, plural (e.g., `recipes`, `display_ingredients`).  
- **Columns**: snake_case (e.g., `recipe_id`, `created_at`).  
- **Foreign Keys**: `<singular_table_name>_id` (e.g., `recipe_id`).  

### Modularity Principles

- **Single Responsibility**: Each file should have one clear purpose (e.g., validation logic does not belong in a scraper).  
- **Dependency Injection**: Services should receive dependencies (e.g., repositories) as parameters or through a constructor, not import them directly. This makes testing easy.  
- **Avoid Circular Imports**: Use import patterns that go from top to bottom (e.g., API → service → scraper). If needed, use interfaces or restructure to break cycles.  
- **Interface Segregation**: Define abstract base classes for repositories and services to decouple high‑level logic from implementation details.

### Code Organization Rules

- **`api/`**: Only request/response handling. No business logic, no direct database calls.  
- **`services/`**: Business orchestration. Services may call other services, repositories, or external libraries. Should not know about HTTP or SQL.  
- **`scrapers/`**: External data acquisition. Return raw data or errors, not business objects.  
- **`models/`**: Plain data classes (Pydantic models or dataclasses) for serialisation. No logic except simple validation.  
- **`database/`**: All database interactions: connection, ORM models, repositories.  
- **`utils/`**: Stateless helper functions used by multiple modules.  
- **`config/`**: Configuration variables loaded from environment, not hard‑coded.

### Database Design Principles

- **Version Control**: All schema changes go through Alembic migrations. Never alter production schema manually.  
- **Indexes**: Add indexes on foreign keys and columns used in `WHERE`, `ORDER BY`, `JOIN` clauses.  
- **Soft Deletes**: Consider using a `deleted_at` timestamp instead of physical deletion for auditability.  
- **Audit Columns**: Include `created_at` and `updated_at` for every table.  
- **JSONB Usage**: Use `raw` table to store original scraped data for debugging and reprocessing.  
- **Normalization**: Normalize data to avoid duplication, but denormalize where performance requires (e.g., counts).

### Testing Strategy

- **Unit Tests**:  
  - Each module tested in isolation. Mock dependencies (e.g., mock `scrape_recipe` in service tests).  
  - Live in `tests/unit/` mirroring the package structure.  
- **Integration Tests**:  
  - Test interactions between layers (e.g., API → service → database) with a test database.  
  - Live in `tests/integration/`.  
- **End‑to‑End Tests**:  
  - Test full workflow with a real (or mock) external site. Use a staging environment.  
- **Test Coverage**: Aim for 80%+ on critical modules. Use pytest with coverage plugin.  
- **Database Testing**: Use a separate test database (created/destroyed per test run) to avoid side effects.

### Deployment & Environment Management

- **Environment Variables**: All configuration (database URLs, API keys, timeouts) is stored in environment variables, loaded via `config/settings.py`.  
- **Secrets**: Use a secrets manager (e.g., HashiCorp Vault) in production; for development, use `.env` files (never committed).  
- **Docker**: Package the application as a Docker image for consistent deployments.  
- **CI/CD**: Run tests and linting on every pull request; deploy via GitOps or pipeline.

---

## 3. New Feature Implementation Template

Use this checklist when adding a new feature (e.g., a new API endpoint, a new data source, or a background task).

### Feature Planning Phase

- [ ] **Requirements**: Write a one‑sentence summary and list acceptance criteria.  
- [ ] **Scope**: Is it a new endpoint, a modification to existing services, or a new external integration?  
- [ ] **Data Impact**: Does it require new database tables/columns? Does it change existing data structures?  
- [ ] **Dependencies**: List external libraries or services that will be used.

### File Structure to Create/Modify

- [ ] **API layer**:  
  - If a new endpoint, create a new blueprint in `api/routes.py` or a new module under `api/`.  
- [ ] **Service layer**:  
  - New orchestration? Add function to existing service or create new service file under `services/`.  
- [ ] **Scraper layer**: Only if adding a new scraper type.  
- [ ] **Models**: Update `models/` if new response shape needed.  
- [ ] **Database**:  
  - Create new ORM model in `database/models/`.  
  - Create repository if needed.  
  - Generate Alembic migration (run `flask db migrate -m "description"`).  
- [ ] **Utils**: Add helper functions if they are reusable.  
- [ ] **Configuration**: Add new environment variables to `config/settings.py`.

### Database Schema Changes (if applicable)

- [ ] Design tables/columns with appropriate types, indexes, foreign keys.  
- [ ] Write migration script (Alembic will auto‑generate; review and adjust).  
- [ ] Test migration on a development database.

### API Endpoint / Middleware Additions

- [ ] Define request schema (if any) – use `flask.Request` parsing with validation.  
- [ ] Implement endpoint in API layer, delegate to service.  
- [ ] Add error handling for common failure modes.  
- [ ] Ensure response follows standard shape (`error` field, etc.).

### Error Handling and Logging Setup

- [ ] If new error types appear, update `error_service` to recognise them.  
- [ ] Add appropriate log statements (INFO for normal flow, ERROR for failures).  
- [ ] Ensure exceptions are caught and converted to error responses.

### Testing Checklist

- [ ] Unit tests for new/modified services (mocking dependencies).  
- [ ] Integration tests for new endpoints (if they touch the database).  
- [ ] If scraping is involved, add test with mocked `scrape_recipe`.  
- [ ] Verify error paths return correct status codes and error objects.  
- [ ] Run `pytest` and ensure coverage doesn’t drop.

### Documentation Updates Required

- [ ] Update `README.md` with any new environment variables or run steps.  
- [ ] Update API documentation (e.g., OpenAPI spec) if endpoints change.  
- [ ] Document any new configuration keys.  
- [ ] If schema changed, update the design document.

### Code Review Considerations

- [ ] Does the feature follow the established architecture (API → Service → Repository)?  
- [ ] Are there any circular dependencies introduced?  
- [ ] Are database queries efficient (indexed, no N+1)?  
- [ ] Are errors handled gracefully?  
- [ ] Is the code adequately tested?  

### Deployment Steps

- [ ] Ensure all migrations are applied to production database.  
- [ ] If environment variables added, set them in the deployment environment.  
- [ ] Deploy new version with zero‑downtime (e.g., rolling update).  
- [ ] Monitor logs for unexpected errors after deployment.

---

This document serves as the authoritative reference for the project’s architecture, development practices, and feature implementation process. It should be reviewed and updated as the system evolves.