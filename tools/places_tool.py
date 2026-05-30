"""
Places & Points of Interest Discovery Tool for the AI Travel Planning Agent.
Reads places.json and recommends attractions based on city and type.
"""

import json
import os
from langchain.tools import tool


DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "places.json")


def _load_places() -> list:
    """Load places data from JSON file."""
    with open(DATA_PATH, "r") as f:
        return json.load(f)


@tool
def discover_places(city: str, place_type: str = "all", num_days: int = 3) -> str:
    """
    Discover top attractions and points of interest in a city.

    Args:
        city: Destination city (e.g., 'Goa', 'Delhi').
        place_type: Type of attraction - 'Beach', 'Heritage', 'Nature', 'Market',
                    'Adventure', 'Landmark', 'Shopping', or 'all'.
        num_days: Number of days for the trip (to suggest appropriate number of places).

    Returns:
        A formatted string listing recommended attractions per day.
    """
    try:
        places = _load_places()

        # Filter by city
        city_places = [p for p in places if p["city"].lower() == city.lower()]

        if not city_places:
            return f"No attractions found for {city}. Please check the city name."

        # Filter by type if specified
        if place_type.lower() != "all":
            typed = [p for p in city_places if p["type"].lower() == place_type.lower()]
            if typed:
                city_places = typed

        # Sort by rating
        city_places.sort(key=lambda x: x["rating"], reverse=True)

        # Plan 2-3 attractions per day
        places_per_day = 2 if num_days >= 4 else 3
        total_needed = num_days * places_per_day
        selected = city_places[:total_needed]

        result_lines = [f"🗺 Top Attractions in {city} for a {num_days}-day trip:\n"]

        # Group into days
        for day in range(1, num_days + 1):
            start = (day - 1) * places_per_day
            end = start + places_per_day
            day_places = selected[start:end]

            result_lines.append(f"  📅 Day {day}:")
            for p in day_places:
                fee_str = "Free" if p["entry_fee"] == 0 else f"₹{p['entry_fee']}"
                result_lines.append(
                    f"    • {p['name']} ({p['type']}) | Rating: {p['rating']}/5 | "
                    f"Entry: {fee_str} | ~{p['duration_hrs']}h\n"
                    f"      {p['description']}"
                )
            result_lines.append("")

        return "\n".join(result_lines)

    except Exception as e:
        return f"Error discovering places: {str(e)}"
