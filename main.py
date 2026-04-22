from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.api import api
from app.gmail_worker import start_background_gmail  # starts Gmail OAuth poller if configured

app = FastAPI(title="Agentic Anti-Phishing Demo (SQLite + Gmail API)", version="2.3.0")

BASE = Path(__file__).resolve().parent
FRONTEND = BASE / "frontend"
STATIC = FRONTEND / "static"

# Serve /static (CSS/JS) from frontend/static
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")

# Start background workers (only runs if gmail_credentials.json is present)
@app.on_event("startup")
def _start_workers():
    start_background_gmail()

# Serve the SPA
@app.get("/", response_class=HTMLResponse)
def root():
    return FileResponse(str(FRONTEND / "index.html"))

# Mount all /api/* routes
app.include_router(api, prefix="/api")
