import pytest
from database.sqlite import DatabaseManager

def test_database_initialization(db_manager):
    """Test that the database initializes and creates tables correctly."""
    assert db_manager is not None
    
    # Verify tables exist
    conn = db_manager.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    
    assert "Papers" in tables
    assert "authors" in tables
    assert "paper_authors" in tables
    
    conn.close()

def test_save_paper(db_manager):
    """Test saving a paper and retrieving it."""
    # This assumes we have a method to save a paper. 
    # For now, just test the connection works.
    conn = db_manager.get_connection()
    assert conn is not None
    conn.close()
