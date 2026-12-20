import sqlite3
import uuid
from contextlib import contextmanager
from src.study_assistant.config import Paths

DB_PATH = str(Paths.DATA_PATH / "app.db")

@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL DEFAULT 'New chat',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

def create_conversation(title: str = "New chat") -> dict:
    conv_id = str(uuid.uuid4())
    with get_conn() as conn:
        conn.execute("INSERT INTO conversations (id, title) VALUES (?, ?)", (conv_id, title))
    return {"id": conv_id, "title": title}

def list_conversations() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, title FROM conversations ORDER BY created_at DESC, rowid DESC"
        ).fetchall()
    return [dict(r) for r in rows]

def get_conversation(conv_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT id, title FROM conversations WHERE id = ?", (conv_id,)).fetchone()
    return dict(row) if row else None

def rename_conversation(conv_id: str, title: str) -> None:
    with get_conn() as conn:
        conn.execute("UPDATE conversations SET title = ? WHERE id = ?", (title, conv_id))