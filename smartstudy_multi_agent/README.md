# SmartStudy Multi-Agent Planner

NPTEL workshop Task 2, "Beyond Chatbots: Building AI Agents with Google ADK".

An ADK `SequentialAgent` runs a coordinator, planner, three `ParallelAgent` specialists (topics, practice, schedule), a draft writer, a two-iteration `LoopAgent` reviewer and a final writer. It now generates plans of the requested length instead of hardcoding 10 days.

Requires `GOOGLE_API_KEY` and optionally `GEMINI_MODEL`. Note: every full plan makes multiple LLM requests; free API quotas can be reached quickly.
