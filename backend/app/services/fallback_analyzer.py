"""Deterministic demo and fallback requirement analyzer.

Produces structured, evidence-traced requirement analyses without calling an external LLM.
Every Confirmed and Unclear item quotes an exact substring from `original_request`.
Never fabricates unsupported deliverables or marks AI assumptions as confirmed facts.
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Optional

from app.models import (
    AnalyzeResponse,
    ClientQuestion,
    ConfirmedRequirement,
    DeliverableItem,
    GeneratedBrief,
    MissingInformation,
    ProjectOverview,
    UnclearRequirement,
)

AMBIGUOUS_TERMS: list[tuple[str, str, str]] = [
    (r"\bmodern\b", "Subjective Quality", "Define visual references, brand guidelines, or UI patterns that represent 'modern' to the stakeholder."),
    (r"\bclean\b", "Subjective Quality", "Clarify layout density, whitespace preferences, and specific design references."),
    (r"\bsleek\b", "Subjective Quality", "Request 2-3 reference sites/apps to align on visual style and motion expectations."),
    (r"\bprofessional\b", "Subjective Quality", "Specify brand tone, typography, and visual standards expected for the target audience."),
    (r"\buser[- ]friendly\b", "Subjective Quality", "Define measurable usability goals, accessibility standards (e.g., WCAG AA), or key user journeys."),
    (r"\bintuitive\b", "Subjective Quality", "Clarify what workflows must require zero training and how usability will be tested."),
    (r"\bbetter ux\b", "Subjective Quality", "Identify specific friction points in the current experience and target conversion/usability metrics."),
    (r"\bseamless\b", "Ambiguous Functionality", "Specify exact steps, guest checkout rules, or integrations required to make the flow friction-free."),
    (r"\bsimple\b", "Unbounded Scope", "Clarify which features are in scope for v1 vs excluded to keep it 'simple'."),
    (r"\bfast\b", "Undefined Metric", "Clarify whether 'fast' refers to page load latency (<2s), checkout speed, or delivery timeline."),
    (r"\bquickly\b|\bquick\b", "Vague Timeline", "Replace with a specific target launch date, milestone dates, or sprint deadline."),
    (r"\basap\b", "Vague Timeline", "Confirm an exact calendar deadline and whether phased delivery is acceptable."),
    (r"\bsoon\b|\bnext month\b", "Vague Timeline", "Lock down exact kickoff date, UAT window, and hard go-live date."),
    (r"\bscalable\b", "Undefined Metric", "Specify expected concurrent users, peak traffic, or data volume targets."),
    (r"\bmaybe\b|\blater\b|\betc\.?\b|\band more\b", "Unbounded Scope", "Explicitly decide whether these items are out of scope for Phase 1 or require an estimate."),
    (r"\boutdated\b|\bslow\b", "Ambiguous Functionality", "Gather analytics, Lighthouse scores, or concrete complaints about the existing product."),
    (r"\bconversions? go up\b", "Undefined Metric", "Establish baseline conversion rates and measurable success KPIs."),
]

CONCRETE_PATTERNS: list[tuple[str, str, str]] = [
    (r"\b(?:web\s*app(?:lication)?|website|site|portal|landing page|online store|e-commerce)\b", "Platform", "Web platform requested"),
    (r"\bmobile and desktop\b|\bresponsive\b|\bmobile\b", "Design", "Responsive / multi-device support (mobile and desktop)"),
    (r"\bcontact form\b", "Feature", "Contact form functionality"),
    (r"\b(?:student\s+)?registration\b|\bsign[- ]?up\b", "Feature", "User / student registration flow"),
    (r"\bschedule page\b|\bcalendar\b|\bbooking flow\b|\bappointment booking\b", "Feature", "Scheduling / booking functionality"),
    (r"\bqr(?:\s*code)?\s*check[- ]?in\b", "Feature", "QR code check-in capability"),
    (r"\badmin\s*(?:dashboard|calendar|panel)\b", "Feature", "Administrative management interface"),
    (r"\bexport\b[^.?!,\n]{0,40}\bcsv\b|\bcsv\b", "Feature", "CSV data export capability"),
    (r"\bemail confirmation\b|\bsendgrid\b", "Integrations", "Automated email confirmation / SendGrid integration"),
    (r"\bdoctors?\s*directory\b", "Pages", "Doctors directory page"),
    (r"\b30[- ]minute slot\b", "Business Logic", "30-minute appointment slot duration"),
    (r"\bredesign\b", "Scope", "Redesign of an existing digital product"),
    (r"\bcheckout\b", "Feature", "Checkout workflow"),
    (r"\bb2b accounting startup\b", "Audience", "Target context: B2B accounting startup"),
    (r"\bcollege tech fest[^.?!,\n]*", "Audience", "Target event / audience identified"),
    (r"\bpatient[s]?\b|\bdental clinic\b", "Audience", "Target users: dental clinic patients and staff"),
    (r"\bfixed budget is \$[\d,]+|\$[\d,]+", "Budget", "Explicit project budget stated"),
    (r"\btarget launch date is [^.?!,\n]+|\b\d{1,2}\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{4}\b", "Timeline", "Explicit target launch date specified"),
    (r"\bclinic staff will provide [^.?!,\n]+", "Content Ownership", "Client-supplied content ownership defined"),
    (r"\brequired pages:\s*[^.?!\n]+", "Pages", "Explicit list of required pages specified"),
]


def _extract_sentence_around(text: str, start: int, end: int) -> str:
    """Return the exact clause or short phrase from `text` containing [start, end]."""
    left_boundaries = [text.rfind(sep, 0, start) for sep in (".", "!", "?", "\n")]
    left = max(left_boundaries) + 1
    right_candidates = [pos for sep in (".", "!", "?", "\n") if (pos := text.find(sep, end)) != -1]
    right = min(right_candidates) if right_candidates else len(text)
    snippet = text[left:right].strip()
    if len(snippet) > 140:
        # Narrow around match while keeping whole words
        win_start = max(left, start - 45)
        win_end = min(right, end + 45)
        while win_start > left and text[win_start - 1] != " ":
            win_start -= 1
        while win_end < right and text[win_end] != " ":
            win_end += 1
        snippet = text[win_start:win_end].strip()
    return snippet


def _extract_confirmed_requirements(text: str) -> list[ConfirmedRequirement]:
    confirmed: list[ConfirmedRequirement] = []
    seen_phrases: set[str] = set()

    for pattern, category, label in CONCRETE_PATTERNS:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            exact_match = text[match.start():match.end()].strip()
            clause = _extract_sentence_around(text, match.start(), match.end())
            source_phrase = exact_match if len(exact_match) >= 12 else clause
            # Ensure source_phrase is literally in text
            if source_phrase not in text:
                source_phrase = exact_match
            key = (category, source_phrase.lower())
            if key in seen_phrases or not source_phrase:
                continue
            seen_phrases.add(key)

            req_text = label
            if category in {"Budget", "Timeline", "Pages", "Content Ownership", "Audience"}:
                req_text = f"{label}: {exact_match}"
            else:
                req_text = f"{label} ({exact_match})"

            confirmed.append(
                ConfirmedRequirement(
                    id=f"CONF-{len(confirmed) + 1}",
                    requirement=req_text,
                    category=category,
                    source_phrase=source_phrase,
                )
            )

    return confirmed


def _extract_unclear_requirements(text: str) -> list[UnclearRequirement]:
    unclear: list[UnclearRequirement] = []
    seen_terms: set[str] = set()

    for pattern, ambiguity_type, clarification in AMBIGUOUS_TERMS:
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            exact_term = text[match.start():match.end()].strip()
            phrase = _extract_sentence_around(text, match.start(), match.end())
            if phrase not in text:
                phrase = exact_term
            norm = f"{exact_term.lower()}::{phrase.lower()}"
            if norm in seen_terms:
                continue
            seen_terms.add(norm)
            unclear.append(
                UnclearRequirement(
                    id=f"UNC-{len(unclear) + 1}",
                    term_or_requirement=f'Ambiguous term "{exact_term}"',
                    source_phrase=phrase,
                    clarification_needed=clarification,
                    ambiguity_type=ambiguity_type,
                )
            )

    return unclear


def _detect_missing_info(text: str, confirmed: list[ConfirmedRequirement]) -> list[MissingInformation]:
    lower = text.lower()
    missing: list[MissingInformation] = []

    has_deadline = bool(
        re.search(r"\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*\s+\d{4}\b", lower)
        or re.search(r"\b(?:by|before|deadline|launch date)\s+(?:is\s+)?(?:\d{4}-\d{2}-\d{2}|\w+\s+\d{1,2})\b", lower)
        or re.search(r"\b\d+\s+(?:weeks?|days?|months?)\b", lower)
    )
    if not has_deadline:
        missing.append(
            MissingInformation(
                id=f"MISS-{len(missing) + 1}",
                topic="Target Launch Deadline & Milestones",
                description="No concrete calendar deadline, milestone schedule, or UAT window is specified.",
                impact_area="Schedule",
            )
        )

    has_budget = bool(re.search(r"[\$€£₹]\s*\d+|\bbudget\b|\bfixed price\b|\bhourly\b", lower))
    if not has_budget:
        missing.append(
            MissingInformation(
                id=f"MISS-{len(missing) + 1}",
                topic="Budget & Commercial Constraints",
                description="No budget range, pricing model, or third-party service cost limit is stated.",
                impact_area="Cost",
            )
        )

    has_pages = bool(re.search(r"\brequired pages\b|\bpages?:\b|\bhome\b|\babout\b|\bpricing\b|\bschedule page\b", lower))
    if not has_pages:
        missing.append(
            MissingInformation(
                id=f"MISS-{len(missing) + 1}",
                topic="Complete Page / Screen Inventory",
                description="The exact list of pages, views, or user flows required for launch is not defined.",
                impact_area="Scope",
            )
        )

    has_content_ownership = bool(re.search(r"\bprovide\b|\bcopywriting\b|\bbrand guidelines\b|\bassets\b|\bcontent\b", lower))
    if not has_content_ownership:
        missing.append(
            MissingInformation(
                id=f"MISS-{len(missing) + 1}",
                topic="Content, Copy & Brand Asset Ownership",
                description="It is unspecified who will supply copywriting, logos, imagery, and brand guidelines.",
                impact_area="Delivery",
            )
        )

    has_acceptance = bool(re.search(r"\bacceptance criteria\b|\bsuccess metric\b|\bwcag\b|\blighthouse\b|\bkpi\b", lower))
    if not has_acceptance:
        missing.append(
            MissingInformation(
                id=f"MISS-{len(missing) + 1}",
                topic="Acceptance Criteria & Definition of Done",
                description="No objective testing, browser support, performance, or sign-off criteria are provided.",
                impact_area="Delivery",
            )
        )

    has_hosting = bool(re.search(r"\bhost(?:ing)?\b|\baws\b|\bvercel\b|\bnetlify\b|\bdomain\b|\bdeploy\b", lower))
    if not has_hosting:
        missing.append(
            MissingInformation(
                id=f"MISS-{len(missing) + 1}",
                topic="Hosting, Domain & Deployment Ownership",
                description="Target hosting environment, domain setup, and post-launch maintenance responsibility are unstated.",
                impact_area="Delivery",
            )
        )

    has_roles = bool(re.search(r"\badmin\b|\bvolunteer\b|\bpatient\b|\bdentist\b|\brole\b|\blogin\b|\bauth", lower))
    if not has_roles:
        missing.append(
            MissingInformation(
                id=f"MISS-{len(missing) + 1}",
                topic="User Roles, Authentication & Permissions",
                description="It is unclear whether user accounts, authentication, or admin editing permissions are required.",
                impact_area="Scope",
            )
        )

    return missing


def _build_deliverables(confirmed: list[ConfirmedRequirement], text: str) -> list[DeliverableItem]:
    """Generate actionable deliverables strictly anchored to confirmed request phrases."""
    deliverables: list[DeliverableItem] = []
    seen_titles: set[str] = set()

    def add_item(title: str, description: str, evidence: str) -> None:
        if title in seen_titles:
            return
        seen_titles.add(title)
        deliverables.append(
            DeliverableItem(
                id=f"DEL-{len(deliverables) + 1}",
                title=title,
                description=description,
                source_evidence=evidence,
                completed=False,
            )
        )

    for item in confirmed:
        cat = item.category
        src = item.source_phrase
        low = src.lower()

        if cat == "Platform":
            add_item(
                "Core Web Application Setup & Architecture",
                "Initialize repository, build pipeline, and core web structure corresponding to the requested web platform.",
                src,
            )
        elif cat == "Design":
            add_item(
                "Responsive Desktop & Mobile UI Implementation",
                "Implement responsive layouts verified across desktop and mobile viewports.",
                src,
            )
        elif "contact form" in low:
            add_item(
                "Contact Form with Validation & Submission Handling",
                "Build validated contact form fields and wire submission routing (recipient destination to be confirmed).",
                src,
            )
        elif "registration" in low:
            add_item(
                "Registration Workflow & Form Validation",
                "Build attendee/user registration capture and confirmation state.",
                src,
            )
        elif "schedule" in low or "booking" in low or "calendar" in low:
            add_item(
                "Scheduling / Appointment Booking Flow",
                "Implement slot/schedule viewing and selection workflow based on stated rules.",
                src,
            )
        elif "qr" in low:
            add_item(
                "QR Code Check-In Module",
                "Generate/scan attendee QR codes to support check-in workflow.",
                src,
            )
        elif "admin" in low:
            add_item(
                "Administrative Dashboard View",
                "Create protected admin view to inspect and manage submitted records.",
                src,
            )
        elif "csv" in low:
            add_item(
                "CSV Export Endpoint / Action",
                "Implement structured CSV export of stored records.",
                src,
            )
        elif "sendgrid" in low or "email" in low:
            add_item(
                "Automated Email Notification Integration",
                "Integrate transactional email confirmation workflow (e.g., SendGrid).",
                src,
            )
        elif cat == "Pages":
            add_item(
                "Specified Core Pages Implementation",
                f"Build and route the explicitly requested pages ({src}).",
                src,
            )
        elif "checkout" in low:
            add_item(
                "Checkout Flow Redesign",
                "Redesign the checkout screens and step transitions based on existing store capabilities.",
                src,
            )
        elif "redesign" in low:
            add_item(
                "UI/UX Redesign Specification & Refresh",
                "Audit current screens and deliver updated UI components aligned with agreed brand references.",
                src,
            )

    if not deliverables:
        excerpt = text.strip()[:90]
        add_item(
            "Discovery & Scope Alignment Workshop",
            "Confirm concrete pages, features, and acceptance criteria before committing implementation tasks.",
            excerpt,
        )

    return deliverables


def _build_client_questions(
    missing: list[MissingInformation],
    unclear: list[UnclearRequirement],
) -> list[ClientQuestion]:
    questions: list[ClientQuestion] = []

    question_map: dict[str, tuple[str, str, list[str], str]] = {
        "Target Launch Deadline & Milestones": (
            "P1 - Critical",
            "What is your exact target launch date, and are there any fixed external events or hard milestones?",
            ["Schedule", "Delivery"],
            "Determines sprint capacity, whether phased delivery is required, and realistic QA time.",
        ),
        "Budget & Commercial Constraints": (
            "P1 - Critical",
            "What is your approved budget range (including third-party APIs or hosting fees)?",
            ["Cost", "Scope"],
            "Prevents proposing architecture or custom features that exceed financial constraints.",
        ),
        "Complete Page / Screen Inventory": (
            "P1 - Critical",
            "Which exact pages, screens, and user flows must be included in the initial launch?",
            ["Scope", "Cost", "Schedule"],
            "Every additional page or workflow directly changes design, development, and testing effort.",
        ),
        "User Roles, Authentication & Permissions": (
            "P2 - High",
            "Who are the distinct user roles, and do any areas require login, role permissions, or admin controls?",
            ["Scope", "Delivery"],
            "Authentication and role-based access control add backend, security, and testing scope.",
        ),
        "Content, Copy & Brand Asset Ownership": (
            "P2 - High",
            "Who will provide final copy, imagery, logos, and brand guidelines, and by what date?",
            ["Schedule", "Delivery"],
            "Missing client content is one of the most common causes of launch delays.",
        ),
        "Acceptance Criteria & Definition of Done": (
            "P2 - High",
            "What measurable acceptance criteria (supported browsers, performance targets, sign-off process) define project completion?",
            ["Delivery", "Scope"],
            "Establishes an objective Definition of Done and avoids subjective revision loops.",
        ),
        "Hosting, Domain & Deployment Ownership": (
            "P3 - Medium",
            "Where will the application be hosted, who owns the domain/cloud accounts, and who handles post-launch support?",
            ["Delivery", "Cost"],
            "Clarifies infrastructure billing, DevOps access, and handover responsibilities.",
        ),
    }

    for miss in missing:
        spec = question_map.get(miss.topic)
        if spec:
            priority, q_text, impacts, why = spec
        else:
            priority = "P2 - High"
            q_text = f"Could you clarify the expectations around {miss.topic.lower()}?"
            impacts = [miss.impact_area]
            why = miss.description

        questions.append(
            ClientQuestion(
                id=f"Q-{len(questions) + 1}",
                question=q_text,
                priority=priority,  # type: ignore[arg-type]
                impact_areas=impacts,  # type: ignore[arg-type]
                why_it_matters=why,
                related_missing_topic=miss.topic,
            )
        )

    if unclear:
        terms = ", ".join(dict.fromkeys(u.term_or_requirement.replace("Ambiguous term ", "") for u in unclear[:4]))
        questions.append(
            ClientQuestion(
                id=f"Q-{len(questions) + 1}",
                question=f"You mentioned subjective or open-ended terms ({terms}). Could you share 2–3 reference examples or concrete criteria for what success looks like?",
                priority="P2 - High",
                impact_areas=["Scope", "Delivery"],
                why_it_matters="Aligning on concrete benchmarks early prevents costly visual or functional rework during review.",
                related_missing_topic="Subjective Quality & Scope Definitions",
            )
        )

    priority_rank = {"P1 - Critical": 0, "P2 - High": 1, "P3 - Medium": 2}
    questions.sort(key=lambda item: priority_rank.get(item.priority, 9))
    for idx, q in enumerate(questions, start=1):
        q.id = f"Q-{idx}"

    return questions


def _infer_overview(text: str, confirmed: list[ConfirmedRequirement]) -> ProjectOverview:
    lower = text.lower()
    title = "Project Clarification Brief"
    if "dental" in lower or "brightsmile" in lower:
        title = "BrightSmile Dental Clinic Appointment Booking Portal"
    elif "codeastra" in lower or "tech fest" in lower:
        title = "CodeAstra 2026 Event & QR Check-In Web App"
    elif "accounting" in lower:
        title = "B2B Accounting Startup Marketing Website"
    elif "online store" in lower or "redesign" in lower:
        title = "E-Commerce Store UX & Checkout Redesign"
    else:
        first_sentence = re.split(r"[.!?\n]", text.strip())[0].strip()
        if first_sentence:
            title = (first_sentence[:68] + "...") if len(first_sentence) > 68 else first_sentence

    audience = next(
        (c.source_phrase for c in confirmed if c.category == "Audience"),
        "To be confirmed",
    )
    timeline = next(
        (c.source_phrase for c in confirmed if c.category == "Timeline"),
        "To be confirmed",
    )
    budget = next(
        (c.source_phrase for c in confirmed if c.category == "Budget"),
        "To be confirmed",
    )

    confirmed_count = len(confirmed)
    summary = (
        f"Structured brief generated from the original client request ({confirmed_count} confirmed "
        f"element{'s' if confirmed_count != 1 else ''} identified). "
        f"Target audience: {audience}. Timeline: {timeline}. Budget: {budget}."
    )

    return ProjectOverview(
        title=title,
        summary=summary,
        target_audience=audience,
        timeline=timeline,
        budget=budget,
    )


def build_generated_brief(
    overview: ProjectOverview,
    confirmed: list[ConfirmedRequirement],
    unclear: list[UnclearRequirement],
    missing: list[MissingInformation],
    deliverables: list[DeliverableItem],
    questions: list[ClientQuestion],
) -> GeneratedBrief:
    """Assemble the 6 editable brief sections with explicit 'To be confirmed' labels."""
    overview_text = (
        f"Project Title: {overview.title}\n"
        f"Summary: {overview.summary}\n"
        f"Target Audience: {overview.target_audience or 'To be confirmed'}\n"
        f"Target Timeline: {overview.timeline or 'To be confirmed'}\n"
        f"Budget: {overview.budget or 'To be confirmed'}"
    )

    if confirmed:
        confirmed_text = "\n".join(
            f"- [{c.category}] {c.requirement}\n  Evidence: \"{c.source_phrase}\""
            for c in confirmed
        )
    else:
        confirmed_text = "- No unambiguous technical or commercial requirements confirmed yet (To be confirmed)."

    if unclear:
        unclear_text = "\n".join(
            f"- {u.term_or_requirement} ({u.ambiguity_type})\n  Source phrase: \"{u.source_phrase}\"\n  Clarification needed: {u.clarification_needed}"
            for u in unclear
        )
    else:
        unclear_text = "- No major ambiguous terms detected."

    if missing:
        missing_text = "\n".join(
            f"- {m.topic} [{m.impact_area} Impact] — Status: {m.status}\n  Gap: {m.description}"
            for m in missing
        )
    else:
        missing_text = "- All core planning decisions appear addressed."

    if deliverables:
        scope_text = "\n".join(
            f"- [ ] {d.title}: {d.description}\n  Anchored to: \"{d.source_evidence}\""
            for d in deliverables
        )
    else:
        scope_text = "- Scope and deliverables: To be confirmed pending discovery."

    if questions:
        questions_text = "\n".join(
            f"{idx}. [{q.priority}] ({', '.join(q.impact_areas)}) {q.question}\n   Why it matters: {q.why_it_matters}"
            for idx, q in enumerate(questions, start=1)
        )
    else:
        questions_text = "No open client questions remaining."

    return GeneratedBrief(
        project_overview=overview_text,
        confirmed_requirements=confirmed_text,
        unclear_requirements=unclear_text,
        missing_decisions=missing_text,
        scope_and_deliverables=scope_text,
        open_questions=questions_text,
    )


def analyze_with_fallback(request_text: str, fallback_reason: Optional[str] = None) -> AnalyzeResponse:
    """Run deterministic, evidence-traced requirement analysis."""
    confirmed = _extract_confirmed_requirements(request_text)
    unclear = _extract_unclear_requirements(request_text)
    missing = _detect_missing_info(request_text, confirmed)
    deliverables = _build_deliverables(confirmed, request_text)
    questions = _build_client_questions(missing, unclear)
    overview = _infer_overview(request_text, confirmed)
    brief = build_generated_brief(overview, confirmed, unclear, missing, deliverables, questions)

    return AnalyzeResponse(
        original_request=request_text,
        analysis_mode="demo_fallback",
        provider_label="Deterministic Demo Analyzer (Offline / Rule-Based)",
        fallback_reason=fallback_reason or "Demo mode active: deterministic rule-based extraction.",
        analyzed_at=datetime.now(timezone.utc).isoformat(),
        project_overview=overview,
        confirmed=confirmed,
        unclear=unclear,
        missing=missing,
        deliverables=deliverables,
        client_questions=questions,
        generated_brief=brief,
    )

