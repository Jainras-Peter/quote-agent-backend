"""FastAPI dependency injection helpers."""

from src.config.settings import get_settings, Settings


def get_current_settings() -> Settings:
    """Dependency to inject settings into routes."""
    return get_settings()
