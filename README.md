<div align="center">

<img src="docs/readme-assets/banner.svg" width="100%" alt="AGENT STUDIO — Two agents. One browser workspace.">

# AGENT STUDIO

**Two agents. One browser workspace.**

![Status](https://img.shields.io/badge/status-Workshop%20demonstration-e4c479?style=flat-square) [![Last commit](https://img.shields.io/github/last-commit/EthicalMaster/google-adk-workshop-agents?style=flat-square)](https://github.com/EthicalMaster/google-adk-workshop-agents/commits/main)

Python · Google ADK · FastAPI · Groq · Gemini

</div>

---

## Overview

Two projects from the NPTEL Google ADK workshop, wrapped in a responsive FastAPI web application. One agent uses tools for general requests; the other coordinates specialists to create a study plan.

## Capabilities

| Area | Details |
|---|---|
| **Personal Assistant** | Search, safe arithmetic and text statistics with configurable model access. |
| **SmartStudy** | Coordinator, planner, three parallel specialists, draft writer and two revision rounds. |
| **Web facade** | Bounded chat API, configuration status, optional access code and responsive UI. |
| **Verification** | Stubbed HTTP tests and calculator tests independent of live provider credentials. |

## Architecture

```mermaid
flowchart TD
  A[Browser] --> B[FastAPI facade]
  B --> C[ADK runner]
  C --> D[Personal assistant]
  D --> E[Search calculator and text tools]
  C --> F[SmartStudy coordinator]
  F --> G[Planner]
  G --> H[Parallel specialists]
  H --> I[Draft and review loop]
  I --> J[Final study plan]
```

*Conceptual flow, not a screenshot, performance graph or proof of live integration.*

## Quick start and verification

Python 3.11 and provider credentials for live inference.

```powershell
git clone https://github.com/EthicalMaster/google-adk-workshop-agents.git
cd google-adk-workshop-agents
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Set provider keys and a private demo access code
.\.venv\Scripts\python.exe -m uvicorn webapp.app:app --host 127.0.0.1 --port 8765
```
Open <http://127.0.0.1:8765>. Endpoints: `GET /health`, `GET /api/status`, `POST /api/chat`. Install `requirements-dev.txt` and run `pytest -q` through the venv. For Render use [render.yaml](render.yaml), set keys and access code as environment variables, and verify both agents.

## Repository map

| Path | Responsibility |
|---|---|
| `personal_ai_assistant/` | Tool-enabled assistant and arithmetic |
| `smartstudy_multi_agent/` | Multi-agent workflow |
| `webapp/` | FastAPI facade, runner and static UI |
| `tests/` | API and arithmetic regression tests |

## Boundaries and release notes

- Memory-only sessions and request limits reset on restart. This is a demo, not hardened multi-tenant hosting.
- Provider model identifiers and quotas may change; live calls need real credentials and separate checks.

## Documentation

- [Personal agent](personal_ai_assistant/README.md)
- [SmartStudy agent](smartstudy_multi_agent/README.md)
- [Deployment blueprint](render.yaml)

## Repository activity

[Commit history](https://github.com/EthicalMaster/google-adk-workshop-agents/commits/main) · [Pulse / activity graph](https://github.com/EthicalMaster/google-adk-workshop-agents/pulse) · [Issues](https://github.com/EthicalMaster/google-adk-workshop-agents/issues)

## License

No root license file was visible in the reviewed tree. Do not assume unrestricted redistribution. Third-party components retain their own terms.

<details>
<summary>Previous README and documentation provenance</summary>

[Original README at the reviewed revision](https://github.com/EthicalMaster/google-adk-workshop-agents/blob/522eb092123c9af13cf2b9eb3cb886df3c711cf5/README.md). The previous file remains in Git history, including detailed historical commands and release notes. This overview reflects the inspected default branch, not unpublished local work.

</details>

---

<div align="center"><sub>ETHICALMASTER · DOCUMENTATION SERIES / 06</sub></div>
