import json
import re
from datetime import date
from typing import Any

from sqlalchemy.orm import Session

from app.models import HCP, Interaction
from app.schemas import InteractionCreate, InteractionUpdate


def seed_demo_data(db: Session) -> None:
    if db.query(HCP).count():
        return

    db.add_all(
        [
            HCP(
                name="Dr. Aisha Mehta",
                specialty="Cardiology",
                institution="Apollo Heart Centre",
                territory="Mumbai Central",
                prescribing_interest="High interest in GLP-1 cardiovascular outcomes",
                notes="Prefers concise clinical evidence and patient affordability data.",
            ),
            HCP(
                name="Dr. Rohan Sen",
                specialty="Endocrinology",
                institution="City Diabetes Clinic",
                territory="Bengaluru East",
                prescribing_interest="Evaluating new diabetes therapy positioning",
                notes="Usually asks for guideline references and sample availability.",
            ),
            HCP(
                name="Dr. Kavya Rao",
                specialty="Internal Medicine",
                institution="Sunrise Multispeciality",
                territory="Delhi South",
                prescribing_interest="Moderate interest, values safety and access programs",
                notes="Best reached in the afternoon; wants follow-up materials by email.",
            ),
        ]
    )
    db.commit()


def _compliance_flags(text: str) -> list[str]:
    risk_terms = {
        "guaranteed cure": "Avoid cure guarantees.",
        "off label": "Potential off-label discussion.",
        "cash incentive": "Financial inducement risk.",
        "competitor is unsafe": "Unsupported competitor claim.",
    }
    lower_text = text.lower()
    return [warning for term, warning in risk_terms.items() if term in lower_text]


def _sentiment(text: str) -> str:
    lower_text = text.lower()
    positive = ["interested", "positive", "agreed", "open", "requested", "strong"]
    negative = ["concern", "skeptical", "not interested", "declined", "barrier"]
    score = sum(word in lower_text for word in positive) - sum(word in lower_text for word in negative)
    if score > 0:
        return "Positive"
    if score < 0:
        return "Concerned"
    return "Neutral"


def _fallback_summary(text: str) -> str:
    clean = " ".join(text.split())
    if len(clean) <= 220:
        return clean
    return f"{clean[:217]}..."


def _extract_date(message: str) -> date:
    match = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", message)
    if match:
        return date.fromisoformat(match.group(1))
    return date.today()


def _extract_product(message: str) -> str:
    match = re.search(r"(?:product|therapy|brand)\s*[:=-]\s*([A-Za-z0-9 -]+)", message, re.IGNORECASE)
    return match.group(1).strip() if match else "Priority Therapy"


def get_hcp_profile(db: Session, hcp_id: int) -> dict[str, Any]:
    hcp = db.get(HCP, hcp_id)
    if not hcp:
        return {"error": "HCP not found"}
    return {
        "id": hcp.id,
        "name": hcp.name,
        "specialty": hcp.specialty,
        "institution": hcp.institution,
        "territory": hcp.territory,
        "prescribing_interest": hcp.prescribing_interest,
        "notes": hcp.notes,
    }


def log_interaction(
    db: Session,
    payload: InteractionCreate,
    llm_summary: str | None = None,
) -> dict[str, Any]:
    interaction = Interaction(
        hcp_id=payload.hcp_id,
        channel=payload.channel,
        interaction_date=payload.interaction_date,
        product=payload.product,
        objective=payload.objective,
        discussion=payload.discussion,
        samples=payload.samples,
        sentiment=_sentiment(payload.discussion),
        summary=llm_summary or _fallback_summary(payload.discussion),
        next_step=payload.next_step or "Confirm follow-up action with the HCP.",
        compliance_flags=json.dumps(_compliance_flags(payload.discussion)),
    )
    db.add(interaction)
    db.commit()
    db.refresh(interaction)
    return {"interaction_id": interaction.id, "summary": interaction.summary, "sentiment": interaction.sentiment}


def edit_interaction(db: Session, interaction_id: int, payload: InteractionUpdate) -> dict[str, Any]:
    interaction = db.get(Interaction, interaction_id)
    if not interaction:
        return {"error": "Interaction not found"}

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(interaction, field, value)
    if payload.discussion:
        interaction.sentiment = payload.sentiment or _sentiment(payload.discussion)
        interaction.compliance_flags = json.dumps(_compliance_flags(payload.discussion))
    db.commit()
    db.refresh(interaction)
    return {"interaction_id": interaction.id, "summary": interaction.summary, "sentiment": interaction.sentiment}


def suggest_next_best_action(db: Session, hcp_id: int) -> dict[str, Any]:
    hcp = db.get(HCP, hcp_id)
    if not hcp:
        return {"error": "HCP not found"}
    latest = (
        db.query(Interaction)
        .filter(Interaction.hcp_id == hcp_id)
        .order_by(Interaction.created_at.desc())
        .first()
    )
    if latest and latest.sentiment == "Concerned":
        action = "Send safety evidence and schedule a short objection-handling follow-up."
    elif latest and latest.sentiment == "Positive":
        action = "Share formulary access material and ask for appropriate patient profile feedback."
    else:
        action = "Open with HCP priorities, then position evidence relevant to their specialty."
    return {"hcp": hcp.name, "next_best_action": action}


def search_medical_content(query: str) -> dict[str, Any]:
    content_library = [
        {"title": "Cardiometabolic outcomes summary", "tags": ["cardiology", "glp-1", "outcomes"]},
        {"title": "Diabetes guideline talking points", "tags": ["endocrinology", "guidelines"]},
        {"title": "Patient affordability program overview", "tags": ["access", "affordability"]},
        {"title": "Safety and tolerability FAQ", "tags": ["safety", "objections"]},
    ]
    terms = query.lower().split()
    matches = [
        item for item in content_library if any(term in " ".join(item["tags"]).lower() for term in terms)
    ]
    return {"query": query, "results": matches or content_library[:2]}


def schedule_follow_up(db: Session, hcp_id: int, reason: str, follow_up_date: str | None = None) -> dict[str, Any]:
    hcp = db.get(HCP, hcp_id)
    if not hcp:
        return {"error": "HCP not found"}
    return {
        "hcp": hcp.name,
        "follow_up_date": follow_up_date or "Within 7 days",
        "reason": reason,
        "status": "Draft follow-up created",
    }


def parse_chat_to_interaction(message: str, active_hcp_id: int | None) -> InteractionCreate:
    return InteractionCreate(
        hcp_id=active_hcp_id or 1,
        channel="Field Visit" if "visit" in message.lower() else "Chat Logged",
        interaction_date=_extract_date(message),
        product=_extract_product(message),
        objective="AI-captured HCP interaction",
        discussion=message,
        samples="Mentioned in chat" if "sample" in message.lower() else "",
        next_step="AI to recommend next best action.",
    )
