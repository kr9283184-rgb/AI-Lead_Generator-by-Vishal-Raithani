import httpx
import re
from typing import Any
from ..config import get_settings


async def search_leads(api_key: str, prompt: str, max_results: int = 50) -> list[dict[str, Any]]:
    settings = get_settings()
    page_size = min(max_results, 500)

    filters = _build_filters(prompt)

    payload = {
        "mode": "full",
        "size": max_results,
        "page_size": page_size,
        "filters": filters,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(
            f"{settings.vibe_prospecting_api_url}/v1/businesses",
            headers={"api_key": api_key},
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()

    return _parse_response(data)


def _build_filters(prompt: str) -> dict:
    filters: dict[str, Any] = {}
    words = prompt.lower().split()

    locations = ["usa", "united states", "uk", "united kingdom", "canada", "australia",
                 "germany", "france", "spain", "italy", "netherlands", "switzerland",
                 "sweden", "norway", "denmark", "finland", "belgium", "austria",
                 "ireland", "new zealand", "singapore", "japan", "china", "india",
                 "brazil", "mexico", "uae", "dubai"]
    for loc in locations:
        if loc in prompt.lower():
            filters["website_keywords"] = {"values": [prompt]}
            return filters

    city_state = re.findall(r'in\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', prompt)
    if city_state:
        filters["city_region"] = {"values": city_state}

    if not filters:
        filters["website_keywords"] = {"values": [prompt]}

    return filters


def _parse_response(data: Any) -> list[dict[str, Any]]:
    businesses = (data.get("data") or []) if isinstance(data, dict) else (data or [])

    mapped = []
    for item in businesses:
        mapped.append({
            "business_name": item.get("name", "Unknown"),
            "industry": _guess_industry(item),
            "country": item.get("country_name"),
            "city": item.get("city_name"),
            "website": item.get("website") or item.get("domain"),
            "public_email": item.get("email"),
            "public_phone": item.get("phone_number") or item.get("phone"),
            "social_links": {},
            "google_business_url": None,
            "notes": item.get("business_description"),
            "source": "vibe_prospecting",
        })

    return mapped


def _guess_industry(item: dict) -> str:
    for key in ("naics_description", "sic_code_description", "business_description"):
        val = item.get(key)
        if val:
            words = val.split()
            if len(words) <= 5:
                return val
            return " ".join(words[:5])
    return "Local Services"
