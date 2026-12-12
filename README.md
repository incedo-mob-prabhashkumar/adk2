# Google ADK notebooks

This workspace contains two Google Agent Development Kit (ADK) notebooks:

- `agentadk1.ipynb` builds an agent that uses a local Ollama model.
- `agentadkday2.ipynb` builds agents with the Gemini API.
- `fastapi_agent/` exposes an ADK agent with the same ADK-info and web-search
  tools as `agentadk1.ipynb` through a local FastAPI service.

## Set up a local Python environment

From the workspace folder, create and activate a virtual environment in
PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

In VS Code, open the notebook and select the `.venv` Python environment as its
kernel. The notebooks also contain package-install cells; these can be used
instead if you are running in a hosted notebook environment.

## Configure Gemini for `agentadkday2.ipynb`

For local use, make a private environment file from the checked-in template:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace the `GOOGLE_API_KEY` placeholder with a key from
[Google AI Studio](https://aistudio.google.com/apikey). The notebook loads
`.env` and checks for `GOOGLE_API_KEY` before creating Gemini agents. Never
commit `.env` or share its contents.

In Kaggle, add the key as a Kaggle Secret named `GOOGLE_API_KEY` and enable it
for the notebook instead of creating a local `.env` file.

## Configure Ollama for `agentadk1.ipynb`

Install and start [Ollama](https://ollama.com/), then download the model used
by the notebook:

```powershell
ollama pull gemma4:latest
```

The notebook expects Ollama's OpenAI-compatible endpoint at
`http://localhost:11434/v1` and uses `gemma4:latest`. Its setup cell currently
sets `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `LOCAL_MODEL`, and
`OPENAI_FALLBACK_MODEL` directly, so those values in `.env` do not override the
cell. The `.env.example` values also document the local settings written to
`sample_agent/.env` by the notebook.

## Run the FastAPI sample agent

From the workspace root, copy `.env.example` to `.env` if you have not already,
then start Ollama and pull the configured model. With the virtual environment
active, start the API:

```powershell
python -m pip install -r fastapi_agent/requirements.txt
python -m uvicorn fastapi_agent.api:app --reload --host 127.0.0.1 --port 8000
```

The API is intended for local development and has no authentication. Check
`http://127.0.0.1:8000/health` for service health, or open
`http://127.0.0.1:8000/docs` to try the endpoints.

Send a message to `POST http://127.0.0.1:8000/chat`:

```json
{
  "message": "What is Google ADK, and what are the latest updates?",
  "user_id": "local-user"
}
```

The response includes a `session_id`. Pass that ID with the same `user_id` in
subsequent requests to continue the conversation. Sessions are held in memory
and are lost when the service restarts.

## Run the notebooks

Run notebook cells in order, one at a time. Avoid **Run All**: the notebooks
warn that rapid model calls can hit request-per-minute limits and return
`429` errors.
