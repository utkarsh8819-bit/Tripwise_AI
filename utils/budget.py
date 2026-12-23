import re

from pydantic import BaseModel


class Costs(BaseModel):
    """Estimated costs for the whole group."""
    travel_round_trip: float
    accommodation: float
    food: float
    local_transport: float
    activities: float


def parse_budget(text: str):
    """Read '₹50,000', '50k' or '1.5 lakh' as a number. None if unclear."""
    cleaned = text.lower().replace(",", "")
    found = re.findall(r"(\d+(?:\.\d+)?)\s*(lakh|lac|k\b)?", cleaned)
    if len(found) != 1:
        return None
    number, unit = found[0]
    factor = {"lakh": 100000, "lac": 100000, "k": 1000}.get(unit, 1)
    return float(number) * factor


def estimate_costs(planner, preferences, itinerary: str, travel_text: str = ""):
    """Ask Gemini for costs in a fixed structure. Returns Costs or None."""
    prompt = f"""
Estimate the costs of this trip for all {preferences.travellers} traveller(s),
in the same currency as the budget "{preferences.budget}".
Give one number per category. Travel is the round trip between
{preferences.start_location} and {preferences.destination}.
Do not reduce estimates to make them fit the budget.

Itinerary:
{itinerary}

Travel fare research (use for round-trip travel if present):
{travel_text or "Not available"}
"""
    reply = planner._generate(
        prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": Costs,
        },
    )

    try:
        return Costs.model_validate_json(reply)
    except Exception as e:
        print("Budget Error:", e)
        return None