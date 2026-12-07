 # Test plan

- [x] Valid JPEG and PNG uploads succeed.
- [x] Renamed or unsupported file types are rejected safely.
- [x] Oversized files are rejected.
- [x] Missing metadata is reported as unavailable, not suspicious by itself.
- [x] Hash is stable for identical file bytes.
- [x] Provenance statuses are represented accurately.
- [x] Reports include limitations and avoid definitive authenticity claims.
- [x] Temporary uploaded files are deleted according to the configured policy.
- [x] API validation and database errors do not expose internal details.
