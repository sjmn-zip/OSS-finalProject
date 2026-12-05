"""Entry point for the JupGo demo: run with `uvicorn app.main:app`."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.map_router import router as map_router


app = FastAPI(title = "JupGO")
app.include_router(map_router)
# app.include_router(items_router)  # item_router 추가되면 추가


app.mount("/", StaticFiles(directory="web", html=True), name="web")