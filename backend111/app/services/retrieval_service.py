from ..documents.index_builder import get_index

class RetrievalService:
    def search(self, query: str, top_k: int = 3):
        idx = get_index()
        if not idx:
            return []
        return idx.search(query, top_k=top_k)
