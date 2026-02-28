from __future__ import annotations

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.db.database import get_database, telemetry_collection_name
from app.models.telemetry import PaginatedTelemetry, TelemetryStats
from app.services.telemetry_service import get_last_hour_stats, get_paginated_telemetry
from app.services.websocket_manager import manager

router = APIRouter(prefix="/v1", tags=["sensors"])


@router.get("/stats/{sensor_id}", response_model=TelemetryStats)
async def sensor_stats(sensor_id: str) -> TelemetryStats:
    database = get_database()
    collection_name = telemetry_collection_name()
    stats = await get_last_hour_stats(database, collection_name, sensor_id)
    return TelemetryStats(**stats)


@router.get("/telemetry", response_model=PaginatedTelemetry)
async def list_telemetry(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    sensor_id: str | None = Query(None),
) -> PaginatedTelemetry:
    database = get_database()
    collection_name = telemetry_collection_name()
    result = await get_paginated_telemetry(database, collection_name, page, size, sensor_id)
    return PaginatedTelemetry(**result)


@router.websocket("/alerts")
async def alerts(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
