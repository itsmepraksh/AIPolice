# Architecture

React browser app
    -> FastAPI upload/report endpoints
        -> validation and analysis services
        -> PostgreSQL case records

## Responsibilities
- React: upload form, progress, results, case list.
- FastAPI: validation, analysis orchestration, API responses.
- Analysis services: metadata, hash, supported provenance checks.
- PostgreSQL: case details and analysis summaries.
- pgAdmin: local database administration only; do not expose it publicly.

Uploaded images should be processed temporarily and deleted after analysis
unless a documented, authorized retention requirement is added.
