"""Automated tests for BriefReady backend API and analysis pipeline."""

import httpx
import pytest
import pytest_asyncio

from app.config import Settings
from app.main import app
from app.services import analyzer
from app.services.llm_provider import LLMProviderError, parse_llm_json


@pytest_asyncio.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as async_client:
        yield async_client


@pytest.mark.asyncio
async def test_health_endpoint(client: httpx.AsyncClient) -> None:
    response = await client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "live_ai_configured" in body


@pytest.mark.asyncio
async def test_examples_endpoint(client: httpx.AsyncClient) -> None:
    response = await client.get("/api/examples")
    assert response.status_code == 200
    items = response.json()
    assert len(items) >= 4
    assert all("request_text" in item and "title" in item for item in items)


@pytest.mark.asyncio
async def test_empty_and_short_input_validation(client: httpx.AsyncClient) -> None:
    for bad_text in ["", "   ", "\n\t", "hi"]:
        response = await client.post("/api/analyze", json={"request_text": bad_text})
        assert response.status_code == 422


@pytest.mark.asyncio
async def test_vague_request_and_ambiguous_wording(client: httpx.AsyncClient) -> None:
    request_text = (
        "We need a modern, simple, user-friendly website for our consulting firm. "
        "Please build it quickly and launch ASAP."
    )
    response = await client.post("/api/analyze", json={"request_text": request_text, "mode": "demo"})
    assert response.status_code == 200
    data = response.json()

    # Preserves exact original request
    assert data["original_request"] == request_text
    # Clearly labelled demo mode
    assert data["analysis_mode"] == "demo_fallback"
    assert data["fallback_reason"]

    # Ambiguous wording detected with exact source phrases
    unclear_terms = {u["term_or_requirement"].lower() for u in data["unclear"]}
    for expected in ["modern", "simple", "user-friendly", "quickly", "asap"]:
        assert any(expected in t for t in unclear_terms), f"Expected '{expected}' in unclear terms"

    for u in data["unclear"]:
        assert u["source_phrase"] in request_text
        assert u["clarification_needed"]

    for c in data["confirmed"]:
        assert c["source_phrase"] in request_text

    # Missing deadlines & budget flagged and marked To be confirmed
    missing_topics = " ".join(m["topic"].lower() for m in data["missing"])
    assert "deadline" in missing_topics
    assert "budget" in missing_topics
    assert data["project_overview"]["timeline"] == "To be confirmed"
    assert data["project_overview"]["budget"] == "To be confirmed"

    # All 6 brief sections present
    brief = data["generated_brief"]
    for key in [
        "project_overview",
        "confirmed_requirements",
        "unclear_requirements",
        "missing_decisions",
        "scope_and_deliverables",
        "open_questions",
    ]:
        assert brief[key].strip()
    assert "To be confirmed" in brief["project_overview"]


@pytest.mark.asyncio
async def test_complete_request_recognition(client: httpx.AsyncClient) -> None:
    request_text = (
        "We need a patient appointment booking web application for BrightSmile Dental Clinic. "
        "Required pages: Home, Services, Doctors Directory, Online Booking Flow, and Admin Calendar. "
        "Patients must pick a dentist, choose a 30-minute slot, and receive an email confirmation via SendGrid. "
        "Target launch date is 15 January 2027. Fixed budget is $4,500. "
        "Clinic staff will provide all doctor photos and service descriptions."
    )
    response = await client.post("/api/analyze", json={"request_text": request_text, "mode": "demo"})
    assert response.status_code == 200
    data = response.json()

    assert data["project_overview"]["timeline"] != "To be confirmed"
    assert "15 January 2027" in data["project_overview"]["timeline"]
    assert "$4,500" in data["project_overview"]["budget"]
    assert len(data["confirmed"]) >= 5
    assert len(data["deliverables"]) >= 3

    # Missing list should NOT falsely claim deadline or budget are missing
    missing_topics = [m["topic"].lower() for m in data["missing"]]
    assert not any("deadline" in t for t in missing_topics)
    assert not any("budget" in t for t in missing_topics)


@pytest.mark.asyncio
async def test_missing_deadline_detection(client: httpx.AsyncClient) -> None:
    request_text = (
        "Build a web app with student registration, schedule page, and QR code check-in. "
        "Fixed budget is $2,000 and we will provide logos and copywriting."
    )
    response = await client.post("/api/analyze", json={"request_text": request_text, "mode": "demo"})
    assert response.status_code == 200
    data = response.json()

    assert data["project_overview"]["timeline"] == "To be confirmed"
    assert any("deadline" in m["topic"].lower() for m in data["missing"])
    assert any(q["priority"] == "P1 - Critical" for q in data["client_questions"])


def test_parse_malformed_llm_json_raises() -> None:
    with pytest.raises(LLMProviderError):
        parse_llm_json("Here is my analysis: not valid json at all")

    with pytest.raises(LLMProviderError):
        parse_llm_json("")


@pytest.mark.asyncio
async def test_api_failure_falls_back_gracefully(monkeypatch: pytest.MonkeyPatch) -> None:
    async def failing_call(request_text: str, settings: Settings):
        raise LLMProviderError("Simulated upstream 503 Service Unavailable")

    monkeypatch.setattr(analyzer, "call_llm_provider", failing_call)

    cfg = Settings(llm_provider="openai", llm_api_key="sk-test-fake-key", force_demo_mode=False)
    result = await analyzer.analyze_project_request(
        "Need a simple website with a contact form ASAP.",
        cfg,
        requested_mode="auto",
    )

    assert result.analysis_mode == "demo_fallback"
    assert "503 Service Unavailable" in (result.fallback_reason or "")
    assert result.original_request == "Need a simple website with a contact form ASAP."


@pytest.mark.asyncio
async def test_malformed_ai_output_falls_back_gracefully(monkeypatch: pytest.MonkeyPatch) -> None:
    async def malformed_call(request_text: str, settings: Settings):
        return {"project_overview": "invalid-not-a-dict", "confirmed": "bad"}

    monkeypatch.setattr(analyzer, "call_llm_provider", malformed_call)

    cfg = Settings(llm_provider="openai", llm_api_key="sk-test-fake-key", force_demo_mode=False)
    result = await analyzer.analyze_project_request(
        "Build a website with a contact form and mobile support.",
        cfg,
        requested_mode="auto",
    )

    assert result.analysis_mode == "demo_fallback"
    assert result.fallback_reason is not None


@pytest.mark.asyncio
async def test_live_ai_demotes_ungrounded_hallucinations(monkeypatch: pytest.MonkeyPatch) -> None:
    async def mocked_live_call(request_text: str, settings: Settings):
        return {
            "project_overview": {
                "title": "Startup Contact Website",
                "summary": "A website with a contact form.",
                "target_audience": "unknown",
                "timeline": None,
                "budget": "",
            },
            "confirmed": [
                {
                    "id": "CONF-1",
                    "requirement": "Contact form required",
                    "category": "Feature",
                    "source_phrase": "contact form",
                },
                {
                    "id": "CONF-2",
                    "requirement": "Stripe payment gateway",
                    "category": "Integrations",
                    "source_phrase": "Stripe payment gateway",
                },
            ],
            "unclear": [
                {
                    "id": "UNC-1",
                    "term_or_requirement": "Modern look",
                    "source_phrase": "modern",
                    "clarification_needed": "Share design references.",
                    "ambiguity_type": "Subjective Quality",
                }
            ],
            "missing": [
                {
                    "id": "MISS-1",
                    "topic": "Launch Deadline",
                    "description": "No launch date given.",
                    "impact_area": "Schedule",
                    "status": "To be confirmed",
                }
            ],
            "deliverables": [
                {
                    "id": "DEL-1",
                    "title": "Contact Form",
                    "description": "Build contact form",
                    "source_evidence": "contact form",
                },
                {
                    "id": "DEL-2",
                    "title": "Stripe Integration",
                    "description": "Integrate Stripe",
                    "source_evidence": "Stripe payment gateway",
                },
            ],
            "client_questions": [
                {
                    "id": "Q-1",
                    "question": "When do you need to launch?",
                    "priority": "P1 - Critical",
                    "impact_areas": ["Schedule"],
                    "why_it_matters": "Controls timeline.",
                    "related_missing_topic": "Launch Deadline",
                }
            ],
        }

    monkeypatch.setattr(analyzer, "call_llm_provider", mocked_live_call)

    cfg = Settings(llm_provider="openai", llm_api_key="sk-test-fake-key", force_demo_mode=False)
    req = "We want a modern website with a contact form."
    result = await analyzer.analyze_project_request(req, cfg, requested_mode="auto")

    assert result.analysis_mode == "live_ai"
    assert result.project_overview.target_audience == "To be confirmed"
    assert result.project_overview.timeline == "To be confirmed"
    assert result.project_overview.budget == "To be confirmed"

    assert len(result.confirmed) == 1
    assert result.confirmed[0].source_phrase == "contact form"
    assert any("Stripe payment gateway" in m.topic for m in result.missing)

    assert len(result.deliverables) == 1
    assert result.deliverables[0].title == "Contact Form"
