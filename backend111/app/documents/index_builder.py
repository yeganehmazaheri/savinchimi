from dataclasses import dataclass
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..config import settings

_INDEX = None

@dataclass
class RagIndex:
    titles: list[str]
    contents: list[str]
    vectorizer: TfidfVectorizer
    matrix: any

    def search(self, query: str, top_k: int | None = None) -> list[dict]:
        top_k = top_k or settings.TOP_K
        qv = self.vectorizer.transform([query])
        sims = cosine_similarity(qv, self.matrix).flatten()

        # top indices
        ranked = sims.argsort()[::-1][:top_k]
        results = []
        for i in ranked:
            if sims[i] < 0.10:
                continue
            results.append({"title": self.titles[i], "content": self.contents[i], "score": float(sims[i])})
        return results


def _parse_answers(text: str) -> tuple[list[str], list[str]]:
    # هر بخش با "###" جدا می‌شود
    raw_blocks = [b.strip() for b in text.split("###") if b.strip()]

    titles, contents = [], []
    for idx, block in enumerate(raw_blocks, start=1):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue

        # عنوان: اولین خط
        title = lines[0][:120]
        content = "\n".join(lines[1:]).strip() if len(lines) > 1 else lines[0]

        titles.append(title if title else f"Section {idx}")
        contents.append(content)

    return titles, contents



def build_index():
    global _INDEX
    with open(settings.ANSWERS_PATH, "r", encoding="utf-8") as f:
        text = f.read().strip()

    # اگر فایل خالیه، ایندکس نساز و کرش نکن
    if not text:
        _INDEX = None
        return

    titles, contents = _parse_answers(text)

    # اگر بعد از پارس کردن چیزی درنیومد، باز هم ایندکس نساز
    if not contents:
        _INDEX = None
        return

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform(contents)

    _INDEX = RagIndex(titles=titles, contents=contents, vectorizer=vectorizer, matrix=matrix)

def get_index():
    return _INDEX
