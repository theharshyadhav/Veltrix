from fastapi import APIRouter
from app.data import mock_data
from app.models.schemas import Machine, Worker, SensorReading, TopMetrics

router = APIRouter(prefix="/sensors", tags=["sensors"])


@router.get("/machines", response_model=list[Machine])
def machines():
    return mock_data.get_machines()


@router.get("/workers", response_model=list[Worker])
def workers():
    return mock_data.get_workers()


@router.get("/readings", response_model=list[SensorReading])
def readings():
    return mock_data.get_sensors()


@router.get("/metrics", response_model=TopMetrics)
def metrics():
    return mock_data.get_top_metrics()
