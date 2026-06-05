import json
from typing import Any
from ..models.lead import Lead
from ..models.audit import WebsiteAudit
from ..config import get_settings

settings = get_settings()


async def generate_audit_report(lead: Lead, audit: WebsiteAudit) -> str:
    try:
        from ollama import AsyncClient

        client = AsyncClient(host=settings.ollama_host)

        audit_summary = build_audit_summary(audit)
        prompt = f"""You are a business development consultant. Analyze this business's digital presence and provide specific recommendations.

Business: {lead.business_name}
Industry: {lead.industry}
Location: {lead.city or ''}, {lead.country or ''}
Website: {lead.website or 'No website'}

Audit Results:
{audit_summary}

Based on these findings, generate a concise business analysis (3-5 sentences) that:
1. Identifies the biggest gaps in their digital presence
2. Recommends specific services that would help (website design, AI receptionist, appointment booking, WhatsApp automation, CRM automation, etc.)
3. Explains the business value of each recommendation

Keep it professional and actionable."""

        response = await client.generate(
            model=settings.ollama_model,
            prompt=prompt,
            options={"temperature": 0.7, "max_tokens": 300},
        )
        return response.get("response", "").strip()

    except Exception as e:
        return fallback_report(lead, audit)


def build_audit_summary(audit: WebsiteAudit) -> str:
    lines = [
        f"Website exists: {audit.website_exists}",
        f"SSL valid: {audit.ssl_valid}",
        f"Mobile responsive: {audit.mobile_responsive}",
        f"Loading speed: {audit.loading_speed_score}/100",
        f"Modern UI: {audit.modern_ui_score}/100",
        f"SEO score: {audit.seo_score}/100",
        f"Has contact form: {audit.has_contact_form}",
        f"Has booking system: {audit.has_booking_system}",
        f"Has WhatsApp: {audit.has_whatsapp}",
        f"Has chatbot: {audit.has_chatbot}",
        f"Has online ordering: {audit.has_online_ordering}",
        f"Broken links: {audit.broken_links_count}",
        f"Accessibility: {audit.accessibility_score}/100",
        f"Health score: {audit.health_score}/100",
        f"Conversion score: {audit.conversion_score}/100",
    ]
    return "\n".join(lines)


def fallback_report(lead: Lead, audit: WebsiteAudit) -> str:
    parts: list[str] = []
    if not audit.website_exists:
        parts.append(f"{lead.business_name} does not have a website. A modern website would help attract more customers and establish credibility.")
    else:
        gaps: list[str] = []
        if not audit.mobile_responsive:
            gaps.append("lacks mobile optimization")
        if not audit.has_booking_system:
            gaps.append("no online appointment booking")
        if not audit.has_chatbot:
            gaps.append("no automated customer support")
        if not audit.has_whatsapp:
            gaps.append("no WhatsApp integration")
        if audit.modern_ui_score < 50:
            gaps.append("outdated website design")
        if gaps:
            parts.append(f"{lead.business_name}'s website {', '.join(gaps)}.")
        else:
            parts.append(f"{lead.business_name} has a functional website.")

    recs: list[str] = []
    if not audit.website_exists:
        recs.append("Website design and development")
    else:
        if not audit.mobile_responsive:
            recs.append("Mobile-responsive redesign")
        if not audit.has_booking_system:
            recs.append("Appointment booking system integration")
        if not audit.has_chatbot:
            recs.append("AI receptionist/chatbot")
        if not audit.has_whatsapp:
            recs.append("WhatsApp automation")
        if not audit.has_contact_form:
            recs.append("Contact form with CRM integration")

    if recs:
        parts.append(f"Recommended services: {', '.join(recs)}.")

    return " ".join(parts)
