"""Requirement analysis orchestrator with strict evidence verification and graceful fallback."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal, Optional

from pydantic import ValidationError

from app.config import Settings
from app.models import (
    AnalyzeResponse,
    ClientQuestion,
    ConfirmedRequirement,
    DeliverableItem,
    MissingInformation,
    ProjectOverview,
    UnclearRequirement,
)
from app.services.fallback_analyzer import analyze_with_fallback, build_generated_brief
from app.services.llm_provider import LLMProviderError, call_llm_provider


def _match_verbatim_phrase(phrase: str, original_request: str) -> Optional[str]:
    """Verify that `phrase` genuinely appears in `original_request`, returning exact original casing."""
    if not phrase or not phrase.strip():
        return None
    cleaned = phrase.strip().strip('"').strip("'")
    if not cleaned:
        return None
    if cleaned in original_request:
        return cleaned
    idx = original_request.lower().find(cleaned.lower())
    if idx != -1:
        return original_request[idx : idx + len(cleaned)]
    return None


def _normalize_tbc(value: Optional[str]) -> str:
    if not value or not value.strip():
        return "To be confirmed"
    low = value.strip().lower()
    if low in {"unknown", "none", "n/a", "na", "unspecified", "not specified", "tbd", "tbc"}:
        return "To be confirmed"
    return value.strip()


def validate_and_ground_llm_output(
    raw_data: dict[str, Any],
    original_request: str,
    provider_label: str,
) -> AnalyzeResponse:
    """Validate LLM JSON with Pydantic and enforce verbatim evidence traceability."""
    if not isinstance(raw_data, dict):
        raise ValueError("LLM output root must be a JSON object.")

    raw_overview = raw_data.get("project_overview") or {}
    if not isinstance(raw_overview, dict):
        raise ValueError("LLM output 'project_overview' must be an object.")

    for list_field in ("confirmed", "unclear", "missing", "deliverables", "client_questions"):
        val = raw_data.get(list_field)
        if val is not None and not isinstance(val, list):
            raise ValueError(f"LLM output '{list_field}' must be a list.")
    overview = ProjectOverview(
        title=_normalize_tbc(raw_overview.get("title")) if raw_overview.get("title") else "Project Clarification Brief",
        summary=raw_overview.get("summary") or "Structured brief generated from the submitted request.",
        target_audience=_normalize_tbc(raw_overview.get("target_audience")),
        timeline=_normalize_tbc(raw_overview.get("timeline")),
        budget=_normalize_tbc(raw_overview.get("budget")),
    )

    confirmed: list[ConfirmedRequirement] = []
    unverified_demotions: list[MissingInformation] = []
    for idx, item in enumerate(raw_data.get("confirmed") or [], start=1):
        model = ConfirmedRequirement.model_validate(
            {
                "id": item.get("id") or f"CONF-{idx}",
                "requirement": item.get("requirement", ""),
                "category": item.get("category") or "Feature",
                "source_phrase": item.get("source_phrase", ""),
            }
        )
        matched = _match_verbatim_phrase(model.source_phrase, original_request)
        if matched:
            model.source_phrase = matched
            model.id = f"CONF-{len(confirmed) + 1}"
            confirmed.append(model)
        else:
            # Never represent unverified AI assumptions as confirmed facts
            unverified_demotions.append(
                MissingInformation(
                    id=f"MISS-DEM-{len(unverified_demotions) + 1}",
                    topic=f"Unverified Assumption: {model.requirement[:60]}",
                    description="Mentioned during analysis without an exact supporting quote in the original request; confirm explicitly with client.",
                    impact_area="Scope",
                    status="To be confirmed",
                )
            )

    unclear: list[UnclearRequirement] = []
    for idx, item in enumerate(raw_data.get("unclear") or [], start=1):
        model = UnclearRequirement.model_validate(
            {
                "id": item.get("id") or f"UNC-{idx}",
                "term_or_requirement": item.get("term_or_requirement", ""),
                "source_phrase": item.get("source_phrase", ""),
                "clarification_needed": item.get("clarification_needed", ""),
                "ambiguity_type": item.get("ambiguity_type") or "Subjective Quality",
            }
        )
        matched = _match_verbatim_phrase(model.source_phrase, original_request)
        if matched:
            model.source_phrase = matched
            model.id = f"UNC-{len(unclear) + 1}"
            unclear.append(model)

    missing: list[MissingInformation] = []
    for idx, item in enumerate(raw_data.get("missing") or [], start=1):
        model = MissingInformation.model_validate(
            {
                "id": f"MISS-{idx}",
                "topic": item.get("topic", ""),
                "description": item.get("description", ""),
                "impact_area": item.get("impact_area") if item.get("impact_area") in {"Scope", "Cost", "Schedule", "Delivery"} else "Scope",
                "status": "To be confirmed",
            }
        )
        missing.append(model)

    for dem in unverified_demotions:
        dem.id = f"MISS-{len(missing) + 1}"
        missing.append(dem)

    deliverables: list[DeliverableItem] = []
    for idx, item in enumerate(raw_data.get("deliverables") or [], start=1):
        evidence = item.get("source_evidence") or ""
        matched_ev = _match_verbatim_phrase(evidence, original_request)
        if not matched_ev and confirmed:
            # Allow linking to a verified confirmed requirement's phrase if verbatim
            matched_ev = next(
                (c.source_phrase for c in confirmed if c.source_phrase.lower() in evidence.lower() or evidence.lower() in c.requirement.lower()),
                None,
            )
        if not matched_ev:
            continue  # Skip unsupported deliverables
        deliverables.append(
            DeliverableItem(
                id=f"DEL-{len(deliverables) + 1}",
                title=item.get("title", ""),
                description=item.get("description", ""),
                source_evidence=matched_ev,
                completed=False,
            )
        )

    questions: list[ClientQuestion] = []
    for idx, item in enumerate(raw_data.get("client_questions") or [], start=1):
        priority = item.get("priority")
        if priority not in {"P1 - Critical", "P2 - High", "P3 - Medium"}:
            priority = "P2 - High"
        impacts = [a for a in (item.get("impact_areas") or ["Scope"]) if a in {"Scope", "Cost", "Schedule", "Delivery"}]
        if not impacts:
            impacts = ["Scope"]
        questions.append(
            ClientQuestion(
                id=f"Q-{idx}",
                question=item.get("question", ""),
                priority=priority,
                impact_areas=impacts,
                why_it_matters=item.get("why_it_matters", ""),
                related_missing_topic=item.get("related_missing_topic") or "General",
            )
        )

    brief = build_generated_brief(overview, confirmed, unclear, missing, deliverables, questions)

    return AnalyzeResponse(
        original_request=original_request,
        analysis_mode="live_ai",
        provider_label=provider_label,
        fallback_reason=None,
        analyzed_at=datetime.now(timezone.utc).isoformat(),
        project_overview=overview,
        confirmed=confirmed,
        unclear=unclear,
        missing=missing,
        deliverables=deliverables,
        client_questions=questions,
        generated_brief=brief,
    )


async def analyze_project_request(
    request_text: str,
    settings: Settings,
    requested_mode: Literal["auto", "demo"] = "auto",
) -> AnalyzeResponse:
    """Analyze a project request using Live AI when available, or deterministic fallback."""
    if requested_mode == "demo":
        return analyze_with_fallback(
            request_text,
            fallback_reason="Demo mode selected explicitly by user.",
        )

    if settings.force_demo_mode:
        return analyze_with_fallback(
            request_text,
            fallback_reason="FORCE_DEMO_MODE is enabled in server configuration.",
        )

    if not settings.llm_api_key.strip():
        return analyze_with_fallback(
            request_text,
            fallback_reason="No LLM_API_KEY configured in backend environment; running Deterministic Demo Analyzer.",
        )

    provider_label = f"{settings.llm_provider.upper()} ({settings.llm_model})"
    try:
        raw_llm_data = await call_llm_provider(request_text, settings)
        return validate_and_ground_llm_output(raw_llm_data, request_text, provider_label)
    except (LLMProviderError, ValidationError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return analyze_with_fallback(
            request_text,
            fallback_reason=f"Live AI unavailable ({exc}); automatically switched to Deterministic Demo Analyzer.",
        )

