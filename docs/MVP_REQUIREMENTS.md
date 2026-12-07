IN SCOPE
- Upload JPEG or PNG with size/type validation
- Create a case ID
- Extract format, dimensions, file size, and available metadata
- Check supported C2PA credentials
- Calculate SHA-256 hash
- Store case results in PostgreSQL
- Display findings, limitations, and an investigation report

OUT OF SCOPE
- Identifying the creator or uploader
- Declaring an image definitively fake or authentic
- Face recognition, surveillance, or suspect ranking
- Video analysis, bulk uploads, or automated enforcement
- Production evidence-management or legal-chain-of-custody claims

Acceptance:
- Invalid files are rejected safely
- Missing credentials produce “not found,” not “AI-generated”
- Every report lists checks performed and known limitations
- Automated tests cover successful and failed uploads
