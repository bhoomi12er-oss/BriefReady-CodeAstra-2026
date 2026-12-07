import { FileCheck2, RotateCcw, Sparkles, Cpu } from 'lucide-react';

export function Header({ health, selectedMode, onModeChange, onReset, hasResults }) {
  const liveConfigured = Boolean(health?.live_ai_configured);

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6 lg:px-8">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-navy-900 text-white shadow-sm ring-1 ring-navy-800">
            <FileCheck2 className="h-5 w-5 text-brand-400" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-lg font-bold tracking-tight text-navy-900">BriefReady</h1>
              <span className="rounded-full bg-brand-50 px-2 py-0.5 text-[11px] font-semibold text-brand-700 ring-1 ring-brand-200">
                MVP
              </span>
            </div>
            <p className="text-xs text-slate-500">
              AI Requirement Clarification &amp; Project Brief System
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          {/* Provider configuration badge */}
          <div
            className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium ring-1 ${
              liveConfigured
                ? 'bg-emerald-50 text-emerald-700 ring-emerald-200'
                : 'bg-amber-50 text-amber-800 ring-amber-200'
            }`}
            title={
              liveConfigured
                ? `Configured provider: ${health?.provider} (${health?.model})`
                : 'No LLM_API_KEY configured on backend — Deterministic Demo Mode ready'
            }
          >
            {liveConfigured ? (
              <>
                <Sparkles className="h-3.5 w-3.5" />
                <span>Live AI Ready ({health?.provider})</span>
              </>
            ) : (
              <>
                <Cpu className="h-3.5 w-3.5" />
                <span>Demo Fallback Mode</span>
              </>
            )}
          </div>

          {/* Mode toggle */}
          <div
            className="inline-flex rounded-lg border border-slate-200 bg-slate-50 p-0.5 text-xs"
            role="group"
            aria-label="Analysis mode selection"
          >
            <button
              type="button"
              onClick={() => onModeChange('auto')}
              className={`rounded-md px-2.5 py-1 font-medium transition ${
                selectedMode === 'auto'
                  ? 'bg-white text-navy-900 shadow-sm'
                  : 'text-slate-600 hover:text-navy-900'
              }`}
            >
              Auto
            </button>
            <button
              type="button"
              onClick={() => onModeChange('demo')}
              className={`rounded-md px-2.5 py-1 font-medium transition ${
                selectedMode === 'demo'
                  ? 'bg-white text-brand-700 shadow-sm'
                  : 'text-slate-600 hover:text-navy-900'
              }`}
            >
              Demo Mode
            </button>
          </div>

          {hasResults && (
            <button
              type="button"
              onClick={onReset}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 hover:text-navy-900"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              <span>New Request</span>
            </button>
          )}
        </div>
      </div>
    </header>
  );
}

