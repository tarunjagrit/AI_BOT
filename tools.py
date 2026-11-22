from datetime import datetime
from zoneinfo import ZoneInfo
import requests

#GETS the current date and time. Uses the computer's local timezone if none is given.
def get_current_time(timezone=None):
    """Current date and time. Uses the computer's local timezone if none is given."""
    if timezone is None:
        now = datetime.now().astimezone()
    else:
        try:
            now = datetime.now(ZoneInfo(timezone))
        except Exception:
            return f"Error: unknown timezone '{timezone}'. Use names like 'Asia/Kolkata'."
    return now.strftime("%Y-%m-%d %H:%M:%S (%A) %Z")

def get_weather(location):
    url = f"https://wttr.in/{location}?format=3"
    response = requests.get(url, timeout=10)

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text

    except requests.RequestException as e:
        return f"Unable to fetch weather: {e}"



TOOLS= [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": (
            "Get the current date and time. "
            "If the user mentions a city, pass its IANA timezone. "
            "Examples: Toronto = America/Toronto, "
            "London = Europe/London, Delhi = Asia/Kolkata. "
            "If no location is mentioned, call without arguments."
            ),
            "parameters": {"type": "object", 
                            "properties": {
                                "timezone": {"type": "string", "description": "The timezone to get the current time for. Use names like 'Asia/Kolkata' or 'America/New_York'. If not provided, the computer's local timezone will be used."}
                            }}
        }
    },

    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": (
                "Get current weather for a geographical city or location. "
                "The location argument MUST be a city name, never a timezone. "
                "Examples: Jaipur, Bhilwara, Delhi, Toronto, London. "
                "For follow-up questions like 'what about Jaipur?', "
                "use Jaipur as the location."
            ),
            "parameters": {"type": "object", 
                            "properties": {
                                "location": {"type": "string", "description": "The location to get the weather for."} 
                            }}
        }
    }
    ]

function_name_to_function ={
    "get_current_time": get_current_time,
    "get_weather": get_weather
}