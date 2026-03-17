from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import spacy

from config import settings
from db.database import engine, Base
from api import analyze, feedback, health


nlp_model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Startup ──────────────────────────────────────────────────────────────
    global nlp_model
    nlp_model = spacy.load("en_core_web_md")
    app.state.nlp = nlp_model

    # Create all PostgreSQL tables if they don't exist yet
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield
    # ── Shutdown (nothing to clean up for MVP) ────────────────────────────────


app = FastAPI(
    title="ScamShield API",
    version="1.0.0",
    description="Backend for the ScamShield Chrome extension.",
    lifespan=lifespan,
)

# ── CORS ─────────────────────────────────────────────────────────────────────
# Allow the Chrome extension to call this API.
# In production: replace ALLOWED_ORIGINS with your exact extension ID.
origins = [settings.ALLOWED_ORIGINS]
if settings.ENVIRONMENT == "development":
    origins += ["http://localhost:3000", "http://localhost:8080", "*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

# ── Routes ───────────────────────────────────────────────────────────────────
app.include_router(analyze.router, tags=["analyze"])
app.include_router(feedback.router, tags=["feedback"])
app.include_router(health.router, tags=["health"])
