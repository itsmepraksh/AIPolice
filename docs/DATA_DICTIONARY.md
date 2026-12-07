| Field | Meaning | MVP handling |
|---|---|---|
| `case_id` | Unique identifier for an analysis | Store |
| `created_at` | Time the case was created | Store |
| `file_name` | Original upload name | Prefer not to store; sanitize if needed |
| `mime_type` | Detected file media type | Store |
| `file_size_bytes` | Size of uploaded file | Store |
| `width`, `height` | Image dimensions | Store |
| `sha256` | Fingerprint of exact file bytes | Store |
| `metadata_summary` | Allowlisted metadata status and fields; GPS is excluded | Store only what is needed |
| `c2pa_status` | Credential result: valid, invalid, absent, unsupported, error | Store |
| `limitations` | Explanation of what results cannot establish | Include in report |
| `image_path` | Temporary file location, if used | Delete after processing |


# Stored fields

cases
- id: unique case identifier
- created_at: when the record was created
- status: processing, complete, or failed
- file_hash_sha256: fingerprint of uploaded file bytes
- file_format: detected format
- width / height: image dimensions
- file_size_bytes: file size
- provenance_status: valid, invalid, absent, unsupported, or error
- metadata_summary: limited, reviewed metadata findings
- report_version: version of the report format

Do not store the original image by default.
Do not store exact GPS metadata by default.
Do not log image contents or secrets.
