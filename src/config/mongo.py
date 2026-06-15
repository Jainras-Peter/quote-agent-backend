from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from src.config.settings import get_settings

_client: AsyncIOMotorClient | None = None
_database: AsyncIOMotorDatabase | None = None


async def connect_mongo() -> None:
    """Initialise the Motor client and select the database."""
    global _client, _database
    settings = get_settings()
    _client = AsyncIOMotorClient(settings.MONGO_URI)
    _database = _client[settings.MONGO_DB_NAME]
    # Verify connectivity
    await _client.admin.command("ping")
    print(f"✅ Connected to MongoDB: {settings.MONGO_DB_NAME}")


async def close_mongo() -> None:
    """Close the Motor client."""
    global _client, _database
    if _client:
        _client.close()
        _client = None
        _database = None
        print("🔌 MongoDB connection closed")


def get_database() -> AsyncIOMotorDatabase:
    """Return the active database handle."""
    if _database is None:
        raise RuntimeError("MongoDB is not connected. Call connect_mongo() first.")
    return _database
