# Initial API contract

## GET /api/v1/health

Returns application and dependency status for local development:

```json
{
  "status": "ok",
  "service": "image-evidence-api",
  "dependencies": { "database": "ok" }
}
```

The overall status is `degraded` when PostgreSQL is unavailable. This endpoint
does not expose connection details or database errors.

## POST /api/v1/cases
Accepts one multipart image upload in the `file` field.

Validation rules:
- JPEG and PNG image content only
- Maximum size: 10 MiB
- Filename and MIME type are not treated as proof of file type
- Invalid, empty, unsupported, or oversized files are rejected

Returns:
- case_id
- status

For a successful upload, the initial analysis stores file facts and returns
`status: complete`. The image itself is not retained.

The stored metadata summary is limited to selected fields such as camera make,
camera model, software, and orientation. GPS metadata is excluded. Missing or
unsupported metadata is represented as `unavailable`.

Provenance checking currently detects possible C2PA/JUMBF markers. No marker is
reported as `absent`; a marker without an available verifier is reported as
`unsupported`. Neither result establishes whether an image is authentic.

Successful response status: `201 Created`.

Possible validation responses: `400`, `413`, `415`, and `503`.

## GET /api/v1/cases/{case_id}
Returns:
- case_id
- status
- outcome: always `inconclusive` for the MVP
- file_facts: format, dimensions, byte_size, sha256
- metadata_summary
- provenance: status and available summary
- limitations
- created_at

Possible provenance statuses:
- valid
- invalid
- absent
- unsupported
- error

Never return a definitive “real” or “fake” verdict.

## GET /api/v1/cases/{case_id}/report

Downloads a plain-text report using the same fields as the case response. The
download includes the inconclusive outcome, file facts, metadata summary,
provenance status, timestamp, and limitations. The original image is never
included.
