from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..models.lead import Lead
from ..models.outreach import OutreachMessage
from ..services.outreach_generator import generate_proposal

router = APIRouter()


class OutreachRequest(BaseModel):
    lead_id: str
    proposal_type: str  # redesign, ai_receptionist, automation, shopify
    tone: Optional[str] = "professional"


class OutreachResponse(BaseModel):
    message: str
    proposal_type: str
    lead_id: str


@router.post("/generate", response_model=OutreachResponse)
async def create_outreach(data: OutreachRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Lead).where(Lead.id == data.lead_id))
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    proposal_types = ["redesign", "ai_receptionist", "automation", "shopify"]
    if data.proposal_type not in proposal_types:
        raise HTTPException(status_code=400, detail=f"Invalid type. Choose: {', '.join(proposal_types)}")

    message = await generate_proposal(lead, data.proposal_type, data.tone)

    outreach = OutreachMessage(
        lead_id=lead.id, proposal_type=data.proposal_type, message_content=message
    )
    db.add(outreach)
    await db.commit()

    return OutreachResponse(message=message, proposal_type=data.proposal_type, lead_id=lead.id)


@router.get("/{lead_id}")
async def get_outreach_history(lead_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(OutreachMessage).where(OutreachMessage.lead_id == lead_id).order_by(OutreachMessage.created_at.desc())
    )
    messages = result.scalars().all()
    return [
        {"id": m.id, "proposal_type": m.proposal_type, "message": m.message_content, "created_at": m.created_at.isoformat()}
        for m in messages
    ]
