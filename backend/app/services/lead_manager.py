from ..models.lead import Lead
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select


async def create_lead_from_discovery(session: AsyncSession, data: dict) -> Lead:
    lead = Lead(**data)
    session.add(lead)
    await session.commit()
    await session.refresh(lead)
    return lead


async def get_lead_by_website(session: AsyncSession, website: str) -> Lead | None:
    result = await session.execute(select(Lead).where(Lead.website == website))
    return result.scalar_one_or_none()


async def get_lead_by_name(session: AsyncSession, name: str) -> Lead | None:
    result = await session.execute(select(Lead).where(Lead.business_name.ilike(name)))
    return result.scalar_one_or_none()
