import sqlite3
from pathlib import Path
from contextlib import contextmanager

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "taskpilot.db"

@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    
    try:
        with connection:
            yield connection
    finally:
        connection.close()

def initialize_database():
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                priority INTEGER NOT NULL,
                completed BOOLEAN DEFAULT 0,
                deleted BOOLEAN DEFAULT 0
            )
        """)