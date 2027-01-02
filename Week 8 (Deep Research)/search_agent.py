from pydantic import BaseModel, Field
from agents import Agent, ModelSettings
from provider import MODEL, SEARCH_TOOL, PROVIDER

INSTRUCTIONS = """
You are a research assistant. Given a search term, you always call the web search tool first, then
produce a concise summary of the results, less than 300 words. Only report what the pages say,
and list the pages you used as sources with their real title and URL.
"""


class Source(BaseModel):
    title: str = Field(description="The page title.")
    url: str = Field(description="The full URL of the page.")


class SearchResult(BaseModel):
    summary: str = Field(description="Concise summary of the findings.")
    sources: list[Source] = Field(description="The pages the summary is based on.")


# Gemini rejects a forced tool call combined with a JSON answer, so only OpenAI forces it.
settings = ModelSettings(tool_choice="required") if PROVIDER == "openai" else ModelSettings()
tools = [SEARCH_TOOL]

search_agent = Agent(name="Search Agent", instructions=INSTRUCTIONS, tools=tools, model=MODEL,
                     model_settings=settings, output_type=SearchResult)
