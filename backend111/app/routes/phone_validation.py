from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import re
from ..database import get_conn

router = APIRouter()

class PhoneNumberRequest(BaseModel):
    phone_number: str

def validate_phone_number(phone_number: str) -> bool:
    # چک کردن اینکه شماره تلفن عددی است و بین 3 تا 15 رقم باشد
    if len(phone_number) < 3 or len(phone_number) > 15 or not phone_number.isdigit():
        return False
    return True

@router.post("/validate-phone")
def validate_phone(req: PhoneNumberRequest):
    if not validate_phone_number(req.phone_number):
        raise HTTPException(status_code=400, detail="لطفا شماره تلفن درست ارسال کنید")

    # اتصال به دیتابیس و ذخیره شماره تلفن
    conn = get_conn()
    cur = conn.cursor()

    # بررسی اینکه آیا شماره تلفن قبلاً ثبت شده است یا خیر
    cur.execute("SELECT * FROM users WHERE phone_number = ?", (req.phone_number,))
    existing_user = cur.fetchone()

    if existing_user:
        raise HTTPException(status_code=400, detail="این شماره تلفن قبلاً ثبت شده است")

    # ذخیره شماره تلفن جدید
    cur.execute("INSERT INTO users (phone_number) VALUES (?)", (req.phone_number,))
    conn.commit()
    conn.close()

    return {"message": "شماره شما با موفقیت ذخیره شد. حالا می‌توانید با بات چت کنید"}
