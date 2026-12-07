from pathlib import Path

import psycopg

from app.database import database_url


def main() -> None:
    migration = Path(__file__).parents[1] / "migrations" / "001_create_cases.sql"
    with psycopg.connect(database_url()) as connection:
        connection.execute(migration.read_text())
        connection.commit()
    print("Database migration applied: 001_create_cases.sql")


if __name__ == "__main__":
    main()
