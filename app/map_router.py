from fastapi import APIRouter
from fastapi.responses import HTMLResponse
from app.map_view import render_map_html
from app.geocode import get_coords

router = APIRouter()


@router.get("/map", response_class=HTMLResponse) #"http://localhost:8000/map?lat=*&lng=*&name=*" 
def get_map(place: str | None = None):
    if place is None:
        return render_map_html(None, None, None)

    coords = get_coords(place)
    if coords is None:
        return render_map_html(None, None, None)

    lat, lng = coords
    return render_map_html(lat, lng, place)