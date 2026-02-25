import requests
from ..config import settings

class ModelService:
    def chat(self, system_prompt: str, user_message: str) -> str:
        headers = {
            "Authorization": f"Bearer {settings.ZAI_API_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": settings.ZAI_MODEL,
            "stream": False,
            "temperature": 0.05,
            "max_tokens": 1200,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
        }

        url = f"{settings.ZAI_BASE_URL.rstrip('/')}/chat/completions"

        r = requests.post(url, headers=headers, json=payload, timeout=60)
        r.raise_for_status()
        data = r.json()

        return data["choices"][0]["message"]["content"]
