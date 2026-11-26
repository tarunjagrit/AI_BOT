from datetime import datetime
from zoneinfo import ZoneInfo
import requests


def get_current_time(timezone=None):
    """Current date and time. Uses the computer's local timezone if none is given."""
    if not timezone:
        now = datetime.now().astimezone()
    else:
        try:
            now = datetime.now(ZoneInfo(timezone))
        except Exception:
            return f"Error: unknown timezone '{timezone}'. Use names like 'Asia/Kolkata'."
    return now.strftime("%Y-%m-%d %H:%M:%S (%A) %Z")


def _resolve_place(name):
    r = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": name, "count": 1},
        timeout=10,
    )
    r.raise_for_status()
    results = r.json().get("results")
    return results[0] if results else None


def get_weather(location):
    try:
        place = _resolve_place(location)
        if place is None:
            return (f"Error: '{location}' is not a known city or place. "
                    "Do not guess. Tell the user and ask for a valid city.")
        r = requests.get(
            f"https://wttr.in/{place['latitude']},{place['longitude']}",
            params={"format": "%c %t"},
            timeout=10,
        )
        r.raise_for_status()
        return f"{place['name']}, {place.get('country', '')}: {r.text.strip()}"
    except requests.RequestException as e:
        return f"Unable to fetch weather: {e}"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": (
                "Get the current date and time. Only use when the user asks for the time or date. "
                "Pass a timezone only if the user named a place; otherwise omit it for local time."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone name like 'Asia/Kolkata' or 'America/New_York'.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "Get current weather for a real city or place. Only use when the user asks about "
                "weather and has named a real place. Never invent a place."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "A real city name, e.g. 'Paris'.",
                    }
                },
                "required": ["location"],
            },
        },
    },
]

function_name_to_function = {
    "get_current_time": get_current_time,
    "get_weather": get_weather,
}