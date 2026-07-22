from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class LoginRequest(BaseModel):
    operator_id: str
    access_key: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    operator_id: str


class Machine(BaseModel):
    id: str
    name: str
    status: Literal["good", "warn", "crit"]
    temperature_c: float
    pressure_psi: float
    x: float
    z: float
    failure_risk_72h_pct: float
    last_maintenance_days_ago: int


class Worker(BaseModel):
    id: str
    name: str
    heart_rate_bpm: int
    fatigue_index: float
    ppe_compliant: bool
    current_task: str
    risk_score_pct: float
    x: float
    z: float


class SensorReading(BaseModel):
    id: str
    kind: Literal["gas", "temperature", "pressure", "humidity"]
    value: float
    unit: str
    threshold: float
    x: float
    z: float


class TopMetrics(BaseModel):
    safety_score: float
    workers_active: int
    machines_running: int
    machines_total: int
    current_risk_pct: float
    ai_confidence_pct: float
    production_pct: float
    emergency_level: int
    compliance_pct: float
    timestamp: datetime


class DetectionEvent(BaseModel):
    id: str
    camera_id: str
    kind: Literal["ppe_violation", "fire", "smoke", "unsafe_posture", "unauthorized_zone"]
    confidence_pct: float
    worker_id: Optional[str] = None
    timestamp: datetime


class SimulationRequest(BaseModel):
    scenario: Literal[
        "gas_leak", "explosion", "worker_collapse", "fire",
        "chemical_spill", "power_failure", "forklift_collision",
    ]
    zone: str
    severity: Literal["low", "medium", "high"] = "medium"


class SimulationResult(BaseModel):
    scenario: str
    zone: str
    severity: str
    estimated_affected_workers: int
    evacuation_time_minutes: float
    estimated_financial_loss_usd: int
    estimated_downtime_hours: float
    root_cause: str
    mitigation_steps: list[str]
    ai_narrative: str


class ReportRequest(BaseModel):
    report_type: Literal[
        "incident", "compliance", "risk", "executive_summary", "maintenance",
    ]
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None


class AgentStatus(BaseModel):
    key: str
    name: str
    confidence_pct: float
    current_task: str
    status: Literal["idle", "thinking", "active"]


class FeedMessage(BaseModel):
    agent: str
    agent_key: str
    message: str
    timestamp: datetime
