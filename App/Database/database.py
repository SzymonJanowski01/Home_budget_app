import sqlite3
import math
from pathlib import Path
from contextlib import contextmanager
from collections.abc import Iterator
from datetime import date

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "budget.db"
DEV_DATABASE_PATH = DATA_DIR / "dev_budget.db"

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

MAX_HOUSEHOLD_MEMBERS = 5

EXPENSE_PERIODS = {"Daily", "Weekly", "Bi-weekly", "Monthly", "Bi-monthly", "Quarterly", "Yearly"}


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
def create_account(username: str, email: str, password_hash: str, password_salt, currency: str = "PLN",
                   db_path=DATABASE_PATH) -> int:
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


def get_account_by_identifier(identifier: str, db_path=DATABASE_PATH) -> dict[str, str] | None:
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


def add_member(account_id: int, name: str, income: float, db_path=DATABASE_PATH) -> int:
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


# region Expense
def validate_expense(name: str, amount: float, period: str) -> tuple[str, float]:
    name = name.strip()

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        raise ValueError("Expense amount must be a valid number.")

    if not name:
        raise ValueError("Expense name cannot be empty.")

    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("Expense amount must be greater than zero.")

    if period not in EXPENSE_PERIODS:
        raise ValueError("Invalid expense recurrence period.")

    return name, amount


def get_expenses(account_id: int, db_path: Path = DATABASE_PATH, active_only: bool = True) -> list[dict]:
    with get_connection(db_path) as connection:
        query = """
            SELECT expenses.id,
                   expenses.name,
                   expenses.amount,
                   expenses.period,
                   expenses.reference_date,
                   expenses.is_tracked,
                   expenses.is_active,
                   expenses.created_at
            FROM expenses
            JOIN households
                ON expenses.household_id = households.id
            WHERE households.account_id = ?
        """

        if active_only:
            query += " AND expenses.is_active = 1"

        query += " ORDER BY expenses.id"

        rows = connection.execute(
            query,
            (account_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_monthly_expenses_total(account_id: int, db_path: Path = DATABASE_PATH):
    expenses = get_expenses(account_id, db_path=db_path)

    occurrences_per_year = {
        "Daily": 365,
        "Weekly": 52,
        "Bi-weekly": 26,
        "Monthly": 12,
        "Bi-monthly": 6,
        "Quarterly": 4,
        "Yearly": 1
    }

    yearly_total = sum(
        expense["amount"] * occurrences_per_year[expense["period"]]
        for expense in expenses
    )

    return yearly_total / 12


def add_expense(account_id: int, name: str, amount: float, period: str, is_tracked: bool = False,
                db_path: Path = DATABASE_PATH) -> int:
    name, amount = validate_expense(name, amount, period)

    with get_connection(db_path) as connection:
        household = connection.execute(
            "SELECT id FROM households WHERE account_id = ?",
            (account_id,)
        ).fetchone()

        if household is None:
            raise ValueError("Household not found.")

        cursor = connection.execute(
            """
            INSERT INTO expenses (
                household_id,
                name,
                amount,
                period,
                is_tracked
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                household["id"],
                name,
                amount,
                period,
                int(bool(is_tracked))
            )
        )

        return cursor.lastrowid


def update_expense(account_id: int, expense_id: int, name: str, amount: float, period: str, is_tracked: bool,
                   db_path: Path = DATABASE_PATH) -> bool:
    name, amount = validate_expense(name, amount, period)

    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE expenses
            SET name = ?,
                amount = ?,
                period = ?,
                is_tracked = ?
            WHERE id = ?
              AND is_active = 1
              AND household_id = (
                  SELECT id FROM households
                  WHERE account_id = ?
              )
            """,
            (
                name,
                amount,
                period,
                int(bool(is_tracked)),
                expense_id,
                account_id
            )
        )

        return cursor.rowcount > 0


def deactivate_expense(account_id: int, expense_id: int, db_path: Path = DATABASE_PATH) -> bool:
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE expenses
            SET is_active = 0
            WHERE id = ?
              AND household_id = (
                  SELECT id FROM households
                  WHERE account_id = ?
              )
              AND is_active = 1
            """,
            (expense_id, account_id)
        )

        return cursor.rowcount > 0


def delete_expense(account_id: int, expense_id: int, db_path: Path = DATABASE_PATH) -> bool:
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            DELETE FROM expenses
            WHERE id = ?
              AND household_id = (
                  SELECT id FROM households
                  WHERE account_id = ?
              )
            """,
            (expense_id, account_id)
        )

        return cursor.rowcount > 0


def set_expense_reference_date(account_id: int, expense_id: int, reference_date: date,
                               db_path: Path = DATABASE_PATH) -> bool:
    if not isinstance(reference_date, date):
        raise TypeError("Reference date must be a datetime.date")

    with get_connection(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE expenses
            SET reference_date = ?
            WHERE id = ?
                AND is_active = 1
                AND is_tracked = 1
                AND household_id = (
                    SELECT id FROM households
                    WHERE account_id = ?)
            """,
            (reference_date.isoformat(), expense_id, account_id)
        )

        return cursor.rowcount > 0


def get_expense_paid_dates(account_id: int, expense_id: int, db_path: Path = DATABASE_PATH) -> set[date]:
    with get_connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT expense_payments.scheduled_date
            FROM expense_payments
            JOIN expenses
                ON expense_payments.expense_id = expenses.id
            JOIN households
                ON expenses.household_id = households.id
            WHERE expenses.id = ?
                AND households.account_id = ?
                and expense_payments.scheduled_date IS NOT NULL
            """,
            (expense_id, account_id)
        ).fetchall()

        return {date.fromisoformat(row["scheduled_date"]) for row in rows}


def get_last_expense_payment_date(account_id: int, expense_id: int, db_path: Path = DATABASE_PATH) -> date | None:
    with get_connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT expense_payments.payment_date
            FROM expense_payments
            JOIN expenses
                ON expense_payments.expense_id = expenses.id
            JOIN households
                ON expenses.household_id = households.id
            WHERE expenses.id = ?
                AND households.account_id = ?
            ORDER BY expense_payments.payment_date DESC,
                    expense_payments.id DESC
            LIMIT 1
            """,
            (expense_id, account_id)
        ).fetchone()

        if row is None:
            return None

        return date.fromisoformat(row["payment_date"])


def get_last_expense_payment_dates(account_id: int, db_path: Path = DATABASE_PATH) -> dict[int, date]:
    with get_connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT 
                expense_payments.expense_id,
                MAX(expense_payments.payment_date) AS last_expense_payment_date
            FROM expense_payments
            JOIN expenses
                ON expense_payments.expense_id = expenses.id
            JOIN households
                ON expenses.household_id = households.id
            WHERE households.account_id = ?
            GROUP BY expense_payments.expense_id
            """,
            (account_id,)
        ).fetchall()

        return {row["expense_id"]: date.fromisoformat(row["last_payment_date"]) for row in rows}


if __name__ == "__main__":
    initialize_db()
    print(f"Database initialized at: {DATABASE_PATH}")
