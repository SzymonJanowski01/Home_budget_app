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

def create_account(username: str, email: str, password_hash: str, password_salt, currency: str = "PLN", db_path = DATABASE_PATH) -> int:
    email = email.strip()
    if not email:
        raise ValueError("Email is required")
    if not password_hash:
        raise ValueError("Password is required")
    if not password_salt:
        raise ValueError("Password salt is required")

    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO accounts (username, email, password_hash, password_salt)
            VALUES (?, ?, ?, ?)
            """,
            (username, email, password_hash, password_salt),
        )

        account_id = cursor.lastrowid

        connection.execute(
            """
            INSERT INTO households (account_id, currency)
            VALUES (?, ?)
            """,
            (account_id, currency),
        )

        connection.execute(
            """
            INSERT INTO settings (account_id)
            VALUES (?)
            """,
            (account_id,)
        )

        return account_id

def get_account_by_identifier(identifier: str, db_path = DATABASE_PATH) -> dict[str, str] | None:
    identifier = identifier.strip()

    if not identifier:
        return None

    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            SELECT id, username, email, password_hash, password_salt, created_at
            FROM accounts
            WHERE username = ? OR email = ?
            """,
            (identifier, identifier)
        )

        account = cursor.fetchone()

        return dict(account) if account else None

if __name__ == "__main__":
    initialize_db()
    print(f"Database initialized at: {DATABASE_PATH}")