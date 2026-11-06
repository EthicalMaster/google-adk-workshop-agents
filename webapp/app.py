"""Self-hosted HTTP+web UI facade for two Google ADK workshop agents.

IMPORTANT: The ADK development API server is deliberately NOT exposed publicly.
This app only exposes the bounded text-chat endpoint and a static web page.
"""
from __future__ import annotations

import asyncio
from collections import defaultdict, deque
import logging
import os
from pathlib import Path
import re
import secrets
from time import monotonic

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from itsdangerous import BadSignature, URLSafeTimedSerializer
from pydantic import BaseModel, Field

load_dotenv()

BASE = Path(__file__).resolve().parent
app = FastAPI(title="ADK Agent Studio", docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/assets", StaticFiles(directory=BASE / "static"), name="assets")

SIGNING_KEY = os.getenv("SESSION_SIGNING_KEY") or secrets.token_urlsafe(32)
signer = URLSafeTimedSerializer(SIGNING_KEY, salt="adk-studio-visitor-v1")
CODE = os.getenv("APP_ACCESS_CODE", "")
WINDOW_SECONDS = 60 * 60
RATE_LIMIT = max(1, min(120, int(os.getenv("RATE_LIMIT_PER_HOUR", "12"))))
# In-memory rate limits are best-effort, reset when Render's free instance sleeps.
hits: dict[str, deque[float]] = defaultdict(deque)
locks: dict[str, asyncio.Lock] = {}
logger = logging.getLogger(__name__)
VALID_SESSION = re.compile(r"^[A-Za-z0-9_-]{8,100}$")


class ChatRequest(BaseModel):
    agent: str = Field(pattern=r"^(assistant|smartstudy)$")
    message: str = Field(min_length=1, max_length=5000)
    session_id: str | None = Field(default=None, max_length=100)


@app.get("/")
async def home() -> FileResponse:
    return FileResponse(BASE / "static" / "index.html")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "adk-agent-studio"}


@app.get("/api/status")
async def status() -> dict:
    return {
        "assistant_ready": bool(os.getenv("GROQ_API_KEY")),
        "smartstudy_ready": bool(os.getenv("GOOGLE_API_KEY")),
        "access_code_required": bool(CODE),
    }


def _visitor(request: Request) -> tuple[str, bool]:
    encoded = request.cookies.get("adk_visitor")
    if encoded:
        try:
            value = signer.loads(encoded, max_age=60 * 60 * 24 * 7)
            if isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_-]{32,80}", value):
                return value, False
        except BadSignature:
            pass
    return secrets.token_urlsafe(32), True


def _check_quota(request: Request) -> None:
    # A best-effort safeguard; not a distributed or tamper-proof rate limiter.
    address = request.client.host if request.client else "unknown"
    now = monotonic()
    queue = hits[address]
    while queue and queue[0] <= now - WINDOW_SECONDS:
        queue.popleft()
    if len(queue) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Demo request limit reached. Try again later.")
    queue.append(now)
    if len(hits) > 20000:
        hits.clear()


@app.post("/api/chat")
async def chat(body: ChatRequest, request: Request, response: Response) -> dict:
    _check_quota(request)
    if CODE and not secrets.compare_digest(request.headers.get("X-App-Access-Code", ""), CODE):
        raise HTTPException(status_code=401, detail="Incorrect access code.")
    if body.agent == "assistant" and not os.getenv("GROQ_API_KEY"):
        raise HTTPException(status_code=503, detail="The assistant is not configured on this server.")
    if body.agent == "smartstudy" and not os.getenv("GOOGLE_API_KEY"):
        raise HTTPException(status_code=503, detail="SmartStudy is not configured on this server.")
    session_id = body.session_id or secrets.token_urlsafe(24)
    if not VALID_SESSION.fullmatch(session_id):
        raise HTTPException(status_code=422, detail="Invalid session ID.")

    visitor_id, new_cookie = _visitor(request)
    lock_key = f"{body.agent}:{visitor_id}:{session_id}"
    lock = locks.setdefault(lock_key, asyncio.Lock())
    if len(locks) > 10000:
        locks.clear()
        locks[lock_key] = lock
    try:
        async with lock:
            from .engine import run_query  # lazy import: health works without API keys
            text = await run_query(body.agent, visitor_id, session_id, body.message)
    except Exception as exc:
        logger.error("Agent request failed: %s", type(exc).__name__)
        raise HTTPException(
            status_code=502,
            detail="The agent couldn't complete this request. Verify model access, provider quota, and server logs.",
        ) from None

    if new_cookie:
        response.set_cookie(
            "adk_visitor", signer.dumps(visitor_id),
            httponly=True, samesite="lax",
            secure=request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https",
            max_age=7 * 24 * 60 * 60,
        )
    return {"agent": body.agent, "session_id": session_id, "reply": text}
