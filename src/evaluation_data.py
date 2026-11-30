import json
from dataclasses import dataclass
from pathlib import Path

from .dataset import EXPECTED_IDS, PROJECT_ROOT


EVALUATION_DIR = PROJECT_ROOT / "evaluation"
GROUND_TRUTH_PATH = EVALUATION_DIR / "queries_ground_truth.json"
RESULTS_PATH = EVALUATION_DIR / "results_top5.json"
METHOD_LABELS = {"tfidf": "TF-IDF", "siglip2": "SigLIP 2"}


@dataclass(frozen=True)
class EvaluationQuery:
    query_id: str
    category_vi: str
    query_vi: str
    relevant_ids: list[str]
    rationale_vi: str


def load_ground_truth(path: Path = GROUND_TRUTH_PATH) -> list[EvaluationQuery]:
    queries = [EvaluationQuery(**entry) for entry in json.loads(path.read_text(encoding="utf-8"))]
    expected_query_ids = {f"Q{number:02d}" for number in range(1, 11)}
    if len(queries) != len(expected_query_ids) or {q.query_id for q in queries} != expected_query_ids:
        raise ValueError("Tập đánh giá phải có đúng 10 truy vấn từ Q01 đến Q10.")
    for query in queries:
        ids = set(query.relevant_ids)
        if not ids or not ids <= EXPECTED_IDS or len(ids) != len(query.relevant_ids):
            raise ValueError(f"{query.query_id} có danh sách đáp án không hợp lệ.")
        if not query.query_vi.strip():
            raise ValueError(f"{query.query_id} có nội dung truy vấn rỗng.")
    return sorted(queries, key=lambda query: query.query_id)
