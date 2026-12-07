"""Pydantic data models for BriefReady request/response contracts."""

from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    """Incoming project request payload."""

    request_text: str = Field(..., description="Raw project request pasted by the user.")
    mode: Literal["auto", "demo"] = Field(
        default="auto",
        description="Analysis mode: 'auto' uses Live AI when configured, 'demo' forces deterministic demo mode.",
    )

    @field_validator("request_text")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Project request cannot be empty. Please paste or select a project request.")
        if len(value.strip()) < 10:
            raise ValueError("Project request is too short (minimum 10 characters) to analyse meaningfully.")
        if len(value) > 15000:
            raise ValueError("Project request exceeds the 15,000-character limit.")
        return value


class ConfirmedRequirement(BaseModel):
    """Explicitly stated requirement backed by an exact phrase from the original request."""

    id: str
    requirement: str
    category: str
    source_phrase: str


class UnclearRequirement(BaseModel):
    """Ambiguous wording or subjective requirement needing client clarification."""

    id: str
    term_or_requirement: str
    source_phrase: str
    clarification_needed: str
    ambiguity_type: str


class MissingInformation(BaseModel):
    """Unanswered project decision omitted from the request."""

    id: str
    topic: str
    description: str
    impact_area: Literal["Scope", "Cost", "Schedule", "Delivery"]
    status: str = "To be confirmed"


class DeliverableItem(BaseModel):
    """Actionable deliverable derived strictly from confirmed elements in the request."""

    id: str
    title: str
    description: str
    source_evidence: str
    completed: bool = False


class ClientQuestion(BaseModel):
    """Prioritised follow-up question for missing or unclear information."""

    id: str
    question: str
    priority: Literal["P1 - Critical", "P2 - High", "P3 - Medium"]
    impact_areas: list[Literal["Scope", "Cost", "Schedule", "Delivery"]]
    why_it_matters: str
    related_missing_topic: str


class ProjectOverview(BaseModel):
    """High-level summary of the requested project with unresolved fields marked 'To be confirmed'."""

    title: str
    summary: str
    target_audience: str = "To be confirmed"
    timeline: str = "To be confirmed"
    budget: str = "To be confirmed"


class GeneratedBrief(BaseModel):
    """Six-section editable project brief."""

    project_overview: str
    confirmed_requirements: str
    unclear_requirements: str
    missing_decisions: str
    scope_and_deliverables: str
    open_questions: str


class AnalyzeResponse(BaseModel):
    """Validated structured output returned by POST /api/analyze."""

    original_request: str
    analysis_mode: Literal["live_ai", "demo_fallback"]
    provider_label: str
    fallback_reason: Optional[str] = None
    analyzed_at: str
    project_overview: ProjectOverview
    confirmed: list[ConfirmedRequirement]
    unclear: list[UnclearRequirement]
    missing: list[MissingInformation]
    deliverables: list[DeliverableItem]
    client_questions: list[ClientQuestion]
    generated_brief: GeneratedBrief


class ExamplePrompt(BaseModel):
    """Sample scenario prompt for quick testing and demos."""

    id: str
    title: str
    tag: str
    description: str
    request_text: str


class HealthResponse(BaseModel):
    """Backend health and AI configuration status."""

    status: str
    live_ai_configured: bool
    provider: str
    model: str
    force_demo_mode: bool

