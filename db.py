import sqlite3
from typing import List, Dict, Optional

DB_FILE = "app.db"

def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db_and_seed():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        age INTEGER NOT NULL
    )
    """)

    cur.execute("SELECT COUNT(*) as c FROM users")
    count = cur.fetchone()["c"]

    if count == 0:
        seed = [
            ("Amartya", "amartya@example.com", 24),
            ("Ravan", "ravan@example.com", 23),
            ("Vidhu", "vidhu@example.com", 22),
        ]
        cur.executemany("INSERT INTO users (name, email, age) VALUES (?, ?, ?)", seed)

    conn.commit()
    conn.close()

def list_users() -> List[Dict]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_user(user_id: int) -> Optional[Dict]:
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def create_user(name: str, email: str, age: int) -> Dict:
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            (name, email, age),
        )
        conn.commit()
        new_id = cur.lastrowid
        row = conn.execute("SELECT * FROM users WHERE id = ?", (new_id,)).fetchone()
        return dict(row)
    finally:
        conn.close()

def update_user(user_id: int, name: Optional[str], email: Optional[str], age: Optional[int]) -> Optional[Dict]:
    conn = get_conn()

    existing = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not existing:
        conn.close()
        return None

    new_name = name if name is not None else existing["name"]
    new_email = email if email is not None else existing["email"]
    new_age = age if age is not None else existing["age"]

    try:
        conn.execute(
            "UPDATE users SET name = ?, email = ?, age = ? WHERE id = ?",
            (new_name, new_email, new_age, user_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row)
    finally:
        conn.close()

def delete_user(user_id: int) -> bool:
    conn = get_conn()
    cur = conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return cur.rowcount > 0
