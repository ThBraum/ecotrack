<div align="center">

# 🌍 EcoTrack

**Real-Time IoT Sensor Monitoring System**

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-green)](https://fastapi.tiangolo.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Time--Series-success)](https://www.mongodb.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-blue)](https://www.docker.com/)

*A scalable, production-ready platform for monitoring thousands of IoT environmental sensors with real-time analytics and WebSocket-based alerting.*

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Docker Deployment (Recommended)](#docker-deployment-recommended)
  - [Local Development](#local-development)
- [API Documentation](#-api-documentation)
- [Data Simulator](#-data-simulator)
- [Real-Time Alerts](#-real-time-alerts)
- [Configuration](#-configuration)
- [Development](#-development)
- [Production Considerations](#-production-considerations)
- [Troubleshooting](#-troubleshooting)
- [License](#-license)

---

## 🎯 Overview

**EcoTrack** is a comprehensive IoT monitoring solution designed to ingest, store, and analyze telemetry data from thousands of environmental sensors in real-time. Built with modern Python async frameworks and MongoDB Time-Series collections, it provides:

- **High-throughput data ingestion**: Batch insert support for processing up to 50 sensor readings per request
- **Time-series optimization**: Leverages MongoDB's native time-series collections for efficient storage and querying
- **Real-time alerting**: WebSocket-based push notifications when temperature thresholds are exceeded
- **Scalable architecture**: Async I/O throughout the stack (FastAPI + Motor + httpx)
- **Production-ready**: Docker Compose orchestration with separate networks for security

### Use Cases

- **Environmental Monitoring**: Track temperature, humidity, and CO2 levels across multiple locations
- **Data Center Management**: Monitor server room conditions with real-time alerts
- **Smart Building Systems**: Aggregate HVAC sensor data for energy optimization
- **Industrial IoT**: Collect and analyze manufacturing floor environmental metrics

---

## ✨ Key Features

### 🚀 High-Performance Data Ingestion
- **Batch API Endpoint**: Process up to 50 telemetry readings in a single request
- **Async Processing**: Non-blocking I/O with asyncio and Motor (MongoDB async driver)
- **Time-Series Storage**: Optimized MongoDB collections with automatic bucketing and compression

### 📊 Advanced Analytics
- **Aggregation Pipeline**: Pre-computed statistics (average, max) over rolling time windows (last 60 minutes)
- **Paginated Queries**: Retrieve telemetry data with cursor-based pagination (up to 100 items per page)
- **Sensor-Specific Search**: Filter telemetry by `sensor_id` for targeted analysis

### 🔔 Real-Time Alerting
- **WebSocket Streaming**: Instant push notifications to connected clients
- **Threshold-Based Triggers**: Configurable temperature alerts (default: 40°C)
- **Web Dashboard**: Static HTML page with live alert feed (`http://localhost:8000`)

### 🛡️ Production-Grade Infrastructure
- **Container Orchestration**: Docker Compose with health checks and automatic restarts
- **Network Isolation**: Separate `app_net` and `db_net` for enhanced security
- **Persistent Storage**: Named Docker volumes for MongoDB data persistence
- **Error Handling**: Custom middleware for MongoDB connection failures (503 responses)

---

## 🏗️ Architecture

### System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         EcoTrack System                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐                      ┌──────────────────────┐  │
│  │  Simulator  │                      │   Web Dashboard      │  │
│  │  (httpx)    │                      │   (static/index.html)│  │
│  └──────┬──────┘                      └──────────┬───────────┘  │
│         │ POST /v1/telemetry                     │ WebSocket    │
│         │ (batch: 50 readings)                   │ /v1/alerts   │
│         ▼                                         ▼              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              FastAPI Application                         │   │
│  │  ┌──────────────────────────────────────────────────┐   │   │
│  │  │  API Layer (app/api/v1/)                         │   │   │
│  │  │  • POST /v1/telemetry  (batch insert)            │   │   │
│  │  │  • GET  /v1/stats/{sensor_id} (aggregations)     │   │   │
│  │  │  • GET  /v1/telemetry (paginated list + search)  │   │   │
│  │  │  • WebSocket /v1/alerts (real-time stream)       │   │   │
│  │  └─────────────────┬────────────────────────────────┘   │   │
│  │                    │                                      │   │
│  │  ┌─────────────────▼────────────────────────────────┐   │   │
│  │  │  Service Layer (app/services/)                   │   │   │
│  │  │  • telemetry_service: CRUD + aggregations        │   │   │
│  │  │  • websocket_manager: connection pool + broadcast│   │   │
│  │  └─────────────────┬────────────────────────────────┘   │   │
│  │                    │                                      │   │
│  │  ┌─────────────────▼────────────────────────────────┐   │   │
│  │  │  Data Layer (app/db/)                            │   │   │
│  │  │  • Motor (AsyncIOMotorClient)                    │   │   │
│  │  │  • Time-Series Collection Management             │   │   │
│  │  └─────────────────┬────────────────────────────────┘   │   │
│  └────────────────────┼──────────────────────────────────┘   │
│                       │                                        │
│         ┌─────────────▼──────────────┐                        │
│         │   MongoDB Time-Series DB   │                        │
│         │  • Collection: telemetry   │                        │
│         │  • timeField: timestamp    │                        │
│         │  • metaField: metadata     │                        │
│         │  • granularity: seconds    │                        │
│         │  • Indexes: sensor_id, ts  │                        │
│         └────────────────────────────┘                        │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Ingestion**: Simulator generates random telemetry → POST to `/v1/telemetry` (batch of 50)
2. **Processing**: FastAPI validates via Pydantic → Service layer transforms to time-series format
3. **Storage**: Motor inserts documents with metadata field (`sensor_id`) into MongoDB time-series collection
4. **Retrieval**: Clients query `/v1/stats/{sensor_id}` for aggregations or `/v1/telemetry` for raw data
5. **Alerting**: When temperature > threshold, WebSocket manager broadcasts to all connected clients

### MongoDB Time-Series Schema

```javascript
{
  timestamp: ISODate("2026-02-28T10:30:00Z"),  // timeField
  metadata: {
    sensor_id: "sensor-0001"                    // metaField (indexed)
  },
  temperature: 34.5,
  humidity: 65.2,
  co2: 420.1
}
```

**Why Time-Series?**
- **Compression**: 90% storage reduction vs standard collections
- **Query Optimization**: Automatic bucketing for time-range queries
- **Automatic TTL**: Easy expiration policies for old data (optional)

---

## 🛠️ Tech Stack

### Backend
- **[FastAPI 0.115.0](https://fastapi.tiangolo.com/)**: Async web framework with OpenAPI docs
- **[Motor 3.6.0](https://motor.readthedocs.io/)**: Async MongoDB driver for asyncio
- **[Pydantic v2](https://docs.pydantic.dev/)**: Data validation with `BaseModel` and `BaseSettings`
- **[Uvicorn](https://www.uvicorn.org/)**: ASGI server with uvloop for high performance

### Database
- **[MongoDB 7.x](https://www.mongodb.com/)**: NoSQL database with native time-series support
- **Time-Series Collections**: Optimized for sensor data with `timeField`, `metaField`, and `granularity`

### Infrastructure
- **[Docker](https://www.docker.com/)**: Multi-stage builds with python:3.12-slim
- **[Docker Compose](https://docs.docker.com/compose/)**: Orchestration with networks, volumes, and health checks
- **[Poetry](https://python-poetry.org/)**: Dependency management and virtual environment isolation

### Testing & Development
- **[httpx](https://www.python-httpx.org/)**: Async HTTP client for simulator
- **[Validators](https://validators.readthedocs.io/)**: Data validation (slugs, URLs, etc.)

---

## 📁 Project Structure

```
EcoTrack/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI app + lifespan + middleware
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py              # Pydantic settings (env vars)
│   ├── db/
│   │   ├── __init__.py
│   │   └── database.py            # Motor client + time-series init
│   ├── models/
│   │   ├── __init__.py
│   │   └── telemetry.py           # Pydantic models (In/Out/Stats)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── telemetry_service.py   # CRUD + aggregations + pagination
│   │   └── websocket_manager.py   # Connection pool + broadcast
│   └── api/
│       └── v1/
│           ├── __init__.py
│           ├── telemetry.py       # POST /v1/telemetry
│           └── sensors.py         # GET /v1/stats, /v1/telemetry, WebSocket
├── scripts/
│   └── simulator.py               # Async data generator (httpx)
├── static/
│   └── index.html                 # WebSocket client dashboard
├── Dockerfile                     # Multi-stage build
├── docker-compose.yml             # Orchestration (api + mongodb)
├── pyproject.toml                 # Poetry dependencies
├── .env.example                   # Environment template
├── .env                           # Local environment (git-ignored)
├── .gitignore                     # Git exclusions
├── .dockerignore                  # Docker build exclusions
└── README.md                      # This file
```

### Key Files Explained

- **`app/main.py`**: Application entry point with lifespan context manager for DB initialization, MongoDB error middleware (503 responses), and conditional static file mounting
- **`app/db/database.py`**: Creates time-series collection with indexes on `metadata.sensor_id` and `timestamp`
- **`app/services/telemetry_service.py`**: Business logic for batch inserts, aggregations ($match + $group), and paginated queries
- **`static/index.html`**: Minimal WebSocket client that connects to `/v1/alerts` and displays temperature alerts in real-time

---

## 🚀 Getting Started

### Prerequisites

- **Docker**: 20.x or higher (for containerized deployment)
- **Python**: 3.11 - 3.12 (for local development)
- **Poetry**: 1.8+ (for dependency management)

### Docker Deployment (Recommended)

The fastest way to run EcoTrack is with Docker Compose:

```bash
# Clone the repository
git clone https://github.com/ThBraum/EcoTrack.git
cd EcoTrack

# Copy environment template
cp .env.example .env

# Start services (API + MongoDB)
docker compose up --build

# In a new terminal, run the simulator
docker exec -it ecotrack-api poetry run python scripts/simulator.py
```

**What happens:**
1. MongoDB container starts with persistent volume `mongo_data`
2. FastAPI container builds from `Dockerfile`, installs dependencies via Poetry
3. API initializes time-series collection with indexes on startup
4. Simulator sends batches of 50 sensor readings every 1 second
5. Web dashboard available at `http://localhost:8000`

### Local Development

For active development without Docker:

```bash
# Install dependencies
poetry install

# Copy environment file
cp .env.example .env

# Edit .env to point to local MongoDB
# MONGODB_URI=mongodb://localhost:27017

# Start MongoDB (requires local installation)
mongod --dbpath /path/to/data

# Run FastAPI server
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# In another terminal, run simulator
poetry run python scripts/simulator.py
```

**Development Features:**
- `--reload`: Auto-restart on code changes
- OpenAPI docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## 📚 API Documentation

### Base URL
```
http://localhost:8000
```

### Endpoints

#### 1. **POST /v1/telemetry** - Batch Telemetry Ingestion

**Description**: Insert multiple sensor readings in a single request (up to 50).

**Request Body**:
```json
{
  "items": [
    {
      "sensor_id": "sensor-0001",
      "timestamp": "2026-02-28T10:30:00Z",
      "temperature": 34.5,
      "humidity": 65.2,
      "co2": 420.1
    }
  ]
}
```

**Validation Rules**:
- `sensor_id`: Slug format (lowercase, hyphens allowed)
- `timestamp`: ISO 8601 datetime
- `temperature`: Float (°C)
- `humidity`: 0-100 (%)
- `co2`: Positive float (ppm)

**Response**:
```json
{
  "inserted_count": 50
}
```

**Example**:
```bash
curl -X POST http://localhost:8000/v1/telemetry \
  -H "Content-Type: application/json" \
  -d '{
    "items": [
      {
        "sensor_id": "sensor-0001",
        "timestamp": "2026-02-28T10:30:00Z",
        "temperature": 22.5,
        "humidity": 55.0,
        "co2": 400.0
      }
    ]
  }'
```

---

#### 2. **GET /v1/stats/{sensor_id}** - Sensor Statistics

**Description**: Get aggregated statistics for the last 60 minutes.

**Path Parameters**:
- `sensor_id` (required): Sensor identifier (e.g., `sensor-0001`)

**Response**:
```json
{
  "sensor_id": "sensor-0001",
  "avg_temperature": 34.25,
  "max_temperature": 42.1,
  "from_timestamp": "2026-02-28T09:30:00Z",
  "to_timestamp": "2026-02-28T10:30:00Z"
}
```

**Example**:
```bash
curl http://localhost:8000/v1/stats/sensor-0001
```

---

#### 3. **GET /v1/telemetry** - Paginated Telemetry List

**Description**: Retrieve telemetry data with pagination and optional sensor filtering.

**Query Parameters**:
- `page` (default: 1): Page number (minimum: 1)
- `size` (default: 20): Items per page (1-100)
- `sensor_id` (optional): Filter by specific sensor

**Response**:
```json
{
  "items": [
    {
      "sensor_id": "sensor-0001",
      "timestamp": "2026-02-28T10:30:00Z",
      "temperature": 34.5,
      "humidity": 65.2,
      "co2": 420.1
    }
  ],
  "total": 1000,
  "page": 1,
  "size": 20
}
```

**Examples**:
```bash
# First page (20 items)
curl http://localhost:8000/v1/telemetry

# Page 2 with 10 items
curl "http://localhost:8000/v1/telemetry?page=2&size=10"

# Filter by sensor
curl "http://localhost:8000/v1/telemetry?sensor_id=sensor-0001"

# Combined
curl "http://localhost:8000/v1/telemetry?page=1&size=5&sensor_id=sensor-0001"
```

---

#### 4. **WebSocket /v1/alerts** - Real-Time Temperature Alerts

**Description**: Stream temperature alerts when threshold is exceeded.

**Connection**:
```javascript
const ws = new WebSocket("ws://localhost:8000/v1/alerts");

ws.onmessage = (event) => {
  console.log("Alert:", event.data);
  // Example: "🚨 ALERT: sensor-0003 reached 42.5°C!"
};
```

**Trigger Condition**:
- Temperature > `ALERT_TEMPERATURE_THRESHOLD` (default: 40°C)

**Dashboard**:
Open `http://localhost:8000` to see live alerts in a web interface.

---

## 🎲 Data Simulator

The included simulator generates realistic telemetry data for testing and development.

### Configuration (`.env`)
```env
SIMULATOR_API_URL=http://localhost:8000/v1/telemetry
SIMULATOR_SENSORS=250          # Number of unique sensors
SIMULATOR_BATCH_SIZE=50        # Readings per POST request
SIMULATOR_INTERVAL_SEC=1.0     # Delay between batches
```

### Data Generation Logic
- **Sensor IDs**: `sensor-0001` to `sensor-0250` (zero-padded)
- **Temperature**: 15-45°C (uniform random)
- **Humidity**: 30-80% (uniform random)
- **CO2**: 350-600 ppm (uniform random)
- **Timestamp**: Current UTC time

### Running the Simulator

**Docker**:
```bash
docker exec -it ecotrack-api poetry run python scripts/simulator.py
```

**Local**:
```bash
poetry run python scripts/simulator.py
```

**Output**:
```
Sending batch 1 with 50 readings...
✅ Sent batch 1: 50 readings inserted
Sending batch 2 with 50 readings...
✅ Sent batch 2: 50 readings inserted
...
```

**Stop**: Press `Ctrl+C`

---

## 🔔 Real-Time Alerts

EcoTrack includes a built-in WebSocket dashboard for monitoring temperature alerts.

### Access the Dashboard
1. Ensure the API is running: `docker compose up`
2. Open browser: `http://localhost:8000`
3. WebSocket connects automatically to `/v1/alerts`

### Dashboard Features
- **Connection Status**: Shows "WebSocket conectado" when active
- **Live Alert Feed**: New alerts appear at the top of the list
- **Auto-Reconnect**: Handles connection drops gracefully

### Alert Format
```
🚨 ALERT: sensor-0142 reached 42.3°C!
```

### Customizing Threshold
Edit `.env`:
```env
ALERT_TEMPERATURE_THRESHOLD=35.0  # Lower threshold for more alerts
```

---

## ⚙️ Configuration

### Environment Variables

All configuration is managed via `.env` file (see `.env.example` for template).

| Variable | Default | Description |
|----------|---------|-------------|
| `MONGODB_URI` | `mongodb://mongodb:27017` | MongoDB connection string |
| `MONGODB_DB` | `ecotrack` | Database name |
| `ALERT_TEMPERATURE_THRESHOLD` | `40.0` | Temperature alert threshold (°C) |
| `API_HOST` | `0.0.0.0` | FastAPI bind address |
| `API_PORT` | `8000` | FastAPI port |
| `SIMULATOR_API_URL` | `http://localhost:8000/v1/telemetry` | Simulator target endpoint |
| `SIMULATOR_SENSORS` | `250` | Number of simulated sensors |
| `SIMULATOR_BATCH_SIZE` | `50` | Readings per batch |
| `SIMULATOR_INTERVAL_SEC` | `1.0` | Delay between batches (seconds) |

### Docker Compose Overrides

You can override defaults without editing `docker-compose.yml`:

```bash
MONGODB_DB=production_ecotrack docker compose up
```

---

## 🔧 Development

### Code Style
- **Formatter**: Ruff (configured in `pyproject.toml`)
- **Linter**: Ruff with FastAPI best practices
- **Type Hints**: Python 3.11+ syntax (`str | None` instead of `Optional[str]`)

### Running Tests
```bash
poetry run pytest
```

### Adding Dependencies
```bash
poetry add package-name
poetry lock
```

### Database Inspection

**MongoDB Shell (Docker)**:
```bash
docker exec -it ecotrack-mongodb mongosh

use ecotrack
db.telemetry.countDocuments()
db.telemetry.find().limit(5)
db.telemetry.aggregate([
  { $group: { _id: "$metadata.sensor_id", count: { $sum: 1 } } }
])
```

---

## 🚀 Production Considerations

### Performance Optimizations
1. **Connection Pooling**: Motor uses connection pools by default (50 connections)
2. **Indexes**: Ensure `metadata.sensor_id` and `timestamp` indexes exist (auto-created)
3. **Horizontal Scaling**: Run multiple FastAPI instances behind a load balancer (Nginx/Traefik)
4. **MongoDB Replica Set**: Use 3-node replica set for high availability

### Security
- **Environment Secrets**: Use Docker secrets or AWS Secrets Manager for `MONGODB_URI`
- **Authentication**: Add MongoDB user authentication (`mongodb://user:pass@host`)
- **HTTPS**: Terminate SSL at load balancer or use Uvicorn with `--ssl-keyfile`
- **CORS**: Configure allowed origins in `app/main.py` if needed

### Monitoring
- **Health Check Endpoint**: Add `/health` route that checks MongoDB connectivity
- **Metrics**: Integrate Prometheus + Grafana for visualization
- **Logging**: Replace print statements with `structlog` or `loguru`

### Data Retention
Configure MongoDB TTL index for automatic data expiration:
```javascript
db.telemetry.createIndex(
  { "timestamp": 1 },
  { expireAfterSeconds: 2592000 }  // 30 days
)
```

---

## 🐛 Troubleshooting

### Issue: "Directory 'static' does not exist"
**Cause**: Docker build missing static files  
**Solution**: Ensure `COPY static ./static` is in `Dockerfile`

### Issue: "Connection refused" (MongoDB)
**Cause**: MongoDB container not ready  
**Solution**: Add `depends_on` in `docker-compose.yml` or implement health checks

### Issue: "Python 3.14.2 not allowed"
**Cause**: Poetry constraint `python = ">=3.11,<3.13"`  
**Solution**: Install Python 3.12 via `brew install python@3.12` and `poetry env use python3.12`

### Issue: Simulator not loading `.env`
**Cause**: Missing dotenv loading  
**Solution**: Ensure `_load_dotenv()` function is called in `simulator.py`

### Issue: WebSocket connection fails
**Cause**: API not serving static files  
**Solution**: Check logs for "Static directory not found" warnings, verify `static/` exists

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built with care using FastAPI, MongoDB, and Docker**

[Report Bug](https://github.com/ThBraum/EcoTrack/issues) · [Request Feature](https://github.com/ThBraum/EcoTrack/issues)

</div>

**Developed by [Matheus Braum](https://github.com/thbraum)**
