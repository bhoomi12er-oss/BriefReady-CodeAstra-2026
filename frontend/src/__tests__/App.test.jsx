import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import App from '../App';

const MOCK_ANALYSIS_RESPONSE = {
  original_request: 'We need a modern website with a contact form ASAP.',
  analysis_mode: 'demo_fallback',
  provider_label: 'Deterministic Demo Analyzer (Offline / Rule-Based)',
  fallback_reason: 'No LLM_API_KEY configured in backend environment; running Deterministic Demo Analyzer.',
  analyzed_at: '2026-12-06T12:00:00Z',
  project_overview: {
    title: 'We need a modern website with a contact form ASAP',
    summary: 'Structured brief generated from the original client request.',
    target_audience: 'To be confirmed',
    timeline: 'To be confirmed',
    budget: 'To be confirmed',
  },
  confirmed: [
    {
      id: 'CONF-1',
      requirement: 'Contact form functionality (contact form)',
      category: 'Feature',
      source_phrase: 'contact form',
    },
  ],
  unclear: [
    {
      id: 'UNC-1',
      term_or_requirement: 'Ambiguous term "modern"',
      source_phrase: 'We need a modern website with a contact form ASAP',
      clarification_needed: 'Define visual references or brand guidelines.',
      ambiguity_type: 'Subjective Quality',
    },
  ],
  missing: [
    {
      id: 'MISS-1',
      topic: 'Target Launch Deadline & Milestones',
      description: 'No concrete calendar deadline is specified.',
      impact_area: 'Schedule',
      status: 'To be confirmed',
    },
  ],
  deliverables: [
    {
      id: 'DEL-1',
      title: 'Contact Form with Validation & Submission Handling',
      description: 'Build validated contact form fields.',
      source_evidence: 'contact form',
      completed: false,
    },
  ],
  client_questions: [
    {
      id: 'Q-1',
      question: 'What is your exact target launch date?',
      priority: 'P1 - Critical',
      impact_areas: ['Schedule', 'Delivery'],
      why_it_matters: 'Determines sprint capacity and realistic QA time.',
      related_missing_topic: 'Target Launch Deadline & Milestones',
    },
  ],
  generated_brief: {
    project_overview: 'Project Title: Sample\nTarget Timeline: To be confirmed',
    confirmed_requirements: '- [Feature] Contact form functionality',
    unclear_requirements: '- Ambiguous term "modern"',
    missing_decisions: '- Target Launch Deadline & Milestones — Status: To be confirmed',
    scope_and_deliverables: '- [ ] Contact Form with Validation & Submission Handling',
    open_questions: '1. [P1 - Critical] What is your exact target launch date?',
  },
};

describe('BriefReady App workflow', () => {
  beforeEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  it('validates empty input before submitting', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue({
      ok: true,
      json: async () => ({ status: 'ok', live_ai_configured: false, provider: 'openai', model: 'gpt-4o-mini', force_demo_mode: false }),
    });

    const user = userEvent.setup();
    const writeTextSpy = vi
      .spyOn(navigator.clipboard, 'writeText')
      .mockResolvedValue(undefined);
    render(<App />);

    await user.click(screen.getByRole('button', { name: /analyse requirements/i }));
    expect(screen.getByRole('alert')).toHaveTextContent(/please paste a project request/i);
  });

  it('analyses request, allows checklist toggling, editing brief, and copying', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (url) => {
      if (String(url).includes('/api/health')) {
        return {
          ok: true,
          json: async () => ({ status: 'ok', live_ai_configured: false, provider: 'openai', model: 'gpt-4o-mini', force_demo_mode: false }),
        };
      }
      if (String(url).includes('/api/examples')) {
        return { ok: true, json: async () => [] };
      }
      if (String(url).includes('/api/analyze')) {
        return { ok: true, json: async () => MOCK_ANALYSIS_RESPONSE };
      }
      throw new Error(`Unexpected URL: ${url}`);
    });

    const user = userEvent.setup();
    const writeTextSpy = vi
      .spyOn(navigator.clipboard, 'writeText')
      .mockResolvedValue(undefined);
    render(<App />);

    const input = screen.getByLabelText(/project request text/i);
    await user.type(input, 'We need a modern website with a contact form ASAP.');
    await user.click(screen.getByRole('button', { name: /analyse requirements/i }));

    await waitFor(() => {
      expect(screen.getByText(/deterministic demo mode \(fallback\)/i)).toBeInTheDocument();
    });

    expect(screen.getByText('Contact form functionality (contact form)')).toBeInTheDocument();
    expect(screen.getByText('Ambiguous term "modern"')).toBeInTheDocument();
    expect(screen.getByText('Target Launch Deadline & Milestones')).toBeInTheDocument();

    // Toggle deliverable checklist item
    const checkbox = screen.getByRole('checkbox');
    expect(checkbox).not.toBeChecked();
    await user.click(checkbox);
    expect(checkbox).toBeChecked();
    expect(screen.getByText(/1 of 1 deliverables completed/i)).toBeInTheDocument();

    // Edit Project Overview section
    const overviewTextarea = screen.getByLabelText(/^project overview$/i);
    await user.clear(overviewTextarea);
    await user.type(overviewTextarea, 'Updated custom overview');
    expect(overviewTextarea).toHaveValue('Updated custom overview');
    expect(screen.getByText('Edited')).toBeInTheDocument();

    // Copy individual section
    await user.click(screen.getByRole('button', { name: /copy project overview/i }));
    expect(writeTextSpy).toHaveBeenCalledWith(
      expect.stringContaining('Updated custom overview')
    );
    expect(screen.getByText(/copied!/i)).toBeInTheDocument();

    // Copy full brief
    await user.click(screen.getByRole('button', { name: /copy full brief/i }));
    expect(writeTextSpy).toHaveBeenCalledWith(
      expect.stringContaining('Original Request (Preserved)')
    );
  });

  it('handles API failure gracefully', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (url) => {
      if (String(url).includes('/api/analyze')) {
        return {
          ok: false,
          status: 500,
          json: async () => ({ detail: 'Internal backend failure' }),
        };
      }
      return { ok: true, json: async () => [] };
    });

    const user = userEvent.setup();
    const writeTextSpy = vi
      .spyOn(navigator.clipboard, 'writeText')
      .mockResolvedValue(undefined);
    render(<App />);

    const input = screen.getByLabelText(/project request text/i);
    await user.type(input, 'Build a booking portal for a dental clinic.');
    await user.click(screen.getByRole('button', { name: /analyse requirements/i }));

    await waitFor(() => {
      expect(screen.getByText(/analysis request failed/i)).toBeInTheDocument();
    });
    expect(screen.getByRole('alert')).toHaveTextContent(/internal backend failure/i);
  });
});

