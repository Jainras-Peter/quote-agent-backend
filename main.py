"""
Quote Agent — FastAPI Application Entry Point

Run with: uvicorn main:app --reload --port 8000
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI

from src.config.logging import setup_logging
from src.config.mongo import connect_mongo, close_mongo
from src.api.middleware import register_middleware
from src.api.routes.chat import router as chat_router
from src.api.routes.health import router as health_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup & shutdown lifecycle hooks."""
    setup_logging()
    await connect_mongo()
    yield
    await close_mongo()


app = FastAPI(
    title="Quote AI Agent",
    description="Stateful AI agent for freight quote management",
    version="0.1.0",
    lifespan=lifespan,
)

# Middleware
register_middleware(app)

# Routes
app.include_router(health_router)
app.include_router(chat_router)
