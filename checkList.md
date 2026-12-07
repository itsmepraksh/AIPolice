The repository currently contains the project documentation and API contract, but no application implementation yet. The build should therefore begin with the foundation and proceed one independently testable feature at a time.

## 1. Build checklist and why

### 1. Project foundation and development setup

- [x] Create the React frontend structure.
- [x] Create the FastAPI backend structure.
- [x] Add environment configuration templates.
- [x] Add local PostgreSQL connection configuration.
- [x] Add basic README setup instructions.
- [x] Add health-check endpoints and a minimal frontend shell.

Why: This establishes a predictable local development environment and confirms that the frontend, backend, and database can run independently before feature work begins.

### 2. Database schema and migrations

- [x] Create the `cases` table.
- [x] Add fields defined in `DATA_DICTIONARY.md`.
- [x] Add database initialization or migration support.
- [x] Verify PostgreSQL connectivity.

Why: The backend must be the authority for persistence, and the schema should follow the existing documented contract before API endpoints are implemented.

### 3. Upload validation

- [x] Add `POST /api/v1/cases`.
- [x] Accept one multipart image.
- [x] Validate actual file contents, not only the filename.
- [x] Allow JPEG and PNG only.
- [x] Enforce a documented maximum file size.
- [x] Reject invalid files safely.
- [x] Create and return a `case_id`.

Why: Safe validation is the entry point for every later analysis feature and protects the application from unsupported or unsafe uploads.

### 4. Temporary file handling

- [x] Store uploads outside the public web directory.
- [x] Process files temporarily.
- [x] Delete temporary files after analysis.
- [x] Ensure failures also trigger cleanup.
- [x] Avoid storing the original image by default.

Why: The product is intended to preserve evidence facts without retaining sensitive image content unnecessarily.

### 5. Basic file facts

- [x] Detect file format.
- [x] Extract width and height.
- [x] Record file size.
- [x] Calculate the SHA-256 hash.
- [x] Store these results in the case record.

Why: These are explainable, deterministic facts that help reviewers identify and compare files without making authenticity claims.

### 6. Metadata inspection

- [x] Inspect available metadata.
- [x] Store only a limited, non-sensitive summary.
- [x] Exclude exact GPS data by default.
- [x] Represent missing metadata as unavailable.
- [x] Add tests for images with and without metadata.

Why: Metadata can provide useful context, but its absence or presence does not prove that an image is genuine or manipulated.

### 7. Provenance credential checks

- [x] Add the supported C2PA/provenance inspection.
- [x] Represent the documented statuses: `valid`, `invalid`, `absent`, `unsupported`, and `error`.
- [x] Store a cautious summary.
- [x] Avoid interpreting missing credentials as evidence of fakery.

Why: Provenance credentials can provide useful supporting information, but they are only one evidence source and must remain clearly limited.

### 8. Case retrieval and report response

- [x] Implement `GET /api/v1/cases/{case_id}`.
- [x] Return file facts, metadata summary, provenance result, limitations, status, and timestamp.
- [x] Never return a “real” or “fake” verdict.
- [x] Include an explicit inconclusive outcome.

Why: Reviewers need a consistent report containing both findings and limitations.

### 9. React upload and report interface

- [x] Build the single-image upload form.
- [x] Display validation errors.
- [x] Show processing status.
- [x] Display the cautious report.
- [x] Clearly show limitations and human-review requirements.
- [x] Avoid language implying certainty or automated enforcement.

Why: The frontend should make the evidence understandable while preserving the project’s safety boundaries.

### 10. Testing and security verification

- [x] Add backend tests for valid JPEG and PNG uploads.
- [x] Test unsupported, renamed, and oversized files.
- [x] Test stable hashes.
- [x] Test metadata absence.
- [x] Test every provenance status.
- [x] Test temporary-file cleanup.
- [x] Test database and validation error handling.
- [x] Verify logs do not contain image contents or sensitive metadata.

Why: These tests confirm both functional behavior and the privacy/security requirements documented for the MVP.

### 11. Downloadable report

- [x] Add a report download endpoint or frontend action.
- [x] Use the existing report fields only.
- [x] Include findings, limitations, provenance status, hash, and timestamps.
- [x] Preserve the inconclusive framing.

Why: A downloadable report supports evidence organization while remaining a record of observations rather than a final authenticity judgment.

## 2. Recommended build sequence

Each milestone should be completed and tested before starting the next:

1. Project foundation and local development setup  
2. PostgreSQL schema and migrations  
3. Upload validation and case creation  
4. Temporary-file lifecycle  
5. File facts and SHA-256 analysis  
6. Metadata inspection  
7. Provenance credential checking  
8. Case retrieval and cautious report API  
9. React upload and report interface  
10. Full automated tests and security review  
11. Downloadable report  

## 3. Features being built

### Project foundation

Sets up the React, FastAPI, and PostgreSQL applications, their environment variables, local commands, and health checks. This confirms the basic architecture before adding analysis logic.

### Case creation

Allows an authorized reviewer to upload one supported image and receive a unique case ID. The backend validates the file and controls the case lifecycle.

### File validation

Checks the uploaded file’s content, detected type, and size. Invalid or unsupported files are rejected without exposing internal implementation details.

### File facts and hashing

Records objective facts such as format, dimensions, byte size, and SHA-256 hash. The hash identifies exact file bytes but does not prove origin, authorship, or authenticity.

### Metadata inspection

Reports selected available metadata while minimizing sensitive information. Missing metadata is shown as unavailable rather than suspicious.

### Provenance checking

Checks for supported provenance credentials, such as C2PA, and records the result using the documented status values. The result remains supporting evidence, not a final conclusion.

### Cautious report

Combines the analysis results, limitations, and an inconclusive outcome into a consistent report. It will not declare an image real or fake or recommend action against anyone.

### PostgreSQL persistence

Stores case identifiers, timestamps, file facts, hashes, metadata summaries, provenance status, processing status, and report version. Original image files are not stored permanently by default.

### Human-review interface

Provides a simple React workflow for uploading an image, viewing processing status, and reviewing the report. The interface will keep the reviewer responsible for interpretation.

### Testing and privacy controls

Verifies successful and failed uploads, analysis behavior, cleanup, error handling, and safe logging. Development will use synthetic or public test images only.

The first implementation milestone should be the project foundation and local development setup. No feature code should be added beyond that milestone until its frontend, backend, and database connectivity are confirmed.
