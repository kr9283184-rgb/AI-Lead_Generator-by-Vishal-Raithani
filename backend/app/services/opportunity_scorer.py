from ..models.audit import WebsiteAudit


def score_opportunity(audit: WebsiteAudit | None) -> int:
    if audit is None:
        return 100
    if not audit.website_exists:
        return 100
    if audit.health_score < 20:
        return 90
    if audit.modernity_score < 30:
        return 85
    if not audit.mobile_responsive:
        return 80
    if not audit.has_booking_system:
        return 75
    if not audit.has_whatsapp:
        return 70
    if not audit.has_chatbot:
        return 65
    if not audit.has_contact_form:
        return 60
    if audit.conversion_score < 40:
        return 60
    return max(20, 100 - audit.health_score)


def get_opportunity_label(score: int) -> str:
    if score >= 85:
        return "Hot"
    if score >= 70:
        return "Warm"
    if score >= 50:
        return "Moderate"
    return "Low"
