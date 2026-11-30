from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from .dataset import ItemRecord


@dataclass(frozen=True)
class SearchResult:
    rank: int
    item: ItemRecord
    score: float


def rank_by_score(
    items: Sequence[ItemRecord], scores: Iterable[float], top_k: int
) -> list[SearchResult]:
    ranked = sorted(zip(items, scores, strict=True), key=lambda pair: (-pair[1], pair[0].id))
    return [
        SearchResult(rank, item, float(score))
        for rank, (item, score) in enumerate(ranked[:top_k], start=1)
    ]
