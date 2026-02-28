from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Iterable, List

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.telemetry import TelemetryIn


def _utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


def build_timeseries_documents(items: Iterable[TelemetryIn]) -> List[dict]:
    documents = []
    for item in items:
        documents.append(
            {
                "metadata": {"sensor_id": item.sensor_id},
                "timestamp": item.timestamp,
                "temperature": item.temperature,
                "humidity": item.humidity,
                "co2": item.co2,
            }
        )
    return documents


def build_last_hour_avg_pipeline(sensor_id: str) -> List[dict]:
    end_time = _utc_now()
    start_time = end_time - timedelta(minutes=60)
    pipeline = [
        {
            "$match": {
                "metadata.sensor_id": sensor_id,
                "timestamp": {"$gte": start_time, "$lte": end_time},
            }
        },
        {
            "$group": {
                "_id": "$metadata.sensor_id",
                "avg_temperature": {"$avg": "$temperature"},
                "max_temperature": {"$max": "$temperature"},
            }
        },
    ]
    return pipeline


async def insert_telemetry_batch(
    database: AsyncIOMotorDatabase, collection_name: str, items: Iterable[TelemetryIn]
) -> int:
    documents = build_timeseries_documents(items)
    if not documents:
        return 0
    result = await database[collection_name].insert_many(documents)
    return len(result.inserted_ids)


async def get_last_hour_stats(
    database: AsyncIOMotorDatabase, collection_name: str, sensor_id: str
) -> dict:
    pipeline = build_last_hour_avg_pipeline(sensor_id)
    cursor = database[collection_name].aggregate(pipeline)
    results = await cursor.to_list(length=1)
    end_time = _utc_now()
    start_time = end_time - timedelta(minutes=60)
    if not results:
        return {
            "sensor_id": sensor_id,
            "avg_temperature": None,
            "max_temperature": None,
            "from_timestamp": start_time,
            "to_timestamp": end_time,
        }
    data = results[0]
    return {
        "sensor_id": sensor_id,
        "avg_temperature": data.get("avg_temperature"),
        "max_temperature": data.get("max_temperature"),
        "from_timestamp": start_time,
        "to_timestamp": end_time,
    }


async def get_paginated_telemetry(
    database: AsyncIOMotorDatabase,
    collection_name: str,
    page: int,
    size: int,
    sensor_id: str | None = None,
) -> dict:
    skip = (page - 1) * size
    match_filter = {}
    if sensor_id:
        match_filter["metadata.sensor_id"] = sensor_id

    cursor = (
        database[collection_name].find(match_filter).sort("timestamp", -1).skip(skip).limit(size)
    )
    items = await cursor.to_list(length=size)
    total = await database[collection_name].count_documents(match_filter)

    telemetry_items = [
        {
            "sensor_id": doc["metadata"]["sensor_id"],
            "timestamp": doc["timestamp"],
            "temperature": doc["temperature"],
            "humidity": doc["humidity"],
            "co2": doc["co2"],
        }
        for doc in items
    ]

    return {"items": telemetry_items, "total": total, "page": page, "size": size}
