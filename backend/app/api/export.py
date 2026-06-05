from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..database import get_db
from ..models.lead import Lead
from ..services.exporter import generate_csv, generate_xlsx
import io, tempfile

router = APIRouter()


@router.get("/csv")
async def export_csv(
    status: str = Query(None),
    industry: str = Query(None),
    country: str = Query(None),
    db: AsyncSession = Depends(get_db),
):
    query = select(Lead)
    if status:
        query = query.where(Lead.status == status)
    if industry:
        query = query.where(Lead.industry == industry)
    if country:
        query = query.where(Lead.country == country)

    result = await db.execute(query)
    leads = result.scalars().all()

    csv_content = generate_csv(leads)
    return StreamingResponse(
        io.StringIO(csv_content),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=leads.csv"},
    )


@router.get("/xlsx")
async def export_xlsx(
    status: str = Query(None),
    industry: str = Query(None),
    country: str = Query(None),
    db: AsyncSession = Depends(get_db),
):
    query = select(Lead)
    if status:
        query = query.where(Lead.status == status)
    if industry:
        query = query.where(Lead.industry == industry)
    if country:
        query = query.where(Lead.country == country)

    result = await db.execute(query)
    leads = result.scalars().all()

    buffer = generate_xlsx(leads)
    return StreamingResponse(
        io.BytesIO(buffer),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=leads.xlsx"},
    )
