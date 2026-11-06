"""Thin ADK Runner integration; no external API calls occur at import time."""
from __future__ import annotations

import asyncio
from functools import lru_cache

from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

AGENTS = {
    "assistant": ("personal_ai_assistant", "personal_ai_assistant"),
    "smartstudy": ("smartstudy_multi_agent", "final_plan_agent"),
}


@lru_cache(maxsize=2)
def build_runtime(mode: str) -> tuple[Runner, InMemorySessionService]:
    if mode == "assistant":
        from personal_ai_assistant.agent import root_agent
    elif mode == "smartstudy":
        from smartstudy_multi_agent.agent import root_agent
    else:
        raise ValueError("Unknown agent")
    name, _ = AGENTS[mode]
    service = InMemorySessionService()
    runner = Runner(agent=root_agent, app_name=name, session_service=service)
    return runner, service


async def run_query(mode: str, user_id: str, session_id: str, message: str) -> str:
    """Execute one complete ADK turn; only reveal the final user-facing text."""
    runner, sessions = build_runtime(mode)
    app_name, expected_author = AGENTS[mode]
    session = await sessions.get_session(
        app_name=app_name, user_id=user_id, session_id=session_id
    )
    if session is None:
        await sessions.create_session(
            app_name=app_name, user_id=user_id, session_id=session_id
        )

    user_content = types.Content(role="user", parts=[types.Part(text=message)])
    response = ""
    async for event in runner.run_async(
        user_id=user_id, session_id=session_id, new_message=user_content
    ):
        if not event.content or not event.content.parts:
            continue
        parts = [part.text for part in event.content.parts if getattr(part, "text", None)]
        if not parts:
            continue
        candidate = "\n".join(parts).strip()
        if event.author == expected_author:
            response = candidate
        elif not response and event.is_final_response():
            response = candidate

    if not response:
        raise RuntimeError("The agent completed without a user-facing reply.")
    return response
