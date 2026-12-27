import pytest

from Database.database import (
    create_account,
    get_members,
    add_member,
    update_member,
    delete_member
)


@pytest.fixture
def test_account(test_db_path):
    account_id = create_account(
        username="testuser",
        email="test@example.com",
        password_hash="test_hash",
        password_salt="test_salt",
        db_path=test_db_path
    )
    return account_id


def test_add_member(test_db_path, test_account):
    member_id = add_member(
        test_account, "Alice", 5000, db_path=test_db_path
    )

    members = get_members(test_account, db_path=test_db_path)

    assert len(members) == 1
    assert members[0]["id"] == member_id
    assert members[0]["name"] == "Alice"
    assert members[0]["monthly_income"] == 5000


def test_update_member(test_db_path, test_account):
    member_id = add_member(
        test_account, "Alice", 5000, db_path=test_db_path
    )

    result = update_member(
        test_account, member_id, "Alice Smith", 6000,
        db_path=test_db_path
    )

    members = get_members(test_account, db_path=test_db_path)

    assert result is True
    assert members[0]["name"] == "Alice Smith"
    assert members[0]["monthly_income"] == 6000


def test_delete_member(test_db_path, test_account):
    member_id = add_member(
        test_account, "Alice", 5000, db_path=test_db_path
    )

    result = delete_member(
        test_account, member_id, db_path=test_db_path
    )

    assert result is True
    assert get_members(test_account, db_path=test_db_path) == []


def test_empty_household(test_db_path, test_account):
    assert get_members(test_account, db_path=test_db_path) == []
