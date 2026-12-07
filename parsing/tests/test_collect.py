import json
from datetime import date
from pathlib import Path

import pytest

import collect

FIXTURES = Path(__file__).parent / "fixtures"
TODAY = date(2026, 12, 7)


class FakeAPI:
    """Stands in for the police API: no network calls."""

    def __init__(self, monkeypatch, regions):
        self.regions = regions  # {code: [(id, foundDate)]}, or an error XML file name
        self.calls = []
        monkeypatch.setattr(collect, "load_env", lambda: None)
        monkeypatch.setattr(collect, "fetch_items", self.fetch_items)
        monkeypatch.setattr(collect, "REGIONS", {"LCA000": "서울", "LCT000": "부산"})

    def fetch_items(self, start, end, page, rows, region):
        self.calls.append((region, start, end, page))
        answer = self.regions.get(region, [])
        if isinstance(answer, str):
            return (FIXTURES / answer).read_bytes()
        hits = [(i, d) for i, d in answer if start <= d.replace("-", "") <= end]
        body = "".join(f"<item><atcId>{i}</atcId><fdPrdtNm>지갑</fdPrdtNm><fdYmd>{d}</fdYmd></item>"
                       for i, d in hits[(page - 1) * rows:page * rows])
        return f"<response><body><items>{body}</items><totalCount>{len(hits)}</totalCount></body></response>"


def ids(out, d):
    path = out / d[:7] / f"{d}.json"
    return [i["id"] for i in json.loads(path.read_text(encoding="utf-8"))] if path.exists() else None


def load(out, name):
    return json.loads((out / name).read_text(encoding="utf-8"))


def test_fetches_every_page_of_the_last_30_days(monkeypatch, tmp_path):
    monkeypatch.setattr(collect, "ROWS", 2)
    api = FakeAPI(monkeypatch, {"LCA000": [(f"A{n}", "2026-12-05") for n in range(5)]})
    collect.collect(str(tmp_path), today=TODAY)

    assert [c for c in api.calls if c[0] == "LCA000"] == [("LCA000", "20261108", "20261207", p) for p in (1, 2, 3)]
    assert ids(tmp_path, "2026-12-05") == ["A0", "A1", "A2", "A3", "A4"]
    item = load(tmp_path, "2026-12/2026-12-05.json")[0]
    assert list(item) == ["id", "sn", "name", "title", "category", "color", "foundDate", "storedAt", "photo",
                          "region", "foundPlace", "tel", "lat", "lng"]
    assert item["region"] == "LCA000" and item["foundDate"] == "2026-12-05"
    assert (item["foundPlace"], item["tel"], item["lat"], item["lng"]) == ("", "", None, None)
    assert load(tmp_path, "index.json")["dates"] == ["2026-12-05"]
    assert load(tmp_path, "regions.json") == {"LCA000": "서울", "LCT000": "부산"}


def test_returned_items_disappear_on_the_next_run(monkeypatch, tmp_path):
    seoul = [("A1", "2026-12-05"), ("A2", "2026-12-05"), ("A3", "2026-12-04")]
    FakeAPI(monkeypatch, {"LCA000": seoul})
    collect.collect(str(tmp_path), today=TODAY)
    del seoul[1:]
    collect.collect(str(tmp_path), today=TODAY)

    assert ids(tmp_path, "2026-12-05") == ["A1"]
    assert ids(tmp_path, "2026-12-04") is None
    assert load(tmp_path, "index.json")["dates"] == ["2026-12-05"]


def test_a_failed_region_keeps_its_data(monkeypatch, tmp_path):
    regions = {"LCA000": [("A1", "2026-12-05")], "LCT000": [("B1", "2026-12-05")]}
    FakeAPI(monkeypatch, regions)
    collect.collect(str(tmp_path), today=TODAY)
    regions["LCA000"], regions["LCT000"] = "result_error.xml", []
    collect.collect(str(tmp_path), today=TODAY)

    assert ids(tmp_path, "2026-12-05") == ["A1"]


def test_every_region_failing_is_an_error(monkeypatch, tmp_path):
    FakeAPI(monkeypatch, {"LCA000": "auth_error.xml", "LCT000": "auth_error.xml"})
    with pytest.raises(RuntimeError, match="모든 지역"):
        collect.collect(str(tmp_path), today=TODAY)


def test_days_older_than_30_days_are_deleted(monkeypatch, tmp_path):
    regions = {"LCA000": [("A1", "2026-11-08"), ("A2", "2026-12-07")]}
    FakeAPI(monkeypatch, regions)
    collect.collect(str(tmp_path), today=TODAY)
    regions["LCA000"] = "result_error.xml"  # even kept items leave once they are too old
    collect.collect(str(tmp_path), today=date(2026, 12, 8))

    assert ids(tmp_path, "2026-11-08") is None
    assert not (tmp_path / "2026-11").exists()
    assert load(tmp_path, "index.json")["dates"] == ["2026-12-07"]
