import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent/"memory"/"projects.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DB_PATH)

def initialize_db():
    with get_connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS projects(
        project_id TEXT PRIMARY KEY,
        project_path TEXT NOT NULL,
        thread_id TEXT NOT NULL UNIQUE,
        status TEXT NOT NULL DEFAULT 'running'
        )
        
    """)

    print("\n\nDATABASE CREATED")

initialize_db()