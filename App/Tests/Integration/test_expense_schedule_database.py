from datetime import date

import pytest

from Database.database import (
    create_account,
    add_expense,
    deactivate_expense,
    get_expenses,
    get_connection,
    set_expense_reference_date,
    get_expense_paid_dates,
    get_last_expense_payment_date
)


def create_test_account(db_path, username="testuser"):
    return create_account(
        username=username,
        email=f"{username}@example.com",
        password_hash="test_hash",
        password_salt="test_salt",
        db_path=db_path
    )

def test_set_expense_reference_date(test_db_path):
    account_id = create_test_account(test_db_path)

    expense_id = add_expense(
        account_id,
        "Rent",
        1500,
        "Monthly",
        is_tracked=True,
        db_path=test_db_path
    )

    reference_date = date(2027, 1, 10)

    result = set_expense_reference_date(
        account_id,
        expense_id,
        reference_date,
        db_path=test_db_path
    )

    expenses = get_expenses(account_id, db_path=test_db_path)

    assert result is True
    assert expenses[0]["reference_date"] == "2027-01-10"


def test_set_reference_date_rejects_untracked_expense(test_db_path):
    account_id = create_test_account(test_db_path)

    expense_id = add_expense(
        account_id,
        "Groceries",
        300,
        "Monthly",
        is_tracked=False,
        db_path=test_db_path
    )

    result = set_expense_reference_date(
        account_id,
        expense_id,
        date(2027, 1, 10),
        db_path=test_db_path
    )

    assert result is False


def test_set_reference_date_rejects_inactive_expense(test_db_path):
    account_id = create_test_account(test_db_path)

    expense_id = add_expense(
        account_id,
        "Rent",
        1500,
        "Monthly",
        is_tracked=True,
        db_path=test_db_path
    )

    deactivate_expense(account_id, expense_id, db_path=test_db_path)

    result = set_expense_reference_date(
        account_id,
        expense_id,
        date(2027, 1, 10),
        db_path=test_db_path
    )

    assert result is False


def test_set_reference_date_rejects_another_accounts_expense(test_db_path):
    account_id_1 = create_test_account(test_db_path, "user1")
    account_id_2 = create_test_account(test_db_path, "user2")

    expense_id = add_expense(
        account_id_1,
        "Rent",
        1500,
        "Monthly",
        is_tracked=True,
        db_path=test_db_path
    )

    result = set_expense_reference_date(
        account_id_2,
        expense_id,
        date(2027, 1, 10),
        db_path=test_db_path
    )

    assert result is False


def test_set_reference_date_rejects_invalid_date_type(test_db_path):
    account_id = create_test_account(test_db_path)

    expense_id = add_expense(
        account_id,
        "Rent",
        1500,
        "Monthly",
        is_tracked=True,
        db_path=test_db_path
    )

    with pytest.raises(TypeError):
        set_expense_reference_date(
            account_id,
            expense_id,
            "2027-01-10",
            db_path=test_db_path
        )


def test_get_expense_paid_dates(test_db_path):
    account_id = create_test_account(test_db_path)

    expense_id = add_expense(
        account_id,
        "Rent",
        1500,
        "Monthly",
        is_tracked=True,
        db_path=test_db_path
    )

    with get_connection(test_db_path) as connection:
        connection.executemany(
            """
            INSERT INTO expense_payments (
                expense_id,
                expense_name_snapshot,
                amount_paid,
                scheduled_date,
                payment_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (expense_id, "Rent", 1500, "2027-01-10", "2027-01-10"),
                (expense_id, "Rent", 1500, "2027-02-10", "2027-02-12"),
            ]
        )

    paid_dates = get_expense_paid_dates(
        account_id,
        expense_id,
        db_path=test_db_path
    )

    assert paid_dates == {
        date(2027, 1, 10),
        date(2027, 2, 10)
    }


def test_get_expense_paid_dates_returns_empty_set(test_db_path):
    account_id = create_test_account(test_db_path)

    expense_id = add_expense(
        account_id,
        "Rent",
        1500,
        "Monthly",
        is_tracked=True,
        db_path=test_db_path
    )

    paid_dates = get_expense_paid_dates(
        account_id,
        expense_id,
        db_path=test_db_path
    )

    assert paid_dates == set()


def test_get_expense_paid_dates_rejects_another_accounts_expense(test_db_path):
    account_id_1 = create_test_account(test_db_path, "user1")
    account_id_2 = create_test_account(test_db_path, "user2")

    expense_id = add_expense(
        account_id_1,
        "Rent",
        1500,
        "Monthly",
        is_tracked=True,
        db_path=test_db_path
    )

    with get_connection(test_db_path) as connection:
        connection.execute(
            """
            INSERT INTO expense_payments (
                expense_id,
                expense_name_snapshot,
                amount_paid,
                scheduled_date,
                payment_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (expense_id, "Rent", 1500, "2027-01-10", "2027-01-10")
        )

    paid_dates = get_expense_paid_dates(
        account_id_2,
        expense_id,
        db_path=test_db_path
    )

    assert paid_dates == set()


def test_get_last_expense_payment_date(test_db_path):
    account_id = create_test_account(test_db_path)

    expense_id = add_expense(
        account_id,
        "Rent",
        1000,
        "Monthly",
        True,
        db_path=test_db_path
    )

    with get_connection(test_db_path) as connection:
        connection.execute(
            """
            INSERT INTO expense_payments (
                expense_id,
                expense_name_snapshot,
                amount_paid,
                scheduled_date,
                payment_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (expense_id, "Rent", 1000, "2026-11-10", "2026-11-12")
        )

        connection.execute(
            """
            INSERT INTO expense_payments (
                expense_id,
                expense_name_snapshot,
                amount_paid,
                scheduled_date,
                payment_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (expense_id, "Rent", 1000, "2026-12-10", "2026-12-15")
        )

    result = get_last_expense_payment_date(
        account_id,
        expense_id,
        db_path=test_db_path
    )

    assert result == date(2026, 12, 15)


def test_get_last_expense_payment_date_returns_none(test_db_path):
    account_id = create_test_account(test_db_path)

    expense_id = add_expense(
        account_id,
        "Rent",
        1000,
        "Monthly",
        True,
        db_path=test_db_path
    )

    result = get_last_expense_payment_date(
        account_id,
        expense_id,
        db_path=test_db_path
    )

    assert result is None