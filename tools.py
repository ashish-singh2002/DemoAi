import requests
import geocoder
import os
from dotenv import load_dotenv

load_dotenv()
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

def get_location():
    """
    Try geocoder.ip('me') first, fallback to ipinfo.io
    Returns city (string) or 'Unknown'
    """
    try:
        g = geocoder.ip('me')
        if g and g.city:
            return g.city
    except Exception:
        pass
    # fallback
    try:
        r = requests.get("https://ipinfo.io/json", timeout=5)
        if r.status_code == 200:
            jd = r.json()
            return jd.get("city") or jd.get("region") or jd.get("country") or "Unknown"
    except Exception:
        pass
    return "Unknown"

def get_weather(city_name=None):
    """
    Returns a simple weather sentence using OpenWeatherMap.
    If city_name is None, will call get_location() to pick city.
    """
    if not WEATHER_API_KEY:
        return "Weather API key not configured. Please set WEATHER_API_KEY in .env."
    if not city_name:
        city_name = get_location()
    if not city_name or city_name == "Unknown":
        return "Could not determine your city for weather."
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={WEATHER_API_KEY}&units=metric"
        r = requests.get(url, timeout=6)
        if r.status_code != 200:
            return f"Could not fetch weather for {city_name}."
        jd = r.json()
        desc = jd["weather"][0]["description"]
        temp = jd["main"]["temp"]
        feels = jd["main"].get("feels_like")
        return f"Current temperature in {city_name} is {temp}°C (feels like {feels}°C) with {desc}."
    except Exception as e:
        return f"Error getting weather: {e}"
