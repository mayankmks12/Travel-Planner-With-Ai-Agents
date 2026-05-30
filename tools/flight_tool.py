"""
Flight Search Tool for the AI Travel Planning Agent.
Reads flights.json and filters/ranks flights based on user criteria.
"""

import json
import os
from typing import Optional
from langchain.tools import tool


DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "flights.json")


def _load_flights() -> list:
    """Load flights data from JSON file."""
    with open(DATA_PATH, "r") as f:
        return json.load(f)


@tool
def search_flights(source: str, destination: str, preference: str = "cheapest") -> str:
    """
    Search for available flights between two cities.

    Args:
        source: Departure city (e.g., 'Delhi', 'Mumbai').
        destination: Arrival city (e.g., 'Goa', 'Bangalore').
        preference: Sorting preference - 'cheapest', 'fastest', or 'earliest'.

    Returns:
        A formatted string listing top flight options with price and timing.
    """
    try:
        flights = _load_flights()

        # Filter by source and destination (case-insensitive)
        filtered = [
            f for f in flights
            if f["from"].lower() == source.lower()
            and f["to"].lower() == destination.lower()
        ]

        if not filtered:
            return f"No flights found from {source} to {destination}. Please check city names."

        # Sort based on preference
        if preference == "cheapest":
            filtered.sort(key=lambda x: x["price"])
        elif preference == "fastest":
            filtered.sort(key=lambda x: x["duration_hrs"])
        elif preference == "earliest":
            filtered.sort(key=lambda x: x["departure"])

        # Return top 3 options
        top = filtered[:3]
        result_lines = [f"✈ Flights from {source} to {destination} (sorted by {preference}):\n"]
        for i, f in enumerate(top, 1):
            result_lines.append(
                f"  {i}. {f['airline']} | Departs: {f['departure']} | Arrives: {f['arrival']} "
                f"| Duration: {f['duration_hrs']}h | Price: ₹{f['price']:,} | Seats: {f['seats_available']}"
            )

        # Best recommendation
        best = top[0]
        result_lines.append(
            f"\n✅ Recommended: {best['airline']} at ₹{best['price']:,} departing {best['departure']}"
        )
        return "\n".join(result_lines)

    except Exception as e:
        return f"Error searching flights: {str(e)}"
