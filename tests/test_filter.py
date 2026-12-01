from app.filter import filter_items, search_items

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




FILTER_ITEMS = [
    {"name": "검정 지갑", "category": "지갑 > 남성용 지갑", "foundDate": "2026-11-20", "region": "LCA000"},
    {"name": "아이폰", "category": "휴대폰 > 스마트폰", "foundDate": "2026-11-21", "region": "LCA000"},
    {"name": "카드지갑", "category": "지갑 > 여성용 지갑", "foundDate": "2026-11-25", "region": "LCI000"},
    {"name": "우산", "category": "기타물품 > 우산"},
]


def test_no_conditions_returns_all():
    assert len(filter_items(FILTER_ITEMS)) == 4


def test_filter_by_category():
    assert len(filter_items(FILTER_ITEMS, category="지갑")) == 2


def test_filter_by_region():
    assert len(filter_items(FILTER_ITEMS, region="LCA000")) == 2


def test_combined_conditions():
    result = filter_items(FILTER_ITEMS, category="지갑",
                          start_date="2026-11-19", end_date="2026-11-22")
    assert [item["name"] for item in result] == ["검정 지갑"]


def test_start_and_end_dates_are_included():
    result = filter_items(FILTER_ITEMS, start_date="2026-11-20", end_date="2026-11-21")
    assert len(result) == 2


def test_reversed_dates_are_swapped():
    result = filter_items(FILTER_ITEMS, start_date="2026-11-22", end_date="2026-11-19")
    assert len(result) == 2


def test_items_without_date_are_excluded_by_date_filter():
    result = filter_items(FILTER_ITEMS, start_date="2026-11-01")
    assert all("foundDate" in item for item in result)


def test_filter_no_match_returns_empty():
    assert filter_items(FILTER_ITEMS, category="노트북") == []

def test_filter_by_full_category():
    result = filter_items(FILTER_ITEMS, category="지갑 > 여성용 지갑")
    assert [item["name"] for item in result] == ["카드지갑"]