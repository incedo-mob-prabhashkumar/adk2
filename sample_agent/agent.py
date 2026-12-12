import os
from ddgs import DDGS
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

def web_search(query: str) -> str:
    """Searches the web for current information, news, weather, or facts.

    Args:
        query: The search query string to look up online.
    """
    results = DDGS().text(query, max_results=3)
    if not results:
        return "No search results found."
    return "\n\n".join(
        f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}"
        for r in results
    )

local_model = os.getenv("LOCAL_MODEL", "gemma4:latest")

root_agent = Agent(
    name="sample_agent",
    model=LiteLlm(model=f"openai/{local_model}"),
    description="A helpful assistant powered by local Ollama.",
    instruction="You are a helpful assistant. Use web_search when asked about current events or unfamiliar topics.",
    tools=[web_search],
)
