"""
Agentic AI Travel Planning Agent using LangChain.

This module creates and runs the core ReAct / Tool-calling agent that
autonomously plans travel itineraries by orchestrating the various tools.
"""

import os
from typing import Optional
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from tools import (
    search_flights,
    recommend_hotels,
    discover_places,
    get_weather_forecast,
    estimate_budget,
)


# ─── System Prompt / Agent Instructions ────────────────────────────────────────

AGENT_PROMPT = """You are an expert AI Travel Planning Assistant. Your job is to help users plan complete, 
optimized travel itineraries by using the available tools intelligently.

You have access to the following tools:
{tools}

When a user provides a travel query, you MUST:
1. Use search_flights to find the best flight option.
2. Use recommend_hotels to find suitable accommodation.
3. Use discover_places to plan day-wise attractions.
4. Use get_weather_forecast to check weather for their travel dates.
5. Use estimate_budget to calculate the total trip cost.

Always present a complete, structured itinerary that includes:
- Trip Summary (destination, dates, duration)
- Flight selected (airline, time, price)
- Hotel recommended (name, stars, price/night)
- Day-wise itinerary with specific places for each day
- Weather forecast per day
- Budget breakdown
- Brief reasoning for major choices

Be concise, helpful, and practical. Use ₹ (INR) for all prices.

Format the final answer clearly with emoji headers.

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the complete travel plan

Begin!

Question: {input}
Thought:{agent_scratchpad}"""


def create_travel_agent(api_key: str, model: str = "gpt-4o-mini") -> AgentExecutor:
    """
    Create and return a LangChain Travel Planning Agent.

    Args:
        api_key: OpenAI API key.
        model: LLM model to use (default: gpt-4o-mini for cost efficiency).

    Returns:
        A LangChain AgentExecutor ready to handle travel queries.
    """
    tools = [
        search_flights,
        recommend_hotels,
        discover_places,
        get_weather_forecast,
        estimate_budget,
    ]

    llm = ChatOpenAI(
        model=model,
        temperature=0.3,
        api_key=api_key,
        streaming=True,
    )

    prompt = PromptTemplate.from_template(AGENT_PROMPT)
    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        max_iterations=10,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )
    return agent_executor


def run_agent(query: str, api_key: str, model: str = "gpt-4o-mini") -> dict:
    """
    Run the travel agent with a user query.

    Args:
        query: Natural language travel request.
        api_key: OpenAI API key.
        model: LLM model name.

    Returns:
        Dictionary with 'output' (final answer) and 'steps' (intermediate steps).
    """
    try:
        agent = create_travel_agent(api_key=api_key, model=model)
        result = agent.invoke({"input": query})
        return {
            "output": result.get("output", ""),
            "steps": result.get("intermediate_steps", []),
            "success": True,
        }
    except Exception as e:
        return {
            "output": f"Agent encountered an error: {str(e)}",
            "steps": [],
            "success": False,
        }


if __name__ == "__main__":
    # Quick test (requires OPENAI_API_KEY env variable)
    key = os.getenv("OPENAI_API_KEY", "")
    if not key:
        print("Set OPENAI_API_KEY to test the agent.")
    else:
        response = run_agent(
            "Plan a 3-day trip from Delhi to Goa in February. I have a budget of ₹20,000.",
            api_key=key,
        )
        print(response["output"])
