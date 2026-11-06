# Agent Studio — Google ADK Workshop Agents

**Two Google Agent Development Kit projects, one shareable AI web app.**

This repository began as two projects for the NPTEL workshop **Beyond Chatbots: Building AI Agents with Google ADK**. It now includes a FastAPI backend and a responsive frontend with safely formatted AI replies so you can use both agents through a URL. No Google Cloud deployment required.

## What's inside

| Agent | Model | What it does |
| --- | --- | --- |
| Personal Assistant | Groq-hosted `qwen/qwen3.8-27b` (configurable) | DDGS web search, safe calculator, text statistics, multi-tool requests |
| SmartStudy | Gemini `gemini-3.5-flash-lite` (configurable) | Coordinator, planner, 3 parallel specialists, draft writer, two review/revision rounds, final study plan |

**Note:** The configured model IDs are the IDs from the original workshop project. Availability, pricing, and free quotas can change. Select other provider-supported IDs via `.env` if required.

## Project structure

```text
.
├── personal_ai_assistant/          # Workshop agent 1, tools, tests
│   ├── agent.py
│   └── arithmetic.py
├── smartstudy_multi_agent/        # Workshop agent 2, orchestration
│   └── agent.py
├── webapp/
│   ├── app.py                     # Public FastAPI facade, safeguards
│   ├── engine.py                  # Google ADK Runner integration
│   └── static/                    # Responsive one-page frontend
├── tests/                         # HTTP and calculator unit tests
├── .env.example                   # Key/configuration template
├── render.yaml                    # Render free Blueprint
└── requirements.txt               # Deployment dependencies
```

## Run locally (Windows PowerShell)

1. Clone your repo, or extract this folder over your existing clone on a new Git branch.
2. Open it in VS Code and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

3. Open `.env` and enter your real `GROQ_API_KEY` and `GOOGLE_API_KEY` (get both only from their official provider consoles). Set `APP_ACCESS_CODE` for a private demo. **Do not commit `.env`.**
4. Start the app:

```powershell
python -m uvicorn webapp.app:app --host 127.0.0.1 --port 8765
```

5. Visit **http://127.0.0.1:8765**. Select Personal Assistant or SmartStudy. SmartStudy may take longer due to multiple sequential model calls.

Health: `GET /health` | Configuration flags (never secrets): `GET /api/status` | Chat: `POST /api/chat`.

### Check before pushing

```powershell
pip install -r requirements-dev.txt
pytest -q
python -m compileall -q personal_ai_assistant smartstudy_multi_agent webapp
```

> The tests cover REST wiring using a stubbed model, and safe arithmetic. Real API calls are **not** tested by them; try each agent locally with provider keys before deploying.

## Publish on Render's free plan

The web frontend is served by the **same backend**, so no Vercel deployment is necessary for the first live link.

1. Push these code changes to your **existing GitHub repository**. Verify `.env` has **not** been staged or uploaded.
2. Sign in to Render. Choose **New > Blueprint**, connect this repository, and select `render.yaml`.
3. Confirm it uses the `free` plan. Set `GROQ_API_KEY`, `GOOGLE_API_KEY`, and a strong `APP_ACCESS_CODE` as environment variables. The Blueprint generates `SESSION_SIGNING_KEY` automatically.
4. Deploy and open the Render URL, typically of the form `https://<your-service>.onrender.com` (the exact URL is assigned by Render).
5. Verify `/health`, then use both agents in the browser. **Send your access code separately** to people you invite to use the demo.

Alternatively use Render's normal **New > Web Service** workflow, with build `pip install -r requirements.txt` and start `uvicorn webapp.app:app --host 0.0.0.0 --port $PORT`.

### Free-tier limitations and responsible public access

- Render free services can sleep after inactivity; first visit may be slow. Render also enforces free bandwidth and build limits; check current billing rules before using a public link. No hosting provider can guarantee zero costs in every scenario.
- Agent session state and basic request limits are in memory; both reset on restart/sleep. Chats are **not durable**. The web UI also resets its displayed history on reload.
- APIs from Groq and Gemini have changing free-tier availability, quotas and rate limits. A successful Render deployment does **not** guarantee a working model if provider access is unavailable.
- Protect your API quota by setting `APP_ACCESS_CODE`. The in-memory IP rate limit (`RATE_LIMIT_PER_HOUR`) is just a best-effort demo safeguard and **not** equivalent to production-grade authentication or billing protection.
- This is a small demonstration, not a production multi-tenant app. For unrestricted public access, add persistent identity, an external rate limiter, provider quota controls and abuse monitoring.
- The original Google ADK development API server is **not** exposed publicly: only this project's bounded `/api/chat` endpoint is reachable.
- The application does not intentionally save prompts on disk. Model providers receive submitted prompts, subject to their own policies; do not enter secrets or highly sensitive personal information.

## Continue editing and push to GitHub

```powershell
git checkout -b feature/deployable-adk-studio
git add .
git status  # verify .env is NOT present
git commit -m "Turn ADK workshop agents into deployable web app"
git push -u origin feature/deployable-adk-studio
```

Open a pull request and merge it into `main`, or push to `main` directly if that is your preferred workflow. Then Render can automatically deploy from the connected branch on future pushes.

## Original workshop learning goals

- **Task 1:** tool-enabled general assistant with search, calculator and text analyzer.
- **Task 2:** sequential coordination, parallel specialist analysis and a revision loop to compose a personalized plan.

This work preserves those architectures while adding browser access, API wrapping, safer calculations and a dynamic study-plan duration.

## Verification scope

Local HTTP endpoint tests and code syntax checks have passed. The real ADK model calls have **not** been exercised with live Groq or Gemini credentials in this build environment, and no Render deployment has yet been performed. You should test the keys and workflow locally, then deploy.
