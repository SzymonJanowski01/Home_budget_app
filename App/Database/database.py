import sqlite3
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Iterator

from numpy.ma.extras import row_stack

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "budget.db"
DEV_DATABASE_PATH = DATA_DIR / "dev_budget.db"

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

MAX_HOUSEHOLD_MEMBERS = 5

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

# region Account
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

# region Member
def get_members(account_id: int, db_path: Path = DATABASE_PATH) -> list[dict]:
    with get_connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT members.id, members.name, members.monthly_income
            FROM members
            JOIN households ON members.household_id = households.id
            WHERE households.account_id = ?
            ORDER BY members.id
            """,
            (account_id,)
        ).fetchall()

        return [dict(row) for row in rows]

def add_member(account_id: int, name: str, income: float, db_path = DATABASE_PATH) -> int:
    name = name.strip()
    income = float(income)

    if not name or income < 0:
        raise ValueError("Invalid member details")

    with get_connection(db_path) as connection:
        household = connection.execute(
            "SELECT id FROM households WHERE account_id = ?",
            (account_id,)
        ).fetchone()

        member_count = connection.execute(
            "SELECT COUNT(*) FROM members WHERE household_id = ?",
            (household["id"],)
        ).fetchone()[0]

        if member_count >= MAX_HOUSEHOLD_MEMBERS:
            raise ValueError("Maximum household member limit reached.")

        cursor = connection.execute(
            """
            INSERT INTO members (household_id, name, monthly_income)
            VALUES (?, ?, ?)
            """,
            (household["id"], name, income)
        )

        return cursor.lastrowid

def update_member(account_id: int, member_id: int, name: str, income: float, db_path: Path = DATABASE_PATH) -> bool:

    name = name.strip()
    income = float(income)

    if not name or income < 0:
        raise ValueError("Invalid member details.")

    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE members
            SET name = ?, monthly_income = ?
            WHERE id = ?
              AND household_id = (
                  SELECT id FROM households WHERE account_id = ?
              )
            """,
            (name, income, member_id, account_id)
        )

        return cursor.rowcount > 0

def delete_member(account_id: int, member_id: int, db_path: Path = DATABASE_PATH) -> bool:
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            DELETE FROM members
            WHERE id = ?
              AND household_id = (
                  SELECT id FROM households WHERE account_id = ?
              )
            """,
            (member_id, account_id)
        )

        return cursor.rowcount > 0

if __name__ == "__main__":
    initialize_db()
    print(f"Database initialized at: {DATABASE_PATH}")