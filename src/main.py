# main.py
# FastAPI entry point — this is what uvicorn runs.
# Start with:  uvicorn src.main:app --reload --port 8000
#
# FREE bonus: go to http://localhost:8000/docs
# FastAPI auto-generates interactive API documentation.
# You can test every endpoint right from the browser — no Postman needed.

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config import settings

# Import all route modules
from src.routes import extract

app = FastAPI(
    title="AnchorLex API",
    description="Legal deadline extraction from court orders.",
    version="1.0.0",
)

# ── CORS ──────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ────────────────────────────────────────────────────────────
app.include_router(extract.router, prefix="/extract", tags=["Extract"])


# ── Health check ──────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health():
    """Azure App Service pings this to know the app is alive."""
    return {"status": "ok", "version": "1.0.0"}
