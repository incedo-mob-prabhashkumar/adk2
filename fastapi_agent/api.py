from fastapi import FastAPI, HTTPException
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from pydantic import BaseModel, Field

from .agent import root_agent

APP_NAME = "fastapi_sample_agent"

session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=session_service,
)

app = FastAPI(title="Google ADK FastAPI Sample")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    user_id: str = Field(default="local-user", min_length=1, max_length=128)
    session_id: str | None = None


class ChatResponse(BaseModel):
    user_id: str
    session_id: str
    response: str


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    session_id = request.session_id
    if session_id is None:
        session = await session_service.create_session(
            app_name=APP_NAME,
            user_id=request.user_id,
        )
        session_id = session.id
    else:
        session = await session_service.get_session(
            app_name=APP_NAME,
            user_id=request.user_id,
            session_id=session_id,
        )
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")

    content = types.Content(
        role="user",
        parts=[types.Part(text=request.message)],
    )
    response_text = ""
    async for event in runner.run_async(
        user_id=request.user_id,
        session_id=session_id,
        new_message=content,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            response_text = "".join(
                part.text for part in event.content.parts if part.text
            )

    if not response_text:
        raise HTTPException(
            status_code=502,
            detail="The agent did not return a text response",
        )

    return ChatResponse(
        user_id=request.user_id,
        session_id=session_id,
        response=response_text,
    )
