from app.filter import search_items

ITEMS = [
    {"name": "검정색 지갑", "title": "강남역 지갑 습득"},
    {"name": "AirPods", "title": "버스 이어폰 습득"},
    {"name": "우산", "title": "지하철 우산 습득"},
]


def test_partial_match():
    assert len(search_items(ITEMS, "지갑")) == 1


def test_case_insensitive():
    assert len(search_items(ITEMS, "airpods")) == 1


def test_strip_spaces():
    assert len(search_items(ITEMS, "  우산  ")) == 1


def test_empty_keyword_returns_all():
    assert len(search_items(ITEMS, "")) == 3


def test_no_match_returns_empty():
    assert search_items(ITEMS, "노트북") == []


def test_missing_fields_do_not_fail():
    assert len(search_items([{"name": "지갑"}], "지갑")) == 1