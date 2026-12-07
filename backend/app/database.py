import os

import psycopg


def database_url() -> str:
    return os.getenv(
        "DATABASE_URL",
        "postgresql://image_evidence:change-me@localhost:5432/image_evidence",
    )


def check_database() -> bool:
    with psycopg.connect(database_url(), connect_timeout=2) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone() == (1,)
