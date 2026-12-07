import { Cpu, Sparkles, Info } from 'lucide-react';

export function AnalysisModeBanner({ analysisMode, providerLabel, fallbackReason, analyzedAt }) {
  const isLive = analysisMode === 'live_ai';
  const formattedTime = analyzedAt
    ? new Date(analyzedAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    : '';

  return (
    <div
      className={`animate-fade-in-up flex flex-wrap items-start justify-between gap-3 rounded-xl border px-4 py-3 text-sm ${
        isLive
          ? 'border-emerald-200 bg-emerald-50/70 text-emerald-950'
          : 'border-amber-200 bg-amber-50/80 text-amber-950'
      }`}
    >
      <div className="flex items-start gap-2.5">
        <div
          className={`mt-0.5 rounded-lg p-1.5 ${
            isLive ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'
          }`}
        >
          {isLive ? <Sparkles className="h-4 w-4" /> : <Cpu className="h-4 w-4" />}
        </div>
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-semibold">
              {isLive ? 'Live AI Analysis' : 'Deterministic Demo Mode (Fallback)'}
            </span>
            <span
              className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${
                isLive ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
              }`}
            >
              {providerLabel}
            </span>
          </div>
          {!isLive && fallbackReason && (
            <p className="mt-1 flex items-center gap-1.5 text-xs text-amber-800">
              <Info className="h-3.5 w-3.5 shrink-0" />
              <span>{fallbackReason}</span>
            </p>
          )}
        </div>
      </div>

      {formattedTime && (
        <span className="text-xs font-medium opacity-75">Analysed at {formattedTime}</span>
      )}
    </div>
  );
}

