# Image Evidence Assistant

A human-reviewed tool that records image file facts and checks supported
provenance credentials. It does not determine whether an image is true,
identify its creator, or make enforcement decisions.

## Stack
- Frontend: React with JavaScript
- Backend: FastAPI with Python
- Database: PostgreSQL, managed locally with pgAdmin during development

## Local services
- React app: localhost:5173
- FastAPI: localhost:8000
- PostgreSQL: localhost:5432

## Development rule
Do not upload real sensitive case material during development.
Use test images and synthetic records.

## Build status

Milestone 5 adds deterministic file facts and SHA-256 hashing. Successful cases
store the detected format, dimensions, byte size, and exact-file hash while the
temporary image is still removed after processing.

## Local setup

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Run from the repository root after setting DATABASE_URL:
PYTHONPATH=backend python backend/scripts/init_db.py
uvicorn app.main:app --reload --port 8000
```

Check `http://localhost:8000/health` for API liveness and
`http://localhost:8000/api/v1/health` for API plus PostgreSQL status.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend calls `/api/v1/health` through the
Vite development proxy and displays the backend status. PostgreSQL configuration
is represented in `.env.example`.
