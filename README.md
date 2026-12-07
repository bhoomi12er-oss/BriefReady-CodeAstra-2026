# BriefReady

### AI-Powered Project Requirement Clarification & Brief Generation System

**Built for CodeAstra India 2026 – Round 2**

BriefReady transforms vague client emails, chat messages, and hackathon pitches into structured, evidence-backed, editable project briefs.

It helps freelancers, small development teams, and student project teams clarify requirements before development begins.

---

## Table of Contents

- [Core Features](#core-features)
- [Project Architecture](#project-architecture)
- [How It Works](#how-it-works)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [AI Modes and Limitations](#ai-modes-and-limitations)

---

## Core Features

### 1. Request Input & Draft Preservation

- Clean request input workspace.
- Four built-in example scenarios:
  - Vague SaaS Marketing Website
  - Campus Event & QR Check-In App
  - Dental Clinic Booking Portal
  - E-Commerce App Redesign
- Client-side and server-side input validation.
- Preserves the original request text verbatim.
- Saves drafts locally using browser `localStorage`.

### 2. Evidence-Based Requirement Analysis

BriefReady separates requirements into three categories:

**Confirmed Requirements**
- Identifies explicitly stated facts.
- Each confirmed requirement includes an exact supporting quote (`source_phrase`) from the original request.

**Unclear / Ambiguous Requirements**
- Identifies subjective or unbounded terms such as "modern", "simple", "quickly", "user-friendly", "ASAP", and "seamless".
- Explains why clarification is necessary.
- Links ambiguous terms to their original context.

**Missing Information**
- Identifies unanswered decisions, including:
  - Budget
  - Deadlines and milestones
  - Pages and features
  - Content ownership
  - Acceptance criteria
  - Hosting and deployment
  - User roles and authentication
- Marks unresolved decisions as `To be confirmed`.

**Interactive Evidence Highlighting**

Hovering over or clicking a Confirmed or Unclear requirement highlights its supporting text in the original request viewer.

**Grounded Analysis**

The Live AI validation pipeline checks generated evidence against the original request. Unsupported claims are demoted to Missing / Unverified instead of being presented as confirmed facts.

### 3. Editable Six-Section Project Brief

Generates an editable project brief containing:

1. Project Overview
2. Confirmed Requirements
3. Unclear Requirements
4. Missing Decisions
5. Scope and Deliverables
6. Open Questions

Additional functionality:
- Inline editing of brief sections.
- Individual section copy buttons.
- Copy Full Brief as Markdown.
- Reset Edits functionality.
- Explicit `To be confirmed` labels for unresolved information.

### 4. Actionable Deliverables Checklist

- Generates deliverables based on confirmed request statements.
- Interactive checklist completion toggles.
- Live completion progress tracking.
- Clipboard export.
- Avoids introducing unsupported project scope.

### 5. Prioritised Client Questions

Generates clarification questions with three priority levels:

- `P1 – Critical`
- `P2 – High`
- `P3 – Medium`

Each question includes:
- Affected impact areas: Scope, Cost, Schedule, and Delivery.
- An explanation of why the clarification matters.

### 6. Configurable Live AI & Deterministic Demo Fallback

The backend supports configurable integration with:

- OpenAI
- Google Gemini
- Anthropic Claude
- OpenAI-compatible endpoints

When Live AI is unavailable, BriefReady uses its deterministic, rule-based Demo Analyzer.

Fallback scenarios include:
- Missing API key.
- Forced demo mode.
- External API errors or timeouts.
- Malformed LLM responses.

The application clearly identifies fallback output as Demo Fallback Mode rather than falsely presenting it as Live AI output.

---

## Project Architecture

```text
wecodeastra/
│
├── backend/
│   ├── app/
│   │   ├── data/
│   │   │   └── examples.py
│   │   │
│   │   ├── services/
│   │   │   ├── analyzer.py
│   │   │   ├── fallback_analyzer.py
│   │   │   └── llm_provider.py
│   │   │
│   │   ├── config.py
│   │   ├── main.py
│   │   └── models.py
│   │
│   ├── tests/
│   │   └── test_analyze.py
│   │
│   ├── .env.example
│   ├── pytest.ini
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   └── client.js
│   │   │
│   │   ├── components/
│   │   │   ├── AnalysisModeBanner.jsx
│   │   │   ├── ClientQuestionsPanel.jsx
│   │   │   ├── DeliverablesChecklist.jsx
│   │   │   ├── Header.jsx
│   │   │   ├── OriginalRequestViewer.jsx
│   │   │   ├── ProjectBriefEditor.jsx
│   │   │   ├── RequestInputPanel.jsx
│   │   │   ├── RequirementsBreakdown.jsx
│   │   │   ├── SummaryStatsBar.jsx
│   │   │   └── Toast.jsx
│   │   │
│   │   ├── utils/
│   │   │   └── clipboard.js
│   │   │
│   │   ├── __tests__/
│   │   │   └── App.test.jsx
│   │   │
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   └── vite.config.js
│
└── README.md
```

---

## How It Works

1. The user enters a vague project request.
2. The React frontend sends the request to the FastAPI backend.
3. The backend validates the input.
4. The analyzer selects Live AI or Deterministic Demo Fallback Mode.
5. The analysis identifies confirmed requirements, ambiguous terms, and missing decisions.
6. Evidence phrases are checked against the original request.
7. The system generates deliverables, prioritised clarification questions, and a six-section project brief.
8. The frontend displays the results in interactive and editable panels.

### Data Flow

```text
User Request
     |
     v
React + Vite Frontend
     |
     v
FastAPI Backend
     |
     v
Input Validation
     |
     v
Requirement Analyzer
     |
     +----------------------+
     |                      |
     v                      v
   Live AI             Demo Analyzer
     |                      |
     +----------+-----------+
                |
                v
       Evidence Validation
                |
                v
       Structured Analysis
                |
       +--------+---------+
       |        |         |
       v        v         v
   Requirements Checklist Questions
       |        |         |
       +--------+---------+
                |
                v
       Editable Project Brief
```

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Data Validation | Pydantic |
| AI Integration | OpenAI, Gemini, Claude, OpenAI-compatible APIs |
| Demo Analysis | Python rule-based analyzer |
| Frontend Testing | Vitest, React Testing Library |
| Backend Testing | Pytest |
| Local Storage | Browser localStorage |

---

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 20+
- npm 10+

### 1. Clone the Repository

```bash
git clone https://github.com/bhoomi12er-oss/BriefReady-CodeAstra-2026.git
cd BriefReady-CodeAstra-2026
```

### 2. Backend Setup

Open a terminal:

```powershell
cd backend

python -m venv .venv

.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt

Copy-Item .env.example .env
```

### 3. Configure Environment Variables (Optional)

Edit `backend/.env` to configure a Live AI provider.

Example OpenAI configuration:

```env
LLM_PROVIDER=openai
LLM_API_KEY=your_secret_api_key
LLM_MODEL=gpt-4o-mini
FORCE_DEMO_MODE=false
```

**Important:** Never commit your actual API keys or `.env` file to GitHub.

Demo Mode works without an API key.

### 4. Start the Backend

From the `backend` directory:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Backend URL:

`http://127.0.0.1:8000`

### 5. Frontend Setup

Open a second terminal from the project root:

```powershell
cd frontend

npm install

npm run dev
```

Frontend URL:

`http://localhost:5173`

The Vite development server proxies `/api/*` requests to the FastAPI backend.

For separately deployed frontend and backend services, configure `VITE_API_URL` with the backend API URL.

---

## API Documentation

### 1. Health Check

`GET /api/health`

Checks backend availability and Live AI configuration.

Example response:

```json
{
  "status": "ok",
  "live_ai_configured": false,
  "provider": "openai",
  "model": "gpt-4o-mini",
  "force_demo_mode": false
}
```

### 2. Get Example Requests

`GET /api/examples`

Returns curated example project requests containing:
- `id`
- `title`
- `tag`
- `description`
- `request_text`

### 3. Analyze Requirements

`POST /api/analyze`

Analyzes a project request and returns structured requirements and an editable project brief.

Example request:

```json
{
  "request_text": "We need a modern website with a contact form ASAP.",
  "mode": "auto"
}
```

Request fields:

| Field | Description |
|---|---|
| `request_text` | Required project request text |
| `mode` | `auto` or `demo`; defaults to `auto` |

Input validation:
- Empty input is rejected.
- Whitespace-only input is rejected.
- Requests shorter than 10 characters are rejected.
- Maximum request length is 15,000 characters.

Example response structure:

```json
{
  "original_request": "We need a modern website with a contact form ASAP.",
  "analysis_mode": "demo_fallback",
  "provider_label": "Deterministic Demo Analyzer (Offline / Rule-Based)",
  "fallback_reason": "No LLM_API_KEY configured in backend environment; running Deterministic Demo Analyzer.",
  "analyzed_at": "2026-12-06T12:00:00+00:00",
  "project_overview": {},
  "confirmed": [],
  "unclear": [],
  "missing": [],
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

The response contains the complete structured analysis. The arrays and overview fields are populated according to the request and analysis mode.

**Validation Error:** HTTP `422 Unprocessable Entity` is returned for invalid request input.

---

## Testing

### Backend Tests

From the project root:

```powershell
cd backend

.\.venv\Scripts\pytest.exe -v
```

Backend tests cover:
- Vague and complete requests.
- Missing deadlines.
- Ambiguous wording.
- Empty input validation.
- Malformed LLM JSON.
- Upstream API failures.
- Evidence traceability and unsupported claim demotion.

### Frontend Tests

From the frontend directory:

```powershell
cd frontend

npm test
```

Frontend tests cover:
- Empty input validation.
- Analysis rendering.
- Deliverables checklist interactions.
- Inline brief editing.
- Clipboard copy functionality.
- API error handling.

---

## AI Modes and Current Limitations

BriefReady supports both Live AI integration and a deterministic fallback analyzer.

**Current implementation status:**
- The deterministic Demo Analyzer is available offline.
- Live AI provider configuration is supported.
- A working API key is required to use Live AI.
- The current demo environment does not have an LLM API key configured.
- The application does not require user authentication.
- External integrations are not included in the current MVP.

The interface transparently indicates which analysis mode is being used.

---

## Project Information

**Project:** BriefReady  
**Hackathon:** CodeAstra India 2026 – Round 2  
**Team:** CoderBhoomi  
**Team Leader:** Bhoomi Kumari  
**GitHub Repository:** https://github.com/bhoomi12er-oss/BriefReady-CodeAstra-2026

---

*BriefReady — Turning vague ideas into clear, actionable project requirements.*
