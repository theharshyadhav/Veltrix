# Veltrix Backend

FastAPI service powering the Veltrix AI Operating System for Industrial Safety.

## What's real vs. mocked in this scaffold

This is a genuine, runnable FastAPI application — not pseudocode. To make it runnable
without you standing up Postgres/Redis/Neo4j/Qdrant first, persistence defaults to
in-memory stores (`app/data/mock_data.py`) behind the same interfaces a real DB layer
would use, so swapping in SQLAlchemy/Postgres later means changing the repository
functions, not the routers or schemas.

**Real and working out of the box:**
- FastAPI app, routers, Pydantic schemas, WebSocket broadcast manager
- `AIProvider` abstraction that calls the real Groq API (needs your `GROQ_API_KEY`)
- Model fallback chain across `llama-3.3-70b-versatile`, `qwen/qwen3-32b`, `deepseek-r1-distill-llama-70b`
- Mock factory/worker/machine/sensor data generator with realistic drift over time
- Simulation engine (rule-based + LLM-explained) for gas leak / fire / forklift scenarios

**Stubbed, with a clear seam to plug in the real thing:**
- Postgres/SQLAlchemy — `app/core/config.py` has `DATABASE_URL`; swap `mock_data.py` calls for a real `Repository` class
- Redis pub/sub for multi-instance WebSocket fan-out — currently single-process in-memory
- Neo4j knowledge graph — `KnowledgeAI` reasons over a flat mock corpus; swap for a Neo4j driver query
- Qdrant vector search — `KnowledgeAI.search()` does keyword matching; swap for an embedding + Qdrant query
- YOLO/OpenCV/MediaPipe — `vision.py` returns scripted mock detections; swap for a real inference loop reading frames

## Folder structure

```
veltrix-backend/
├── app/
│   ├── main.py                 # FastAPI app, CORS, router registration, startup tasks
│   ├── core/
│   │   ├── config.py            # Settings (env vars) via pydantic-settings
│   │   └── security.py          # JWT auth (demo login issues a real signed token)
│   ├── ai/
│   │   ├── provider.py          # AIProvider abstraction + GroqProvider (real API calls)
│   │   └── agents.py            # The 10 agent personas + reasoning/orchestration prompts
│   ├── routers/
│   │   ├── auth.py
│   │   ├── sensors.py           # Machines / gas / pressure / temperature feeds
│   │   ├── vision.py            # PPE / fire / hazard detection (mocked CV)
│   │   ├── simulation.py        # Scenario engine: gas leak, fire, forklift collision, etc.
│   │   ├── reports.py           # Groq-generated incident/compliance/executive reports
│   │   ├── analytics.py         # Aggregated metrics for charts
│   │   └── agents.py            # Agent status + live reasoning feed (WebSocket)
│   ├── models/
│   │   └── schemas.py           # All Pydantic request/response models
│   ├── data/
│   │   └── mock_data.py         # Deterministic-but-live factory data generator
│   └── websockets/
│       └── manager.py           # Connection manager for realtime broadcast
├── requirements.txt
├── .env.example
└── README.md
```

## Install

```bash
cd veltrix-backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

## Environment variables (`.env`)

```
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL_PRIMARY=llama-3.3-70b-versatile
GROQ_MODEL_FALLBACK_1=qwen/qwen3-32b
GROQ_MODEL_FALLBACK_2=deepseek-r1-distill-llama-70b

JWT_SECRET=change_me_to_a_long_random_string
JWT_EXPIRE_MINUTES=480

DATABASE_URL=postgresql+asyncpg://veltrix:veltrix@localhost:5432/veltrix   # not required for the mock scaffold
REDIS_URL=redis://localhost:6379/0                                        # not required for the mock scaffold
NEO4J_URI=bolt://localhost:7687                                           # not required for the mock scaffold
QDRANT_URL=http://localhost:6333                                          # not required for the mock scaffold

CORS_ORIGINS=http://localhost:3000
```

### Getting a Groq API key
1. Create an account at https://console.groq.com
2. Go to **API Keys** → **Create API Key**
3. Paste it into `.env` as `GROQ_API_KEY`
4. Groq's free tier is sufficient for demo/hackathon load — the app falls back
   across three models automatically if one is rate-limited or down (see `app/ai/provider.py`).

## Run

```bash
uvicorn app.main:app --reload --port 8000
```

- API docs (Swagger): http://localhost:8000/docs
- WebSocket feed: `ws://localhost:8000/ws/live`
- Demo login: `POST /auth/login` with `{"operator_id": "commander@veltrix.ai", "access_key": "demo"}`

## Wiring to the frontend

The `veltrix-mission-control.html` artifact in this deliverable is a fully self-contained
frontend demo (mocked in-browser, no backend calls) so it runs instantly with zero setup.
To wire a real Next.js frontend to this backend:
- Point `NEXT_PUBLIC_API_URL` at `http://localhost:8000`
- Open a WebSocket to `/ws/live` for the metrics/agent-feed/timeline streams
- Use React Query for the REST endpoints (`/sensors`, `/vision`, `/simulation`, `/reports`, `/analytics`)

## Future improvements (beyond this scaffold)
- Replace `mock_data.py` with SQLAlchemy models + Alembic migrations against Postgres
- Real YOLOv8 inference service (separate container, GPU-backed) publishing detections to Redis, consumed by `vision.py`
- Neo4j-backed knowledge graph for `KnowledgeAI` (incidents ↔ equipment ↔ procedures ↔ regulations)
- Qdrant collection of embedded safety-manual chunks for `KnowledgeAI.search()`
- Redis pub/sub so `websockets/manager.py` fans out across multiple backend replicas
- Real camera ingestion (RTSP) with OpenCV frame sampling → YOLO → MediaPipe PPE keypoint checks
- Signed webhook from a real sensor gateway (MQTT) instead of the synthetic drift generator
