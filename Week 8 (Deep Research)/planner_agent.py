from pydantic import BaseModel, Field
from agents import Agent
from provider import MODEL
import os
from dotenv import load_dotenv
load_dotenv(override=True)

HOW_MANY_SEARCHES = int(os.getenv("HOW_MANY_SEARCHES", 3))

INSTRUCTIONS = f"""
You are a research planner. Given a research question, come up with at most {HOW_MANY_SEARCHES}
web searches that together answer it. Do not answer the question yourself.
Each search must cover a different angle; no two searches may overlap.
The question may be in Arabic: write the search terms in whatever language finds the best sources
(usually English).
"""


class WebSearchItem(BaseModel):
    reason: str = Field(description="Your reasoning for why this search is important to the query.")
    query: str = Field(description="The search term to use for the web search.")


class WebSearchPlan(BaseModel):
    searches: list[WebSearchItem] = Field(description="A list of web searches to perform to best answer the query.")


planner_agent = Agent(name="Planner Agent", instructions=INSTRUCTIONS, model=MODEL, output_type=WebSearchPlan)
