"""Task 2: Create the raw/staged/curated/outputs/logs folder layout."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FOLDERS = [
    "data/raw",
    "data/staged",
    "data/curated",
    "outputs/csv",
    "outputs/json",
    "outputs/xml",
    "outputs/exports",
    "outputs/day4",
    "logs",
]


def setup_folders(base_dir: Path = BASE_DIR) -> list[Path]:
    created = []
    for rel in FOLDERS:
        p = base_dir / rel
        p.mkdir(parents=True, exist_ok=True)
        created.append(p)
    return created


def main() -> None:
    created = setup_folders()
    print(f"Verified {len(created)} project directories under {BASE_DIR}:")
    for p in created:
        print(f"  - {p.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
