from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agents.hcp_agent import HCPInteractionAgent
from app.agents.hcp_tools import log_interaction, seed_demo_data
from app.db.session import get_db
from app.models import HCP, Interaction
from app.schemas import AgentRequest, AgentResponse, HCPRead, InteractionCreate, InteractionRead, InteractionUpdate
from app.agents.hcp_tools import edit_interaction as edit_interaction_tool


router = APIRouter()


@router.post("/seed", status_code=201)
def seed(db: Session = Depends(get_db)):
    seed_demo_data(db)
    return {"status": "demo data ready"}


@router.get("/hcps", response_model=list[HCPRead])
def list_hcps(db: Session = Depends(get_db)):
    seed_demo_data(db)
    return db.query(HCP).order_by(HCP.name).all()


@router.get("/interactions", response_model=list[InteractionRead])
def list_interactions(db: Session = Depends(get_db)):
    return db.query(Interaction).order_by(Interaction.created_at.desc()).limit(25).all()


@router.post("/interactions", response_model=dict)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    hcp = db.get(HCP, payload.hcp_id)
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return log_interaction(db, payload)


@router.patch("/interactions/{interaction_id}", response_model=dict)
def update_interaction(interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)):
    result = edit_interaction_tool(db, interaction_id, payload)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.post("/agent", response_model=AgentResponse)
def run_agent(payload: AgentRequest, db: Session = Depends(get_db)):
    seed_demo_data(db)
    agent = HCPInteractionAgent(db)
    result = agent.invoke(payload.message, payload.active_hcp_id)
    return AgentResponse(
        reply=result.get("reply", "Done."),
        tool_used=result.get("tool_used", "Unknown"),
        data=result.get("data", {}),
    )
