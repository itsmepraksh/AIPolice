# Instructions for coding agents

## Project context
Build an image evidence assistant for human review. The first version supports
single-image uploads, basic file facts, metadata inspection, a file hash,
supported provenance checks, and a cautious report.

## Architecture
- Frontend: React + JavaScript
- Backend: FastAPI + Python
- Database: PostgreSQL
- Frontend calls the backend through documented API endpoints.
- The backend is the authority for validation and persistence.

## Agent workflow
- Make only the requested change.
- Explain files changed and tests run.
- Do not add dependencies without explaining why.
- Do not invent API fields; update docs/API.md when changing the contract.
- Ask for human review before changing security, retention, or analysis behavior.

## Never
- Claim an image is definitely real or fake based on these checks.
- Identify or accuse a person.
- Add face recognition, person tracking, scraping, or automated enforcement.
- Store uploaded images permanently by default.
