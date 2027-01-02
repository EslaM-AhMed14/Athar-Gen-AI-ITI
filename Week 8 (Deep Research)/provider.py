"""Chooses the model provider. PROVIDER=gemini (default) or PROVIDER=openai in .env.

gemini: Gemini models through Google's OpenAI-compatible endpoint, DuckDuckGo for web search.
openai: OpenAI models and OpenAI's hosted WebSearchTool.
Tracing always goes to OpenAI and needs OPENAI_API_KEY; without it the app still runs, untraced.
"""
from agents import AsyncOpenAI, OpenAIChatCompletionsModel, WebSearchTool, function_tool
from ddgs import DDGS
from dotenv import load_dotenv
import os

load_dotenv(override=True)

PROVIDER = os.getenv("PROVIDER", "gemini").lower()

if PROVIDER == "openai":
    MODEL = os.getenv("MODEL_NAME", "gpt-5.4-mini")
else:
    gemini_client = AsyncOpenAI(
        api_key=os.getenv("GEMINI_API_KEY"),
        base_url=os.getenv("BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
    )
    MODEL = OpenAIChatCompletionsModel(model=os.getenv("MODEL_NAME", "gemini-3.5-flash-lite"),
                                       openai_client=gemini_client)


@function_tool
def web_search(query: str) -> list[dict]:
    """Search the web with DuckDuckGo and return the top results (title, url, snippet).

    Args:
        query: The search term.
    """
    results = DDGS().text(query, max_results=6)
    return [{"title": r["title"], "url": r["href"], "snippet": r["body"]} for r in results]


SEARCH_TOOL = WebSearchTool() if PROVIDER == "openai" else web_search
