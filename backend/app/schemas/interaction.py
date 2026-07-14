from datetime import date
from typing import Any

from pydantic import BaseModel, Field


class HCPRead(BaseModel):
    id: int
    name: str
    specialty: str
    institution: str
    territory: str
    prescribing_interest: str
    notes: str

    model_config = {"from_attributes": True}


class InteractionCreate(BaseModel):
    hcp_id: int
    channel: str
    interaction_date: date
    product: str
    objective: str
    discussion: str
    samples: str = ""
    next_step: str = ""


class InteractionUpdate(BaseModel):
    channel: str | None = None
    interaction_date: date | None = None
    product: str | None = None
    objective: str | None = None
    discussion: str | None = None
    samples: str | None = None
    sentiment: str | None = None
    summary: str | None = None
    next_step: str | None = None


class InteractionRead(BaseModel):
    id: int
    hcp_id: int
    channel: str
    interaction_date: date
    product: str
    objective: str
    discussion: str
    samples: str
    sentiment: str
    summary: str
    next_step: str
    compliance_flags: str

    model_config = {"from_attributes": True}


class AgentRequest(BaseModel):
    message: str = Field(..., min_length=2)
    active_hcp_id: int | None = None


class AgentResponse(BaseModel):
    reply: str
    tool_used: str
    data: dict[str, Any]
