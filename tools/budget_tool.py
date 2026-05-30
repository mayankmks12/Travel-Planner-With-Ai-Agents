"""
Budget Estimation Tool for the AI Travel Planning Agent.
Calculates total trip cost based on flights, hotels, and daily local expenses.
"""

from langchain.tools import tool


# Estimated daily local expenses (food + local transport + misc) per city in INR
DAILY_LOCAL_EXPENSES = {
    "goa": 1500,
    "mumbai": 2000,
    "delhi": 1800,
    "bangalore": 1700,
    "kolkata": 1200,
    "chennai": 1400,
    "hyderabad": 1500,
    "jaipur": 1300,
    "agra": 1200,
    "varanasi": 1000,
}


@tool
def estimate_budget(
    destination: str,
    flight_cost: int,
    hotel_cost_per_night: int,
    num_days: int,
    num_travelers: int = 1,
) -> str:
    """
    Estimate the total budget for a trip.

    Args:
        destination: Destination city (e.g., 'Goa').
        flight_cost: One-way flight cost per person in INR.
        hotel_cost_per_night: Hotel cost per night in INR.
        num_days: Duration of the trip in days.
        num_travelers: Number of travelers (default: 1).

    Returns:
        A detailed budget breakdown as a formatted string.
    """
    try:
        dest_key = destination.lower().strip()
        local_daily = DAILY_LOCAL_EXPENSES.get(dest_key, 1500)

        # Calculate costs
        total_flight = flight_cost * num_travelers * 2  # return trip
        num_nights = num_days - 1 if num_days > 1 else num_days
        total_hotel = hotel_cost_per_night * num_nights
        total_local = local_daily * num_days * num_travelers
        grand_total = total_flight + total_hotel + total_local

        # Build breakdown
        result_lines = [
            f"💰 Budget Breakdown for {num_travelers} traveler(s), {num_days} days in {destination.title()}:\n",
            f"  ✈ Flights (return):        ₹{total_flight:,}",
            f"     → ₹{flight_cost:,} × {num_travelers} person(s) × 2 (return)",
            f"  🏨 Hotel ({num_nights} nights):       ₹{total_hotel:,}",
            f"     → ₹{hotel_cost_per_night:,}/night × {num_nights} nights",
            f"  🍽 Food & Local Travel:     ₹{total_local:,}",
            f"     → ₹{local_daily:,}/day × {num_days} days × {num_travelers} person(s)",
            f"  {'─' * 35}",
            f"  💵 TOTAL ESTIMATED COST:   ₹{grand_total:,}",
            f"\n  📌 Per person total: ₹{grand_total // num_travelers:,}",
            f"  (Estimates are approximate. Activity entry fees and shopping not included.)",
        ]
        return "\n".join(result_lines)

    except Exception as e:
        return f"Error estimating budget: {str(e)}"
