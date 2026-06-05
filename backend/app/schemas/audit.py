from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class WebsiteAuditResponse(BaseModel):
    id: str
    lead_id: str
    website_exists: bool
    ssl_valid: bool
    mobile_responsive: bool
    loading_speed_score: int
    modern_ui_score: int
    seo_score: int
    has_contact_form: bool
    has_booking_system: bool
    has_whatsapp: bool
    has_chatbot: bool
    has_online_ordering: bool
    broken_links_count: int
    accessibility_score: int
    health_score: int
    modernity_score: int
    conversion_score: int
    recommendations: Optional[list] = None
    raw_page_title: Optional[str] = None
    raw_meta_description: Optional[str] = None
    ai_report: Optional[str] = None
    audited_at: datetime

    model_config = {"from_attributes": True}


class AuditTriggerResponse(BaseModel):
    lead_id: str
    status: str
    message: str
