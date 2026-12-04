from app.map_view import render_map_html


def test_map_with_coords_shows_marker():
    html = render_map_html(37.5714, 126.9768, "Jongno")
    assert "L.marker" in html


def test_map_without_coords_has_no_marker():
    html = render_map_html(None, None, None)
    assert "L.marker" not in html
    assert "37.566824" in html #seoul city hall
