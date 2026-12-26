from contextlib import contextmanager
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent/"memory"/"projects.db"

@contextmanager
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def initialize_db():
    with get_connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS projects(
        project_id TEXT PRIMARY KEY,
        project_name TEXT NOT NULL,
        project_path TEXT NOT NULL,
        thread_id TEXT NOT NULL UNIQUE,
        status TEXT NOT NULL DEFAULT 'running'
        )
        
    """)
        cols = {row[1] for row in conn.execute("PRAGMA table_info(projects)").fetchall()}
        if "project_name" not in cols:
            conn.execute(
                "ALTER TABLE projects ADD COLUMN project_name TEXT NOT NULL DEFAULT 'Untitled Project'"
            )

    print("\n\nDATABASE CREATED")

initialize_db()