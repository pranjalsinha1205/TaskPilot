import pytest
import database.db as db

@pytest.fixture
def test_database(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test_taskpilot.db"
    monkeypatch.setattr(db, "DB_PATH", test_db_path)
    db.initialize_database()
    yield test_db_path