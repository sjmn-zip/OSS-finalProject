import json
from pathlib import Path

from fastapi import APIRouter

from app.filter import filter_items, search_items

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

router = APIRouter()


def load_items(data_dir=None):
    """Load items from index.json and the monthly folders, newest date first."""
    data_dir = Path(data_dir or DATA_DIR)
    index_file = data_dir / "index.json"
    if not index_file.exists():
        return []

    index = json.loads(index_file.read_text(encoding="utf-8"))
    items = []
    for date in index.get("dates", []):
        daily_file = data_dir / date[:7] / f"{date}.json"
        if daily_file.exists():
            items.extend(json.loads(daily_file.read_text(encoding="utf-8")))
    return items


@router.get("/api/items")
def get_items(category: str = "", start: str = "", q: str = ""):
    """Return items filtered by category, start date, and keyword."""
    items = load_items()
    items = filter_items(items, category=category or None,
                         start_date=start or None)
    return search_items(items, q)