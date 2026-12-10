"""Entry point for the JoopGo demo: run with `uvicorn app.main:app`."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.items_router import router as items_router
from app.map_router import router as map_router


app = FastAPI(title = "JoopGo")
app.include_router(map_router)
app.include_router(items_router) 


app.mount("/", StaticFiles(directory="web", html=True), name="web")