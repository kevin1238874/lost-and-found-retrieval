import csv
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET_DIR = PROJECT_ROOT / "data" / "CS336_Do_that_lac_50_anh"
EXPECTED_IDS = frozenset(f"I{number:03d}" for number in range(1, 51))


@dataclass(frozen=True)
class ItemRecord:
    id: str
    image_path: str
    abs_image_path: Path
    category_vi: str
    caption_vi: str
    width: int
    height: int
    source_title: str
    source_page: str
    author: str
    attribution: str
    license: str


def load_dataset(dataset_dir: Path | str = DEFAULT_DATASET_DIR) -> list[ItemRecord]:
    dataset_dir = Path(dataset_dir).resolve()
    with (dataset_dir / "metadata.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    ids = [row["id"] for row in rows]
    if len(ids) != len(EXPECTED_IDS) or set(ids) != EXPECTED_IDS:
        raise ValueError("metadata.csv phải có đúng 50 ID duy nhất từ I001 đến I050.")

    items = []
    for row in rows:
        image_path = row["image_path"]
        abs_image_path = (dataset_dir / image_path).resolve()
        if not abs_image_path.is_file():
            raise FileNotFoundError(f"Thiếu ảnh {row['id']} tại {abs_image_path}")
        items.append(
            ItemRecord(
                id=row["id"],
                image_path=image_path,
                abs_image_path=abs_image_path,
                category_vi=row["category_vi"],
                caption_vi=row["caption_vi"],
                width=int(row["width"]),
                height=int(row["height"]),
                source_title=row["source_title"],
                source_page=row["source_page"],
                author=row["author"],
                attribution=row["attribution"],
                license=row["license"],
            )
        )
    return items


def compute_dataset_fingerprint(dataset_dir: Path | str) -> str:
    return sha256((Path(dataset_dir) / "metadata.csv").read_bytes()).hexdigest()
