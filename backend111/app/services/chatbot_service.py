from .retrieval_service import RetrievalService
from .model_service import ModelService
from ..config import settings
from ..utils.prompts import BASE_PROMPT

class ChatbotService:
    def __init__(self):
        self.retrieval = RetrievalService()
        self.model = ModelService()

    def get_answer(self, user_message: str) -> dict:
        results = self.retrieval.search(user_message, top_k=settings.TOP_K)

        if not results:
            system_prompt = BASE_PROMPT + """

    No relevant document sections were found for this query.

    If the user asks something general like 'who are you',
    introduce Savin Chimie Hormoz briefly:
    - Say who you are
    - Mention main business areas
    - Provide contact information

    If the question is unrelated to the company,
    say you focus only on company-related topics.
    """
        else:
            sections_text = ""
            for r in results:
                sections_text += f"""
    Section: {r['title']}
    Content: {r['content']}
    """

            system_prompt = BASE_PROMPT + f"""

    Answer using ONLY the following information:

    {sections_text}

    Base your response strictly on this content.
    If it does not fully answer the question,
    say: 'I don't have that specific detail, but here's what I can share.'
    """

        sources = []
        for r in results:
            sources.append({
                "title": r["title"],
                "score": r["score"]
            })

        answer = self.model.chat(
            system_prompt=system_prompt,
            user_message=user_message
        )

        return {
            "answer": answer,
            "sources": sources,
            "top_k": settings.TOP_K,
        }
