import { AlertCircle, ArrowRight, Eraser, Loader2, Sparkles, BookOpen } from 'lucide-react';

export function RequestInputPanel({
  requestText,
  onChangeText,
  onAnalyze,
  onClear,
  examples,
  isLoading,
  validationError,
}) {
  const charCount = requestText.length;
  const wordCount = requestText.trim() ? requestText.trim().split(/\s+/).length : 0;

  const handleSubmit = (e) => {
    e.preventDefault();
    onAnalyze();
  };

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
      <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-base font-semibold text-navy-900 sm:text-lg">
            1. Paste Raw Project Request
          </h2>
          <p className="mt-0.5 text-sm text-slate-500">
            Drop a client email, chat message, or hackathon pitch. BriefReady separates facts from
            assumptions and preserves your exact original text.
          </p>
        </div>
        {requestText.trim().length > 0 && (
          <button
            type="button"
            onClick={onClear}
            disabled={isLoading}
            className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-800 disabled:opacity-50"
          >
            <Eraser className="h-3.5 w-3.5" />
            Clear
          </button>
        )}
      </div>

      {/* Example Prompt Chips */}
      {examples.length > 0 && (
        <div className="mb-4">
          <div className="mb-2 flex items-center gap-1.5 text-xs font-medium text-slate-500">
            <BookOpen className="h-3.5 w-3.5 text-brand-600" />
            <span>Try a sample scenario:</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {examples.map((ex) => {
              const isSelected = requestText === ex.request_text;
              return (
                <button
                  key={ex.id}
                  type="button"
                  disabled={isLoading}
                  onClick={() => onChangeText(ex.request_text)}
                  className={`group inline-flex items-center gap-2 rounded-lg border px-3 py-1.5 text-left text-xs transition ${
                    isSelected
                      ? 'border-brand-500 bg-brand-50 text-brand-800 shadow-sm'
                      : 'border-slate-200 bg-slate-50/70 text-slate-700 hover:border-brand-300 hover:bg-brand-50/40'
                  }`}
                  title={ex.description}
                >
                  <span className="font-semibold">{ex.title}</span>
                  <span
                    className={`rounded px-1.5 py-0.5 text-[10px] font-medium ${
                      isSelected
                        ? 'bg-brand-200/70 text-brand-900'
                        : 'bg-slate-200/70 text-slate-600'
                    }`}
                  >
                    {ex.tag}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <label htmlFor="project-request-input" className="sr-only">
          Project Request Text
        </label>
        <textarea
          id="project-request-input"
          rows={6}
          value={requestText}
          onChange={(e) => onChangeText(e.target.value)}
          disabled={isLoading}
          placeholder="Example: Hi team, we need a modern, simple, user-friendly website for our startup with a contact form and mobile support. We want to launch ASAP..."
          className={`w-full resize-y rounded-xl border bg-slate-50/60 p-4 text-sm leading-relaxed text-navy-900 placeholder-slate-400 transition focus:bg-white focus:outline-none focus:ring-2 ${
            validationError
              ? 'border-rose-300 focus:border-rose-500 focus:ring-rose-200'
              : 'border-slate-200 focus:border-brand-600 focus:ring-brand-100'
          }`}
        />

        {validationError && (
          <div
            role="alert"
            className="mt-2.5 flex items-center gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-xs font-medium text-rose-700"
          >
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{validationError}</span>
          </div>
        )}

        <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
          <div className="text-xs text-slate-500">
            <span>{wordCount} words</span>
            <span className="mx-1.5 text-slate-300">•</span>
            <span>{charCount} / 15,000 characters</span>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="inline-flex items-center gap-2 rounded-xl bg-brand-700 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-brand-800 focus:outline-none focus:ring-2 focus:ring-brand-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-70"
          >
            {isLoading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                <span>Analysing Requirements...</span>
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                <span>Analyse Requirements</span>
                <ArrowRight className="h-4 w-4" />
              </>
            )}
          </button>
        </div>
      </form>
    </section>
  );
}

