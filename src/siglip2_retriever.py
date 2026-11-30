from collections.abc import Sequence
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock
from zipfile import BadZipFile

import numpy as np
import torch
from PIL import Image
from transformers import AutoModel, AutoProcessor

from .dataset import (
    DEFAULT_DATASET_DIR,
    PROJECT_ROOT,
    ItemRecord,
    compute_dataset_fingerprint,
)
from .retrieval import SearchResult, rank_by_score


SIGLIP2_MODEL_ID = "google/siglip2-base-patch16-224"
DEFAULT_CACHE_PATH = PROJECT_ROOT / "artifacts" / "siglip2_image_embeddings.npz"
IMAGE_BATCH_SIZE = 8


def extract_feature_tensor(output: object) -> torch.Tensor:
    if isinstance(output, torch.Tensor):
        return output
    pooled = getattr(output, "pooler_output", None)
    if isinstance(pooled, torch.Tensor):
        return pooled
    raise TypeError(f"SigLIP 2 trả về đặc trưng không hợp lệ ({type(output).__name__}).")


def normalize_features(output: object) -> np.ndarray:
    features = extract_feature_tensor(output).detach().to(device="cpu", dtype=torch.float32)
    norms = torch.linalg.vector_norm(features, dim=-1, keepdim=True)
    if not torch.isfinite(norms).all() or torch.any(norms == 0):
        raise ValueError("SigLIP 2 trả về vectơ có chuẩn L2 bằng 0 hoặc không hữu hạn.")
    return (features / norms).numpy()


class Siglip2Retriever:
    def __init__(
        self,
        items: Sequence[ItemRecord],
        dataset_dir: Path | str = DEFAULT_DATASET_DIR,
        cache_path: Path | str = DEFAULT_CACHE_PATH,
        model_id: str = SIGLIP2_MODEL_ID,
    ) -> None:
        self.items = tuple(items)
        self.ids = tuple(item.id for item in self.items)
        self.dataset_fingerprint = compute_dataset_fingerprint(dataset_dir)
        self.cache_path = Path(cache_path)
        self.model_id = model_id
        self.device = "cpu"
        self._model_and_processor = None
        self._image_embeddings: np.ndarray | None = None
        self._tokenizer_lock = Lock()

    def load_model(self):
        if self._model_and_processor is None:
            processor = AutoProcessor.from_pretrained(self.model_id)
            model = AutoModel.from_pretrained(self.model_id)
            model.to(device=self.device, dtype=torch.float32)
            model.eval()
            self._model_and_processor = model, processor
        return self._model_and_processor

    def _read_cache(self) -> np.ndarray | None:
        try:
            with np.load(self.cache_path, allow_pickle=False) as cache:
                if (
                    not np.array_equal(cache["ids"], self.ids)
                    or cache["model_id"].item() != self.model_id
                    or cache["dataset_fingerprint"].item() != self.dataset_fingerprint
                ):
                    return None
                embeddings = cache["embeddings"]
        except (OSError, ValueError, KeyError, TypeError, BadZipFile, EOFError):
            return None

        if (
            embeddings.dtype != np.float32
            or embeddings.ndim != 2
            or embeddings.shape[0] != len(self.items)
            or embeddings.shape[1] == 0
            or not np.allclose(np.linalg.norm(embeddings, axis=1), 1.0, atol=1e-5)
        ):
            return None
        return embeddings

    def _write_cache(self, embeddings: np.ndarray) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self.cache_path.parent, suffix=".npz", delete=False) as handle:
            temporary_path = Path(handle.name)
        try:
            np.savez_compressed(
                temporary_path,
                embeddings=embeddings,
                ids=np.asarray(self.ids),
                model_id=self.model_id,
                dataset_fingerprint=self.dataset_fingerprint,
            )
            temporary_path.replace(self.cache_path)
        finally:
            temporary_path.unlink(missing_ok=True)

    def precompute_image_embeddings(self, force: bool = False) -> np.ndarray:
        if not force:
            if self._image_embeddings is not None:
                return self._image_embeddings
            cached = self._read_cache()
            if cached is not None:
                self._image_embeddings = cached
                return cached

        model, processor = self.load_model()
        batches = []
        with torch.inference_mode():
            for start in range(0, len(self.items), IMAGE_BATCH_SIZE):
                images = []
                for item in self.items[start : start + IMAGE_BATCH_SIZE]:
                    with Image.open(item.abs_image_path) as image:
                        images.append(image.convert("RGB"))
                inputs = processor(images=images, return_tensors="pt").to(self.device)
                batches.append(normalize_features(model.get_image_features(**inputs)))

        embeddings = np.concatenate(batches, axis=0)
        self._write_cache(embeddings)
        self._image_embeddings = embeddings
        return embeddings

    def search(self, query: str, top_k: int = 5) -> list[SearchResult]:
        query = query.strip().lower()
        if not query or top_k <= 0:
            return []

        embeddings = self.precompute_image_embeddings()
        model, processor = self.load_model()
        # Streamlit chia sẻ processor giữa các phiên, kể cả cấu hình padding của tokenizer.
        with self._tokenizer_lock:
            inputs = processor(
                text=[query],
                padding="max_length",
                max_length=64,
                truncation=True,
                return_tensors="pt",
            ).to(self.device)
        with torch.inference_mode():
            query_vector = normalize_features(model.get_text_features(**inputs))[0]
        scores = embeddings @ query_vector
        return rank_by_score(self.items, scores, top_k)
