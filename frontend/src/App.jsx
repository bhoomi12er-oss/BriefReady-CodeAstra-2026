import { useEffect, useRef, useState } from 'react';
import { AlertTriangle, FileCheck2, ShieldCheck, Sparkles } from 'lucide-react';
import { analyzeRequest, fetchExamples, fetchHealth } from './api/client';
import { AnalysisModeBanner } from './components/AnalysisModeBanner';
import { ClientQuestionsPanel } from './components/ClientQuestionsPanel';
import { DeliverablesChecklist } from './components/DeliverablesChecklist';
import { Header } from './components/Header';
import { OriginalRequestViewer } from './components/OriginalRequestViewer';
import { ProjectBriefEditor } from './components/ProjectBriefEditor';
import { RequestInputPanel } from './components/RequestInputPanel';
import { RequirementsBreakdown } from './components/RequirementsBreakdown';
import { SummaryStatsBar } from './components/SummaryStatsBar';
import { Toast } from './components/Toast';

const DRAFT_STORAGE_KEY = 'briefready_request_draft_v1';

const FALLBACK_EXAMPLES = [
  {
    id: 'vague-agency-site',
    title: 'Vague SaaS Marketing Website',
    tag: 'Vague Request',
    description:
      'Typical ambiguous client email with subjective adjectives and missing scope, budget, and deadline.',
    request_text:
      'Hi team, we need a modern, clean, and user-friendly website for our B2B accounting startup. It should explain our product clearly, have a contact form, and look professional on mobile and desktop. We want something simple that we can launch ASAP. Please share how fast you can build this.',
  },
  {
    id: 'campus-event-app',
    title: 'Campus Event & QR Check-In App',
    tag: 'Partial Spec',
    description:
      'Student team request with concrete features but unclear UX terms and missing ownership/hosting.',
    request_text:
      'Build a web app for our college tech fest (CodeAstra 2026) with student registration, a schedule page, and QR code check-in for volunteers. We also need a simple admin dashboard to export attendee lists to CSV. Needs to be fast and intuitive before the fest next month.',
  },
];

export default function App() {
  const [requestText, setRequestText] = useState(() => {
    try {
      return localStorage.getItem(DRAFT_STORAGE_KEY) || '';
    } catch {
      return '';
    }
  });
  const [examples, setExamples] = useState(FALLBACK_EXAMPLES);
  const [health, setHealth] = useState(null);
  const [selectedMode, setSelectedMode] = useState('auto');

  const [isLoading, setIsLoading] = useState(false);
  const [validationError, setValidationError] = useState('');
  const [apiError, setApiError] = useState('');

  const [analysis, setAnalysis] = useState(null);
  const [editableBrief, setEditableBrief] = useState(null);
  const [deliverables, setDeliverables] = useState([]);
  const [activeHighlight, setActiveHighlight] = useState(null);
  const [toast, setToast] = useState(null);

  const toastTimerRef = useRef(null);

  const showToast = (message, type = 'success') => {
    if (toastTimerRef.current) {
      clearTimeout(toastTimerRef.current);
    }
    setToast({ message, type });
    toastTimerRef.current = setTimeout(() => setToast(null), 2600);
  };

  useEffect(() => {
    try {
      localStorage.setItem(DRAFT_STORAGE_KEY, requestText);
    } catch {
      // Ignore storage quota / privacy mode errors
    }
  }, [requestText]);

  useEffect(() => {
    let mounted = true;
    fetchHealth()
      .then((data) => {
        if (mounted) setHealth(data);
      })
      .catch(() => {
        // Health check failure is handled gracefully in UI
      });

    fetchExamples()
      .then((items) => {
        if (mounted && Array.isArray(items) && items.length > 0) {
          setExamples(items);
        }
      })
      .catch(() => {
        // Keep local fallback examples if backend is offline
      });

    return () => {
      mounted = false;
    };
  }, []);

  const handleChangeText = (value) => {
    setRequestText(value);
    if (validationError) setValidationError('');
    if (apiError) setApiError('');
  };

  const handleClear = () => {
    setRequestText('');
    setValidationError('');
    setApiError('');
  };

  const handleResetAll = () => {
    setAnalysis(null);
    setEditableBrief(null);
    setDeliverables([]);
    setActiveHighlight(null);
    setValidationError('');
    setApiError('');
  };

  const handleAnalyze = async () => {
    const trimmed = requestText.trim();
    if (!trimmed) {
      setValidationError('Please paste a project request or choose a sample scenario first.');
      return;
    }
    if (trimmed.length < 10) {
      setValidationError(
        'Please enter at least 10 characters so BriefReady can extract meaningful requirements.'
      );
      return;
    }

    setValidationError('');
    setApiError('');
    setIsLoading(true);

    try {
      const result = await analyzeRequest({
        requestText,
        mode: selectedMode,
      });
      setAnalysis(result);
      setEditableBrief({ ...result.generated_brief });
      setDeliverables(result.deliverables || []);
      setActiveHighlight(null);
    } catch (err) {
      const msg =
        err?.message ||
        'Could not reach the BriefReady API. Make sure the FastAPI backend is running on port 8000.';
      setApiError(msg);
      showToast(msg, 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const handleToggleDeliverable = (id) => {
    setDeliverables((prev) =>
      prev.map((item) => (item.id === id ? { ...item, completed: !item.completed } : item))
    );
  };

  const handleUpdateBriefSection = (key, value) => {
    setEditableBrief((prev) => (prev ? { ...prev, [key]: value } : prev));
  };

  const handleResetBrief = () => {
    if (analysis?.generated_brief) {
      setEditableBrief({ ...analysis.generated_brief });
      showToast('Project brief restored to original generated version');
    }
  };

  const isBriefEdited =
    Boolean(analysis?.generated_brief && editableBrief) &&
    Object.keys(analysis.generated_brief).some(
      (k) => analysis.generated_brief[k] !== editableBrief[k]
    );

  const completedDeliverablesCount = deliverables.filter((d) => d.completed).length;

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Header
        health={health}
        selectedMode={selectedMode}
        onModeChange={setSelectedMode}
        onReset={handleResetAll}
        hasResults={Boolean(analysis)}
      />

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6 lg:px-8">
        {/* Intro Strip when no results yet */}
        {!analysis && (
          <div className="rounded-2xl border border-slate-200 bg-white px-5 py-4 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="max-w-2xl">
                <h2 className="text-base font-semibold text-navy-900">
                  Turn ambiguous project pitches into evidence-backed briefs
                </h2>
                <p className="mt-1 text-sm text-slate-600">
                  Built for freelancers, small dev agencies, and student hackathon teams. Every
                  confirmed fact is quoted verbatim from the original message—unresolved gaps are
                  explicitly flagged as <span className="font-semibold text-navy-900">To be confirmed</span>.
                </p>
              </div>
              <div className="flex flex-wrap gap-2 text-xs text-slate-600">
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-3 py-1.5 font-medium">
                  <ShieldCheck className="h-3.5 w-3.5 text-emerald-600" />
                  Zero Hallucinated Scope
                </span>
                <span className="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-3 py-1.5 font-medium">
                  <Sparkles className="h-3.5 w-3.5 text-brand-600" />
                  Editable 6-Part Brief
                </span>
              </div>
            </div>
          </div>
        )}

        {/* Step 1: Request Input */}
        <RequestInputPanel
          requestText={requestText}
          onChangeText={handleChangeText}
          onAnalyze={handleAnalyze}
          onClear={handleClear}
          examples={examples}
          isLoading={isLoading}
          validationError={validationError}
        />

        {/* API Failure Alert */}
        {apiError && (
          <div
            role="alert"
            className="flex items-start gap-3 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-900"
          >
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-rose-600" />
            <div>
              <p className="font-semibold">Analysis Request Failed</p>
              <p className="mt-0.5 text-xs text-rose-800">{apiError}</p>
            </div>
          </div>
        )}

        {/* Step 2+: Analysis Results Workspace */}
        {analysis && editableBrief && (
          <div className="animate-fade-in-up space-y-6">
            <AnalysisModeBanner
              analysisMode={analysis.analysis_mode}
              providerLabel={analysis.provider_label}
              fallbackReason={analysis.fallback_reason}
              analyzedAt={analysis.analyzed_at}
            />

            <SummaryStatsBar
              data={analysis}
              completedDeliverablesCount={completedDeliverablesCount}
            />

            <OriginalRequestViewer
              originalRequest={analysis.original_request}
              activeHighlight={activeHighlight}
            />

            <RequirementsBreakdown
              confirmed={analysis.confirmed}
              unclear={analysis.unclear}
              missing={analysis.missing}
              activeHighlight={activeHighlight}
              onSelectHighlight={setActiveHighlight}
            />

            {/* Deliverables + Client Questions */}
            <div className="grid gap-6 lg:grid-cols-2">
              <DeliverablesChecklist
                deliverables={deliverables}
                onToggleDeliverable={handleToggleDeliverable}
                onCopySuccess={(msg) => showToast(msg)}
              />
              <ClientQuestionsPanel
                questions={analysis.client_questions}
                onCopySuccess={(msg) => showToast(msg)}
              />
            </div>

            {/* Editable 6-Section Project Brief */}
            <ProjectBriefEditor
              brief={editableBrief}
              originalRequest={analysis.original_request}
              projectTitle={analysis.project_overview?.title}
              onUpdateSection={handleUpdateBriefSection}
              onResetBrief={handleResetBrief}
              isEdited={isBriefEdited}
              onCopySuccess={(msg) => showToast(msg)}
            />
          </div>
        )}
      </main>

      <footer className="mt-12 border-t border-slate-200/80 bg-white py-5">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 text-xs text-slate-500 sm:px-6 lg:px-8">
          <div className="flex items-center gap-1.5 font-medium text-navy-900">
            <FileCheck2 className="h-3.5 w-3.5 text-brand-600" />
            <span>BriefReady</span>
          </div>
          <span>CodeAstra India 2026 Round 2 MVP • Evidence-Traced Requirement Clarification</span>
        </div>
      </footer>

      <Toast toast={toast} onDismiss={() => setToast(null)} />
    </div>
  );
}

