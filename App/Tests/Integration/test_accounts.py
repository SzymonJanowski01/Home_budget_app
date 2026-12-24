import pytest
import sqlite3

from Database.database import create_account, get_account_by_identifier
from Database.auth import hash_password, authenticate_user

def test_create_account(test_db_path):
    password_hash, password_salt = hash_password("TestPassword123!")

    account_id = create_account(
        "test",
        "test@example.com",
        password_hash,
        password_salt,
        db_path=test_db_path
    )

    assert account_id > 0

    account = get_account_by_identifier(
        "test@example.com",
        db_path=test_db_path
    )

    assert account is not None
    assert account["email"] == "test@example.com"
    assert account["password_hash"] == password_hash
    assert account["password_salt"] == password_salt


def test_account_creates_household_and_settings(test_db_path):
    password_hash, password_salt = hash_password("TestPassword123!")

    account_id = create_account(
        "test",
        "test@example.com",
        password_hash,
        password_salt,
        db_path=test_db_path
    )

    with sqlite3.connect(test_db_path) as connection:
        household = connection.execute(
            "SELECT account_id FROM households WHERE account_id = ?",
            (account_id,)
        ).fetchone()

        settings = connection.execute(
            "SELECT account_id FROM settings WHERE account_id = ?",
            (account_id,)
        ).fetchone()

    assert household is not None
    assert settings is not None


def test_duplicate_email(test_db_path):
    password_hash, password_salt = hash_password("TestPassword123!")

    create_account(
        "test",
        "test@example.com",
        password_hash,
        password_salt,
        db_path=test_db_path
    )

    with pytest.raises(sqlite3.IntegrityError):
        create_account(
            "test2",
            "test@example.com",
            password_hash,
            password_salt,
            db_path=test_db_path
        )

def test_duplicate_username(test_db_path):
    password_hash, password_salt = hash_password("TestPassword123!")

    create_account(
        "test",
        "test@example.com",
        password_hash,
        password_salt,
        db_path=test_db_path
    )

    with pytest.raises(sqlite3.IntegrityError):
        create_account(
            "test",
            "test1@example.com",
            password_hash,
            password_salt,
            db_path=test_db_path
        )


def test_account_not_found(test_db_path):
    account = get_account_by_identifier(
        "nonexistent@example.com",
        db_path=test_db_path
    )

    assert account is None


def create_test_account(test_db_path, password="correct-password"):
    password_hash, password_salt = hash_password(password)

    create_account(
        username="test",
        email="test@example.com",
        password_hash=password_hash,
        password_salt=password_salt,
        db_path=test_db_path
    )


def test_authenticate_user_success(test_db_path):
    create_test_account(test_db_path)

    account = authenticate_user(
        "test@example.com",
        "correct-password",
        db_path=test_db_path
    )

    assert account is not None
    assert account["email"] == "test@example.com"
    assert "id" in account
    assert "password_hash" not in account
    assert "password_salt" not in account


def test_authenticate_user_wrong_password(test_db_path):
    create_test_account(test_db_path)

    account = authenticate_user(
        "test@example.com",
        "wrong-password",
        db_path=test_db_path
    )

    assert account is None


def test_authenticate_user_unknown_email(test_db_path):
    account = authenticate_user(
        "unknown@example.com",
        "correct-password",
        db_path=test_db_path
    )

    assert account is None

def test_authenticate_user_case_insensitive_email(test_db_path):
    create_test_account(test_db_path)

    account = authenticate_user(
        "TEST@EXAMPLE.COM",
        "correct-password",
        db_path=test_db_path
    )

    assert account is not None
    assert account["email"] == "test@example.com"


def test_authenticate_user_email_with_whitespace(test_db_path):
    create_test_account(test_db_path)

    account = authenticate_user(
        "  test@example.com  ",
        "correct-password",
        db_path=test_db_path
    )

    assert account is not None
    assert account["email"] == "test@example.com"


def test_authenticate_user_empty_password(test_db_path):
    create_test_account(test_db_path)

    account = authenticate_user(
        "test@example.com",
        "",
        db_path=test_db_path
    )

    assert account is None