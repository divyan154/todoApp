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
    """Initialize the database with the users and todos tables."""
    with get_db() as conn:
        cursor = conn.cursor()

        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                username TEXT UNIQUE NOT NULL,
                hashed_password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create todos table with user_id foreign key
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item TEXT NOT NULL,
                completed BOOLEAN NOT NULL DEFAULT 0,
                user_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        """)

        # Create index on user_id for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_todos_user_id ON todos(user_id)
        """)


def get_all_todos(user_id: int) -> List[dict]:
    """Get all todos for a specific user from the database."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, item, completed, created_at FROM todos WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def get_todo_by_id(todo_id: int, user_id: int) -> Optional[dict]:
    """Get a single todo by ID for a specific user."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, item, completed, created_at FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, user_id)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def create_todo(item: str, user_id: int) -> dict:
    """Create a new todo for a specific user."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO todos (item, completed, user_id) VALUES (?, ?, ?)",
            (item, False, user_id)
        )
        todo_id = cursor.lastrowid
        # Fetch the todo within the same connection
        cursor.execute(
            "SELECT id, item, completed, created_at FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, user_id)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def update_todo(todo_id: int, user_id: int, item: Optional[str] = None, completed: Optional[bool] = None) -> Optional[dict]:
    """Update a todo's item text and/or completed status for a specific user."""
    with get_db() as conn:
        cursor = conn.cursor()

        # Check if todo exists and belongs to user
        cursor.execute(
            "SELECT id FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, user_id)
        )
        if not cursor.fetchone():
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
            # No updates, just fetch and return
            cursor.execute(
                "SELECT id, item, completed, created_at FROM todos WHERE id = ? AND user_id = ?",
                (todo_id, user_id)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

        params.extend([todo_id, user_id])
        query = f"UPDATE todos SET {', '.join(updates)} WHERE id = ? AND user_id = ?"

        cursor.execute(query, params)

        # Fetch updated todo within same connection
        cursor.execute(
            "SELECT id, item, completed, created_at FROM todos WHERE id = ? AND user_id = ?",
            (todo_id, user_id)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def delete_todo(todo_id: int, user_id: int) -> bool:
    """Delete a todo by ID for a specific user."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM todos WHERE id = ? AND user_id = ?", (todo_id, user_id))
        return cursor.rowcount > 0


# User management functions
def create_user(email: str, username: str, hashed_password: str) -> Optional[dict]:
    """Create a new user."""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (email, username, hashed_password) VALUES (?, ?, ?)",
                (email, username, hashed_password)
            )
            user_id = cursor.lastrowid
            # Fetch the user within the same connection
            cursor.execute(
                "SELECT id, email, username, created_at FROM users WHERE id = ?",
                (user_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    except sqlite3.IntegrityError:
        # Username or email already exists
        return None


def get_user_by_email(email: str) -> Optional[dict]:
    """Get a user by email."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, email, username, hashed_password, created_at FROM users WHERE email = ?",
            (email,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def get_user_by_username(username: str) -> Optional[dict]:
    """Get a user by username."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, email, username, hashed_password, created_at FROM users WHERE username = ?",
            (username,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def get_user_by_id(user_id: int) -> Optional[dict]:
    """Get a user by ID."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, email, username, created_at FROM users WHERE id = ?",
            (user_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None
