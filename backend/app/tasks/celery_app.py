from celery import Celery
from ..config import get_settings

settings = get_settings()

celery_app = Celery(
    "lead_generate",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

celery_app.autodiscover_tasks(["app.tasks"])


@celery_app.task(bind=True, name="discover_and_analyze")
def discover_and_analyze(self, search_params: dict):
    import asyncio
    from ..services.discovery import run_discovery
    from ..services.website_analyzer import analyze_website
    from ..services.opportunity_scorer import score_opportunity
    from ..services.audit_report import generate_audit_report
    from ..database import get_sync_db
    from ..models.lead import Lead
    from ..models.audit import WebsiteAudit

    self.update_state(state="PROGRESS", meta={"leads_found": 0, "leads_audited": 0, "status": "discovering"})

    search_params["min_results"] = 10

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        results = loop.run_until_complete(run_discovery(search_params))
    finally:
        loop.close()

    self.update_state(state="PROGRESS", meta={"leads_found": len(results), "leads_audited": 0, "status": "auditing"})

    session = get_sync_db()
    try:
        for lead_data in results:
            lead = Lead(**lead_data)
            session.add(lead)
            session.flush()

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                audit = loop.run_until_complete(analyze_website(lead.website))
            finally:
                loop.close()

            if audit:
                opp = score_opportunity(audit)
                audit.lead_id = lead.id
                session.add(audit)
                lead.website_score = audit.health_score
                lead.opportunity_score = opp

                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    report = loop.run_until_complete(generate_audit_report(lead, audit))
                finally:
                    loop.close()

                audit.ai_report = report
            else:
                lead.website_status = "no_website"
                lead.opportunity_score = 100

        session.commit()
    finally:
        session.close()

    return {"leads_found": len(results), "leads_audited": len(results)}


@celery_app.task(bind=True, name="audit_single_lead")
def audit_single_lead(self, lead_id: str):
    import asyncio
    from ..database import get_sync_db
    from ..models.lead import Lead
    from ..models.audit import WebsiteAudit
    from ..services.website_analyzer import analyze_website
    from ..services.opportunity_scorer import score_opportunity
    from ..services.audit_report import generate_audit_report
    from sqlalchemy import select

    session = get_sync_db()
    try:
        result = session.execute(select(Lead).where(Lead.id == lead_id))
        lead = result.scalar_one_or_none()
        if not lead or not lead.website:
            return {"error": "Lead not found or no website"}

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            audit = loop.run_until_complete(analyze_website(lead.website))
        finally:
            loop.close()

        if audit:
            old = session.execute(select(WebsiteAudit).where(WebsiteAudit.lead_id == lead_id)).scalar_one_or_none()
            if old:
                session.delete(old)
                session.flush()

            opp = score_opportunity(audit)
            audit.lead_id = lead.id
            session.add(audit)
            lead.website_score = audit.health_score
            lead.opportunity_score = opp
            lead.website_status = "audited"

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                report = loop.run_until_complete(generate_audit_report(lead, audit))
            finally:
                loop.close()

            audit.ai_report = report
            session.commit()
            return {"lead_id": lead_id, "score": audit.health_score, "opportunity": opp}
        return {"lead_id": lead_id, "error": "Audit failed"}
    finally:
        session.close()
