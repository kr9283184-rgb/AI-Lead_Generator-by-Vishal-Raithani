import httpx
from typing import Any
from ..config import get_settings

settings = get_settings()

PLACES_TEXT_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
PLACE_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"


async def search_places(query: str, max_results: int = 50, api_key: str | None = None) -> list[dict]:
    key = api_key or settings.google_places_api_key
    if not key:
        print("[GooglePlaces] No API key configured")
        return []

    leads: list[dict] = []
    seen_names: set = set()

    async with httpx.AsyncClient(timeout=15) as client:
        next_page_token = None
        results_fetched = 0

        while results_fetched < max_results:
            params: dict[str, Any] = {
                "query": query,
                "key": key,
            }
            if next_page_token:
                params["pagetoken"] = next_page_token

            try:
                resp = await client.get(PLACES_TEXT_SEARCH_URL, params=params)
                data = resp.json()
            except Exception as e:
                print(f"[GooglePlaces] Request failed: {e}")
                break

            if data.get("status") != "OK":
                print(f"[GooglePlaces] API error: {data.get('status')} - {data.get('error_message', '')}")
                break

            places = data.get("results", [])
            for place in places:
                if results_fetched >= max_results:
                    break

                name = place.get("name", "").strip()
                if not name or name.lower() in seen_names:
                    continue
                seen_names.add(name.lower())

                place_id = place.get("place_id", "")
                details = await fetch_place_details(client, place_id, key)

                lead = {
                    "business_name": name,
                    "website": details.get("website"),
                    "public_phone": details.get("phone"),
                    "public_email": None,
                    "social_links": {},
                    "google_business_url": details.get("url", ""),
                    "address": place.get("formatted_address", ""),
                    "rating": place.get("rating"),
                    "user_ratings_total": place.get("user_ratings_total"),
                }
                leads.append(lead)
                results_fetched += 1

            next_page_token = data.get("next_page_token")
            if not next_page_token:
                break

            import asyncio
            await asyncio.sleep(2)

    return leads


async def fetch_place_details(client: httpx.AsyncClient, place_id: str, api_key: str) -> dict:
    params = {
        "place_id": place_id,
        "fields": "website,formatted_phone_number,international_phone_number,url",
        "key": api_key,
    }
    result: dict[str, Any] = {"website": None, "phone": None, "url": None}

    try:
        resp = await client.get(PLACE_DETAILS_URL, params=params)
        data = resp.json()
        if data.get("status") == "OK":
            detail = data.get("result", {})
            result["website"] = detail.get("website")
            result["phone"] = detail.get("formatted_phone_number") or detail.get("international_phone_number")
            result["url"] = detail.get("url")
    except Exception as e:
        print(f"[GooglePlaces] Details fetch error for {place_id}: {e}")

    return result
