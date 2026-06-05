import re, urllib.parse
from typing import Any
from ..config import get_settings

settings = get_settings()

GOOGLE_MAPS_BASE = "https://www.google.com/maps/search"


def build_search_query(params: dict) -> str:
    parts = [params.get("industry", "")]
    if params.get("keywords"):
        parts.append(params["keywords"])
    if params.get("city"):
        parts.append(params["city"])
    if params.get("country"):
        parts.append(params["country"])
    return " ".join(parts)


def sanitize_business_name(name: str) -> str:
    return re.sub(r"\s+", " ", name.strip())


def extract_website_from_text(text: str) -> str | None:
    pattern = r"https?://(?:www\.)?[a-zA-Z0-9-]+\.[a-zA-Z]{2,}(?:/[a-zA-Z0-9\-._~:/?#\[\]@!$&'()*+,;=]*)?"
    match = re.search(pattern, text)
    if match:
        url = match.group(0)
        if url.endswith("..."):
            url = url[:-3]
        return url.rstrip(".")
    return None


def extract_phone(text: str) -> str | None:
    patterns = [
        r"\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}",
        r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)
    return None


def extract_email(text: str) -> str | None:
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    match = re.search(pattern, text)
    return match.group(0) if match else None


async def run_discovery(params: dict) -> list[dict]:
    base_query = build_search_query(params)
    max_results = params.get("max_results", settings.max_leads_per_search)
    min_results = max(params.get("min_results", 1), 1)
    method = params.get("discovery_method", "scraper")

    leads: list[dict] = []
    seen_names: set = set()
    keyword_variations = ["", "best", "top", "new", "near me", "downtown"]

    for attempt in range(max(5, min_results)):
        variation = keyword_variations[attempt % len(keyword_variations)]
        query = f"{base_query} {variation}".strip() if variation else base_query

        print(f"[Discovery] Attempt {attempt + 1}: query='{query}' (have {len(leads)}/{min_results} leads)")

        if method == "google_places":
            raw_leads = await search_via_google_places(query, max_results, params.get("api_key"))
        else:
            raw_leads = await scrape_google_maps(query, max_results)

        for lead in raw_leads:
            name = sanitize_business_name(lead.get("business_name", ""))
            if not name or name.lower() in seen_names:
                continue

            industry = params.get("industry", "Unknown")

            # Filter 1: Skip leads that already have a website
            if lead.get("website"):
                print(f"[Discovery] Skipping {name} — already has a website ({lead['website']})")
                continue

            # Filter 2: Skip leads with menu links or online ordering on Google Maps
            if lead.get("has_menu_link"):
                print(f"[Discovery] Skipping {name} — has menu or online ordering link")
                continue

            seen_names.add(name.lower())
            lead["business_name"] = name
            lead["source"] = "google_maps" if method == "scraper" else "google_places"
            lead["industry"] = industry
            lead["country"] = params.get("country", "")
            lead["city"] = params.get("city", "")
            lead["status"] = "new"
            lead.pop("has_menu_link", None)
            leads.append(lead)

        if len(leads) >= min_results:
            break

    print(f"[Discovery] Finished with {len(leads)} leads")
    return leads[:max_results]


async def scrape_google_maps(query: str, max_results: int) -> list[dict]:
    leads: list[dict] = []
    try:
        from ..services.scraper import scrape_google_maps_listings
        leads = await scrape_google_maps_listings(query, max_results)
    except Exception as e:
        print(f"[Discovery] Google Maps scrape failed: {e}")
    return leads


async def search_via_google_places(query: str, max_results: int, api_key: str | None = None) -> list[dict]:
    leads: list[dict] = []
    try:
        from ..services.google_places import search_places
        leads = await search_places(query, max_results, api_key=api_key)
    except Exception as e:
        print(f"[Discovery] Google Places API search failed: {e}")
    return leads
