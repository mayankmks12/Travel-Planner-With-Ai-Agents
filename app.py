"""
🌍 Agentic AI Travel Planning Assistant
Built with LangChain + Streamlit

Run: streamlit run app.py
"""

import os
import sys
import json
import streamlit as st

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="✈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Import Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=DM+Sans:wght@300;400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* Hero Header */
    .hero-title {
        font-family: 'Playfair Display', serif;
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #1a73e8 0%, #0d47a1 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.2rem;
    }
    .hero-sub {
        text-align: center;
        color: #555;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }

    /* Cards */
    .info-card {
        background: linear-gradient(135deg, #f0f7ff 0%, #e8f4fd 100%);
        border-left: 4px solid #1a73e8;
        border-radius: 8px;
        padding: 1rem 1.2rem;
        margin: 0.8rem 0;
    }

    /* Result box */
    .result-box {
        background: #fff;
        border: 1px solid #e0e7ef;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 2px 12px rgba(26,115,232,0.07);
    }

    /* Steps expander */
    .step-item {
        background: #f8fafc;
        border-radius: 6px;
        padding: 0.6rem 1rem;
        margin: 0.4rem 0;
        font-size: 0.85rem;
        border-left: 3px solid #4CAF50;
    }

    /* Sidebar */
    .sidebar-header {
        font-family: 'Playfair Display', serif;
        font-size: 1.2rem;
        color: #1a73e8;
        margin-bottom: 1rem;
    }

    /* Quick examples button style */
    .stButton > button {
        background: linear-gradient(135deg, #1a73e8, #0d47a1);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 500;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(26,115,232,0.3);
    }
</style>
""", unsafe_allow_html=True)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def direct_tool_demo(query: str) -> dict:
    """
    Run the travel tools directly (no LLM) to demonstrate the system
    even without an API key. Parses basic info from the query.
    """
    sys.path.insert(0, os.path.dirname(__file__))
    from tools.flight_tool import search_flights
    from tools.hotel_tool import recommend_hotels
    from tools.places_tool import discover_places
    from tools.weather_tool import get_weather_forecast
    from tools.budget_tool import estimate_budget

    q = query.lower()

    # Simple extraction
    cities = ["goa", "mumbai", "delhi", "bangalore", "kolkata", "chennai", "hyderabad"]
    origin = "Delhi"
    destination = "Goa"
    days = 3

    for c in cities:
        if c in q:
            destination = c.title()
            break

    for phrase in ["from ", "leaving "]:
        idx = q.find(phrase)
        if idx != -1:
            for c in cities:
                if c in q[idx:idx+20]:
                    origin = c.title()
                    break

    for d in ["7", "6", "5", "4", "3", "2"]:
        if d + "-day" in q or d + " day" in q:
            days = int(d)
            break

    steps = []
    outputs = []

    # 1. Flights
    flight_result = search_flights.invoke({"source": origin, "destination": destination, "preference": "cheapest"})
    steps.append(("search_flights", f"{origin} → {destination}", flight_result))
    outputs.append(flight_result)

    # 2. Hotels
    hotel_result = recommend_hotels.invoke({"city": destination, "budget_per_night": 5000})
    steps.append(("recommend_hotels", destination, hotel_result))
    outputs.append(hotel_result)

    # 3. Places
    places_result = discover_places.invoke({"city": destination, "place_type": "all", "num_days": days})
    steps.append(("discover_places", destination, places_result))
    outputs.append(places_result)

    # 4. Weather
    weather_result = get_weather_forecast.invoke({"city": destination, "num_days": days})
    steps.append(("get_weather_forecast", destination, weather_result))
    outputs.append(weather_result)

    # 5. Budget (extract flight/hotel cost from results)
    flight_cost = 4800  # default
    hotel_cost = 3200
    try:
        for line in flight_result.split("\n"):
            if "₹" in line and "Price" in line:
                parts = line.split("₹")
                if len(parts) > 1:
                    flight_cost = int("".join(filter(str.isdigit, parts[1].split("|")[0])))
                    break
        for line in hotel_result.split("\n"):
            if "₹" in line and "/night" in line:
                parts = line.split("₹")
                if len(parts) > 1:
                    hotel_cost = int("".join(filter(str.isdigit, parts[1].split("/")[0])))
                    break
    except Exception:
        pass

    budget_result = estimate_budget.invoke({
        "destination": destination,
        "flight_cost": flight_cost,
        "hotel_cost_per_night": hotel_cost,
        "num_days": days,
        "num_travelers": 1,
    })
    steps.append(("estimate_budget", destination, budget_result))
    outputs.append(budget_result)

    # Build combined output
    combined = f"""
## ✈ Your {days}-Day Trip to {destination}

{flight_result}

---

{hotel_result}

---

{places_result}

---

{weather_result}

---

{budget_result}
"""
    return {"output": combined, "steps": steps, "success": True}


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-header">⚙ Configuration</div>', unsafe_allow_html=True)

    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Required for AI-powered itinerary generation. Leave blank to use tool-demo mode.",
    )

    model_choice = st.selectbox(
        "LLM Model",
        ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
        index=0,
        help="gpt-4o-mini is the most cost-efficient option.",
    )

    st.divider()
    st.markdown("**🗺 Quick Examples**")
    examples = [
        "Plan a 3-day trip from Delhi to Goa in February",
        "5-day trip from Mumbai to Goa with ₹30,000 budget",
        "Weekend trip from Bangalore to Goa",
        "7-day trip from Delhi to Mumbai exploring the city",
    ]
    for ex in examples:
        if st.button(ex, key=ex[:30], use_container_width=True):
            st.session_state["query_input"] = ex

    st.divider()
    st.caption("📌 **Supported Cities**")
    st.caption("Goa · Mumbai · Delhi · Bangalore · Kolkata · Chennai · Hyderabad")

    st.divider()
    st.caption("Built with LangChain + Streamlit")
    st.caption("Weather: Open-Meteo API (Free)")


# ─── Main Page ────────────────────────────────────────────────────────────────
st.markdown('<h1 class="hero-title">✈ AI Travel Planner</h1>', unsafe_allow_html=True)
st.markdown('<p class="hero-sub">Agentic AI that plans your perfect trip — flights, hotels, itinerary & budget</p>', unsafe_allow_html=True)

# Input area
col1, col2 = st.columns([5, 1])
with col1:
    query = st.text_area(
        "Describe your trip",
        value=st.session_state.get("query_input", ""),
        placeholder="E.g. Plan a 3-day trip from Delhi to Goa in February with a ₹20,000 budget...",
        height=100,
        label_visibility="collapsed",
    )
with col2:
    st.write("")
    st.write("")
    plan_btn = st.button("🗺 Plan Trip", use_container_width=True, type="primary")

# ─── Run Agent ────────────────────────────────────────────────────────────────
if plan_btn and query.strip():
    with st.spinner("🤖 AI Agent is planning your trip..."):

        if api_key.strip():
            # Use actual LLM agent
            try:
                sys.path.insert(0, os.path.dirname(__file__))
                from agent.travel_agent import run_agent
                result = run_agent(query, api_key=api_key.strip(), model=model_choice)
            except ImportError as e:
                result = {"output": f"Import error: {e}", "steps": [], "success": False}
        else:
            # Demo mode: run tools directly without LLM
            st.info("💡 **Demo Mode** — No API key provided. Running tools directly to show results. Add an OpenAI API key for full AI-generated narratives.", icon="ℹ")
            result = direct_tool_demo(query)

    # ─── Display Results ──────────────────────────────────────────────────────
    if result["success"]:
        st.success("✅ Trip plan ready!")

        # Main output
        with st.container():
            st.markdown('<div class="result-box">', unsafe_allow_html=True)
            st.markdown(result["output"])
            st.markdown('</div>', unsafe_allow_html=True)

        # Agent steps (if LLM was used)
        if result.get("steps"):
            with st.expander("🔍 View Agent Reasoning Steps", expanded=False):
                steps = result["steps"]
                if isinstance(steps[0], tuple):
                    # Demo mode steps: (tool_name, input, output)
                    for i, (tool_name, tool_input, tool_output) in enumerate(steps, 1):
                        st.markdown(f'<div class="step-item">**Step {i}: {tool_name}**<br>Input: `{tool_input}`</div>', unsafe_allow_html=True)
                        with st.expander(f"Output of {tool_name}"):
                            st.text(tool_output)
                else:
                    # LangChain intermediate steps: (AgentAction, observation)
                    for i, (action, observation) in enumerate(steps, 1):
                        st.markdown(f'<div class="step-item">**Step {i}: {action.tool}**<br>Input: `{action.tool_input}`</div>', unsafe_allow_html=True)
                        with st.expander(f"Output of {action.tool}"):
                            st.text(str(observation))

        # Download button
        st.download_button(
            "📥 Download Itinerary",
            data=result["output"],
            file_name="travel_itinerary.md",
            mime="text/markdown",
        )
    else:
        st.error(f"❌ {result['output']}")

elif plan_btn and not query.strip():
    st.warning("Please describe your trip first.")

# ─── Info cards ───────────────────────────────────────────────────────────────
if not (plan_btn and query.strip()):
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="info-card">
        <b>✈ Smart Flight Search</b><br>
        Finds cheapest, fastest, or earliest flights from our dataset.
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="info-card">
        <b>🏨 Hotel Matching</b><br>
        Recommends hotels filtered by city, budget & rating.
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="info-card">
        <b>🌤 Live Weather</b><br>
        Real-time forecasts via Open-Meteo API (no key needed).
        </div>""", unsafe_allow_html=True)

    col4, col5, col6 = st.columns(3)
    with col4:
        st.markdown("""
        <div class="info-card">
        <b>🗺 Day-wise Itinerary</b><br>
        Curated attractions and POIs planned per day.
        </div>""", unsafe_allow_html=True)
    with col5:
        st.markdown("""
        <div class="info-card">
        <b>💰 Budget Estimator</b><br>
        Detailed breakdown of flights, hotel, and daily expenses.
        </div>""", unsafe_allow_html=True)
    with col6:
        st.markdown("""
        <div class="info-card">
        <b>🤖 Agentic AI</b><br>
        LangChain ReAct agent autonomously orchestrates all tools.
        </div>""", unsafe_allow_html=True)
