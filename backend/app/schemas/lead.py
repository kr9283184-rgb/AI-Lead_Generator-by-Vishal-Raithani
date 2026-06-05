from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class LeadCreate(BaseModel):
    business_name: str = Field(..., min_length=1, max_length=255)
    industry: str = Field(..., max_length=100)
    country: Optional[str] = None
    city: Optional[str] = None
    website: Optional[str] = None
    public_email: Optional[str] = None
    public_phone: Optional[str] = None
    social_links: Optional[dict] = None
    google_business_url: Optional[str] = None
    notes: Optional[str] = None
    source: str = "manual"


class LeadUpdate(BaseModel):
    business_name: Optional[str] = None
    industry: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    website: Optional[str] = None
    public_email: Optional[str] = None
    public_phone: Optional[str] = None
    social_links: Optional[dict] = None
    google_business_url: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None


class LeadResponse(BaseModel):
    id: str
    business_name: str
    industry: str
    country: Optional[str] = None
    city: Optional[str] = None
    website: Optional[str] = None
    website_status: Optional[str] = None
    website_score: Optional[int] = None
    opportunity_score: Optional[int] = None
    public_email: Optional[str] = None
    public_phone: Optional[str] = None
    social_links: Optional[dict] = None
    google_business_url: Optional[str] = None
    notes: Optional[str] = None
    status: str
    source: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LeadListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[LeadResponse]
