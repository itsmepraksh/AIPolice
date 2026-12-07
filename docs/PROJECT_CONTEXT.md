Project: AI-media evidence assistant (working name: SignalCheck)

Purpose:
Help a human reviewer inspect an uploaded image and record basic,
explainable evidence. The system does not decide whether a person
committed fraud or whether an image is definitively real or fake.

MVP:
- JavaScript React frontend
- Python FastAPI backend
- Local PostgreSQL database, managed with pgAdmin
- One image per analysis
- Basic file facts, available metadata, C2PA credential check, SHA-256 hash
- Cautious results and a downloadable report

Default principles:
- Human review for consequential decisions
- Minimize collection and retention of image data
- Treat missing metadata or credentials as unknown, not proof
- No facial recognition, person identification, or automated accusations
