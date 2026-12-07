CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS cases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    status TEXT NOT NULL CHECK (status IN ('processing', 'complete', 'failed')),
    file_hash_sha256 CHAR(64),
    file_format TEXT,
    width INTEGER,
    height INTEGER,
    file_size_bytes BIGINT,
    provenance_status TEXT CHECK (
        provenance_status IS NULL OR provenance_status IN (
            'valid', 'invalid', 'absent', 'unsupported', 'error'
        )
    ),
    metadata_summary JSONB,
    report_version TEXT NOT NULL DEFAULT '1'
);
