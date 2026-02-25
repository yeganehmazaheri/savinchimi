from openpyxl import Workbook
from datetime import datetime
import os

from ..database.db import get_conn


def export_messages_to_xlsx():
    conn = get_conn()
    cur = conn.cursor()

    # گرفتن داده‌های sessions (با email)
    cur.execute("""
        SELECT session_id, phone_number, email, created_at
        FROM sessions
        ORDER BY created_at ASC
    """)
    sessions = cur.fetchall()

    # گرفتن داده‌های messages (با phone_number و email)
    cur.execute("""
        SELECT id, session_id, phone_number, email, role, message, created_at
        FROM messages
        ORDER BY id ASC
    """)
    messages = cur.fetchall()

    conn.close()

    # ساخت فایل اکسل
    wb = Workbook()

    # Sheet 1: Sessions
    ws_sessions = wb.active
    ws_sessions.title = "sessions"
    ws_sessions.append(["session_id", "phone_number", "email", "created_at"])

    for row in sessions:
        ws_sessions.append(list(row))

    # Sheet 2: Messages
    ws_messages = wb.create_sheet(title="messages")
    ws_messages.append(["id", "session_id", "phone_number", "email", "role", "message", "created_at"])

    for row in messages:
        ws_messages.append(list(row))

    # ساخت پوشه exports اگر وجود نداشت
    export_dir = "exports"
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)

    filename = f"{export_dir}/chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    wb.save(filename)

    return filename
