"""
In-memory factory state with realistic drift over time. Stands in for the
Postgres-backed repository layer in a full deployment — same shape of data,
swappable behind these same function names.
"""
import random
import time
from datetime import datetime, timezone

_MACHINE_SEED = [
    {"id": "m1", "name": "Press-01", "status": "good", "temperature_c": 62.0, "pressure_psi": 118.0, "x": -14, "z": -6},
    {"id": "m2", "name": "CNC-02", "status": "good", "temperature_c": 58.0, "pressure_psi": 96.0, "x": -8, "z": 4},
    {"id": "m3", "name": "Press-04", "status": "warn", "temperature_c": 81.0, "pressure_psi": 142.0, "x": 0, "z": -8},
    {"id": "m4", "name": "Welder-03", "status": "good", "temperature_c": 71.0, "pressure_psi": 88.0, "x": 6, "z": 5},
    {"id": "m5", "name": "Compressor-A", "status": "crit", "temperature_c": 97.0, "pressure_psi": 168.0, "x": 13, "z": -4},
    {"id": "m6", "name": "Conveyor-06", "status": "good", "temperature_c": 44.0, "pressure_psi": 60.0, "x": 15, "z": 8},
]

_WORKER_NAMES = [f"WK-{110+i}" for i in range(12)]
_TASKS = ["Assembly QC", "Material handling", "Machine tending", "Inspection round", "Forklift operation", "Line setup"]

_state = {
    "machines": {m["id"]: dict(m) for m in _MACHINE_SEED},
    "workers": {
        name: {
            "id": name, "name": name,
            "heart_rate_bpm": random.randint(68, 95),
            "fatigue_index": round(random.uniform(0.1, 0.8), 2),
            "ppe_compliant": random.random() > 0.08,
            "current_task": random.choice(_TASKS),
            "x": random.uniform(-25, 25), "z": random.uniform(-15, 15),
        } for name in _WORKER_NAMES
    },
    "started_at": time.time(),
}

_RISK_WEIGHT = {"good": 4, "warn": 22, "crit": 61}


def _drift(value: float, amount: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value + random.uniform(-amount, amount)))


def get_machines() -> list[dict]:
    out = []
    for m in _state["machines"].values():
        m["temperature_c"] = round(_drift(m["temperature_c"], 1.5, 30, 120), 1)
        m["pressure_psi"] = round(_drift(m["pressure_psi"], 3, 40, 200), 1)
        risk = _RISK_WEIGHT[m["status"]] + random.uniform(-3, 3)
        out.append({
            **m,
            "failure_risk_72h_pct": round(max(0, min(100, risk)), 1),
            "last_maintenance_days_ago": 14,
        })
    return out


def get_workers() -> list[dict]:
    out = []
    for w in _state["workers"].values():
        w["heart_rate_bpm"] = int(_drift(w["heart_rate_bpm"], 4, 55, 165))
        w["fatigue_index"] = round(_drift(w["fatigue_index"], 0.03, 0.0, 1.0), 2)
        risk = w["fatigue_index"] * 60 + (0 if w["ppe_compliant"] else 35) + max(0, (w["heart_rate_bpm"] - 100) * 0.4)
        out.append({**w, "risk_score_pct": round(min(100, risk), 1)})
    return out


def get_sensors() -> list[dict]:
    sensors = [
        {"id": "s1", "kind": "gas", "unit": "ppm", "threshold": 80.0, "x": -4, "z": -2},
        {"id": "s2", "kind": "temperature", "unit": "°C", "threshold": 95.0, "x": 3, "z": 3},
        {"id": "s3", "kind": "pressure", "unit": "psi", "threshold": 180.0, "x": 9, "z": -6},
        {"id": "s4", "kind": "humidity", "unit": "%", "threshold": 85.0, "x": -11, "z": 7},
    ]
    for s in sensors:
        base = {"gas": 45, "temperature": 60, "pressure": 120, "humidity": 50}[s["kind"]]
        s["value"] = round(_drift(base, base * 0.25, 0, s["threshold"] * 1.3), 1)
    return sensors


def get_top_metrics() -> dict:
    machines = get_machines()
    workers = get_workers()
    avg_machine_risk = sum(m["failure_risk_72h_pct"] for m in machines) / len(machines)
    avg_worker_risk = sum(w["risk_score_pct"] for w in workers) / len(workers)
    current_risk = round((avg_machine_risk * 0.5 + avg_worker_risk * 0.5), 1)
    return {
        "safety_score": round(max(0, 100 - current_risk * 0.7), 1),
        "workers_active": len(workers),
        "machines_running": sum(1 for m in machines if m["status"] != "crit"),
        "machines_total": len(machines),
        "current_risk_pct": current_risk,
        "ai_confidence_pct": round(random.uniform(94, 99), 1),
        "production_pct": round(random.uniform(80, 95), 1),
        "emergency_level": 3 if current_risk > 55 else (2 if current_risk > 35 else 1),
        "compliance_pct": round(sum(1 for w in workers if w["ppe_compliant"]) / len(workers) * 100, 1),
        "timestamp": datetime.now(timezone.utc),
    }
