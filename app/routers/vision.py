"""
Vision endpoints. Real deployment: a separate GPU worker runs YOLOv8 + MediaPipe
on RTSP camera streams and pushes DetectionEvent rows here (or via Redis).
This scaffold returns scripted-but-plausible detections so the frontend and
agent orchestration have real data to react to.
"""
import random
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter
from app.models.schemas import DetectionEvent

router = APIRouter(prefix="/vision", tags=["vision"])

_KINDS = ["ppe_violation", "fire", "smoke", "unsafe_posture", "unauthorized_zone"]
_CAMERAS = [f"CAM-{i:02d}" for i in range(1, 25)]


@router.get("/detections", response_model=list[DetectionEvent])
def recent_detections(limit: int = 10):
    """Returns the most recent (simulated) computer-vision detections."""
    out = []
    for _ in range(limit):
        kind = random.choices(_KINDS, weights=[55, 5, 8, 20, 12])[0]
        out.append(DetectionEvent(
            id=str(uuid.uuid4())[:8],
            camera_id=random.choice(_CAMERAS),
            kind=kind,
            confidence_pct=round(random.uniform(82, 99), 1),
            worker_id=f"WK-{110+random.randint(0,11)}" if kind in ("ppe_violation", "unsafe_posture") else None,
            timestamp=datetime.now(timezone.utc),
        ))
    return out
