import asyncio, re, ssl, socket
from datetime import datetime
from typing import Any
from ..models.audit import WebsiteAudit
from ..config import get_settings

settings = get_settings()

MODERN_FRAMEWORKS = ["react", "vue", "angular", "svelte", "next", "nuxt", "gatsby", "tailwind", "bootstrap5"]
SEO_TAGS = ["description", "keywords", "og:title", "og:description", "twitter:card"]
ACCESSIBILITY_ATTRS = ["alt", "aria-label", "role", "aria-hidden", "tabindex"]


async def analyze_website(url: str | None) -> WebsiteAudit | None:
    if not url or url.strip() == "":
        return None

    url = url.strip()
    if not url.startswith("http"):
        url = "https://" + url

    audit = WebsiteAudit(
        website_exists=False,
        ssl_valid=False,
        mobile_responsive=False,
        loading_speed_score=0,
        modern_ui_score=0,
        seo_score=0,
        has_contact_form=False,
        has_booking_system=False,
        has_whatsapp=False,
        has_chatbot=False,
        has_online_ordering=False,
        broken_links_count=0,
        accessibility_score=0,
        health_score=0,
        modernity_score=0,
        conversion_score=0,
        recommendations=[],
    )

    try:
        from playwright.async_api import async_playwright

        async with async_playwright() as pw:
            browser = await pw.chromium.launch(
                headless=settings.playwright_headless,
                args=["--no-sandbox", "--disable-setuid-sandbox"],
            )
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                viewport={"width": 1920, "height": 1080},
            )
            page = await context.new_page()

            try:
                start = asyncio.get_event_loop().time()
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                load_time = asyncio.get_event_loop().time() - start
                audit.website_exists = True

                page_title = await page.title()
                audit.raw_page_title = page_title[:500] if page_title else None

                meta_desc = await page.evaluate("""() => {
                    const el = document.querySelector('meta[name="description"]');
                    return el ? el.getAttribute('content') : null;
                }""")
                audit.raw_meta_description = meta_desc

                audit.loading_speed_score = calculate_speed_score(load_time)

                html = await page.content()
                audit.ssl_valid = check_ssl(url)
                audit.mobile_responsive = await check_mobile_responsive(page)
                audit.modern_ui_score = check_modern_ui(html)
                audit.seo_score = check_seo(html, page_title or "")
                audit.has_contact_form = await check_contact_form(page)
                audit.has_booking_system = await check_booking_system(page)
                audit.has_whatsapp = await check_whatsapp(page)
                audit.has_chatbot = await check_chatbot(page)
                audit.has_online_ordering = await check_online_ordering(page)
                audit.broken_links_count = await check_broken_links(page, url)
                audit.accessibility_score = check_accessibility(html)

                audit.modernity_score = calculate_modernity_score(audit)
                audit.conversion_score = calculate_conversion_score(audit)
                audit.health_score = calculate_health_score(audit)
                audit.recommendations = generate_recommendations(audit)

            except Exception as e:
                print(f"[Analyzer] Error auditing {url}: {e}")
                audit.website_exists = False

            await browser.close()

    except ImportError:
        print("[Analyzer] playwright not installed")

    return audit


def calculate_speed_score(load_time: float) -> int:
    if load_time < 1.5: return 90
    if load_time < 3: return 70
    if load_time < 5: return 50
    if load_time < 8: return 30
    return 10


def check_ssl(url: str) -> bool:
    try:
        host = re.sub(r"https?://", "", url).split("/")[0]
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=5) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                if cert:
                    exp = ssl.match_hostname(cert, host) or True
                return True
    except Exception:
        return False


async def check_mobile_responsive(page) -> bool:
    try:
        has_viewport = await page.evaluate("""() => {
            const meta = document.querySelector('meta[name="viewport"]');
            return meta && meta.getAttribute('content') ? true : false;
        }""")
        return bool(has_viewport)
    except Exception:
        return False


def check_modern_ui(html: str) -> int:
    score = 0
    html_lower = html.lower()
    for framework in MODERN_FRAMEWORKS:
        if framework in html_lower:
            score += 15
    if 'https://' in html:
        score += 10
    if '.min.css' in html_lower or '.min.js' in html_lower:
        score += 5
    if '<!DOCTYPE html>' in html:
        score += 5
    return min(score, 100)


def check_seo(html: str, title: str) -> int:
    score = 0
    html_lower = html.lower()
    if title and len(title) > 10:
        score += 20
    for tag in SEO_TAGS:
        if tag in html_lower:
            score += 15
    if '<h1>' in html_lower:
        score += 10
    if '<h2>' in html_lower:
        score += 5
    if 'canonical' in html_lower:
        score += 5
    return min(score, 100)


async def check_contact_form(page) -> bool:
    try:
        return await page.evaluate("""() => {
            const forms = document.querySelectorAll('form');
            for (const form of forms) {
                const html = form.innerHTML.toLowerCase();
                if (html.includes('email') || html.includes('contact') || html.includes('message') || html.includes('name')) return true;
            }
            return false;
        }""")
    except Exception:
        return False


async def check_booking_system(page) -> bool:
    try:
        text = await page.inner_text("body")
        text_lower = text.lower()
        keywords = ["book now", "book an appointment", "reservation", "schedule", "booking", "appointment", "calendly", "acuity"]
        return any(k in text_lower for k in keywords)
    except Exception:
        return False


async def check_whatsapp(page) -> bool:
    try:
        html = await page.content()
        html_lower = html.lower()
        return "whatsapp" in html_lower or "wa.me" in html_lower or "wa.me/" in html_lower
    except Exception:
        return False


async def check_chatbot(page) -> bool:
    try:
        html = await page.content()
        html_lower = html.lower()
        indicators = ["chatbot", "chat bot", "chat-widget", "chatwidget", "intercom", "tawk", "drift", "zendesk", "crisp", "live chat", "tidio"]
        return any(i in html_lower for i in indicators)
    except Exception:
        return False


async def check_online_ordering(page) -> bool:
    try:
        text = await page.inner_text("body")
        text_lower = text.lower()
        keywords = ["order online", "shop now", "add to cart", "buy now", "menu", "order here", "delivery"]
        return any(k in text_lower for k in keywords)
    except Exception:
        return False


async def check_broken_links(page, base_url: str) -> int:
    broken = 0
    try:
        links = await page.evaluate("""() => {
            const anchors = document.querySelectorAll('a[href]');
            return Array.from(anchors).map(a => a.href).filter(h => h.startsWith('http'));
        }""")
        links = list(set(links))[:30]
        for link in links:
            try:
                import httpx
                async with httpx.AsyncClient(timeout=5, verify=False) as client:
                    resp = await client.head(link, follow_redirects=True)
                    if resp.status_code >= 400:
                        broken += 1
            except Exception:
                broken += 1
    except Exception:
        pass
    return broken


def check_accessibility(html: str) -> int:
    score = 0
    html_lower = html.lower()
    for attr in ACCESSIBILITY_ATTRS:
        count = html_lower.count(attr)
        if count > 0:
            score += min(count * 5, 15)
    if '<nav' in html_lower:
        score += 10
    if '<header' in html_lower or '<footer' in html_lower:
        score += 5
    if 'skip' in html_lower:
        score += 10
    return min(score, 100)


def calculate_modernity_score(audit: WebsiteAudit) -> int:
    score = 0
    score += audit.modern_ui_score * 0.4
    score += audit.loading_speed_score * 0.2
    score += audit.seo_score * 0.15
    score += audit.accessibility_score * 0.15
    score += (100 if audit.mobile_responsive else 0) * 0.1
    return int(min(score, 100))


def calculate_conversion_score(audit: WebsiteAudit) -> int:
    score = 0
    if audit.has_contact_form: score += 20
    if audit.has_booking_system: score += 20
    if audit.has_online_ordering: score += 15
    if audit.has_whatsapp: score += 15
    if audit.has_chatbot: score += 15
    score += audit.modern_ui_score * 0.15
    return int(min(score, 100))


def calculate_health_score(audit: WebsiteAudit) -> int:
    weights = {
        "ssl_valid": 0.05, "mobile_responsive": 0.15, "loading_speed_score": 0.20,
        "modern_ui_score": 0.20, "seo_score": 0.10, "accessibility_score": 0.10,
        "broken_links_count": 0.10, "conversion_score": 0.10,
    }
    score = 0.0
    for attr, weight in weights.items():
        val = getattr(audit, attr, 0)
        if attr == "ssl_valid":
            score += weight * 100 if val else 0
        elif attr == "mobile_responsive":
            score += weight * 100 if val else 0
        elif attr == "broken_links_count":
            link_score = max(0, 100 - int(val) * 10)
            score += weight * link_score
        else:
            score += weight * int(val or 0)
    return int(min(score, 100))


def generate_recommendations(audit: WebsiteAudit) -> list[dict]:
    recs: list[dict] = []
    if not audit.ssl_valid:
        recs.append({"category": "security", "priority": "high", "message": "Install SSL certificate to secure your website"})
    if not audit.mobile_responsive:
        recs.append({"category": "mobile", "priority": "high", "message": "Make website mobile-responsive for better user experience"})
    if audit.loading_speed_score < 50:
        recs.append({"category": "performance", "priority": "high", "message": "Improve website loading speed (current: {audit.loading_speed_score}/100)"})
    if audit.modern_ui_score < 50:
        recs.append({"category": "design", "priority": "medium", "message": "Modernize website design with current UI/UX patterns"})
    if not audit.has_contact_form:
        recs.append({"category": "conversion", "priority": "high", "message": "Add a contact form to capture leads"})
    if not audit.has_booking_system:
        recs.append({"category": "conversion", "priority": "high", "message": "Add online booking or appointment system"})
    if not audit.has_whatsapp:
        recs.append({"category": "communication", "priority": "medium", "message": "Integrate WhatsApp for business communication"})
    if not audit.has_chatbot:
        recs.append({"category": "automation", "priority": "medium", "message": "Add AI chatbot for 24/7 customer support"})
    if not audit.has_online_ordering:
        recs.append({"category": "ecommerce", "priority": "medium", "message": "Add online ordering or e-commerce functionality"})
    if audit.seo_score < 50:
        recs.append({"category": "seo", "priority": "medium", "message": "Improve SEO basics: meta tags, headings, description"})
    if audit.accessibility_score < 50:
        recs.append({"category": "accessibility", "priority": "low", "message": "Improve accessibility: alt text, ARIA labels, contrast"})
    if audit.broken_links_count > 0:
        recs.append({"category": "maintenance", "priority": "medium", "message": f"Fix {audit.broken_links_count} broken link(s) on the website"})
    return recs
