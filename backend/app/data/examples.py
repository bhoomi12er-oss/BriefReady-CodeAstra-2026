"""Curated example project requests covering vague, partial, and complete scenarios."""

from app.models import ExamplePrompt

EXAMPLE_PROMPTS: list[ExamplePrompt] = [
    ExamplePrompt(
        id="vague-agency-site",
        title="Vague SaaS Marketing Website",
        tag="Vague Request",
        description="Typical ambiguous client email with subjective adjectives and missing scope, budget, and deadline.",
        request_text=(
            "Hi team, we need a modern, clean, and user-friendly website for our B2B accounting startup. "
            "It should explain our product clearly, have a contact form, and look professional on mobile and desktop. "
            "We want something simple that we can launch ASAP. Please share how fast you can build this."
        ),
    ),
    ExamplePrompt(
        id="campus-event-app",
        title="Campus Event & QR Check-In App",
        tag="Partial Spec",
        description="Student team request with concrete features but unclear UX terms and missing ownership/hosting.",
        request_text=(
            "Build a web app for our college tech fest (CodeAstra 2026) with student registration, "
            "a schedule page, and QR code check-in for volunteers. We also need a simple admin dashboard "
            "to export attendee lists to CSV. Needs to be fast and intuitive before the fest next month."
        ),
    ),
    ExamplePrompt(
        id="detailed-clinic-portal",
        title="Dental Clinic Booking Portal",
        tag="Well-Defined",
        description="Structured request with explicit pages, integrations, deadline, and budget, leaving minor items TBC.",
        request_text=(
            "We need a patient appointment booking web application for BrightSmile Dental Clinic. "
            "Required pages: Home, Services, Doctors Directory, Online Booking Flow, and Admin Calendar. "
            "Patients must be able to pick a dentist, choose a 30-minute slot, and receive an email confirmation via SendGrid. "
            "Target launch date is 15 January 2027. Fixed budget is $4,500. "
            "Clinic staff will provide all doctor photos and service descriptions."
        ),
    ),
    ExamplePrompt(
        id="ambiguous-redesign",
        title="E-Commerce App Redesign",
        tag="Ambiguous Scope",
        description="Redesign brief full of subjective UX expectations and unbounded scope phrases.",
        request_text=(
            "Our current online store feels outdated and slow. We want a sleek redesign with better UX, "
            "seamless checkout, and scalable architecture so conversions go up. Maybe add loyalty points or wishlist later. "
            "Need a quick turnaround for the upcoming festive sale."
        ),
    ),
]

