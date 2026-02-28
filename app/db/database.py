from __future__ import annotations

from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings

_client: Optional[AsyncIOMotorClient] = None
_database: Optional[AsyncIOMotorDatabase] = None


def get_client() -> AsyncIOMotorClient:
    if _client is None:
        raise RuntimeError("MongoDB client not initialized")
    return _client


def get_database() -> AsyncIOMotorDatabase:
    if _database is None:
        raise RuntimeError("MongoDB database not initialized")
    return _database


async def connect_to_mongo() -> None:
    global _client, _database
    _client = AsyncIOMotorClient(settings.mongodb_uri)
    _database = _client[settings.mongodb_db]
    await _ensure_timeseries_collection(_database)


async def init_db() -> None:
    await connect_to_mongo()


async def close_mongo_connection() -> None:
    global _client, _database
    if _client is not None:
        _client.close()
    _client = None
    _database = None


async def _ensure_timeseries_collection(database: AsyncIOMotorDatabase) -> None:
    collection_name = settings.telemetry_collection
    existing_collections = await database.list_collection_names()
    if collection_name not in existing_collections:
        await database.create_collection(
            collection_name,
            timeseries={
                "timeField": "timestamp",
                "metaField": "metadata",
                "granularity": "seconds",
            },
        )
    await database[collection_name].create_index("metadata.sensor_id")
    await database[collection_name].create_index("timestamp")


def telemetry_collection_name() -> str:
    return settings.telemetry_collection
