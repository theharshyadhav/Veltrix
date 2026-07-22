"""
Scenario simulation engine. Combines a deterministic rule-based impact model
(so numbers are consistent and explainable) with a Groq-generated narrative
explanation (so the output reads like an analyst wrote it).
"""
import random
from fastapi import APIRouter
from app.models.schemas import SimulationRequest, SimulationResult
from app.ai.provider import ai_provider

router = APIRouter(prefix="/simulation", tags=["simulation"])

_SEVERITY_MULT = {"low": 0.5, "medium": 1.0, "high": 1.8}

_BASE_IMPACT = {
    "gas_leak": {"workers": 14, "evac_min": 6.0, "loss": 180_000, "downtime": 8.0,
                 "cause": "Undetected slow leak from a degraded compressor seal, compounded by low ventilation flow."},
    "explosion": {"workers": 22, "evac_min": 3.0, "loss": 950_000, "downtime": 72.0,
                  "cause": "Ignition of accumulated combustible gas in a poorly ventilated enclosure."},
    "worker_collapse": {"workers": 3, "evac_min": 2.0, "loss": 25_000, "downtime": 1.0,
                         "cause": "Heat stress combined with an extended shift and inadequate hydration breaks."},
    "fire": {"workers": 18, "evac_min": 5.0, "loss": 420_000, "downtime": 36.0,
             "cause": "Electrical fault in aging conveyor wiring ignited nearby packaging material."},
    "chemical_spill": {"workers": 9, "evac_min": 7.0, "loss": 150_000, "downtime": 12.0,
                        "cause": "Valve failure during transfer between storage and process tanks."},
    "power_failure": {"workers": 40, "evac_min": 1.5, "loss": 60_000, "downtime": 4.0,
                       "cause": "Grid supply interruption with delayed backup generator cutover."},
    "forklift_collision": {"workers": 2, "evac_min": 1.0, "loss": 18_000, "downtime": 2.0,
                            "cause": "Blind-corner intersection with no mirror or proximity sensor coverage."},
}

_MITIGATIONS = {
    "gas_leak": ["Install continuous leak-rate sensors at all seal points", "Increase ventilation cycling in Zone", "Reduce hot-work permit radius near storage"],
    "explosion": ["Install explosion-relief panels", "Enforce zoned ignition-source controls", "Add continuous LEL monitoring"],
    "worker_collapse": ["Mandate hydration breaks every 90 minutes in heat zones", "Deploy wearable heart-rate monitoring", "Rotate high-heat tasks"],
    "fire": ["Replace aging wiring in flagged conveyor sections", "Add smoke detection at 2x current density", "Relocate packaging material away from electrical runs"],
    "chemical_spill": ["Add secondary containment to transfer lines", "Automate valve shutoff on pressure anomaly", "Retrain transfer-procedure staff"],
    "power_failure": ["Reduce generator cutover time via automatic transfer switch", "Add UPS to safety-critical systems", "Test failover monthly"],
    "forklift_collision": ["Install convex mirrors and proximity sensors at blind corners", "Enforce speed limits via geofencing", "Separate pedestrian and forklift lanes"],
}


@router.post("/run", response_model=SimulationResult)
async def run_simulation(req: SimulationRequest):
    base = _BASE_IMPACT[req.scenario]
    mult = _SEVERITY_MULT[req.severity]

    narrative = await ai_provider.complete(
        system=(
            "You are Veltrix's simulation analyst. Given a structured incident-impact estimate, "
            "write a tight 3-sentence executive narrative: what happens, why, and the single most "
            "important mitigation. No headers, no bullet points, plain prose."
        ),
        user=(
            f"Scenario: {req.scenario} in {req.zone}, severity {req.severity}. "
            f"Estimated affected workers: {round(base['workers']*mult)}. "
            f"Root cause: {base['cause']} "
            f"Top mitigation: {_MITIGATIONS[req.scenario][0]}."
        ),
        max_tokens=180,
    )

    return SimulationResult(
        scenario=req.scenario,
        zone=req.zone,
        severity=req.severity,
        estimated_affected_workers=round(base["workers"] * mult),
        evacuation_time_minutes=round(base["evac_min"] * (1 + (mult - 1) * 0.3), 1),
        estimated_financial_loss_usd=round(base["loss"] * mult),
        estimated_downtime_hours=round(base["downtime"] * mult, 1),
        root_cause=base["cause"],
        mitigation_steps=_MITIGATIONS[req.scenario],
        ai_narrative=narrative.strip(),
    )
