import sqlite3

from Database.database import get_connection, initialize_db

def test_database_tables(db_connection):
    cursor = db_connection.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        """
    )

    tables = {row["name"] for row in cursor.fetchall()}

    expected_tables = {
        "accounts",
        "households",
        "members",
        "settings",
        "expenses",
        "expense_payments"
    }

    assert expected_tables.issubset(tables)

def test_foreign_keys_enabled(db_connection):
    result = db_connection.execute(
        "PRAGMA foreign_keys"
    ).fetchone()

    assert result[0] == 1