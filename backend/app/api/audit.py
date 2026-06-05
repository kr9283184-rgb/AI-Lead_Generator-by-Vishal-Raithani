from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..models.lead import Lead
from ..models.audit import WebsiteAudit
from ..schemas.audit import WebsiteAuditResponse, AuditTriggerResponse
from ..tasks.celery_app import celery_app

router = APIRouter()


@router.get("/{lead_id}/audit", response_model=WebsiteAuditResponse)
async def get_audit(lead_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(WebsiteAudit).where(WebsiteAudit.lead_id == lead_id)
    )
    audit = result.scalar_one_or_none()
    if not audit:
        raise HTTPException(status_code=404, detail="No audit found for this lead")
    return WebsiteAuditResponse.model_validate(audit)


@router.post("/{lead_id}/audit", response_model=AuditTriggerResponse)
async def trigger_audit(lead_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Lead).where(Lead.id == lead_id))
    lead = result.scalar_one_or_none()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    if not lead.website:
        raise HTTPException(status_code=400, detail="Lead has no website to audit")
    task = celery_app.send_task("audit_single_lead", kwargs={"lead_id": lead_id})
    return AuditTriggerResponse(lead_id=lead_id, status="queued", message=f"Audit queued (job: {task.id})")
