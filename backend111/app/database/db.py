import sqlite3
from ..config import settings

def get_conn():
    return sqlite3.connect(settings.DB_PATH)

def init_db():
    import os
    print("DB_PATH =", os.path.abspath(settings.DB_PATH))
    conn = get_conn()
    cur = conn.cursor()

    # جدول sessions با ستون phone_number
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        session_id TEXT PRIMARY KEY,
        phone_number TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # جدول پیام‌ها
    cur.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        role TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 👇 این قسمت جدید برای اضافه کردن ستون phone_number اگر وجود نداشت
    try:
        cur.execute("ALTER TABLE messages ADD COLUMN phone_number TEXT")
    except sqlite3.OperationalError:
        # اگر ستون از قبل وجود داشته باشد، خطا می‌دهد که نادیده می‌گیریم
        pass

    conn.commit()
    conn.close()
