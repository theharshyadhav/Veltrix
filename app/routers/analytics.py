from fastapi import APIRouter
from app.data import mock_data
import random
from datetime import datetime, timedelta, timezone

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/risk-trend")
def risk_trend(days: int = 14):
    """Synthetic historical risk trend for chart rendering."""
    now = datetime.now(timezone.utc)
    points = []
    base = 30
    for i in range(days, 0, -1):
        base = max(10, min(80, base + random.uniform(-6, 6)))
        points.append({"date": (now - timedelta(days=i)).date().isoformat(), "risk_pct": round(base, 1)})
    return points


@router.get("/incident-breakdown")
def incident_breakdown():
    return [
        {"category": "PPE Violation", "count": random.randint(20, 60)},
        {"category": "Gas Anomaly", "count": random.randint(3, 12)},
        {"category": "Equipment Fault", "count": random.randint(5, 20)},
        {"category": "Near Miss", "count": random.randint(2, 9)},
        {"category": "Permit Issue", "count": random.randint(4, 15)},
    ]


@router.get("/zone-heatmap")
def zone_heatmap():
    machines = mock_data.get_machines()
    return [{"zone": m["name"], "x": m["x"], "z": m["z"], "risk": m["failure_risk_72h_pct"]} for m in machines]
