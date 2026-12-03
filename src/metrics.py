from math import log2


def ndcg_at_k(relevance: list[bool], relevant_count: int, k: int = 5) -> float:
    """NDCG với mức liên quan nhị phân và đáp án lý tưởng trong top k."""
    if k <= 0 or relevant_count <= 0:
        return 0.0
    dcg = sum(int(value) / log2(rank + 1) for rank, value in enumerate(relevance[:k], 1))
    ideal = sum(1 / log2(rank + 1) for rank in range(1, min(relevant_count, k) + 1))
    return dcg / ideal
