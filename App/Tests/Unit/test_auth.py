import pytest

from Database.auth import hash_password, verify_password

def test_hash_password():
    password = 'TestPassword123!'

    hashed_password, salt = hash_password(password)

    assert hashed_password != password
    assert verify_password(password, hashed_password, salt)

def test_different_salts():
    password = "TestPassword123!"

    hash_one, salt = hash_password(password)
    hash_two, salt2 = hash_password(password)

    assert hash_one != hash_two
    assert salt != salt2


def test_wrong_password():
    hashed, salt = hash_password("CorrectPassword123!")

    assert not verify_password("WrongPassword123!", hashed, salt)

def test_wrong_salt():
    hashed, salt = hash_password("CorrectPassword123!")
    wrong_salt = "test"

    assert not verify_password("WrongPassword123!", hashed, wrong_salt)


def test_empty_password():
    with pytest.raises(ValueError):
        hash_password("")


def test_invalid_hash():
    assert not verify_password("password", "invalid_hash", "")