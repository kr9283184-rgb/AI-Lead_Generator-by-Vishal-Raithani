from fastapi import APIRouter
from .leads import router as leads_router
from .search import router as search_router
from .audit import router as audit_router
from .analytics import router as analytics_router
from .export import router as export_router
from .outreach import router as outreach_router

api_router = APIRouter()

api_router.include_router(leads_router, prefix="/leads", tags=["Leads"])
api_router.include_router(search_router, prefix="/search", tags=["Search"])
api_router.include_router(audit_router, prefix="/leads", tags=["Audit"])
api_router.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(export_router, prefix="/export", tags=["Export"])
api_router.include_router(outreach_router, prefix="/outreach", tags=["Outreach"])
