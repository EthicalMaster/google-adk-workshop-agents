"""NPTEL workshop personal assistant, with safe arithmetic evaluation."""
from __future__ import annotations

import os

from .arithmetic import safe_arithmetic
from ddgs import DDGS
from google.adk.agents.llm_agent import Agent
from google.adk.integrations.openai import OpenAILlm


def web_search(search_query: str) -> dict:
    """Search for recent online information and return up to five sources."""
    if len(search_query) > 300:
        return {"status": "error", "message": "Search query is too long."}
    try:
        results = DDGS().text(search_query, max_results=5)
        return {
            "status": "success",
            "query": search_query,
            "results": [
                {"title": r.get("title", ""), "body": r.get("body", ""), "url": r.get("href", "")}
                for r in (results or [])
            ],
        }
    except Exception:
        return {"status": "error", "query": search_query, "message": "Search is temporarily unavailable."}


def calculator(expression: str) -> dict:
    """Evaluate basic arithmetic, e.g. 12500 * 18 / 100, safely."""
    try:
        return {"status": "success", "expression": expression, "result": safe_arithmetic(expression)}
    except (ValueError, SyntaxError, TypeError, ZeroDivisionError, OverflowError) as exc:
        return {"status": "error", "message": str(exc)}


def text_analyzer(text: str) -> dict:
    """Count characters, whitespace-separated words, and sentence punctuation."""
    if len(text) > 10000:
        return {"status": "error", "message": "Text is too long (10,000 character limit)."}
    return {
        "status": "success",
        "character_count": len(text),
        "word_count": len(text.split()),
        "sentence_count": sum(char in ".!?" for char in text),
    }


groq_model = OpenAILlm(
    model=os.environ.get("GROQ_MODEL", "qwen/qwen3.8-27b"),
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
)

root_agent = Agent(
    name="personal_ai_assistant",
    model=groq_model,
    description="A personal AI assistant with search, arithmetic and text-analysis tools.",
    instruction="""
You are a useful, accurate Personal AI Assistant.
Pick the correct tools for each user message, using more than one if needed.
Use web_search for recent information and link to its returned sources when relevant.
Use calculator for arithmetic, percentages and numerical expressions.
Use text_analyzer for text length, word count and sentence statistics.
Never claim to have searched if no search tool was called.
When a tool fails, explain the limitation rather than inventing a result.
Keep your final answer clear and concise. Do not reveal internal reasoning.
""",
    tools=[web_search, calculator, text_analyzer],
)
