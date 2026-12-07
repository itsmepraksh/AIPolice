# MVP requirements

## User
An authorized reviewer who needs a consistent first-pass record for an image.

## In scope
- Upload one JPEG or PNG image.
- Validate file type and size.
- Record dimensions, format, and file size.
- Inspect available metadata without treating it as proof.
- Calculate a SHA-256 file hash.
- Check supported provenance credentials, if present.
- Show a report with evidence, limitations, and an inconclusive option.
- Store a basic case record in PostgreSQL.

## Out of scope
- Automatically declaring an image fraudulent.
- Identifying the creator or uploader.
- Face recognition or surveillance.
- Automatic police, disciplinary, or legal decisions.
- Reliable detection of every AI-generated image.
