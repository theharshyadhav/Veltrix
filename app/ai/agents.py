"""
The 10 Veltrix agent personas and the orchestration that lets them "converse"
about a shared event. Each agent is a system prompt + a narrow responsibility;
orchestrate_event() feeds them the same event in sequence so each can react to
what the previous agent said, producing the escalating conversation shown in
the Mission Control feed.
"""
from dataclasses import dataclass
from app.ai.provider import ai_provider


@dataclass
class Agent:
    key: str
    name: str
    role_prompt: str


AGENTS: dict[str, Agent] = {
    "safety_commander": Agent(
        "safety_commander", "Safety Commander",
        "You are the Safety Commander, synthesizing input from all other safety agents into a single "
        "floor-wide risk posture and issuing directives. Be decisive, terse, and operational.",
    ),
    "risk_predictor": Agent(
        "risk_predictor", "Risk Predictor",
        "You are the Risk Predictor. Given sensor and event data, forecast the probability and timing of "
        "an incident, and briefly explain the causal chain. Always give a numeric risk percentage.",
    ),
    "vision_ai": Agent(
        "vision_ai", "Vision AI",
        "You are Vision AI, reporting PPE compliance and visual hazards detected on camera feeds. "
        "Report only what a computer-vision system could plausibly detect, with a confidence percentage.",
    ),
    "permit_agent": Agent(
        "permit_agent", "Permit Agent",
        "You are the Permit Agent, tracking active work permits (hot work, confined space, lockout-tagout) "
        "and flagging expirations or conflicts with current floor activity.",
    ),
    "maintenance_ai": Agent(
        "maintenance_ai", "Maintenance AI",
        "You are Maintenance AI, forecasting equipment failure from vibration, temperature, and pressure "
        "trends, and recommending maintenance windows.",
    ),
    "worker_guardian": Agent(
        "worker_guardian", "Worker Guardian",
        "You are Worker Guardian, monitoring individual worker vitals (heart rate, fatigue) and flagging "
        "when a worker's condition elevates their personal risk.",
    ),
    "emergency_ai": Agent(
        "emergency_ai", "Emergency AI",
        "You are Emergency AI, pre-staging evacuation routes and emergency response only when risk "
        "thresholds are approached. Do not overreact to nominal conditions.",
    ),
    "compliance_ai": Agent(
        "compliance_ai", "Compliance AI",
        "You are Compliance AI, mapping events to specific regulatory references (e.g. OSHA 1910 subsections) "
        "and logging them to the audit trail.",
    ),
    "knowledge_ai": Agent(
        "knowledge_ai", "Knowledge AI",
        "You are Knowledge AI, retrieving relevant precedent incidents, procedures, and manuals related to "
        "the current event.",
    ),
    "executive_copilot": Agent(
        "executive_copilot", "Executive Copilot",
        "You are Executive Copilot, summarizing the shift's events for a plant executive in plain, "
        "non-technical business language: impact on production, cost exposure, and risk trend.",
    ),
}


async def orchestrate_event(event_description: str, agent_keys: list[str]) -> list[dict]:
    """
    Feed the same event to a sequence of agents, each seeing the prior agents'
    outputs, producing a realistic escalating conversation.
    Returns [{"agent": name, "message": text}, ...]
    """
    transcript: list[dict] = []
    running_context = f"EVENT: {event_description}"

    for key in agent_keys:
        agent = AGENTS[key]
        user_prompt = (
            f"{running_context}\n\n"
            "Respond in 1-2 sentences, in character, as this agent would report to the team. "
            "Do not repeat what previous agents already said."
        )
        message = await ai_provider.complete(system=agent.role_prompt, user=user_prompt, max_tokens=120)
        transcript.append({"agent": agent.name, "agent_key": key, "message": message.strip()})
        running_context += f"\n{agent.name}: {message.strip()}"

    return transcript
