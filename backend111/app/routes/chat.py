from fastapi import APIRouter
from pydantic import BaseModel
from fastapi.responses import JSONResponse

from ..services.chatbot_service import ChatbotService
from ..database.repository import (
    ensure_session,
    save_message,
    get_session_phone,
    set_session_phone,
    get_session_email,
    set_session_email,
)

router = APIRouter()
bot = ChatbotService()


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    stream: bool = False


@router.post("")
def chat(req: ChatRequest):
    # 1) ساخت/برگشت session_id
    session_id = ensure_session(req.session_id)

    user_text = (req.message or "").strip()

    # 2) وضعیت session
    phone = get_session_phone(session_id)
    email = get_session_email(session_id)

    # ---------------------------
    # مرحله 1: گرفتن شماره تلفن
    # ---------------------------
    if not phone:
        # شماره نامعتبر: (خالی/متن/کمتر از3/بیشتر از15)
        if (not user_text.isdigit()) or (len(user_text) < 3) or (len(user_text) > 15):
            return JSONResponse(
                status_code=200,
                content={
                    "state": "NEED_PHONE",
                    "message": " Hello! im Savin Chimie Hormoz, please enter your phone number: ",
                    "session_id": session_id,
                },
            )

        # شماره معتبر: ذخیره
        set_session_phone(session_id, user_text)

        return JSONResponse(
            status_code=200,
            content={
                "state": "NEED_EMAIL",
                "message": "The phone number has been successfully saved. For further communication, please send your email ending with @gmail.com: ",
                "session_id": session_id,
            },
        )

    # ---------------------------
    # مرحله 2: گرفتن ایمیل (اختیاری)
    # نکته مهم: هر چیزی کاربر بفرستد را در email ذخیره می‌کنیم
    # و بعد وارد چت می‌شویم
    # ---------------------------
    if email is None:
        # هر چیزی فرستاد ذخیره کن (حتی عدد/حرف/هرچی)
        set_session_email(session_id, user_text if user_text != "" else "")

        # همین پیام ایمیل را هم به عنوان پیام user ذخیره کن
        save_message(
            session_id=session_id,
            role="user",
            message=req.message,
            phone_number=phone,
            email=(user_text if user_text != "" else ""),
        )

        # پاسخ مرحله ایمیل
        if user_text.endswith("@gmail.com"):
            return JSONResponse(
                status_code=200,
                content={
                    "state": "CHAT",
                    "message": "The email has been successfully saved. how can i help you? ",
                    "session_id": session_id,
                },
            )
        else:
            return JSONResponse(
                status_code=200,
                content={
                    "state": "CHAT",
                    "message": "great! how can i help you? ",
                    "session_id": session_id,
                },
            )

    # ---------------------------
    # مرحله 3: چت واقعی (RAG/ZAI)
    # ---------------------------
    save_message(session_id=session_id, role="user", message=req.message)

    result = bot.get_answer(req.message)  # dict
    answer = result["answer"]

    save_message(session_id=session_id, role="assistant", message=answer)

    return {
        "state": "CHAT",
        "session_id": session_id,
        "answer": answer,
        "sources": result.get("sources", []),
        "top_k": result.get("top_k"),
    }
