"""Configurable external LLM API client for BriefReady."""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from app.config import Settings


class LLMProviderError(Exception):
    """Raised when the configured LLM provider fails or returns invalid output."""


SYSTEM_PROMPT = """You are BriefReady, a senior software requirements analyst.
Analyze the user's project request and return ONLY a valid JSON object (no markdown fences, no prose).

STRICT RULES:
1. NEVER invent or assume unstated requirements, pages, deadlines, budgets, or deliverables.
2. Every item in "confirmed" MUST quote an EXACT verbatim substring from the user's request in "source_phrase".
3. Every item in "unclear" MUST quote an EXACT verbatim substring from the user's request in "source_phrase" and explain why clarification is needed.
4. Any omitted decision (deadline, budget, pages, features, content ownership, acceptance criteria, hosting, user roles) MUST go into "missing" with status "To be confirmed".
5. In "project_overview", set target_audience, timeline, and budget to "To be confirmed" if not explicitly stated.
6. "deliverables" MUST only include actionable items directly supported by confirmed elements in the request, each citing "source_evidence" from the request.
7. "client_questions" must be prioritised ("P1 - Critical", "P2 - High", "P3 - Medium"), list impact_areas from ["Scope", "Cost", "Schedule", "Delivery"], and explain why each matters.

REQUIRED JSON SCHEMA:
{
  "project_overview": {
    "title": "string",
    "summary": "string",
    "target_audience": "string or To be confirmed",
    "timeline": "string or To be confirmed",
    "budget": "string or To be confirmed"
  },
  "confirmed": [
    {
      "id": "CONF-1",
      "requirement": "string",
      "category": "Platform|Feature|Integrations|Timeline|Budget|Audience|Design|Content Ownership|Pages|Scope|Business Logic",
      "source_phrase": "EXACT verbatim substring from original request"
    }
  ],
  "unclear": [
    {
      "id": "UNC-1",
      "term_or_requirement": "string",
      "source_phrase": "EXACT verbatim substring from original request",
      "clarification_needed": "string",
      "ambiguity_type": "Subjective Quality|Vague Timeline|Unbounded Scope|Undefined Metric|Ambiguous Functionality"
    }
  ],
  "missing": [
    {
      "id": "MISS-1",
      "topic": "string",
      "description": "string",
      "impact_area": "Scope|Cost|Schedule|Delivery",
      "status": "To be confirmed"
    }
  ],
  "deliverables": [
    {
      "id": "DEL-1",
      "title": "string",
      "description": "string",
      "source_evidence": "exact phrase or confirmed requirement",
      "completed": false
    }
  ],
  "client_questions": [
    {
      "id": "Q-1",
      "question": "string",
      "priority": "P1 - Critical|P2 - High|P3 - Medium",
      "impact_areas": ["Scope", "Cost"],
      "why_it_matters": "string",
      "related_missing_topic": "string"
    }
  ]
}"""


def parse_llm_json(raw_text: str) -> dict[str, Any]:
    """Extract and parse JSON from a raw LLM response string."""
    if not raw_text or not raw_text.strip():
        raise LLMProviderError("LLM returned an empty response.")

    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, flags=re.IGNORECASE)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        brace_match = re.search(r"\{[\s\S]*\}", cleaned)
        if not brace_match:
            raise LLMProviderError("LLM response did not contain valid JSON.")
        try:
            parsed = json.loads(brace_match.group(0))
        except json.JSONDecodeError as exc:
            raise LLMProviderError(f"Malformed JSON returned by LLM: {exc}") from exc

    if not isinstance(parsed, dict):
        raise LLMProviderError("LLM JSON root must be an object.")
    return parsed


async def call_llm_provider(request_text: str, settings: Settings) -> dict[str, Any]:
    """Call the configured LLM provider and return parsed structured JSON."""
    provider = settings.llm_provider.strip().lower()
    api_key = settings.llm_api_key.strip()
    model = settings.llm_model.strip()

    if not api_key:
        raise LLMProviderError("LLM_API_KEY is not configured.")

    user_prompt = f"Analyze this project request:\n\n\"\"\"\n{request_text}\n\"\"\""
    timeout = httpx.Timeout(settings.llm_timeout_seconds)

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            if provider in {"openai", "openai_compatible"}:
                base_url = settings.llm_base_url.strip().rstrip("/") or "https://api.openai.com/v1"
                url = f"{base_url}/chat/completions"
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                }
                payload = {
                    "model": model,
                    "temperature": 0.1,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                }
                resp = await client.post(url, headers=headers, json=payload)
                if resp.status_code >= 400:
                    raise LLMProviderError(f"{provider} HTTP {resp.status_code}: {resp.text[:200]}")
                data = resp.json()
                raw_content = data["choices"][0]["message"]["content"]
                return parse_llm_json(raw_content)

            if provider == "gemini":
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                params = {"key": api_key}
                payload = {
                    "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {
                        "temperature": 0.1,
                        "responseMimeType": "application/json",
                    },
                }
                resp = await client.post(url, params=params, json=payload)
                if resp.status_code >= 400:
                    raise LLMProviderError(f"Gemini HTTP {resp.status_code}: {resp.text[:200]}")
                data = resp.json()
                raw_content = data["candidates"][0]["content"]["parts"][0]["text"]
                return parse_llm_json(raw_content)

            if provider == "anthropic":
                url = "https://api.anthropic.com/v1/messages"
                headers = {
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                }
                payload = {
                    "model": model,
                    "max_tokens": 2048,
                    "temperature": 0.1,
                    "system": SYSTEM_PROMPT,
                    "messages": [{"role": "user", "content": user_prompt}],
                }
                resp = await client.post(url, headers=headers, json=payload)
                if resp.status_code >= 400:
                    raise LLMProviderError(f"Anthropic HTTP {resp.status_code}: {resp.text[:200]}")
                data = resp.json()
                raw_content = data["content"][0]["text"]
                return parse_llm_json(raw_content)

            raise LLMProviderError(f"Unsupported LLM_PROVIDER: '{settings.llm_provider}'.")

    except LLMProviderError:
        raise
    except httpx.TimeoutException as exc:
        raise LLMProviderError(f"LLM request timed out after {settings.llm_timeout_seconds}s.") from exc
    except (httpx.HTTPError, KeyError, IndexError, TypeError) as exc:
        raise LLMProviderError(f"LLM API communication or response structure error: {exc}") from exc

