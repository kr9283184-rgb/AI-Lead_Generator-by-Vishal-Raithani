from pydantic import BaseModel, Field
from typing import Optional


INDUSTRY_CHOICES = [
    "Restaurants", "Cafes", "Hotels", "Resorts", "Travel Agencies",
    "Dental Clinics", "Gyms", "Property Dealers", "Local Services", "Retail Stores",
]


DISCOVERY_METHODS = ["scraper", "google_places", "vibe_prospecting"]


class SearchRequest(BaseModel):
    country: str = Field(..., min_length=1)
    city: Optional[str] = None
    industry: str = Field(..., description=f"One of: {', '.join(INDUSTRY_CHOICES)}")
    keywords: Optional[str] = None
    max_results: int = Field(default=50, ge=1, le=200)
    discovery_method: str = Field(default="scraper", description=f"One of: {', '.join(DISCOVERY_METHODS)}")
    api_key: Optional[str] = None


class SearchResponse(BaseModel):
    leads_found: int
    job_id: str
    status: str = "queued"


class VibeProspectingRequest(BaseModel):
    api_key: str = Field(..., min_length=1)
    prompt: str = Field(..., min_length=1)
    max_results: int = Field(default=50, ge=1, le=200)


class DiscoveryJobResponse(BaseModel):
    job_id: str
    status: str
    leads_found: int
    leads_audited: int
    errors: list[str] = []
