from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import auth, sensors, vision, simulation, reports, analytics, agents

app = FastAPI(
    title="Veltrix API",
    description="AI Operating System for Zero-Harm Industrial Operations",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(sensors.router)
app.include_router(vision.router)
app.include_router(simulation.router)
app.include_router(reports.router)
app.include_router(analytics.router)
app.include_router(agents.router)


@app.get("/")
def health():
    return {"status": "online", "service": "veltrix-api"}
