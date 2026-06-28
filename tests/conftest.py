import pytest
import os
import sqlite3
from database.sqlite import DatabaseManager

@pytest.fixture
def temp_db_path(tmp_path):
    """Provides a temporary database path."""
    db_file = tmp_path / "test_paperlens.db"
    yield str(db_file)
    if db_file.exists():
        os.remove(db_file)

@pytest.fixture
def db_manager(temp_db_path):
    """Provides a DatabaseManager instance connected to a temporary database."""
    manager = DatabaseManager(temp_db_path)
    yield manager
    # Teardown: close any active connections if managed, though sqlite3 typically handles it on exit
