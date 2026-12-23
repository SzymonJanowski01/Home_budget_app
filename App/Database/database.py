import sqlite3
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Iterator

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "budget.db"

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

@contextmanager
def get_connection(
    db_path: Path = DATABASE_PATH
) -> Iterator[sqlite3.Connection]:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

def initialize_db(db_path: Path = DATABASE_PATH) -> None:
    with get_connection(db_path) as connection:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as schema_file:
            schema = schema_file.read()

        connection.executescript(schema)

if __name__ == "__main__":
    initialize_db()
    print(f"Database initialized at: {DATABASE_PATH}")