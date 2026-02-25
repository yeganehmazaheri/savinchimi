from app.database.db import init_db  # مسیر درست برای import کردن تابع init_db از db.py
import uvicorn

if __name__ == "__main__":
    # ایجاد جداول دیتابیس
    init_db()

    # راه‌اندازی سرور uvicorn
    uvicorn.run(
        "app:create_app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        factory=True,
    )
# http://127.0.0.1:8000/export/excel
