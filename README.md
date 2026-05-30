# ✈ Agentic AI Travel Planning Assistant

> **Domain:** Travel/Tourism  
> **Tech Stack:** Python · LangChain · Agentic AI · Streamlit · Open-Meteo API

An intelligent, automated travel planning system that uses a LangChain ReAct agent to autonomously create complete trip itineraries — handling flights, hotels, attractions, weather, and budget estimation in one go.

---

## 🚀 Features

| Feature | Description |
|---|---|
| ✈ Flight Search | Filters flights by source/destination, sorts by price/speed |
| 🏨 Hotel Recommendation | Matches hotels by city, budget, and rating |
| 🗺 Places Discovery | Day-wise POI planning from curated dataset |
| 🌤 Live Weather | Real-time forecasts via Open-Meteo API (free, no key) |
| 💰 Budget Estimator | Flight + hotel + local expenses breakdown |
| 🤖 Agentic AI | LangChain ReAct agent orchestrates all 5 tools autonomously |

---

## 📁 Project Structure

```
travel_agent/
├── app.py                  # Streamlit UI
├── requirements.txt
├── data/
│   ├── flights.json        # 18 sample flight records
│   ├── hotels.json         # 17 sample hotel records
│   └── places.json         # 24 tourist attractions
├── tools/
│   ├── flight_tool.py      # LangChain @tool: flight search
│   ├── hotel_tool.py       # LangChain @tool: hotel recommendation
│   ├── places_tool.py      # LangChain @tool: places discovery
│   ├── weather_tool.py     # LangChain @tool: Open-Meteo weather
│   └── budget_tool.py      # LangChain @tool: budget estimation
└── agent/
    └── travel_agent.py     # ReAct agent + AgentExecutor
```

---

## ⚙ Setup & Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set OpenAI API Key (optional)
```bash
export OPENAI_API_KEY="sk-..."
# OR create a .env file:
echo "OPENAI_API_KEY=sk-..." > .env
```

### 3. Launch the App
```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## 🎯 Usage

### With OpenAI API Key (Full AI Mode)
1. Enter your OpenAI API key in the sidebar.
2. Type a travel query like:
   - *"Plan a 3-day trip from Delhi to Goa in February"*
   - *"5-day trip from Mumbai to Goa with ₹30,000 budget"*
3. Click **Plan Trip**.

The LangChain ReAct agent will call all 5 tools and synthesize a complete itinerary.

### Without API Key (Demo Mode)
All 5 tools run directly — you still get real weather data, flight options, hotel recommendations, places, and a budget breakdown. No AI narration, but fully functional.

---

## 🔧 How the Agent Works

```
User Query
    ↓
LangChain ReAct Agent
    ├── Thought: "I need flight info"
    ├── Action: search_flights(Delhi → Goa, cheapest)
    ├── Observation: [flight options]
    ├── Thought: "Now I need a hotel"
    ├── Action: recommend_hotels(Goa, budget=5000)
    ├── Observation: [hotel options]
    ├── Action: discover_places(Goa, all, 3 days)
    ├── Action: get_weather_forecast(Goa, 3 days)
    ├── Action: estimate_budget(Goa, 4800, 3200, 3)
    └── Final Answer: Complete structured itinerary
```

---

## 📊 Sample Output

```
✈ Your 3-Day Trip to Goa (Feb 12–14)

Flight Selected:
- SpiceJet (₹4,200) – Departs Delhi at 18:00

Hotel Booked:
- Sea View Resort (₹3,200/night, 4⭐)

Weather:
- Day 1: Warm & Sunny ☀ (High: 32°C)
- Day 2: Partly Cloudy 🌤 (High: 30°C)
- Day 3: Pleasant 🌤 (High: 31°C)

Day-wise Itinerary:
- Day 1: Baga Beach, Basilica of Bom Jesus
- Day 2: Fort Aguada, Old Goa Heritage Walk
- Day 3: Water Sports at Calangute, Candolim Beach

Budget Breakdown:
- Flights (return): ₹8,400
- Hotel (2 nights): ₹6,400
- Food & Local: ₹4,500
─────────────────────
Total: ₹19,300
```

---

## 📚 References

- [LangChain Docs](https://docs.langchain.com/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [Open-Meteo Weather API](https://open-meteo.com/)

---

## 📝 Notes

- JSON datasets can be extended with more cities/flights/hotels.
- To add more cities to weather, add lat/lon in `tools/weather_tool.py`.
- The agent uses `gpt-4o-mini` by default for cost efficiency. Switch to `gpt-4o` for richer narratives.
