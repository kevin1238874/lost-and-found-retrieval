import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.dataset import DEFAULT_DATASET_DIR, PROJECT_ROOT, load_dataset
from src.evaluation_data import METHOD_LABELS, RESULTS_PATH, load_ground_truth
from src.metrics import ndcg_at_k
from src.retrieval import SearchResult


def serialize_result(result: SearchResult, relevant_ids: set[str]) -> dict:
    return {
        "rank": result.rank,
        "id": result.item.id,
        "score": result.score,
        "is_relevant": result.item.id in relevant_ids,
        "category_vi": result.item.category_vi,
        "caption_vi": result.item.caption_vi,
    }


def save_report(report: dict) -> None:
    with NamedTemporaryFile(dir=RESULTS_PATH.parent, delete=False) as handle:
        temporary_path = Path(handle.name)
    try:
        temporary_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary_path.replace(RESULTS_PATH)
    finally:
        temporary_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Đánh giá các phương pháp truy xuất.")
    parser.add_argument("--from-results", action="store_true", help="Tính lại NDCG@5 từ kết quả top 5 đã lưu.")
    args = parser.parse_args()
    if args.from_results:
        report = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
        for method, metric in report["metrics"].items():
            scores = [
                ndcg_at_k([row["is_relevant"] for row in query["top5"][method]], len(query["relevant_ids"]))
                for query in report["queries"]
            ]
            metric["ndcg_at_5"] = sum(scores) / len(scores)
        save_report(report)
        for method, metric in report["metrics"].items():
            print(f"{METHOD_LABELS[method]}: NDCG@5 = {metric['ndcg_at_5']:.4f}")
        return

    from src.siglip2_retriever import SIGLIP2_MODEL_ID, Siglip2Retriever
    from src.tfidf_retriever import TfidfRetriever

    queries = load_ground_truth()
    items = load_dataset()
    siglip2 = Siglip2Retriever(items)
    retrievers = {"tfidf": TfidfRetriever(items), "siglip2": siglip2}

    print("Đang chuẩn bị SigLIP 2 trên CPU…", flush=True)
    siglip2.precompute_image_embeddings()
    siglip2.load_model()

    hits = dict.fromkeys(retrievers, 0)
    ndcg_sum = dict.fromkeys(retrievers, 0.0)
    total_query_ms = dict.fromkeys(retrievers, 0.0)
    query_results = []
    for query in queries:
        relevant_ids = set(query.relevant_ids)
        top5 = {}
        query_ms = {}
        for method, retriever in retrievers.items():
            start = perf_counter()
            results = retriever.search(query.query_vi, top_k=5)
            query_ms[method] = (perf_counter() - start) * 1000
            top5[method] = [serialize_result(result, relevant_ids) for result in results]
            hits[method] += int(any(row["is_relevant"] for row in top5[method]))
            ndcg_sum[method] += ndcg_at_k([row["is_relevant"] for row in top5[method]], len(relevant_ids))
            total_query_ms[method] += query_ms[method]
        query_results.append({**asdict(query), "top5": top5, "query_ms": query_ms})

    num_queries = len(queries)
    metrics = {
        method: {
            "hits": hits[method],
            "hit_at_5": hits[method] / num_queries,
            "ndcg_at_5": ndcg_sum[method] / num_queries,
            "mean_query_ms": total_query_ms[method] / num_queries,
        }
        for method in retrievers
    }
    save_report(
        {
            "model_id": SIGLIP2_MODEL_ID,
            "dataset_dir": DEFAULT_DATASET_DIR.relative_to(PROJECT_ROOT).as_posix(),
            "num_queries": num_queries,
            "metrics": metrics,
            "queries": query_results,
        }
    )

    print(f"\n{'Phương pháp':<14} {'Số câu đúng':>12} {'Hit@5':>9} {'NDCG@5':>9} {'TB ms/câu':>12}")
    print("-" * 60)
    for method, metric in metrics.items():
        hit_count = f"{metric['hits']}/{num_queries}"
        print(
            f"{METHOD_LABELS[method]:<14} {hit_count:>12} "
            f"{metric['hit_at_5']:>9.0%} {metric['ndcg_at_5']:>9.4f} {metric['mean_query_ms']:>12.2f}"
        )
    print(f"\nKết quả chi tiết tại {RESULTS_PATH}")


if __name__ == "__main__":
    main()
