import sqlite3
from typing import List, Optional
from contextlib import contextmanager
import os

DATABASE_PATH = os.getenv("DATABASE_PATH", "todos.db")


@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Initialize the database with the todos table."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item TEXT NOT NULL,
                completed BOOLEAN NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Add sample data if table is empty
        cursor.execute("SELECT COUNT(*) as count FROM todos")
        count = cursor.fetchone()["count"]
        if count == 0:
            sample_todos = [
                ("Read a book.", 0),
                ("Cycle around town.", 0)
            ]
            cursor.executemany(
                "INSERT INTO todos (item, completed) VALUES (?, ?)",
                sample_todos
            )


def get_all_todos() -> List[dict]:
    """Get all todos from the database."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, item, completed, created_at FROM todos ORDER BY created_at DESC")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def get_todo_by_id(todo_id: int) -> Optional[dict]:
    """Get a single todo by ID."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, item, completed, created_at FROM todos WHERE id = ?", (todo_id,))
        row = cursor.fetchone()
        return dict(row) if row else None


def create_todo(item: str) -> dict:
    """Create a new todo."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO todos (item, completed) VALUES (?, ?)",
            (item, False)
        )
        todo_id = cursor.lastrowid
        return get_todo_by_id(todo_id)


def update_todo(todo_id: int, item: Optional[str] = None, completed: Optional[bool] = None) -> Optional[dict]:
    """Update a todo's item text and/or completed status."""
    with get_db() as conn:
        cursor = conn.cursor()

        # Check if todo exists
        if not get_todo_by_id(todo_id):
            return None

        # Build dynamic update query
        updates = []
        params = []

        if item is not None:
            updates.append("item = ?")
            params.append(item)

        if completed is not None:
            updates.append("completed = ?")
            params.append(completed)

        if not updates:
            return get_todo_by_id(todo_id)

        params.append(todo_id)
        query = f"UPDATE todos SET {', '.join(updates)} WHERE id = ?"

        cursor.execute(query, params)
        return get_todo_by_id(todo_id)


def delete_todo(todo_id: int) -> bool:
    """Delete a todo by ID."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        return cursor.rowcount > 0
