import pytest
from pathlib import Path

from Database.database import get_connection, initialize_db

@pytest.fixture
def test_db_path(tmp_path) -> Path:
    db_path = tmp_path / "test_budget.db"

    initialize_db(db_path)

    return db_path

@pytest.fixture
def db_connection(test_db_path):
    with get_connection(test_db_path) as conn:
        yield conn