import asyncio, re, urllib.parse, time
from typing import Any
from ..config import get_settings

settings = get_settings()

# Domains to exclude from website extraction (Google-owned, common non-business)
EXCLUDED_DOMAINS = [
    "google.com", "google.co", "youtube.com", "blogger.com",
    "maps.google.com", "plus.google.com", "support.google.com",
    "policies.google.com", "accounts.google.com",
]


async def scrape_google_maps_listings(query: str, max_results: int = 50) -> list[dict]:
    leads: list[dict] = []
    try:
        from playwright.async_api import async_playwright

        async with async_playwright() as pw:
            browser = await pw.chromium.launch(
                headless=settings.playwright_headless,
                args=["--no-sandbox", "--disable-setuid-sandbox"],
            )
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1920, "height": 1080},
                locale="en-US",
            )
            page = await context.new_page()

            encoded_query = urllib.parse.quote(query)
            url = f"https://www.google.com/maps/search/{encoded_query}/"
            print(f"[Scraper] Navigating to: {url}")
            await page.goto(url, wait_until="networkidle", timeout=60000)
            await asyncio.sleep(3)

            await auto_scroll(page, max_results)

            raw_listings = await page.query_selector_all('a[href*="/maps/place/"]')
            listings_data = []
            for el in raw_listings[:max_results * 2]:
                try:
                    name = await el.get_attribute("aria-label")
                    href = await el.get_attribute("href") or ""
                    if name:
                        listings_data.append((name.strip(), href))
                except Exception:
                    continue

            seen_urls: set = set()

            for name, href in listings_data:
                try:
                    path = href if href.startswith("/") else urllib.parse.urlparse(href).path
                    if not path.startswith("/"):
                        continue

                    lead = {
                        "business_name": name,
                        "website": None,
                        "public_phone": None,
                        "public_email": None,
                        "social_links": {},
                        "google_business_url": f"https://www.google.com{path}",
                        "has_menu_link": False,
                    }

                    detail_page = await context.new_page()
                    try:
                        details = await extract_business_details(detail_page, path)
                        lead.update(details)
                    except Exception as e:
                        print(f"[Scraper] Detail extraction failed for {name}: {e}")
                    finally:
                        await detail_page.close()

                    dedup_key = lead["business_name"].lower()
                    if dedup_key not in seen_urls:
                        seen_urls.add(dedup_key)
                        leads.append(lead)

                    if len(leads) >= max_results:
                        break

                except Exception as e:
                    print(f"[Scraper] Error processing listing {name}: {e}")
                    continue

            await browser.close()
    except ImportError:
        print("[Scraper] playwright not installed. Install with: pip install playwright && playwright install chromium")
    except Exception as e:
        print(f"[Scraper] Fatal error: {e}")

    return leads


async def auto_scroll(page, max_items: int):
    try:
        scrollable = await page.query_selector('div[role="feed"]')
        if not scrollable:
            scrollable = page.locator("body").first

        for _ in range(30):
            await scrollable.evaluate("el => el.scrollBy(0, 2000)")
            await asyncio.sleep(1.5)
            items = await page.query_selector_all('a[href*="/maps/place/"]')
            if len(items) >= max_items:
                break
    except Exception as e:
        print(f"[Scraper] Scroll error: {e}")


async def extract_business_details(page, href: str) -> dict:
    details: dict[str, Any] = {
        "website": None,
        "public_phone": None,
        "public_email": None,
        "social_links": {},
        "has_menu_link": False,
    }

    try:
        await page.goto(f"https://www.google.com{href}", wait_until="networkidle", timeout=30000)
        await asyncio.sleep(2)

        text_content = await page.inner_text("body")
        html_content = await page.content()

        website = extract_website(text_content)
        if website:
            details["website"] = website

        phone = extract_phone_number(text_content)
        if phone:
            details["public_phone"] = phone

        email = extract_email_address(text_content)
        if not email:
            email = await extract_email_from_page(page, html_content)
        if email:
            details["public_email"] = email

        socials = extract_social_links(text_content)
        if socials:
            details["social_links"] = socials

        menu_found = detect_menu_link(text_content)
        if menu_found:
            details["has_menu_link"] = True

    except Exception as e:
        print(f"[Scraper] Detail extraction error: {e}")

    return details


async def extract_email_from_page(page, html: str) -> str | None:
    try:
        mailto_links = await page.query_selector_all('a[href^="mailto:"]')
        for link in mailto_links:
            href = await link.get_attribute("href") or ""
            email = href.replace("mailto:", "").split("?")[0].strip()
            if email and "@" in email:
                return email
    except Exception:
        pass

    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    for m in re.finditer(email_pattern, html):
        email = m.group(0)
        local, domain = email.rsplit("@", 1)
        domain_lower = domain.lower()
        if domain_lower.startswith("www.") or domain_lower.count(".") < 1:
            continue
        excluded_exts = (".png", ".jpg", ".gif", ".svg", ".webp", ".css", ".js", ".ico")
        if email.lower().endswith(excluded_exts):
            continue
        return email
    return None


def extract_website(text: str) -> str | None:
    patterns = [
        r"(?:Website|Site|Web)[:\s]*https?://\S+",
        r"https?://(?:www\.)?(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s)]*)?",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            url = match.group(0)
            url = re.sub(r"^[^h]*(https?)", r"\1", url)
            url = url.split(")")[0].split("]")[0].rstrip(".,;:!?").strip()
            if not url.startswith("http"):
                continue
            domain = urllib.parse.urlparse(url).hostname or ""
            domain_lower = domain.lower().lstrip("www.")
            if any(excl in domain_lower for excl in EXCLUDED_DOMAINS):
                continue
            if domain_lower.count(".") < 1:
                continue
            return url
    return None


def extract_phone_number(text: str) -> str | None:
    patterns = [
        r"\+\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}",
        r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
        r"\b\d{7,15}\b",
    ]
    for pattern in patterns:
        matches = re.findall(pattern, text)
        for m in matches:
            cleaned = re.sub(r"[^\d+]", "", m)
            if 7 <= len(cleaned) <= 15:
                return m.strip()
    return None


def extract_email_address(text: str) -> str | None:
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    matches = re.findall(pattern, text)
    for m in matches:
        local, domain = m.rsplit("@", 1)
        domain_lower = domain.lower()
        if not domain_lower.startswith("www.") and "." in domain_lower and len(domain_lower.split(".")[-1]) >= 2:
            if not m.endswith(".png") and not m.endswith(".jpg") and not m.endswith(".gif") and not m.endswith(".svg") and not m.endswith(".webp"):
                return m
    return None


def detect_menu_link(text: str) -> bool:
    """Detect if the Google Maps page has an external menu or online ordering link."""
    patterns = [
        r"(?:^|\n)\s*Menu\s*\n+.*https?://",
        r"(?:^|\n)\s*Order\s*(?:online|here|now|delivery|takeout|takeaway)\s*\n+.*https?://",
        r"View\s*(?:full\s*)?menu\s+https?://",
    ]
    for pattern in patterns:
        if re.search(pattern, text, re.IGNORECASE | re.MULTILINE):
            return True
    return False


def extract_social_links(text: str) -> dict:
    socials: dict[str, str] = {}
    patterns = {
        "facebook": r"https?://(?:www\.)?facebook\.com/[^\s)\"]+",
        "instagram": r"https?://(?:www\.)?instagram\.com/[^\s)\"]+",
        "linkedin": r"https?://(?:www\.)?linkedin\.com/[^\s)\"]+",
        "twitter": r"https?://(?:www\.)?twitter\.com/[^\s)\"]+",
        "youtube": r"https?://(?:www\.)?youtube\.com/[^\s)\"]+",
    }
    for platform, pattern in patterns.items():
        match = re.search(pattern, text)
        if match:
            socials[platform] = match.group(0).rstrip(")")
    return socials
