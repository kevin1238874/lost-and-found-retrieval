import argparse
import sys
from pathlib import Path
from time import perf_counter

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.dataset import load_dataset
from src.siglip2_retriever import DEFAULT_CACHE_PATH, Siglip2Retriever


def main() -> None:
    parser = argparse.ArgumentParser(description="Chuẩn bị vectơ ảnh SigLIP 2 trên CPU.")
    parser.add_argument("--force", action="store_true", help="Tính lại vectơ dù đã có cache.")
    args = parser.parse_args()

    start = perf_counter()
    retriever = Siglip2Retriever(load_dataset())
    embeddings = retriever.precompute_image_embeddings(force=args.force)
    elapsed = perf_counter() - start

    print(f"SigLIP 2 (CPU) | Ma trận {embeddings.shape} | {elapsed:.2f} giây")
    print(f"Cache vectơ ảnh tại {DEFAULT_CACHE_PATH}")


if __name__ == "__main__":
    main()
