from fastapi import APIRouter
from app.models.schemas import ReportRequest
from app.ai.provider import ai_provider
from app.data import mock_data

router = APIRouter(prefix="/reports", tags=["reports"])

_SYSTEM_PROMPTS = {
    "incident": "You write formal industrial incident reports: summary, timeline, root cause, corrective actions.",
    "compliance": "You write OSHA-style compliance reports referencing specific regulatory subsections.",
    "risk": "You write forward-looking risk assessment reports ranking top risks with likelihood and impact.",
    "executive_summary": "You write concise executive summaries for plant leadership: plain language, business impact first.",
    "maintenance": "You write equipment maintenance reports: condition, failure risk, and recommended service windows.",
}


@router.post("/generate")
async def generate_report(req: ReportRequest):
    machines = mock_data.get_machines()
    workers = mock_data.get_workers()
    metrics = mock_data.get_top_metrics()

    context = (
        f"Current safety score: {metrics['safety_score']}. Current risk: {metrics['current_risk_pct']}%. "
        f"Compliance: {metrics['compliance_pct']}%. "
        f"Machines of concern: {[m['name'] for m in machines if m['status'] != 'good']}. "
        f"Workers with elevated risk (>50): {[w['name'] for w in workers if w['risk_score_pct'] > 50]}."
    )

    body = await ai_provider.complete(
        system=_SYSTEM_PROMPTS[req.report_type],
        user=f"Generate the report using this live factory data: {context}",
        max_tokens=900,
    )

    return {"report_type": req.report_type, "content": body.strip()}
