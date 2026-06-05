import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..database import Base


class WebsiteAudit(Base):
    __tablename__ = "website_audits"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=lambda: str(uuid.uuid4()))
    lead_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)

    website_exists: Mapped[bool] = mapped_column(Boolean, default=False)
    ssl_valid: Mapped[bool] = mapped_column(Boolean, default=False)
    mobile_responsive: Mapped[bool] = mapped_column(Boolean, default=False)
    loading_speed_score: Mapped[int] = mapped_column(Integer, default=0)
    modern_ui_score: Mapped[int] = mapped_column(Integer, default=0)
    seo_score: Mapped[int] = mapped_column(Integer, default=0)
    has_contact_form: Mapped[bool] = mapped_column(Boolean, default=False)
    has_booking_system: Mapped[bool] = mapped_column(Boolean, default=False)
    has_whatsapp: Mapped[bool] = mapped_column(Boolean, default=False)
    has_chatbot: Mapped[bool] = mapped_column(Boolean, default=False)
    has_online_ordering: Mapped[bool] = mapped_column(Boolean, default=False)
    broken_links_count: Mapped[int] = mapped_column(Integer, default=0)
    accessibility_score: Mapped[int] = mapped_column(Integer, default=0)

    health_score: Mapped[int] = mapped_column(Integer, default=0)
    modernity_score: Mapped[int] = mapped_column(Integer, default=0)
    conversion_score: Mapped[int] = mapped_column(Integer, default=0)

    recommendations: Mapped[dict | None] = mapped_column(JSONB, nullable=True, default=list)
    raw_page_title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    raw_meta_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_report: Mapped[str | None] = mapped_column(Text, nullable=True)

    audited_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    lead = relationship("Lead", back_populates="audit")
