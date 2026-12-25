from Database.database import (
    DEV_DATABASE_PATH,
    initialize_db,
    create_account
)
from Database.auth import hash_password


def prepare_development_database() -> int:
    if DEV_DATABASE_PATH.exists():
        DEV_DATABASE_PATH.unlink()

    initialize_db(DEV_DATABASE_PATH)

    password_hash, password_salt = hash_password("dev-password")

    account_id = create_account(
        username="developer",
        email="developer@example.com",
        password_hash=password_hash,
        password_salt=password_salt,
        db_path=DEV_DATABASE_PATH
    )

    return account_id