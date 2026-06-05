from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..schemas.search import (
    SearchRequest, SearchResponse, VibeProspectingRequest,
    INDUSTRY_CHOICES, DISCOVERY_METHODS,
)
from ..services.vibe_prospecting import search_leads
from ..models.lead import Lead, LeadSource
from ..schemas.lead import LeadResponse
from ..tasks.celery_app import celery_app

router = APIRouter()


@router.post("/discover", response_model=SearchResponse)
async def discover_businesses(data: SearchRequest, db: AsyncSession = Depends(get_db)):
    if data.industry not in INDUSTRY_CHOICES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid industry. Must be one of: {', '.join(INDUSTRY_CHOICES)}",
        )
    if data.discovery_method not in DISCOVERY_METHODS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid discovery method. Must be one of: {', '.join(DISCOVERY_METHODS)}",
        )
    task = celery_app.send_task("discover_and_analyze", kwargs={"search_params": data.model_dump()})
    return SearchResponse(
        leads_found=0,
        job_id=task.id,
        status="queued",
    )


@router.post("/vibe", response_model=list[LeadResponse])
async def vibe_prospecting(data: VibeProspectingRequest, db: AsyncSession = Depends(get_db)):
    try:
        results = await search_leads(data.api_key, data.prompt, data.max_results)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Vibe Prospecting API error: {str(e)}")

    saved = []
    for lead_data in results:
        lead = Lead(**lead_data, status="new", source=LeadSource.SEARCH.value)
        db.add(lead)
        saved.append(lead)
    await db.commit()
    for lead in saved:
        await db.refresh(lead)
    return [LeadResponse.model_validate(l) for l in saved]


@router.get("/status/{job_id}")
async def get_discovery_status(job_id: str):
    task = celery_app.AsyncResult(job_id)
    if task.state == "PENDING":
        return {"job_id": job_id, "status": "pending", "leads_found": 0, "leads_audited": 0, "errors": []}
    elif task.state == "PROGRESS":
        info = task.info or {}
        return {"job_id": job_id, "status": "running", **info}
    elif task.state == "SUCCESS":
        result = task.result or {}
        return {"job_id": job_id, "status": "completed", **result}
    else:
        return {"job_id": job_id, "status": task.state, "leads_found": 0, "leads_audited": 0, "errors": [str(task.info)]}
