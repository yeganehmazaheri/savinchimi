import uuid
from .db import get_conn


def ensure_session(session_id: str | None) -> str:
    """
    اگر session_id داده نشده باشد، یکی تولید می‌کند و در دیتابیس ذخیره می‌کند.
    اگر session_id داده شده باشد، مطمئن می‌شود در دیتابیس وجود دارد (اگر نبود ایجادش می‌کند).
    """
    conn = get_conn()
    cur = conn.cursor()

    if not session_id:
        session_id = str(uuid.uuid4())
        cur.execute("INSERT INTO sessions(session_id) VALUES (?)", (session_id,))
        conn.commit()
        conn.close()
        return session_id

    # اگر session_id داده شده، مطمئن شو وجود دارد
    cur.execute("SELECT session_id FROM sessions WHERE session_id = ?", (session_id,))
    row = cur.fetchone()
    if not row:
        cur.execute("INSERT INTO sessions(session_id) VALUES (?)", (session_id,))
        conn.commit()

    conn.close()
    return session_id


def get_session_phone(session_id: str) -> str | None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT phone_number FROM sessions WHERE session_id = ?", (session_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


def set_session_phone(session_id: str, phone_number: str) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE sessions SET phone_number = ? WHERE session_id = ?",
        (phone_number, session_id),
    )
    conn.commit()
    conn.close()


# ✅ جدید: گرفتن ایمیل session
def get_session_email(session_id: str) -> str | None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT email FROM sessions WHERE session_id = ?", (session_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else None


# ✅ جدید: ست کردن ایمیل session
def set_session_email(session_id: str, email: str) -> None:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE sessions SET email = ? WHERE session_id = ?",
        (email, session_id),
    )
    conn.commit()
    conn.close()


def save_message(
    session_id: str,
    role: str,
    message: str,
    phone_number: str | None = None,
    email: str | None = None,
):
    """
    پیام را در جدول messages ذخیره می‌کند.
    اگر phone_number داده نشود، از جدول sessions می‌خواند.
    اگر email داده نشود، از جدول sessions می‌خواند.
    """
    if phone_number is None:
        phone_number = get_session_phone(session_id)

    if email is None:
        email = get_session_email(session_id)

    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO messages (session_id, phone_number, email, role, message)
        VALUES (?, ?, ?, ?, ?)
    """, (session_id, phone_number, email, role, message))

    conn.commit()
    conn.close()


def get_all_messages():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, session_id, phone_number, email, role, message, created_at
        FROM messages
        ORDER BY id ASC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows
