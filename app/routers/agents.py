import asyncio
import random
from datetime import datetime, timezone
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.ai.agents import AGENTS, orchestrate_event
from app.models.schemas import AgentStatus
from app.websockets.manager import manager
from app.data import mock_data

router = APIRouter(tags=["agents"])

_SCRIPTED_EVENTS = [
    "A worker in Zone C was detected without a helmet while methane sensor readings drift upward.",
    "Press-04 vibration signature is trending toward a bearing wear pattern.",
    "Hot-work permit #4471 is approaching expiration while work continues nearby.",
    "Forklift-02 and a pedestrian worker are on converging paths near Conveyor-06.",
]


@router.get("/agents/status", response_model=list[AgentStatus])
def agent_status():
    return [
        AgentStatus(
            key=a.key, name=a.name,
            confidence_pct=round(random.uniform(80, 99), 1),
            current_task=f"Monitoring {random.choice(['Zone A', 'Zone B', 'Zone C', 'the full floor'])}",
            status=random.choice(["active", "thinking", "idle"]),
        )
        for a in AGENTS.values()
    ]


@router.websocket("/ws/live")
async def live_feed(ws: WebSocket):
    """
    Single realtime channel carrying three message types distinguished by `type`:
    - 'metrics': top-bar metrics snapshot
    - 'agent_feed': one agent message from an orchestrated event
    - 'event': a timeline event
    Frontend filters by `type` and updates the relevant widget.
    """
    await manager.connect(ws)
    try:
        while True:
            await asyncio.sleep(4)
            await manager.broadcast({"type": "metrics", "data": mock_data.get_top_metrics()})

            event = random.choice(_SCRIPTED_EVENTS)
            sequence = ["vision_ai", "risk_predictor", "worker_guardian", "emergency_ai", "safety_commander"]
            transcript = await orchestrate_event(event, sequence)
            for msg in transcript:
                await manager.broadcast({
                    "type": "agent_feed",
                    "data": {**msg, "timestamp": datetime.now(timezone.utc).isoformat()},
                })
                await asyncio.sleep(1.2)
    except WebSocketDisconnect:
        manager.disconnect(ws)
