import sqlite3
from typing import List, Dict, Optional
from datetime import datetime

DB_FILE = "blogs.db"

def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db_and_seed():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS blogs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """)

    cur.execute("SELECT COUNT(*) as c FROM blogs")
    count = cur.fetchone()["c"]

    if count == 0:
        now = datetime.utcnow().isoformat()
        seed = [
            (
                "How to Choose the Right Bra Fit (Comfort-First)",
                "A simple fit checklist: band should feel firm but not tight, straps should not dig in, cups should lie smooth. "
                "If you’re between sizes, consider sister sizing. Comfort and support matter more than the number on the tag.",
                now, now
            ),
            (
                "Lingerie Care 101: Wash, Dry, Store",
                "Use a gentle detergent, prefer hand-wash or delicate cycle in a mesh bag, air-dry to protect elasticity, and store "
                "bras with cups stacked (not folded). This helps them last longer and stay supportive.",
                now, now
            ),
        ]
        cur.executemany(
            "INSERT INTO blogs (title, content, created_at, updated_at) VALUES (?, ?, ?, ?)",
            seed
        )

    conn.commit()
    conn.close()

def list_blogs() -> List[Dict]:
    conn = get_conn()
    rows = conn.execute("SELECT * FROM blogs ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def create_blog(title: str, content: str) -> Dict:
    conn = get_conn()
    now = datetime.utcnow().isoformat()
    cur = conn.execute(
        "INSERT INTO blogs (title, content, created_at, updated_at) VALUES (?, ?, ?, ?)",
        (title, content, now, now),
    )
    conn.commit()
    blog_id = cur.lastrowid
    row = conn.execute("SELECT * FROM blogs WHERE id = ?", (blog_id,)).fetchone()
    conn.close()
    return dict(row)

def update_blog(blog_id: int, title: str, content: str) -> Optional[Dict]:
    conn = get_conn()
    existing = conn.execute("SELECT * FROM blogs WHERE id = ?", (blog_id,)).fetchone()
    if not existing:
        conn.close()
        return None

    now = datetime.utcnow().isoformat()
    conn.execute(
        "UPDATE blogs SET title = ?, content = ?, updated_at = ? WHERE id = ?",
        (title, content, now, blog_id),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM blogs WHERE id = ?", (blog_id,)).fetchone()
    conn.close()
    return dict(row)

def delete_blog(blog_id: int) -> bool:
    conn = get_conn()
    cur = conn.execute("DELETE FROM blogs WHERE id = ?", (blog_id,))
    conn.commit()
    conn.close()
    return cur.rowcount > 0
