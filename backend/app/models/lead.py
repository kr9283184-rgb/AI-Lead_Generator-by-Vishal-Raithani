import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Text, DateTime, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..database import Base
import enum


class LeadStatus(str, enum.Enum):
    NEW = "new"
    CONTACTED = "contacted"
    INTERESTED = "interested"
    FOLLOW_UP = "follow-up"
    CLOSED = "closed"


class LeadSource(str, enum.Enum):
    MANUAL = "manual"
    GOOGLE_MAPS = "google_maps"
    DIRECTORY = "directory"
    SEARCH = "search"


INDUSTRIES = [
    "Restaurants", "Cafes", "Hotels", "Resorts", "Travel Agencies",
    "Dental Clinics", "Gyms", "Property Dealers", "Local Services", "Retail Stores",
]


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid.uuid4()))
    business_name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    industry: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    country: Mapped[str] = mapped_column(String(100), nullable=True, index=True)
    city: Mapped[str] = mapped_column(String(100), nullable=True, index=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    website_status: Mapped[str | None] = mapped_column(String(50), nullable=True, default="pending")
    website_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    opportunity_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    public_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    public_phone: Mapped[str | None] = mapped_column(String(100), nullable=True)
    social_links: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=dict)
    google_business_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default=LeadStatus.NEW.value)
    source: Mapped[str] = mapped_column(String(50), nullable=False, default=LeadSource.MANUAL.value)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    audit = relationship("WebsiteAudit", back_populates="lead", uselist=False, lazy="joined", cascade="all, delete-orphan")
    outreach_messages = relationship("OutreachMessage", back_populates="lead", lazy="selectin")
