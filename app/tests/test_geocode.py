from app import geocode


class FakeResponse:
    """The fake object used instead of the response returned by requests.get"""
    def __init__(self, status_code, data=None):
        self.status_code = status_code
        self._data = data

    def json(self):
        return self._data


def test_returns_none_without_api_key(monkeypatch):
    monkeypatch.delenv("KAKAO_REST_API", raising=False)
    assert geocode.get_coords("종로경찰서") is None


def test_returns_none_on_error_status(monkeypatch):
    monkeypatch.setenv("KAKAO_REST_API", "test-key")
    monkeypatch.setattr(geocode.rq, "get", lambda *a, **kw: FakeResponse(400))
    assert geocode.get_coords("종로경찰서") is None


def test_returns_none_when_no_results(monkeypatch):
    monkeypatch.setenv("KAKAO_REST_API", "test-key")
    monkeypatch.setattr(
        geocode.rq, "get", lambda *a, **kw: FakeResponse(200 , {"documents": []})
        )
    assert geocode.get_coords("Knights Who Say Ni!") is None


def test_returns_lat_lng_from_first_result(monkeypatch):
    monkeypatch.setenv("KAKAO_REST_API", "test-key")
    data = {
        "documents":[
        {"x": "126.9768", "y": "37.5714"},
        {"x": "127.0000", "y": "37.0000"}
    ]}
    monkeypatch.setattr(geocode.rq, "get", lambda *a, **kw: FakeResponse(200, data))
    assert geocode.get_coords("place") == (37.5714, 126.9768)
