from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.db.database import get_database, telemetry_collection_name
from app.models.telemetry import TelemetryBatchIn, TelemetryInsertResult
from app.services.telemetry_service import insert_telemetry_batch
from app.services.websocket_manager import manager

router = APIRouter(prefix="/v1/telemetry", tags=["telemetry"])


@router.post("", response_model=TelemetryInsertResult, status_code=status.HTTP_201_CREATED)
async def ingest_telemetry(payload: TelemetryBatchIn) -> TelemetryInsertResult:
    database = get_database()
    collection_name = telemetry_collection_name()
    inserted_count = await insert_telemetry_batch(database, collection_name, payload.items)

    if inserted_count == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Empty payload")

    for item in payload.items:
        if item.temperature >= settings.alert_temperature_threshold:
            await manager.broadcast(
                {
                    "type": "temperature_alert",
                    "sensor_id": item.sensor_id,
                    "temperature": item.temperature,
                    "timestamp": item.timestamp.isoformat(),
                }
            )

    return TelemetryInsertResult(inserted_count=inserted_count)
