import importlib
import sys
from types import ModuleType

import pytest
from fastapi.testclient import TestClient

api = importlib.import_module("webapp.app")
client = TestClient(api.app)


def test_home_and_health():
    assert client.get("/").status_code == 200
    assert "ADK / Agent Studio" in client.get("/").text
    assert client.get("/health").json()["status"] == "ok"


def test_status_has_no_secrets():
    result = client.get("/api/status")
    assert result.status_code == 200
    assert set(result.json()) == {"assistant_ready", "smartstudy_ready", "access_code_required"}


def test_reject_invalid_agent():
    result = client.post("/api/chat", json={"agent": "unknown", "message": "Hi"})
    assert result.status_code == 422


def test_reject_oversized_message():
    result = client.post("/api/chat", json={"agent": "assistant", "message": "a" * 5001})
    assert result.status_code == 422


def test_successful_chat_with_stubbed_agent(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "unused-fake-test-key")
    monkeypatch.setattr(api, "CODE", "")
    monkeypatch.setattr(api, "RATE_LIMIT", 120)
    api.hits.clear()

    fake = ModuleType("webapp.engine")

    async def run_query(mode, user_id, session_id, message):
        assert mode == "assistant"
        assert message == "Hello"
        assert len(user_id) >= 32 and len(session_id) >= 8
        return "Hello from ADK"

    fake.run_query = run_query
    monkeypatch.setitem(sys.modules, "webapp.engine", fake)
    response = client.post("/api/chat", json={"agent": "assistant", "message": "Hello"})
    assert response.status_code == 200, response.text
    assert response.json()["reply"] == "Hello from ADK"
    assert "adk_visitor" in response.cookies


def test_access_code(monkeypatch):
    monkeypatch.setattr(api, "CODE", "strong-demo-code")
    monkeypatch.setattr(api, "RATE_LIMIT", 120)
    api.hits.clear()
    response = client.post("/api/chat", json={"agent": "assistant", "message": "Hi"})
    assert response.status_code == 401
