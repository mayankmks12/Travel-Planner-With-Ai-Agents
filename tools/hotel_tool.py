"""
Hotel Recommendation Tool for the AI Travel Planning Agent.
Reads hotels.json and filters hotels by city, rating, and price range.
"""

import json
import os
from langchain.tools import tool


DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "hotels.json")


def _load_hotels() -> list:
    """Load hotels data from JSON file."""
    with open(DATA_PATH, "r") as f:
        return json.load(f)


@tool
def recommend_hotels(city: str, budget_per_night: int = 10000, min_rating: float = 3.5) -> str:
    """
    Recommend hotels in a given city based on budget and rating filters.

    Args:
        city: Destination city (e.g., 'Goa', 'Mumbai').
        budget_per_night: Maximum price per night in INR (default: 10000).
        min_rating: Minimum acceptable rating out of 5 (default: 3.5).

    Returns:
        A formatted string with top hotel recommendations.
    """
    try:
        hotels = _load_hotels()

        # Filter by city and constraints
        filtered = [
            h for h in hotels
            if h["city"].lower() == city.lower()
            and h["price_per_night"] <= budget_per_night
            and h["rating"] >= min_rating
        ]

        if not filtered:
            # Relax filters and try again
            filtered = [h for h in hotels if h["city"].lower() == city.lower()]
            if not filtered:
                return f"No hotels found in {city}. Please check the city name."
            return f"No hotels match your budget of ₹{budget_per_night}/night in {city}. " \
                   f"Here is the cheapest available: {filtered[0]['name']} at ₹{filtered[0]['price_per_night']:,}/night."

        # Sort by rating descending
        filtered.sort(key=lambda x: x["rating"], reverse=True)
        top = filtered[:3]

        result_lines = [f"🏨 Hotels in {city} (budget ≤ ₹{budget_per_night:,}/night, rating ≥ {min_rating}):\n"]
        for i, h in enumerate(top, 1):
            amenities_str = ", ".join(h["amenities"][:4])
            result_lines.append(
                f"  {i}. {h['name']} ({h['stars']}⭐) | ₹{h['price_per_night']:,}/night | "
                f"Rating: {h['rating']}/5 | {h['location']}\n"
                f"     Amenities: {amenities_str}"
            )

        best = top[0]
        result_lines.append(
            f"\n✅ Recommended: {best['name']} — ₹{best['price_per_night']:,}/night, rated {best['rating']}/5"
        )
        return "\n".join(result_lines)

    except Exception as e:
        return f"Error recommending hotels: {str(e)}"
