"""FastAPI application entry point for anomaly monitoring system."""

import logging
import mimetypes
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.api import detection, health, stream

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Absolute paths based on this file's location
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = Path(r"D:\05Data\anomaly-monitoring\data").resolve()
FRONTEND_DIR = (BASE_DIR / "frontend").resolve()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Frontend dir: {FRONTEND_DIR}")
    logger.info(f"Data dir: {DATA_DIR}")
    if not DATA_DIR.exists():
        raise RuntimeError(f"Configured data directory does not exist: {DATA_DIR}")
    yield


app = FastAPI(
    title="Tibet Anomaly Monitoring System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(detection.router, prefix="/api", tags=["detection"])
app.include_router(stream.router, prefix="/api", tags=["stream"])

# Serve frontend CSS and JS
app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")


@app.get("/video/{file_path:path}")
async def serve_video(file_path: str):
    """Serve video files from data directory."""
    video_path = (DATA_DIR / file_path).resolve()
    if not str(video_path).startswith(str(DATA_DIR)):
        raise HTTPException(status_code=403, detail="Access denied")
    if not video_path.exists():
        raise HTTPException(status_code=404, detail=f"Video not found: {file_path}")
    media_type = mimetypes.guess_type(str(video_path))[0] or "video/mp4"
    return FileResponse(video_path, media_type=media_type)


@app.get("/")
async def serve_index():
    """Serve frontend index.html."""
    index_path = FRONTEND_DIR / "index.html"
    content = index_path.read_text(encoding="utf-8")
    return HTMLResponse(content=content)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})
