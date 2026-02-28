from __future__ import annotations

import asyncio
import os
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import List

import httpx


def _load_dotenv(dotenv_path: str = ".env") -> None:
    path = Path(dotenv_path)
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()

API_URL = os.getenv("SIMULATOR_API_URL", "http://localhost:8000/v1/telemetry")
SENSORS = int(os.getenv("SIMULATOR_SENSORS", "250"))
BATCH_SIZE = int(os.getenv("SIMULATOR_BATCH_SIZE", "50"))
INTERVAL_SEC = float(os.getenv("SIMULATOR_INTERVAL_SEC", "1.0"))


def build_payload() -> dict:
    now = datetime.now(tz=timezone.utc).isoformat()
    items: List[dict] = []
    for _ in range(BATCH_SIZE):
        sensor_id = f"sensor-{random.randint(1, SENSORS):04d}"
        items.append(
            {
                "sensor_id": sensor_id,
                "timestamp": now,
                "temperature": round(random.uniform(18, 55), 2),
                "humidity": round(random.uniform(30, 90), 2),
                "co2": round(random.uniform(350, 1800), 2),
            }
        )
    return {"items": items}


async def run() -> None:
    async with httpx.AsyncClient(timeout=10.0) as client:
        while True:
            payload = build_payload()
            await client.post(API_URL, json=payload)
            await asyncio.sleep(INTERVAL_SEC)


if __name__ == "__main__":
    asyncio.run(run())
