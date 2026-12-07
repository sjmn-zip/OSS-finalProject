"""Collect the last 30 days of found items from every region into daily JSON files (format: issue #24).

Usage: python parsing/collect.py [out_dir]   (default: data)

Every run re-fetches the whole window, so items that were returned to their owners drop out.
Prints only counts: never the API key or request URLs.
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from lost_client import fetch_items, load_env
from lost_parser import parse_items

REGIONS = {
    "LCA000": "서울", "LCE000": "기타", "LCG000": "광주·전남", "LCH000": "강원",
    "LCI000": "경기", "LCJ000": "경남", "LCK000": "경북", "LCL000": "전남",
    "LCM000": "전북", "LCN000": "충남", "LCO000": "충북", "LCP000": "제주",
    "LCR000": "대구", "LCS000": "대전", "LCT000": "부산", "LCU000": "울산",
    "LCV000": "인천", "LCW000": "세종",
}
DAYS = 30
ROWS = 100
MONTH = "[0-9][0-9][0-9][0-9]-[0-9][0-9]"
KST = timezone(timedelta(hours=9))


def collect(out_dir="data", today=None):
    """Rewrite out_dir with the last DAYS days. A failed region keeps its old items.

    Raise RuntimeError (after saving) if every region failed.
    """
    load_env()
    out = Path(out_dir)
    today = today or datetime.now(KST).date()
    start = today - timedelta(days=DAYS - 1)
    old = [i for f in out.glob(f"{MONTH}/*.json") for i in json.loads(f.read_text(encoding="utf-8"))]

    items, ok = [], 0
    for region, name in REGIONS.items():
        try:
            fetched = _fetch_region(region, start, today)
        except RuntimeError as e:
            items += [i for i in old if i.get("region") == region]
            print(f"{region} {name}: 실패, 기존 데이터 유지 ({e})")
            continue
        items += fetched
        ok += 1
        print(f"{region} {name}: {len(fetched)}건")

    by_date = {}
    for i in items:
        if start <= date.fromisoformat(i["foundDate"]) <= today:
            by_date.setdefault(i["foundDate"], []).append(i)
    _save(out, by_date)
    print(f"저장: {len(by_date)}일, {sum(map(len, by_date.values()))}건 ({start} ~ {today})")
    if ok == 0:
        raise RuntimeError("모든 지역 수집에 실패했습니다")


def _fetch_region(region, start, end):
    items, page = [], 1
    while True:
        batch, total = parse_items(fetch_items(f"{start:%Y%m%d}", f"{end:%Y%m%d}", page=page, rows=ROWS, region=region))
        # foundPlace, tel, lat, lng stay empty until the detail API and geocoding are added (#24).
        items += [{**i, "region": region, "foundPlace": "", "tel": "", "lat": None, "lng": None} for i in batch]
        if not batch or page * ROWS >= total:
            return items
        page += 1


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _save(out, by_date):
    for f in out.glob(f"{MONTH}/*.json"):
        f.unlink()
    for d, items in by_date.items():
        _write(out / d[:7] / f"{d}.json", sorted(items, key=lambda i: (i["region"], i["id"], i["sn"])))
    for folder in out.glob(MONTH):
        if not any(folder.iterdir()):
            folder.rmdir()
    _write(out / "regions.json", REGIONS)
    _write(out / "index.json", {
        "updatedAt": datetime.now(KST).isoformat(timespec="seconds"),
        "dates": sorted(by_date, reverse=True),
    })


if __name__ == "__main__":
    try:
        collect(sys.argv[1] if len(sys.argv) > 1 else "data")
    except RuntimeError as e:
        print(e)
        sys.exit(1)
