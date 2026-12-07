from uuid import UUID

import psycopg
from psycopg.types.json import Jsonb

from app.database import database_url


def create_case() -> UUID:
    with psycopg.connect(database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO cases (status) VALUES ('processing') RETURNING id"
            )
            case_id = cursor.fetchone()[0]
        connection.commit()
    return case_id


def save_file_facts(
    case_id: UUID,
    *,
    file_format: str,
    width: int,
    height: int,
    file_size_bytes: int,
    sha256: str,
    metadata_summary: dict,
    provenance_status: str,
) -> None:
    with psycopg.connect(database_url()) as connection:
        connection.execute(
            """
            UPDATE cases
            SET status = 'complete', file_format = %s, width = %s, height = %s,
                file_size_bytes = %s, file_hash_sha256 = %s, metadata_summary = %s,
                provenance_status = %s
            WHERE id = %s
            """,
            (
                file_format,
                width,
                height,
                file_size_bytes,
                sha256,
                Jsonb(metadata_summary),
                provenance_status,
                case_id,
            ),
        )
        connection.commit()


def fetch_case(case_id: UUID) -> dict | None:
    with psycopg.connect(database_url()) as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, created_at, status, file_format, width, height,
                       file_size_bytes, file_hash_sha256, metadata_summary,
                       provenance_status, report_version
                FROM cases
                WHERE id = %s
                """,
                (case_id,),
            )
            row = cursor.fetchone()

    if row is None:
        return None

    return {
        "case_id": str(row[0]),
        "created_at": row[1].isoformat(),
        "status": row[2],
        "file_format": row[3],
        "width": row[4],
        "height": row[5],
        "file_size_bytes": row[6],
        "sha256": row[7],
        "metadata_summary": row[8] or {"status": "unavailable", "fields": {}},
        "provenance_status": row[9] or "error",
        "report_version": row[10],
    }
