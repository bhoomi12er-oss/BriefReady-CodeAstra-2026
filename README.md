# BriefReady

**AI-Powered Project Requirement Clarification & Brief Generation System**

Built for **CodeAstra India 2026 Round 2**, **BriefReady** transforms vague client emails, chat messages, and hackathon pitches into clear, evidence-traced, editable project briefs for freelancers, small development teams, and student project teams.

---

## Core Workflow & Features

1. **Request Input & Draft Preservation**
   - Clean request input workspace with example prompts (*Vague SaaS Marketing Website*, *Campus Event & QR Check-In App*, *Dental Clinic Booking Portal*, *E-Commerce App Redesign*).
   - Validates empty or too-short input on both client and server.
   - Preserves the exact original request text verbatim (`original_request`) and persists drafts locally in `localStorage`.

2. **AI Requirement Analysis with Evidence Traceability**
   - **Confirmed Requirements (Green):** Explicitly stated facts backed by exact verbatim `source_phrase` quotes from the original request.
   - **Unclear / Ambiguous Terms (Amber):** Subjective adjectives and unbounded phrases (`modern`, `simple`, `quickly`, `user-friendly`, `ASAP`, `seamless`, etc.) paired with their exact `source_phrase` and why clarification is needed.
   - **Missing Information (Rose):** Unanswered decisions (deadlines, budget, pages, content ownership, acceptance criteria, hosting, user roles) explicitly marked `To be confirmed`.
   - **Interactive Quote Highlighting:** Hovering or clicking any Confirmed or Unclear card highlights its exact supporting quote inside the Preserved Original Request viewer.
   - **Zero Hallucinated Facts:** Live LLM responses are validated with Pydantic and verified against `original_request`. Any ungrounded claim without a verbatim quote is demoted to *Missing / Unverified* rather than presented as a confirmed fact.

3. **Editable 6-Section Project Brief**
   - Generates and allows inline editing of:
     1. **Project Overview**
     2. **Confirmed Requirements**
     3. **Unclear Requirements**
     4. **Missing Decisions**
     5. **Scope and Deliverables**
     6. **Open Questions**
   - Unresolved fields are explicitly labelled **`To be confirmed`**.
   - Includes individual section **Copy** buttons, a **Copy Full Brief** Markdown export button with instant visual confirmation, and a **Reset Edits** option.

4. **Actionable Deliverables Checklist**
   - Generates checklist items strictly anchored to confirmed request statements (never inventing unsupported scope).
   - Interactive completion toggles with live progress tracking and clipboard export.

5. **Prioritised Client Questions**
   - Generates targeted questions for missing and ambiguous items, prioritised as `P1 - Critical`, `P2 - High`, or `P3 - Medium`.
   - Each question lists affected impact areas (`Scope`, `Cost`, `Schedule`, `Delivery`) and explains *why it matters*.

6. **Transparent Live AI & Deterministic Demo Fallback**
   - Supports **OpenAI**, **Google Gemini**, **Anthropic Claude**, or any **OpenAI-compatible** endpoint via backend environment variables.
   - If no API key is configured, `FORCE_DEMO_MODE=true`, or the external LLM API fails/times out/returns malformed JSON, BriefReady switches to its **Deterministic Demo Analyzer** and clearly labels the result as `Deterministic Demo Mode (Fallback)` with the exact reason—never falsely labelling fallback output as Live AI.

---

## Project Architecture

```text
wecodeastra/
├── backend/
│   ├── app/
│   │   ├── data/
│   │   │   └── examples.py            # Curated sample scenarios
│   │   ├── services/
│   │   │   ├── analyzer.py            # Orchestrator, Pydantic validation, verbatim evidence grounding
│   │   │   ├── fallback_analyzer.py   # Deterministic rule-based requirement & brief engine
│   │   │   └── llm_provider.py        # Configurable async LLM HTTP client (OpenAI/Gemini/Anthropic)
│   │   ├── config.py                  # Environment-based settings (pydantic-settings)
│   │   ├── main.py                    # FastAPI app, CORS, and /api/* routes
│   │   └── models.py                  # Strict Pydantic request/response schemas
│   ├── tests/
│   │   └── test_analyze.py            # Pytest suite (validation, traceability, failure fallback)
│   ├── .env.example                   # Sample environment variables (no secrets)
│   ├── pytest.ini
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── api/
    │   │   └── client.js              # Fetch wrapper for /api/health, /api/examples, /api/analyze
    │   ├── components/
    │   │   ├── AnalysisModeBanner.jsx
    │   │   ├── ClientQuestionsPanel.jsx
    │   │   ├── DeliverablesChecklist.jsx
    │   │   ├── Header.jsx
    │   │   ├── OriginalRequestViewer.jsx
    │   │   ├── ProjectBriefEditor.jsx
    │   │   ├── RequestInputPanel.jsx
    │   │   ├── RequirementsBreakdown.jsx
    │   │   ├── SummaryStatsBar.jsx
    │   │   └── Toast.jsx
    │   ├── utils/
    │   │   └── clipboard.js           # Clipboard copy helper with execCommand fallback
    │   ├── __tests__/
    │   │   └── App.test.jsx           # Vitest + React Testing Library UI workflow tests
    │   ├── App.jsx
    │   ├── index.css
    │   └── main.jsx
    ├── index.html
    ├── package.json
    ├── postcss.config.js
    ├── tailwind.config.js
    └── vite.config.js
```

### Data Flow
1. The React frontend submits `{ "request_text": "...", "mode": "auto" | "demo" }` to `POST /api/analyze`.
2. FastAPI validates non-empty input via `AnalyzeRequest` (returning HTTP `422` for empty/invalid input).
3. `analyzer.py` checks configuration and `mode`:
   - If Live AI is enabled, `llm_provider.py` calls the configured LLM API with strict JSON instructions.
   - `validate_and_ground_llm_output()` validates the JSON schema and verifies every `source_phrase` appears verbatim in `original_request`.
   - On any API error, timeout, or malformed JSON, `analyzer.py` gracefully falls back to `fallback_analyzer.py` and populates `analysis_mode: "demo_fallback"` + `fallback_reason`.
4. The frontend renders the mode banner, interactive evidence highlighter, 3-column breakdown, deliverables checklist, prioritised questions, and 6-section editable brief.

---

## Setup Instructions

### Prerequisites
- **Python 3.11+** (tested on Python 3.13.7)
- **Node.js 20+** and **npm 10+**

### 1. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` if you want to enable Live AI mode (optional—Demo Mode works out of the box with no API key):

```env
LLM_PROVIDER=openai
LLM_API_KEY=your_secret_key_here
LLM_MODEL=gpt-4o-mini
FORCE_DEMO_MODE=false
```

Start the FastAPI server:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Frontend Setup

```powershell
cd frontend
npm install
npm run dev
```

The Vite dev server proxies `/api/*` requests to `http://127.0.0.1:8000` (configured in `frontend/vite.config.js`). You can also override the API base URL with `VITE_API_URL` if deploying separately.

---

## API Documentation

### `GET /api/health`
Returns backend status and whether a Live AI key is configured.

**Response (`200 OK`):**
```json
{
  "status": "ok",
  "live_ai_configured": false,
  "provider": "openai",
  "model": "gpt-4o-mini",
  "force_demo_mode": false
}
```

### `GET /api/examples`
Returns curated example project requests (`id`, `title`, `tag`, `description`, `request_text`).

### `POST /api/analyze`
Analyses a raw project request and returns structured, evidence-traced requirements and an editable 6-section brief.

**Request Body:**
```json
{
  "request_text": "We need a modern website with a contact form ASAP.",
  "mode": "auto"
}
```
- `request_text` (required, string, 10–15,000 non-whitespace chars)
- `mode` (optional, `"auto"` | `"demo"`, default `"auto"`)

**Response (`200 OK`):**
```json
{
  "original_request": "We need a modern website with a contact form ASAP.",
  "analysis_mode": "demo_fallback",
  "provider_label": "Deterministic Demo Analyzer (Offline / Rule-Based)",
  "fallback_reason": "No LLM_API_KEY configured in backend environment; running Deterministic Demo Analyzer.",
  "analyzed_at": "2026-12-06T12:00:00+00:00",
  "project_overview": {
    "title": "...",
    "summary": "...",
    "target_audience": "To be confirmed",
    "timeline": "To be confirmed",
    "budget": "To be confirmed"
  },
  "confirmed": [
    {
      "id": "CONF-1",
      "requirement": "Contact form functionality (contact form)",
      "category": "Feature",
      "source_phrase": "contact form"
    }
  ],
  "unclear": [
    {
      "id": "UNC-1",
      "term_or_requirement": "Ambiguous term \"modern\"",
      "source_phrase": "We need a modern website with a contact form ASAP",
      "clarification_needed": "Define visual references...",
      "ambiguity_type": "Subjective Quality"
    }
  ],
  "missing": [
    {
      "id": "MISS-1",
      "topic": "Target Launch Deadline & Milestones",
      "description": "No concrete calendar deadline...",
      "impact_area": "Schedule",
      "status": "To be confirmed"
    }
  ],
  "deliverables": [],
  "client_questions": [],
  "generated_brief": {
    "project_overview": "...",
    "confirmed_requirements": "...",
    "unclear_requirements": "...",
    "missing_decisions": "...",
    "scope_and_deliverables": "...",
    "open_questions": "..."
  }
}
```

**Validation Errors (`422 Unprocessable Entity`):** Returned when `request_text` is empty, whitespace-only, or under 10 characters.

---

## Testing Instructions

### Backend Tests (`pytest`)
Covers vague requests, complete requests, missing deadlines, ambiguous wording, empty input validation, malformed LLM JSON, upstream API failures, and hallucination demotion:

```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```

### Frontend Tests (`vitest`)
Covers empty input validation, analysis rendering, deliverables checklist toggling, inline brief editing, and clipboard copy actions:

```powershell
cd frontend
npm test
```

