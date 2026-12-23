import time

from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"


def compare_travel_options(api_key: str, preferences) -> dict:
    """Compare ways to reach the destination, using Google Search."""
    prompt = f"""
Search the web and compare ways to travel from {preferences.start_location}
to {preferences.destination} on {preferences.start_date:%d %B %Y}
for {preferences.travellers} traveller(s).
The total trip budget is {preferences.budget}.

Always list all four modes: flight, train, bus and cab. If there is no direct
option, show the best connecting route or say it is not practical.
Give a table with: mode, route, duration, approximate one-way fare per person,
approximate one-way fare for the group, and where to check or book.
Then recommend the best option in 2-3 lines, considering cost and time.

Rules:
- Give expected fares as a price range in Indian rupees unless the trip budget uses another currency.
- Prefer figures from search results. Without them, give a rough estimate.
- Do not discuss seat or ticket availability.
"""
    client = genai.Client(api_key=api_key)
    search = types.GenerateContentConfig(
        tools=[types.Tool(google_search=types.GoogleSearch())]
    )

    response, error = None, ""

    # Try with Google Search first, then without it (uses your normal quota)
    for config in (search, None):
        for attempt in range(3):
            try:
                response = client.models.generate_content(
                    model=MODEL, contents=prompt, config=config
                )
                break
            except Exception as e:
                print("Gemini API Error:", e)
                error = str(e)[:300]
                if "503" not in error or attempt == 2:
                    break
                time.sleep(2 ** (attempt + 1))

        if response:
            break

    if not response:
        return {"text": "", "sources": [], "suggestions": "", "error": error}

    sources, suggestions = [], ""
    meta = response.candidates[0].grounding_metadata if response.candidates else None

    if meta:
        for chunk in meta.grounding_chunks or []:
            if chunk.web:
                sources.append((chunk.web.title, chunk.web.uri))
        if meta.search_entry_point:
            suggestions = meta.search_entry_point.rendered_content or ""

    return {"text": response.text or "", "sources": sources,
            "suggestions": suggestions, "error": ""}