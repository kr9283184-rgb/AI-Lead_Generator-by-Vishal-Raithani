from ..models.lead import Lead
from ..models.audit import WebsiteAudit
from ..config import get_settings

settings = get_settings()

PROPOSAL_PROMPTS = {
    "redesign": """You are a web design consultant. Write a personalized website redesign proposal for {business_name}, a {industry} in {city}, {country}.

Their current website situation:
- Website: {website}
- Mobile responsive: {mobile}
- Modern UI score: {ui_score}/100
- Loading speed: {speed}/100

Write a 3-4 sentence professional proposal explaining why they need a modern website redesign and how it will help their business grow.""",

    "ai_receptionist": """You are an AI automation consultant. Write a personalized AI receptionist proposal for {business_name}, a {industry} in {city}, {country}.

Their current situation:
- Website: {website}
- Has chatbot: {chatbot}
- Has booking system: {booking}
- Has contact form: {form}

Write a 3-4 sentence professional proposal explaining how an AI receptionist can answer calls, book appointments, and handle customer inquiries 24/7.""",

    "automation": """You are a business automation consultant. Write a personalized automation proposal for {business_name}, a {industry} in {city}, {country}.

Their current situation:
- Website: {website}
- Has WhatsApp: {whatsapp}
- Has booking system: {booking}
- Has contact form: {form}

Write a 3-4 sentence professional proposal explaining how CRM automation, WhatsApp automation, and workflow automation can streamline their operations and save time.""",

    "shopify": """You are an e-commerce consultant. Write a personalized Shopify store proposal for {business_name}, a {industry} in {city}, {country}.

Their current situation:
- Website: {website}
- Has online ordering: {ordering}

Write a 3-4 sentence professional proposal explaining how a Shopify store would help them sell products or services online and reach more customers.""",
}


async def generate_proposal(lead: Lead, proposal_type: str, tone: str = "professional") -> str:
    audit = lead.audit

    context = {
        "business_name": lead.business_name,
        "industry": lead.industry,
        "city": lead.city or "your area",
        "country": lead.country or "",
        "website": lead.website or "No website",
        "mobile": audit.mobile_responsive if audit else False,
        "ui_score": audit.modern_ui_score if audit else 0,
        "speed": audit.loading_speed_score if audit else 0,
        "chatbot": audit.has_chatbot if audit else False,
        "booking": audit.has_booking_system if audit else False,
        "form": audit.has_contact_form if audit else False,
        "whatsapp": audit.has_whatsapp if audit else False,
        "ordering": audit.has_online_ordering if audit else False,
    }

    prompt_template = PROPOSAL_PROMPTS.get(proposal_type, PROPOSAL_PROMPTS["redesign"])
    prompt = prompt_template.format(**context)
    prompt += f"\n\nTone: {tone}, concise and persuasive."

    try:
        from ollama import AsyncClient
        client = AsyncClient(host=settings.ollama_host)
        response = await client.generate(
            model=settings.ollama_model,
            prompt=prompt,
            options={"temperature": 0.8, "max_tokens": 300},
        )
        return response.get("response", "").strip()
    except Exception as e:
        return fallback_proposal(lead, proposal_type)


def fallback_proposal(lead: Lead, proposal_type: str) -> str:
    proposals = {
        "redesign": f"Hi {lead.business_name}, we noticed your website could use a modern refresh. A professional, fast-loading website builds trust with customers and drives more leads. We'd love to help you create a website that truly represents your {lead.industry} business.",
        "ai_receptionist": f"Hi {lead.business_name}, did you know you can automate your customer support with an AI receptionist? Never miss a call or booking again. Our AI receptionist handles inquiries, schedules appointments, and works 24/7 for your {lead.industry} business.",
        "automation": f"Hi {lead.business_name}, streamline your {lead.industry} operations with smart automation. From WhatsApp auto-replies to CRM integration, we can help you save hours every week and never lose a lead again.",
        "shopify": f"Hi {lead.business_name}, take your {lead.industry} business online with a professional Shopify store. Start selling products or services 24/7 with seamless checkout, inventory management, and mobile optimization.",
    }
    return proposals.get(proposal_type, proposals["redesign"])
