from collections.abc import Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .dataset import ItemRecord
from .retrieval import SearchResult, rank_by_score


class TfidfRetriever:
    def __init__(self, items: Sequence[ItemRecord]) -> None:
        self.items = tuple(items)
        self.vectorizer = TfidfVectorizer(
            lowercase=True, ngram_range=(1, 2), sublinear_tf=True
        )
        self.caption_vectors = self.vectorizer.fit_transform(
            item.caption_vi for item in self.items
        )

    def search(self, query: str, top_k: int = 5) -> list[SearchResult]:
        query = query.strip()
        if not query or top_k <= 0:
            return []
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.caption_vectors)[0]
        return rank_by_score(self.items, scores, top_k)
