import json
from pathlib import Path
from time import perf_counter

import streamlit as st
from PIL import Image, ImageOps

from src.dataset import load_dataset
from src.evaluation_data import (
    EVALUATION_DIR,
    METHOD_LABELS,
    RESULTS_PATH,
    EvaluationQuery,
    load_ground_truth,
)
from src.retrieval import SearchResult
from src.siglip2_retriever import SIGLIP2_MODEL_ID, Siglip2Retriever
from src.tfidf_retriever import TfidfRetriever


DEMO_PRESETS_PATH = EVALUATION_DIR / "demo_presets.json"


@st.cache_resource(show_spinner="Đang chuẩn bị mô hình và vectơ ảnh trên CPU…")
def load_retrievers() -> tuple[TfidfRetriever, Siglip2Retriever]:
    items = load_dataset()
    tfidf = TfidfRetriever(items)
    siglip2 = Siglip2Retriever(items)
    siglip2.precompute_image_embeddings()
    siglip2.load_model()
    return tfidf, siglip2


def read_optional_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        st.sidebar.warning(f"Không đọc được {path.name}.")
        return None


def demo_quality(query: dict) -> tuple[int, int, int]:
    correct_ranks = [
        [row["rank"] for row in query["top5"][method] if row["is_relevant"]]
        for method in METHOD_LABELS
    ]
    return (
        sum(not ranks for ranks in correct_ranks),
        -sum(len(ranks) for ranks in correct_ranks),
        sum(min(ranks, default=6) for ranks in correct_ranks),
    )


def load_demo_presets(
    queries_by_id: dict[str, EvaluationQuery], report: dict | None
) -> list[tuple[str, str]]:
    """Đọc danh sách có label và một trong hai trường query_id, query_vi."""
    presets = read_optional_json(DEMO_PRESETS_PATH)
    if presets is not None:
        try:
            options = []
            for preset in presets:
                query_id = preset.get("query_id")
                text = queries_by_id[query_id].query_vi if query_id else preset["query_vi"]
                options.append((preset["label"], text.strip()))
            if options and all(label and text for label, text in options):
                return options
        except (AttributeError, KeyError, TypeError):
            pass
        st.sidebar.warning("demo_presets.json cần có nhãn và nội dung truy vấn hợp lệ.")

    good_id, limited_id = "Q06", "Q07"
    if report:
        ranked = sorted(report["queries"], key=demo_quality)
        good_id, limited_id = ranked[0]["query_id"], ranked[-1]["query_id"]
    else:
        st.sidebar.caption("Hai câu đầu là gợi ý trước khi có kết quả đánh giá.")
    return [
        (f"1 phút · Câu làm tốt ({good_id})", queries_by_id[good_id].query_vi),
        (f"2 phút · Câu còn hạn chế ({limited_id})", queries_by_id[limited_id].query_vi),
        ("2 phút · Sửa trực tiếp tại lớp · ngoài tập Hit@5", "balo màu đỏ"),
    ]


def use_query(text: str) -> None:
    st.session_state.query_input = text
    st.session_state.search_preset = True


def render_result_row(
    title: str,
    results: list[SearchResult],
    elapsed_ms: float,
    highlighted_ids: set[str],
    show_caption: bool,
) -> None:
    st.subheader(title)
    st.caption(f"{elapsed_ms:.1f} ms · Độ tương đồng cosine")
    for column, result in zip(st.columns(5), results, strict=True):
        item = result.item
        with column, st.container(border=True):
            st.markdown(f"**#{result.rank} · {item.id}**")
            with Image.open(item.abs_image_path) as image:
                thumbnail = ImageOps.pad(image.convert("RGB"), (224, 224), color="#f2f4f7")
            st.image(thumbnail, width="stretch")
            st.caption(f"{item.category_vi} · {result.score:.4f}")
            if item.id in highlighted_ids:
                st.success("Khớp đáp án")
            if show_caption:
                st.write(item.caption_vi)


def render_evaluation(report: dict | None) -> None:
    with st.expander("Tổng hợp đánh giá (10 truy vấn & Hit@5)"):
        if not report:
            st.info("Chạy `python scripts/evaluate.py` để tạo báo cáo đánh giá.")
            return

        for column, (method, label) in zip(st.columns(2), METHOD_LABELS.items(), strict=True):
            metric = report["metrics"][method]
            with column:
                st.metric(f"{label} · Hit@5", f"{metric['hit_at_5']:.0%}")
                st.caption(
                    f"{metric['hits']}/{report['num_queries']} câu · "
                    f"{metric['mean_query_ms']:.1f} ms/câu trung bình"
                )

        rows = []
        for query in report["queries"]:
            row = {
                "Mã": query["query_id"],
                "Mô tả": query["query_vi"],
                "Đáp án": ", ".join(query["relevant_ids"]),
            }
            for method, label in METHOD_LABELS.items():
                row[label] = ", ".join(
                    result["id"] + (" ✓" if result["is_relevant"] else "")
                    for result in query["top5"][method]
                )
            rows.append(row)
        st.dataframe(rows, hide_index=True)
        st.caption("Các ID được liệt kê theo thứ hạng. Dấu ✓ đánh dấu ảnh đúng.")


def main() -> None:
    st.set_page_config(page_title="Tìm đồ thất lạc bằng mô tả tiếng Việt", layout="wide")
    st.title("Tìm đồ thất lạc bằng mô tả tiếng Việt")
    st.caption("CS336 – UIT")

    queries = load_ground_truth()
    queries_by_id = {query.query_id: query for query in queries}
    queries_by_text = {query.query_vi.casefold(): query for query in queries}
    report = read_optional_json(RESULTS_PATH)

    with st.sidebar:
        st.header("10 truy vấn đánh giá")
        selected_id = st.selectbox(
            "Câu đánh giá",
            options=queries_by_id,
            format_func=lambda query_id: f"{query_id} · {queries_by_id[query_id].category_vi}",
            label_visibility="collapsed",
        )
        selected = queries_by_id[selected_id]
        st.write(selected.query_vi)
        st.caption(f"Đáp án · {', '.join(selected.relevant_ids)}")
        st.button("Dùng câu đánh giá", on_click=use_query, args=(selected.query_vi,))

        st.divider()
        st.header("Kịch bản demo 5 phút")
        presets = load_demo_presets(queries_by_id, report)
        demo_index = st.selectbox(
            "Bước demo",
            options=range(len(presets)),
            format_func=lambda index: presets[index][0],
            label_visibility="collapsed",
        )
        demo_text = presets[demo_index][1]
        st.write(demo_text)
        if demo_text.casefold() not in queries_by_text:
            st.caption("Câu này nằm ngoài 10 câu tính Hit@5. Hãy thêm một chi tiết rồi tìm lại.")
        st.button("Dùng câu demo", on_click=use_query, args=(demo_text,))

        st.divider()
        show_caption = st.checkbox("Hiện mô tả dưới ảnh")
        highlight_answers = st.checkbox("Đánh dấu ảnh khớp đáp án", value=True)

    with st.form("search_form"):
        st.text_input(
            "Mô tả món đồ bằng tiếng Việt",
            key="query_input",
            placeholder="Ví dụ · balo màu đỏ",
        )
        submitted = st.form_submit_button("Tìm kiếm", type="primary")

    search_preset = st.session_state.pop("search_preset", False)
    if submitted or search_preset:
        query = st.session_state.query_input.strip()
        st.session_state.pop("search_results", None)
        if not query:
            st.warning("Hãy nhập mô tả món đồ.")
        else:
            try:
                retrievers = load_retrievers()
                rows = []
                for retriever in retrievers:
                    start = perf_counter()
                    results = retriever.search(query, top_k=5)
                    rows.append((results, (perf_counter() - start) * 1000))
                st.session_state.search_results = query, rows
            except (OSError, RuntimeError, ValueError) as error:
                st.error(f"Tìm kiếm không thành công. {error}")

    if "search_results" in st.session_state:
        query, rows = st.session_state.search_results
        matched = queries_by_text.get(query.casefold())
        highlighted_ids = set(matched.relevant_ids) if matched and highlight_answers else set()
        st.markdown(f"**Truy vấn** · {query}")
        if matched:
            st.caption(f"{matched.query_id} · Đáp án {', '.join(matched.relevant_ids)}")
        titles = (
            "TF-IDF (`caption_vi`)",
            f"SigLIP 2 (`{SIGLIP2_MODEL_ID}`, CPU)",
        )
        for title, (results, elapsed_ms) in zip(titles, rows, strict=True):
            render_result_row(title, results, elapsed_ms, highlighted_ids, show_caption)

    render_evaluation(report)


if __name__ == "__main__":
    main()
