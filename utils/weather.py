import requests

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def _describe(code: int) -> str:
    """Turn a weather code into words."""
    if code == 0:
        return "Clear"
    if code <= 3:
        return "Partly cloudy"
    if code <= 48:
        return "Fog"
    if code <= 67:
        return "Rain"
    if code <= 77:
        return "Snow"
    if code <= 82:
        return "Rain showers"
    if code <= 86:
        return "Snow showers"
    return "Thunderstorm"


def _find_place(destination: str):
    name, _, region = (part.strip() for part in destination.partition(","))
    data = requests.get(
        GEO_URL, params={"name": name, "count": 10}, timeout=10
    )
    data.raise_for_status()
    results = data.json().get("results", [])

    # "Goa, India": prefer the result that matches the part after the comma
    if region:
        for place in results:
            where = f"{place.get('country', '')} {place.get('admin1', '')}".lower()
            if region.lower() in where:
                return place

    return results[0] if results else None


def get_forecast(destination: str, start_date, end_date) -> dict:
    """Daily forecast for the trip dates. Never raises."""
    empty = {"place": "", "days": []}

    try:
        place = _find_place(destination)
        if not place:
            return empty

        response = requests.get(
            FORECAST_URL,
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "daily": "weather_code,temperature_2m_max,"
                         "temperature_2m_min,precipitation_probability_max",
                "timezone": "auto",
                "forecast_days": 16,
            },
            timeout=10,
        )
        response.raise_for_status()
        daily = response.json()["daily"]

        first = start_date.strftime("%Y-%m-%d")
        last = end_date.strftime("%Y-%m-%d")
        days = []

        for date, code, high, low, rain in zip(
            daily["time"],
            daily["weather_code"],
            daily["temperature_2m_max"],
            daily["temperature_2m_min"],
            daily["precipitation_probability_max"],
        ):
            if first <= date <= last and None not in (code, high, low):
                days.append({
                    "Date": date,
                    "Weather": _describe(code),
                    "High °C": round(high),
                    "Low °C": round(low),
                    "Rain chance": "-" if rain is None else f"{rain}%",
                })

        label = ", ".join(
            x for x in (place.get("name"), place.get("admin1"), place.get("country")) if x
        )
        return {"place": label, "days": days}

    except Exception as e:
        print("Weather API Error:", e)
        return empty


def forecast_as_text(forecast: dict) -> str:
    return "\n".join(
        f"{d['Date']}: {d['Weather']}, {d['Low °C']}-{d['High °C']}°C, "
        f"rain chance {d['Rain chance']}"
        for d in forecast["days"]
    )