import os

from ddgs import DDGS
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

load_dotenv()

os.environ.setdefault("OPENAI_API_KEY", "ollama")
os.environ.setdefault("OPENAI_BASE_URL", "http://localhost:11434/v1")

local_model = os.getenv("LOCAL_MODEL", "gemma4:latest")
fallback_model = os.getenv("OPENAI_FALLBACK_MODEL", local_model)


def get_adk_info() -> str:
    """Return a short overview of Google's Agent Development Kit."""
    return (
        "Google Agent Development Kit (ADK) is an open-source framework for "
        "building AI agents. The SDK is available in Python, Go, Java, and TypeScript."
    )


def web_search(query: str) -> str:
    """Search the web for current information, news, weather, or facts."""
    results = DDGS().text(query, max_results=3)
    if not results:
        return "No search results found."
    return "\n\n".join(
        f"Title: {result['title']}\nURL: {result['href']}\nSnippet: {result['body']}"
        for result in results
    )


root_agent = Agent(
    name="fastapi_sample_agent",
    model=LiteLlm(
        model=f"openai/{local_model}",
        fallbacks=[f"openai/{fallback_model}"],
    ),
    description="A helpful assistant powered by a local Ollama model.",
    instruction=(
        "You are a helpful assistant. Use get_adk_info when asked about Google ADK. "
        "Use web_search for current events or unfamiliar topics."
    ),
    tools=[get_adk_info, web_search],
)
