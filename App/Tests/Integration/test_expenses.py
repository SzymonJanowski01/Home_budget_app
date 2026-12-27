import pytest

from Database.database import (
    create_account,
    add_expense,
    get_expenses,
    update_expense,
    deactivate_expense,
    delete_expense
)


@pytest.fixture
def test_accounts(test_db_path):
    account_a = create_account(
        username="user_a",
        email="a@example.com",
        password_hash="hash_a",
        password_salt="salt_a",
        db_path=test_db_path
    )

    account_b = create_account(
        username="user_b",
        email="b@example.com",
        password_hash="hash_b",
        password_salt="salt_b",
        db_path=test_db_path
    )

    return account_a, account_b


def test_add_expense(test_db_path, test_accounts):
    account_id, _ = test_accounts

    expense_id = add_expense(
        account_id,
        "Electricity",
        340,
        "Monthly",
        True,
        db_path=test_db_path
    )

    expenses = get_expenses(account_id, db_path=test_db_path)

    assert len(expenses) == 1
    assert expenses[0]["id"] == expense_id
    assert expenses[0]["name"] == "Electricity"
    assert expenses[0]["amount"] == 340
    assert expenses[0]["period"] == "Monthly"
    assert expenses[0]["is_tracked"] == 1
    assert expenses[0]["is_active"] == 1


def test_get_empty_expenses(test_db_path, test_accounts):
    account_id, _ = test_accounts

    assert get_expenses(account_id, db_path=test_db_path) == []


def test_update_expense(test_db_path, test_accounts):
    account_id, _ = test_accounts

    expense_id = add_expense(
        account_id, "Electricity", 340, "Monthly",
        db_path=test_db_path
    )

    result = update_expense(
        account_id,
        expense_id,
        "Electricity",
        390,
        "Monthly",
        True,
        db_path=test_db_path
    )

    expenses = get_expenses(account_id, db_path=test_db_path)

    assert result is True
    assert expenses[0]["amount"] == 390
    assert expenses[0]["is_tracked"] == 1


def test_update_nonexistent_expense(test_db_path, test_accounts):
    account_id, _ = test_accounts

    result = update_expense(
        account_id, 999, "Electricity", 390, "Monthly",
        False, db_path=test_db_path
    )

    assert result is False


def test_deactivate_expense(test_db_path, test_accounts):
    account_id, _ = test_accounts

    expense_id = add_expense(
        account_id, "Internet", 70, "Monthly",
        db_path=test_db_path
    )

    result = deactivate_expense(
        account_id, expense_id, db_path=test_db_path
    )

    active_expenses = get_expenses(
        account_id, db_path=test_db_path
    )

    all_expenses = get_expenses(
        account_id, db_path=test_db_path, active_only=False
    )

    assert result is True
    assert active_expenses == []
    assert len(all_expenses) == 1
    assert all_expenses[0]["is_active"] == 0


def test_deactivate_nonexistent_expense(test_db_path, test_accounts):
    account_id, _ = test_accounts

    result = deactivate_expense(
        account_id, 999, db_path=test_db_path
    )

    assert result is False


def test_delete_expense(test_db_path, test_accounts):
    account_id, _ = test_accounts

    expense_id = add_expense(
        account_id, "Rent", 1500, "Monthly",
        db_path=test_db_path
    )

    result = delete_expense(
        account_id, expense_id, db_path=test_db_path
    )

    assert result is True
    assert get_expenses(account_id, db_path=test_db_path) == []


def test_delete_nonexistent_expense(test_db_path, test_accounts):
    account_id, _ = test_accounts

    result = delete_expense(
        account_id, 999, db_path=test_db_path
    )

    assert result is False


def test_account_isolation(test_db_path, test_accounts):
    account_a, account_b = test_accounts

    expense_id = add_expense(
        account_a, "Rent", 1500, "Monthly",
        db_path=test_db_path
    )

    assert get_expenses(
        account_b, db_path=test_db_path
    ) == []

    update_result = update_expense(
        account_b,
        expense_id,
        "Modified Rent",
        2000,
        "Monthly",
        False,
        db_path=test_db_path
    )

    delete_result = delete_expense(
        account_b, expense_id, db_path=test_db_path
    )

    assert update_result is False
    assert delete_result is False

    expenses = get_expenses(account_a, db_path=test_db_path)

    assert len(expenses) == 1
    assert expenses[0]["name"] == "Rent"
    assert expenses[0]["amount"] == 1500


@pytest.mark.parametrize(
    "name, amount, period",
    [
        ("", 100, "Monthly"),
        ("   ", 100, "Monthly"),
        ("Electricity", 0, "Monthly"),
        ("Electricity", -100, "Monthly"),
        ("Electricity", float("nan"), "Monthly"),
        ("Electricity", float("inf"), "Monthly"),
        ("Electricity", float("-inf"), "Monthly"),
        ("Electricity", "invalid", "Monthly"),
        ("Electricity", 100, "Invalid"),
    ]
)
def test_invalid_expense_data(
    test_db_path, test_accounts, name, amount, period
):
    account_id, _ = test_accounts

    with pytest.raises(ValueError):
        add_expense(
            account_id,
            name,
            amount,
            period,
            db_path=test_db_path
        )
