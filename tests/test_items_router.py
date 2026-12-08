import json

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import items_router

DAY_1 = [
    {"id": "A1", "name": "검정색 반지갑", "title": "강남역에서 반지갑 습득",
     "category": "지갑 > 남성용 지갑", "foundDate": "2026-12-04"},
    {"id": "A2", "name": "아이폰 15", "title": "버스에서 휴대폰 습득",
     "category": "휴대폰 > 스마트폰", "foundDate": "2026-12-04"},
]
DAY_2 = [
    {"id": "B1", "name": "카드지갑", "title": "지하철에서 카드지갑 습득",
     "category": "지갑 > 여성용 지갑", "foundDate": "2026-12-03"},
]


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


@pytest.fixture
def client(tmp_path, monkeypatch):
    write_json(tmp_path / "index.json",
               {"updatedAt": "2026-12-04T09:00:00+09:00",
                "dates": ["2026-12-04", "2026-12-03"]})
    write_json(tmp_path / "2026-12" / "2026-12-04.json", DAY_1)
    write_json(tmp_path / "2026-12" / "2026-12-03.json", DAY_2)
    monkeypatch.setattr(items_router, "DATA_DIR", tmp_path)

    app = FastAPI()
    app.include_router(items_router.router)
    return TestClient(app)


def ids(response):
    return [item["id"] for item in response.json()]


def test_returns_all_items_newest_first(client):
    response = client.get("/api/items")
    assert response.status_code == 200
    assert ids(response) == ["A1", "A2", "B1"]


def test_filter_by_category(client):
    response = client.get("/api/items", params={"category": "지갑"})
    assert ids(response) == ["A1", "B1"]


def test_filter_by_start_date(client):
    response = client.get("/api/items", params={"start": "2026-12-04"})
    assert ids(response) == ["A1", "A2"]


def test_keyword_search(client):
    response = client.get("/api/items", params={"q": "카드"})
    assert ids(response) == ["B1"]


def test_combined_conditions(client):
    params = {"category": "지갑", "start": "2026-12-04"}
    response = client.get("/api/items", params=params)
    assert ids(response) == ["A1"]


def test_end_is_ignored(client):
    params = {"start": "2026-12-03", "end": "2026-12-03"}
    response = client.get("/api/items", params=params)
    assert ids(response) == ["A1", "A2", "B1"]


def test_missing_data_returns_empty_list(tmp_path, monkeypatch):
    monkeypatch.setattr(items_router, "DATA_DIR", tmp_path / "none")
    app = FastAPI()
    app.include_router(items_router.router)
    response = TestClient(app).get("/api/items")
    assert response.status_code == 200
    assert response.json() == []