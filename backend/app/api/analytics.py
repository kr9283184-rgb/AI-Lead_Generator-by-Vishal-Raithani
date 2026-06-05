from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from ..database import get_db
from ..models.lead import Lead

router = APIRouter()


@router.get("/summary")
async def get_analytics_summary(db: AsyncSession = Depends(get_db)):
    total = await db.execute(select(func.count(Lead.id)))
    total_leads = total.scalar() or 0

    high_opp = await db.execute(select(func.count(Lead.id)).where(Lead.opportunity_score >= 75))
    high_opportunity = high_opp.scalar() or 0

    no_website = await db.execute(select(func.count(Lead.id)).where(Lead.website.is_(None)))
    no_website_count = no_website.scalar() or 0

    poor_website = await db.execute(
        select(func.count(Lead.id)).where(
            Lead.website_score.isnot(None), Lead.website_score < 40
        )
    )
    poor_website_count = poor_website.scalar() or 0

    status_counts_result = await db.execute(
        select(Lead.status, func.count(Lead.id)).group_by(Lead.status)
    )
    status_counts = dict(status_counts_result.all())

    return {
        "total_leads": total_leads,
        "high_opportunity": high_opportunity,
        "no_website": no_website_count,
        "poor_website": poor_website_count,
        "status_counts": status_counts,
    }


@router.get("/by-country")
async def leads_by_country(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Lead.country, func.count(Lead.id))
        .where(Lead.country.isnot(None))
        .group_by(Lead.country)
        .order_by(func.count(Lead.id).desc())
    )
    return [{"country": row[0], "count": row[1]} for row in result.all()]


@router.get("/by-industry")
async def leads_by_industry(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Lead.industry, func.count(Lead.id))
        .group_by(Lead.industry)
        .order_by(func.count(Lead.id).desc())
    )
    return [{"industry": row[0], "count": row[1]} for row in result.all()]
