from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pymongo.errors import AutoReconnect, ServerSelectionTimeoutError

from app.api.v1 import sensors, telemetry
from app.core.config import settings
from app.db.database import close_mongo_connection, init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()
    yield
    await close_mongo_connection()


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

app.include_router(telemetry.router)
app.include_router(sensors.router)

static_dir = Path("static")
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.middleware("http")
async def mongodb_error_middleware(request: Request, call_next):
    try:
        return await call_next(request)
    except (AutoReconnect, ServerSelectionTimeoutError):
        return JSONResponse(status_code=503, content={"detail": "MongoDB indisponível"})
