"""FastAPI entrypoint for BriefReady."""

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import Settings, get_settings
from app.data.examples import EXAMPLE_PROMPTS
from app.models import AnalyzeRequest, AnalyzeResponse, ExamplePrompt, HealthResponse
from app.services.analyzer import analyze_project_request

app = FastAPI(
    title="BriefReady API",
    description="AI-powered Project Requirement Clarification and Brief Generation System.",
    version="1.0.0",
)

settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", response_model=HealthResponse, tags=["System"])
def health_check(cfg: Settings = Depends(get_settings)) -> HealthResponse:
    """Return service health and whether a live LLM provider key is configured."""
    return HealthResponse(
        status="ok",
        live_ai_configured=cfg.is_live_ai_configured,
        provider=cfg.llm_provider,
        model=cfg.llm_model,
        force_demo_mode=cfg.force_demo_mode,
    )


@app.get("/api/examples", response_model=list[ExamplePrompt], tags=["Examples"])
def list_examples() -> list[ExamplePrompt]:
    """Return curated sample project requests for quick demonstration."""
    return EXAMPLE_PROMPTS


@app.post("/api/analyze", response_model=AnalyzeResponse, tags=["Analysis"])
async def analyze_request(
    payload: AnalyzeRequest,
    cfg: Settings = Depends(get_settings),
) -> AnalyzeResponse:
    """Analyze a raw project request into confirmed/unclear/missing requirements and an editable brief."""
    return await analyze_project_request(
        request_text=payload.request_text,
        settings=cfg,
        requested_mode=payload.mode,
    )

