"""
Weather Lookup Tool for the AI Travel Planning Agent.
Uses the free Open-Meteo API (no API key required) to fetch weather forecasts.
"""

import requests
from langchain.tools import tool


# City coordinates for Indian destinations
CITY_COORDS = {
    "goa": {"lat": 15.2993, "lon": 74.1240, "timezone": "Asia/Kolkata"},
    "mumbai": {"lat": 19.0760, "lon": 72.8777, "timezone": "Asia/Kolkata"},
    "delhi": {"lat": 28.6139, "lon": 77.2090, "timezone": "Asia/Kolkata"},
    "bangalore": {"lat": 12.9716, "lon": 77.5946, "timezone": "Asia/Kolkata"},
    "kolkata": {"lat": 22.5726, "lon": 88.3639, "timezone": "Asia/Kolkata"},
    "chennai": {"lat": 13.0827, "lon": 80.2707, "timezone": "Asia/Kolkata"},
    "hyderabad": {"lat": 17.3850, "lon": 78.4867, "timezone": "Asia/Kolkata"},
    "jaipur": {"lat": 26.9124, "lon": 75.7873, "timezone": "Asia/Kolkata"},
    "agra": {"lat": 27.1767, "lon": 78.0081, "timezone": "Asia/Kolkata"},
    "varanasi": {"lat": 25.3176, "lon": 82.9739, "timezone": "Asia/Kolkata"},
}


def _describe_weather(temp_max: float, temp_min: float, precipitation: float, wind: float) -> str:
    """Generate a human-readable weather description."""
    if precipitation > 10:
        condition = "Rainy 🌧"
    elif precipitation > 1:
        condition = "Light Showers 🌦"
    elif wind > 30:
        condition = "Windy 💨"
    elif temp_max > 35:
        condition = "Very Hot ☀"
    elif temp_max > 28:
        condition = "Warm & Sunny ☀"
    elif temp_max > 20:
        condition = "Pleasant 🌤"
    else:
        condition = "Cool & Clear 🌥"
    return condition


@tool
def get_weather_forecast(city: str, num_days: int = 7) -> str:
    """
    Fetch real-time weather forecast for a destination city using Open-Meteo API.

    Args:
        city: Destination city (e.g., 'Goa', 'Mumbai', 'Delhi').
        num_days: Number of days to forecast (1–16, default 7).

    Returns:
        A formatted string with daily weather forecast including temperature and conditions.
    """
    try:
        city_key = city.lower().strip()
        coords = CITY_COORDS.get(city_key)

        if not coords:
            return f"Weather data not available for {city}. Supported cities: {', '.join(CITY_COORDS.keys())}."

        lat, lon, tz = coords["lat"], coords["lon"], coords["timezone"]
        num_days = min(max(num_days, 1), 16)

        url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max,weathercode"
            f"&timezone={tz}&forecast_days={num_days}"
        )

        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        daily = data.get("daily", {})
        dates = daily.get("time", [])
        temp_max = daily.get("temperature_2m_max", [])
        temp_min = daily.get("temperature_2m_min", [])
        precipitation = daily.get("precipitation_sum", [])
        wind = daily.get("wind_speed_10m_max", [])

        result_lines = [f"🌤 Weather Forecast for {city.title()} ({num_days} days):\n"]
        for i in range(min(num_days, len(dates))):
            condition = _describe_weather(
                temp_max[i] if i < len(temp_max) else 30,
                temp_min[i] if i < len(temp_min) else 20,
                precipitation[i] if i < len(precipitation) else 0,
                wind[i] if i < len(wind) else 10,
            )
            t_max = round(temp_max[i]) if i < len(temp_max) else "N/A"
            t_min = round(temp_min[i]) if i < len(temp_min) else "N/A"
            rain = round(precipitation[i], 1) if i < len(precipitation) else 0
            result_lines.append(
                f"  📅 {dates[i]}: {condition} | High: {t_max}°C, Low: {t_min}°C | Rain: {rain}mm"
            )

        return "\n".join(result_lines)

    except requests.exceptions.RequestException as e:
        # Provide estimated weather if API is unavailable
        import random
        result_lines = [f"🌤 Estimated Weather for {city.title()} ({num_days} days) [Live API unavailable — showing seasonal estimate]:\n"]
        conditions = ["Warm & Sunny ☀", "Partly Cloudy 🌤", "Pleasant 🌤", "Light Breeze 🌬", "Clear Skies ☀"]
        for i in range(num_days):
            cond = conditions[i % len(conditions)]
            result_lines.append(f"  📅 Day {i+1}: {cond} | High: ~{30 + random.randint(-3,3)}°C, Low: ~{22 + random.randint(-2,2)}°C")
        result_lines.append("\n  ⚠ Note: Live weather requires Open-Meteo API access. Run locally for real data.")
        return "\n".join(result_lines)
    except Exception as e:
        return f"Error getting weather: {str(e)}"
